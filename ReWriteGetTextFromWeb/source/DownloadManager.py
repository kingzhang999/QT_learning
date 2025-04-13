from time import sleep

import requests
from PyQt6.QtCore import QRunnable, pyqtSlot
from bs4 import BeautifulSoup

from Signals.DownloadManagerSignals import DownloadManagerSignals
from WholeNovelDownloadTask import WholeNovelDownloadTask
import urllib3
urllib3.disable_warnings()

class DownloadManager(QRunnable):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/96.0.4664.110 Safari/537.36 Edg/96.0.1054.62",
        "referer": "https://www.wenkuchina.com/lightnovel/2081/catalog",
    }
    def __init__(self, novel_name_volumes_dict: dict, root_page_url: str, the_starting_ui):
        super().__init__()
        self.download_manager_signals = DownloadManagerSignals()  # 下载管理器的信号槽
        self.novel_volumes_dict = novel_name_volumes_dict
        self.root_page_url = root_page_url
        self.the_starting_ui = the_starting_ui#方便每个task更新日志信息到UI
        self.tasks_list = list()

    def get_root_page_from_web(self, root_page_url):
        # 发送GET请求
        while True:
            try:
                # 发送GET请求
                response = requests.get(url=root_page_url, headers=self.headers, timeout=3.5, verify=False)

                # 检查请求是否成功
                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, 'html.parser')
                    text_list = [strs for strs in str(soup).splitlines()]
                    return text_list
                else:
                    self.download_manager_signals.error.emit('Failed to retrieve the webpage')
                    print('Failed to retrieve the webpage')
            except requests.exceptions.Timeout:
                self.download_manager_signals.error.emit('Timeout Error')
                print('Timeout Error')
                sleep(0.2)# 休眠0.2秒后重试

    def create_novel_download_tasks(self):
        for novel_name_volume in self.novel_volumes_dict.items():
            task = WholeNovelDownloadTask(root_page=self.raw_root_page,
                                          the_novel_name=novel_name_volume[0],
                                          the_novel_volume=novel_name_volume[1],
                                          the_starting_ui=self.the_starting_ui)
            self.tasks_list.append(task)

    @pyqtSlot()
    def run(self):
        #在这获取根页面是为了防止在获取根页面的时候将UI卡死。
        self.raw_root_page = self.get_root_page_from_web(self.root_page_url)#获取根页面
        self.download_manager_signals.result.emit('start executing tasks')#发送信号
        self.create_novel_download_tasks()
        for task in self.tasks_list:
            task.start_whole_task()

# if __name__ == '__main__':#测试
#     import urllib3
#     urllib3.disable_warnings()
#     test_root_page_url = "https://www.wenkuchina.com/lightnovel/2081/catalog"
#     test_the_novel_name = "樱花庄的宠物女孩短篇"
#     test_the_novel_volume = "短篇"
#     test_novel_name_volumes_dict = {test_the_novel_name: test_the_novel_volume,"樱花庄的宠物女孩第一卷": "第一卷"}
#     test_download_manager = DownloadManager(novel_name_volumes_dict=test_novel_name_volumes_dict,
#                                             root_page_url=test_root_page_url)
#     test_download_manager.create_novel_download_tasks()
#     for test_task in test_download_manager.tasks_list:
#         print(test_task.plots_list)#测试
#         print(test_task.last_plot_count)#测试
#         test_task.start_whole_task()
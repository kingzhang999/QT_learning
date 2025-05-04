import re

import requests
from PyQt6.QtCore import QObject
from bs4 import BeautifulSoup

from Signals.WholeNovelDownloadTaskSignals import WholeNovelDownloadTaskSignals
from tools.ToolBox import ToolBox


class WholeNovelDownloadTask_WenKu8:
    """
    从https://www.wenku8.net下载小说的任务类。
    """
    headers = {#定义在这里让它变成类变量(类似于静态变量,可用类名或类的实例来访问),而不是实例变量。
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/96.0.4664.110 Safari/537.36 Edg/96.0.1054.62",
        "referer": "https://www.wenku8.net/book/",
    }
    specific_text = ['上一页', '返回书页', '添加书签','添加书签 |','下一页','推荐本书 |','查看书评 |','返回书目 |'
                     '最新最全的日本动漫轻小说 轻小说文库(http://www.wenku8.com) 为你一网打尽！',
                     '轻小说文库->','-轻小说文库','内容报错','本文来自 轻小说文库'
                     '当前位置:轻之文库轻小说-懂阅读更懂创作的轻小说平台-','「」','[]','返回书目','绅士游戏online']
    special_char = ' '
    max_attempts = 3#最大尝试次数

    #标准头 = https://www.wenku8.net/novel/
    def __init__(self, root_page: list, the_novel_name: str,the_novel_volume: str, the_starting_ui=QObject(),root_page_url:str=None):
        self.download_task_signals = WholeNovelDownloadTaskSignals()
        self.download_task_signals.error.connect(the_starting_ui.write_to_log_area)
        self.download_task_signals.progress_update.connect(the_starting_ui.write_to_log_area)
        self.download_task_signals.result.connect(the_starting_ui.write_to_log_area)
        self.the_novel_name = the_novel_name#小说名
        self.the_novel_volume = the_novel_volume#小说卷数
        parttern_the_first_half_url = re.compile(r'https://www.wenku8.net/novel/\d+/\d+/')
        self.the_first_half_url = parttern_the_first_half_url.match(root_page_url).group()
        # self.is_first_page = True#是否是第一页,因为第一页的链接格式与其余页不同需要特殊处理。
        # self.is_last_page = False#是否是最后一页    #是否删除暂定
        self.root_page_text = root_page
        self.plots_list = self.create_plots_list(root_page)#格式为[(章节链接,章节名),...]
        self.plot_count = 0#标准头/2081/156977.html中.html前的数字，会随着当前章节的下载结束而变化。
        self.last_plot_count = self.plots_list[-1][0].split('/')[5].split('.')[0]#最后一章的章节号，不会变
        #self.page_count = 2#放在标准头/2081/156977_(page_count).html中
        self.plot_name = ""
        self.file_count = 0
        self.fail_urls = dict()
        self.the_starting_ui = the_starting_ui#方便task更新日志信息到UI

    def change_plot_count(self, count):
        self.plot_count = count

    def change_file_count(self, count):
        self.file_count = count

    def change_plot_name(self, name):
        self.plot_name = name

    def get_right_volume_from_web(self, root_page_text):
        is_first_get_novel_websites_root_page = True
        plots_name_url_list = []
        can_start_collect = False
        for text_line in root_page_text:
            if self.the_novel_volume in text_line and is_first_get_novel_websites_root_page:  # 匹配到对应的小说卷数，并且收集该卷数下相应的章节名和章节链接。
                can_start_collect = True
                is_first_get_novel_websites_root_page = False
                continue

            # print(can_start_collect)
            if can_start_collect:
                if '<td class="vcss" colspan="4"' in text_line or '</table>' in text_line:
                    return plots_name_url_list
                if '<a href="' in text_line:
                    text_url = text_line.split('href="')[1].split('"')[0]
                    text_title = text_line.split('">')[2].split('</a>')[0]
                    plots_name_url_list.append((self.the_first_half_url+text_url, text_title))

    def get_each_page_text_of_plot(self, page_url,):
        # 发送GET请求
        response = requests.get(url=page_url, headers=self.headers, timeout=3.5, verify=False)

        # 检查请求是否成功
        if response.status_code == 200:
            # 使用BeautifulSoup解析HTML内容
            soup = BeautifulSoup(response.text, 'html.parser')

            # 获取网页上的所有文字内容
            text = soup.get_text()

            # 删除每一行中的所有特殊字符并保留换行符
            lines = [line.replace(self.special_char, '') for line in text.splitlines()]

            # 移除包含特定文本的行
            lines1 = [line for line in lines if not self.is_special_text_in_line_and_is_last_page(line, self.specific_text)]

            # 移除空白行
            lines2 = [line for line in lines1 if line.strip() != '']

            # 将处理后的行重新组合成一个字符串，其中保留了原始的换行符
            cleaned_text = '\n'.join(lines2)

            # 打印或处理获取到的文字内容
            #print(cleaned_text)
            text_path = f'小说\\{self.the_novel_name}\\{self.file_count} {self.plot_name}{self.plot_count}章1.txt' if self.is_first_page else f'小说\\{self.the_novel_name}\\{self.file_count} {self.plot_name}{self.plot_count}章{self.page_count}.txt'
            ToolBox.write_result_to_file(cleaned_text, self.the_novel_name, self.file_count,
                                         self.plot_name, self.plot_count, self.page_count,
                                         self.is_first_page, text_path) #测试时暂时去掉。
            return
        else:
            self.download_task_signals.error.emit(f"Failed to retrieve the webpage")#发送信号，通知UI下载失败。
            print('Failed to retrieve the webpage')
            return

    def create_plots_list(self, root_page_url):
        return ToolBox.delete_pictures_url(self.get_right_volume_from_web(root_page_url))

    def start_whole_task(self):
        self.download_task_signals.progress_update.emit(str(self.plots_list))#发送信号，打印章节名和链接。
        print(self.plots_list)#打印章节名和链接。
        for url_title_pair in self.plots_list:
            self.change_plot_count(count=url_title_pair[0].split('/')[5].split('.')[0])#"get_plot_count":"url_title_pair[0].split('/')[5].split('.')[0]"
            self.change_plot_name(name=url_title_pair[1])
            self.download_novel_and_change_counts(download_url=url_title_pair[0])
            #print("plot_name:", self.plot_name)
            #print("———————————————分割线—————————————————")
        self.retry_failed_urls()
        self.download_task_signals.progress_update.emit("下载完成！")#发送信号，通知UI下载完成。
        print("下载完成！")
        ToolBox.merge_novel_and_remove_repetition_title_of_novel(self.the_novel_name)#测试时暂时去掉。

    def retry_failed_urls(self):#
        while self.fail_urls:
            url_page_pair = self.fail_urls.popitem()
            failed_url = url_page_pair[0]
            self.plot_count = url_page_pair[1][0]#重设plot_count
            self.page_count = url_page_pair[1][1]#重设page_count
            self.file_count = url_page_pair[1][2]#重设file_count
            self.change_plot_name(name=url_page_pair[1][3])#重设plot_name
            self.start_requests(failed_url)
            self.download_task_signals.progress_update.emit(f"正重新尝试失败的链接... 剩余链接：{len(self.fail_urls)}")
            print(f"正重新尝试失败的链接... 剩余链接：{len(self.fail_urls)}")

    def is_special_text_in_line_and_is_last_page(self,line, specific_texts):#是否删除暂定
        for specific_text1 in specific_texts:
            if specific_text1 in line:
                if '下一章' in line:
                    self.is_last_page = True
                    return True
                return True
        return False

    def start_requests(self, current_url, attempts=0):
        while attempts < self.max_attempts:
            try:
                self.get_each_page_text_of_plot(current_url)
                break
            except requests.exceptions.Timeout:
                self.download_task_signals.error.emit(f"{current_url}Connection timed out. Attempting again...")#发送信号，通知UI下载失败。
                print(f"{current_url} Connection timed out. Attempting again...")
                attempts += 1

            except requests.exceptions.RequestException as e:
                self.download_task_signals.error.emit(f"An error occurred: {e}")#发送信号，通知UI下载失败。
                print("An error occurred:", e)
                attempts += 1

        if attempts == self.max_attempts:
            if self.is_first_page:
                self.fail_urls[current_url] = (self.plot_count, 1, self.file_count, self.plot_name)
            else:
                self.fail_urls[current_url] = (self.plot_count, self.page_count, self.file_count, self.plot_name)
            return False
        return True

    def download_novel_and_change_counts(self, download_url: str):#是否删除暂定
        while True:
            # 目标网站的URL
            first_page_url = download_url
            the_rest_of_pages_url = f'{download_url.split(".html")[0]}_{self.page_count}.html'#download_url.split(".html")[0]从配置文件中读取

            if self.is_first_page:
                self.start_requests(first_page_url)
                self.is_first_page = False
                self.file_count += 1

            else:
                if not self.is_last_page:
                    self.start_requests(the_rest_of_pages_url)
                    self.page_count += 1
                    self.file_count += 1
                else:
                    if self.plot_count == self.last_plot_count:
                        break
                    else:
                        # 切换到下一张时，重置页码号
                        self.page_count = 2
                        self.is_last_page = False
                        self.is_first_page = True
                        break#对标原来的download_novel_easier函数。

# if __name__ == '__main__':
#     import urllib3
#     urllib3.disable_warnings()
#     test_root_page_url = "https://www.wenkuchina.com/lightnovel/2081/catalog"
#     test_the_novel_name = "樱花短篇"
#     test_the_novel_volume = "短篇"

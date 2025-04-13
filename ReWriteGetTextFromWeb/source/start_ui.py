import traceback

import requests
import sys
from PyQt6 import QtWidgets
from PyQt6.QtCore import QThreadPool
from PyQt6.QtWidgets import QWidget

from DownloadManager import DownloadManager
from theMainWindowUI import Ui_theMainWindow
import tools.ToolBox


class StartingUI(QWidget):
    def __init__(self):
        super().__init__()
        self.ui = Ui_theMainWindow()
        self.ui.setupUi(self)
        self.threadpool = QThreadPool()
        tools.ToolBox.Toolbox_signals.progress_update.connect(self.write_to_log_area)
        tools.ToolBox.Toolbox_signals.finished.connect(self.write_to_log_area)
        self.DownloadManager = None

    def is_root_page_url_valid(self, root_page_url):
        if not root_page_url:
            self.write_to_log_area("root_page_url is empty")
            return False
        return True

    def is_novel_volume_list_valid(self):
        if self.ui.novel_volume_list.count() == 0:
            self.write_to_log_area("Please add novels to the list first")
            return False
        return True

    def is_novel_name_or_volume_name_valid(self, novel_name, volume_name):
        if not novel_name:
            self.write_to_log_area("novel_name is empty")
            return False
        if not volume_name:
            self.write_to_log_area("volume_name is empty")
            return False
        return True

    def write_to_log_area(self, text):
        text = str(text)
        self.ui.log_area.append(text)

    def on_start_download_button_released(self):
        novel_name_volumes_dict = {}
        root_page_url = self.ui.root_page_url_input.text()
        # 检查输入是否为有效
        if not self.is_root_page_url_valid(root_page_url):
            return

        try:
            if not self.is_novel_volume_list_valid():
                return
            # 获取下载任务列表
            for i in range(self.ui.novel_volume_list.count()):
                item = self.ui.novel_volume_list.item(i)
                novel_name, volume_name = item.text().split("  ----  ")
                # 去除空格
                novel_name = novel_name.strip()
                volume_name = volume_name.strip()
                # 加入字典
                novel_name_volumes_dict[novel_name] = volume_name

            # 创建下载任务
            self.DownloadManager = DownloadManager(novel_name_volumes_dict, root_page_url,self)
            #self.DownloadManager.create_novel_download_tasks()
            # 开始执行下载任务
            self.write_to_log_area("start download novel from " + root_page_url)
            self.DownloadManager.download_manager_signals.error.connect(self.write_to_log_area)
            self.DownloadManager.download_manager_signals.result.connect(self.write_to_log_area)
            self.threadpool.start(self.DownloadManager)#启动线程池执行下载任务

        except requests.exceptions.MissingSchema:
            self.write_to_log_area("This root_page_url is not right")

        except requests.exceptions.InvalidURL:
            self.write_to_log_area("This root_page_url is not valid")

        except FileNotFoundError:
            self.write_to_log_area("There is no such file or directory")

        except:
            self.write_to_log_area("Unexpected error"+str(traceback.format_exc()))

    def on_add_button_released(self):
        novel_name = self.ui.novel_name_input.text()
        volume_name = self.ui.volume_name_input.text()
        # 检查输入是否为空
        if not self.is_novel_name_or_volume_name_valid(novel_name, volume_name):
            return
        # 添加到列表
        widget_item = QtWidgets.QListWidgetItem(novel_name + "  ----  " + volume_name)
        self.ui.novel_volume_list.addItem(widget_item)
        #清空输入框
        self.ui.novel_name_input.clear()
        self.ui.volume_name_input.clear()

    def on_cancel_button_released(self):
        if self.ui.novel_volume_list.currentItem():
            self.ui.novel_volume_list.takeItem(self.ui.novel_volume_list.currentRow())

    def on_clear_log_area_released(self):
        self.ui.log_area.clear()

if __name__ == '__main__':
    app = QtWidgets.QApplication(sys.argv)
    theMainWindow = StartingUI()
    theMainWindow.show()
    sys.exit(app.exec())
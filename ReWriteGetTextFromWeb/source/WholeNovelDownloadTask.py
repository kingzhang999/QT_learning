from time import sleep

import requests
from bs4 import BeautifulSoup
import os
import re
from tools.ToolBox import ToolBox


class WholeNovelDownloadTask:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/96.0.4664.110 Safari/537.36 Edg/96.0.1054.62",
        "referer": "https://www.wenkuchina.com/lightnovel/2081/catalog",
    }
    specific_text = ['上一章点赞目录+书签下一页', '上一章点赞目录+书签下一章', '上一页点赞目录+书签下一章',
                     '上一页点赞目录+书签下一页',
                     '轻之文库轻小说-懂阅读更懂创作的轻小说平台-发现和创造有趣的故事-日本动漫轻小说在线阅读',
                     '当前位置:轻之文库轻小说-懂阅读更懂创作的轻小说平台-']

    #标准头 = https://www.wenkuchina.com/lightnovel
    def __init__(self, root_page: list, the_novel_name: str,the_novel_volume: str):
        self.the_novel_name = the_novel_name#小说名
        self.the_novel_volume = the_novel_volume#小说卷数
        self.is_last_page = False#是否是最后一页
        self.root_page_text = root_page
        self.plots_list = self.create_plots_list(root_page)
        self.plot_count = 0#标准头/2081/156977.html中.html前的数字
        self.page_count = 2#放在标准头/2081/156977_(page_count).html中
        self.plot_name = ""
        self.plot_url = ""#标准头/小说号/章节号.html或标准头/小说号/章节号_页数(从2开始).html
        self.file_count = 0
        self.fail_urls = dict()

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

            if can_start_collect:
                if '<div class="volume">' in text_line or '</ul>' in text_line:
                    return plots_name_url_list
                if '<a href="' in text_line:
                    text_url = text_line.split('href="')[1].split('"')[0]
                    text_title = text_line.split('">')[2].split('</a>')[0]
                    plots_name_url_list.append((text_url, text_title))

    def get_each_page_text_of_plot(self, page_url):
        pass

    def create_plots_list(self, root_page_url):
        return ToolBox.delete_pictures_url(self.get_right_volume_from_web(root_page_url))

    def start_whole_task(self):
        pass

    def retry_failed_urls(self):
        pass

    def is_special_text_in_line(self,line, specific_texts):
        for specific_text1 in specific_texts:
            if specific_text1 in line:
                if '下一章' in line:
                    self.is_last_page = True
                    return True
                return True
        return False

if __name__ == '__main__':
    import urllib3
    urllib3.disable_warnings()
    test_root_page_url = "https://www.wenkuchina.com/lightnovel/2081/catalog"
    test_the_novel_name = "樱花短篇"
    test_the_novel_volume = "短篇"

from time import sleep

import requests
from bs4 import BeautifulSoup
import os
import re
from tools.ToolBox import ToolBox


class WholeNovelDownloadTask:
    headers = {#定义在这里让它变成类变量(类似于静态变量,可用类名或类的实例来访问),而不是实例变量。
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/96.0.4664.110 Safari/537.36 Edg/96.0.1054.62",
        "referer": "https://www.wenkuchina.com/lightnovel/2081/catalog",
    }
    specific_text = ['上一章点赞目录+书签下一页', '上一章点赞目录+书签下一章', '上一页点赞目录+书签下一章',
                     '上一页点赞目录+书签下一页',
                     '轻之文库轻小说-懂阅读更懂创作的轻小说平台-发现和创造有趣的故事-日本动漫轻小说在线阅读',
                     '当前位置:轻之文库轻小说-懂阅读更懂创作的轻小说平台-','「」']
    special_char = ' '
    max_attempts = 3#最大尝试次数

    #标准头 = https://www.wenkuchina.com/lightnovel
    def __init__(self, root_page: list, the_novel_name: str,the_novel_volume: str):
        self.the_novel_name = the_novel_name#小说名
        self.the_novel_volume = the_novel_volume#小说卷数
        self.is_first_page = True#是否是第一页,因为第一页的链接格式与其余页不同需要特殊处理。
        self.is_last_page = False#是否是最后一页
        self.root_page_text = root_page
        self.plots_list = self.create_plots_list(root_page)#格式为[(章节链接,章节名),...]
        self.plot_count = 0#标准头/2081/156977.html中.html前的数字，会随着当前章节的下载结束而变化。
        self.last_plot_count = self.plots_list[-1][0].split('/')[5].split('.')[0]#最后一章的章节号，不会变
        self.page_count = 2#放在标准头/2081/156977_(page_count).html中
        self.plot_name = ""
        #self.plot_url #标准头/小说号/章节号.html或标准头/小说号/章节号_页数(从2开始).html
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

    def get_each_page_text_of_plot(self, page_url, plot_name=""):
        # 发送GET请求
        response = requests.get(url=page_url, headers=self.headers, timeout=15, verify=False)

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

            # 获取小说的标题并防止标题为空
            self.change_plot_name(plot_name)

            # 将处理后的行重新组合成一个字符串，其中保留了原始的换行符
            cleaned_text = '\n'.join(lines2)

            # 打印或处理获取到的文字内容
            print(cleaned_text)
            text_path = f'小说\\{self.the_novel_name}\\{self.file_count} {self.plot_name}{self.plot_count}章1.txt' if self.is_first_page else f'小说\\{self.the_novel_name}\\{self.file_count} {self.plot_name}{self.plot_count}章{self.page_count}.txt'
            #write_result_to_file(cleaned_text, text_path)#测试时暂时去掉。
            return
        else:
            print('Failed to retrieve the webpage')
            return

    def create_plots_list(self, root_page_url):
        return ToolBox.delete_pictures_url(self.get_right_volume_from_web(root_page_url))

    def start_whole_task(self):
        for url_title_pair in self.plots_list:
            self.change_plot_count(url_title_pair[0].split('/')[5].split('.')[0])
            self.get_each_page_text_of_plot(page_url=url_title_pair[0], plot_name=url_title_pair[1])
            print("plot_name:", self.plot_name)
            print("———————————————分割线—————————————————")
        self.retry_failed_urls()
        print("下载完成！")
        #ToolBox.merge_novel_and_remove_repetition_title_of_novel(self.the_novel_name)#测试时暂时去掉。

    def retry_failed_urls(self):
        pass

    def is_special_text_in_line_and_is_last_page(self,line, specific_texts):
        for specific_text1 in specific_texts:
            if specific_text1 in line:
                if '下一章' in line:
                    self.is_last_page = True
                    return True
                return True
        return False

# if __name__ == '__main__':
#     import urllib3
#     urllib3.disable_warnings()
#     test_root_page_url = "https://www.wenkuchina.com/lightnovel/2081/catalog"
#     test_the_novel_name = "樱花短篇"
#     test_the_novel_volume = "短篇"

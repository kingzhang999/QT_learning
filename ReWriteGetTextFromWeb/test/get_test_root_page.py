import requests
from bs4 import BeautifulSoup
import re

url = "https://www.wenku8.net/novel/3/3354/index.htm"
headers = {#定义在这里让它变成类变量(类似于静态变量,可用类名或类的实例来访问),而不是实例变量。
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/96.0.4664.110 Safari/537.36 Edg/96.0.1054.62",
            "referer": "https://www.wenku8.net/book/",
        }
specific_text = ['上一页', '返回书页', '添加书签','添加书签 |','下一页','推荐本书 |','查看书评 |','返回书目 |',
                     '最新最全的日本动漫轻小说',
                     '轻小说文库->','-轻小说文库','内容报错','本文来自 轻小说文库',
                     '「」','[]','返回书目','绅士游戏online']
special_char = ' '
def get_test_root_page():
    response = requests.get(url, headers=headers)
    response.encoding = response.apparent_encoding
    text = response.text
    #print(text)
    return text

result = get_test_root_page()
the_novel_volume = "第七卷"  # 这里可以修改为你要获取的小说卷数 #test
# soup = BeautifulSoup(result, "html.parser")

# tds = soup.find_all("td", class_="vcss")
# print("tds",tds)
# titles = [title.text for title in tds]
# print("titles",titles)

def get_right_volume_from_web(root_page_text):  # 测试通过
    is_first_get_novel_websites_root_page = True
    plots_name_url_list = []
    can_start_collect = False
    root_page_text = root_page_text.splitlines()
    parttern_the_first_half_url = re.compile(r'https://www.wenku8.net/novel/\d+/\d+/')
    the_first_half_url = parttern_the_first_half_url.match(url).group()
    for text_line in root_page_text:
        if the_novel_volume in text_line and is_first_get_novel_websites_root_page:  # 匹配到对应的小说卷数，并且收集该卷数下相应的章节名和章节链接。
            can_start_collect = True
            is_first_get_novel_websites_root_page = False
            continue

        #print(can_start_collect)
        if can_start_collect:

            if '<td class="vcss" colspan="4"' in text_line or '</table>' in text_line:
                return plots_name_url_list
            if '<a href="' in text_line:
                text_url = text_line.split('href="')[1].split('"')[0]
                text_title = text_line.split('">')[2].split('</a>')[0]
                plots_name_url_list.append((the_first_half_url+text_url, text_title))

def is_special_text_in_line_and_is_last_page(line, specific_texts):#是否删除暂定
    for specific_text1 in specific_texts:
        if specific_text1 in line:
            return True
    return False

def get_each_page_text_of_plot(page_url):
    # 发送GET请求
    response = requests.get(url=page_url, headers=headers, timeout=3.5, verify=False)
    response.encoding = response.apparent_encoding

    # 检查请求是否成功
    if response.status_code == 200:
        # 使用BeautifulSoup解析HTML内容
        soup = BeautifulSoup(response.text, 'html.parser')

        # 获取网页上的所有文字内容
        text = soup.get_text()

        # 删除每一行中的所有特殊字符并保留换行符
        lines = [line.replace(special_char, '') for line in text.splitlines()]

        # 移除包含特定文本的行
        lines1 = [line for line in lines if not is_special_text_in_line_and_is_last_page(line, specific_text)]

        # 移除空白行
        lines2 = [line.strip() for line in lines1 if line.strip() != '']

        # 将处理后的行重新组合成一个字符串，其中保留了原始的换行符
        cleaned_text = '\n'.join(lines2)

        # 打印或处理获取到的文字内容
        print(cleaned_text)
        #text_path = f'小说\\{self.the_novel_name}\\{self.file_count} {self.plot_name}{self.plot_count}章1.txt' if self.is_first_page else f'小说\\{self.the_novel_name}\\{self.file_count} {self.plot_name}{self.plot_count}章{self.page_count}.txt'
        #ToolBox.write_result_to_file(cleaned_text, self.the_novel_name, self.file_count,self.plot_name, self.plot_count, self.page_count,self.is_first_page, text_path) #测试时暂时去掉。
        return
    else:
        #self.download_task_signals.error.emit(f"Failed to retrieve the webpage")#发送信号，通知UI下载失败。
        print('Failed to retrieve the webpage')
    return



if __name__ == '__main__':
    print(get_right_volume_from_web(result))
    test_url = "https://www.wenku8.net/novel/3/3354/154735.htm"
    get_each_page_text_of_plot("https://www.wenku8.net/novel/3/3354/152437.htm")
    #print("".join([test_url.split('l/')[0], 'l/']))

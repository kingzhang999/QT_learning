import requests
from bs4 import BeautifulSoup
import re

url = "https://www.wenku8.net/novel/3/3354/index.htm"
def get_test_root_page():
    headers = {#定义在这里让它变成类变量(类似于静态变量,可用类名或类的实例来访问),而不是实例变量。
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/96.0.4664.110 Safari/537.36 Edg/96.0.1054.62",
            "referer": "https://www.wenku8.net/book/",
        }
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



if __name__ == '__main__':
    print(get_right_volume_from_web(result))
    test_url = "https://www.wenku8.net/novel/3/3354/154735.htm"
    #print("".join([test_url.split('l/')[0], 'l/']))

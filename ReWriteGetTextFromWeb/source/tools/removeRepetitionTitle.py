import re
import os

import tools.ToolBox


def process_file(input_file, output_file):
    # 定义两个正则表达式
    vol_pattern = re.compile(r'第.*卷\s+.*')
    article_pattern = re.compile(r'.*篇\s+.*')
    article_pattern2 = re.compile(r'后记\s+.*')
    article_pattern3 = re.compile(r'序\s+.*')
    article_pattern4 = re.compile(r'BD特典\s+.*')
    article_pattern5 = re.compile(r'外传\s+.*')
    article_pattern6 = re.compile(r'番外\s+.*')

    # 用于存储已经遇到的词汇
    seen_vols = set()
    seen_articles = set()

    with open(input_file, 'r', encoding='utf-8') as file:
        lines = file.readlines()

    with open(output_file, 'w', encoding='utf-8') as file:
        for line in lines:
            vol_match = vol_pattern.search(line)
            article_match = article_pattern.search(line)
            article_match2 = article_pattern2.search(line)
            article_match3 = article_pattern3.search(line)
            article_match4 = article_pattern4.search(line)
            article_match5 = article_pattern5.search(line)
            article_match6 = article_pattern6.search(line)

            if vol_match:
                vol_text = vol_match.group()
                if vol_text not in seen_vols:
                    seen_vols.add(vol_text)
                    file.write(line)
            elif article_match:
                article_text = article_match.group()
                if article_text not in seen_articles:
                    seen_articles.add(article_text)
                    file.write(line)
            elif article_match2:
                article_text2 = article_match2.group()
                if article_text2 not in seen_articles:
                    seen_articles.add(article_text2)
                    file.write(line)
            elif article_match3:
                article_text3 = article_match3.group()
                if article_text3 not in seen_articles:
                    seen_articles.add(article_text3)
                    file.write(line)
            elif article_match4:
                article_text4 = article_match4.group()
                if article_text4 not in seen_articles:
                    seen_articles.add(article_text4)
                    file.write(line)
            elif article_match5:
                article_text5 = article_match5.group()
                if article_text5 not in seen_articles:
                    seen_articles.add(article_text5)
                    file.write(line)
            elif article_match6:
                article_text6 = article_match6.group()
                if article_text6 not in seen_articles:
                    seen_articles.add(article_text6)
                    file.write(line)
            else:
                file.write(line)

def get_all_txt_files(folder_path: str) -> list[str]:
    """
    获取指定文件夹下所有txt文件的绝对路径。
    :param folder_path: 文件夹的绝对路径。
    :return: 包含所有txt文件绝对路径的列表
    """
    txt_files = []
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            if file.endswith('.txt'):
                absolute_path = os.path.abspath(os.path.join(root, file))
                txt_files.append(absolute_path)
    return txt_files

def remove_repetition_title(input_path: str, output_path: str):
    #txt_files = get_all_txt_files(folder_path)
    #for file_path in txt_files:
    process_file(input_path, output_path)
    tools.ToolBox.Toolbox_signals.finished.emit(f"处理文件 {output_path} 完成")
    print(f"处理文件 {output_path} 完成")

if __name__ == '__main__':
    folder_path = 'D:\\python\\python_work\\QT_learning\\ReWriteGetTextFromWeb\\source\\小说\\完整小说\\BD.txt'  # 替换为实际的文件夹路径
    remove_repetition_title(folder_path,folder_path)

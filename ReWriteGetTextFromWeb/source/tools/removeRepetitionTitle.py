import re
import os

import tools.ToolBox


def process_file(input_file, output_file):
    # 定义正则表达式列表
    patterns = [
        re.compile(r'第.*卷\s+.*'),
        re.compile(r'.*篇\s+.*'),
        re.compile(r'后记\s+.*'),
        re.compile(r'序\s+.*'),
        re.compile(r'BD特典\s+.*'),
        re.compile(r'外传\s+.*'),
        re.compile(r'番外\s+.*')
    ]

    # 用于存储已经遇到的词汇
    seen_articles = set()

    try:
        with open(input_file, 'r', encoding='utf-8') as file:
            lines = file.readlines()
    except FileNotFoundError:
        print(f"错误：文件 {input_file} 未找到")
        return
    except IOError:
        print(f"错误：读取文件 {input_file} 时发生错误")
        return

    try:
        if not os.path.exists(f"小说\\完整小说"):
            os.makedirs(f"小说\\完整小说")
        with open(output_file, 'w', encoding='utf-8') as file:
            for line in lines:
                matched = False
                for pattern in patterns:
                    match = pattern.search(line)
                    if match:
                        text = match.group()
                        if text not in seen_articles:
                            seen_articles.add(text)
                            file.write(line)
                        matched = True
                        break
                if not matched:
                    file.write(line)
    except IOError:
        print(f"错误：写入文件 {output_file} 时发生错误")
        return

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

#如果不使用相对引入的话，那么从外部导入当前文件时，sys.path中不含tools目录，所以会报错。
import os

from Signals.ToolBoxSignals import ToolBoxSignals
from . import merge_novel_txt_files as merge_txt
from . import removeRepetitionTitle as remove_repetition_titles

Toolbox_signals = ToolBoxSignals()

class ToolBox:

    @staticmethod
    def delete_pictures_url(url_list):
        for tup in url_list:
            if '插图' in tup:
                url_list.remove(tup)
        return url_list

    @staticmethod
    def merge_novel_and_remove_repetition_title_of_novel(novel_title):
        # 合并小说
        Toolbox_signals.progress_update.emit("开始合并小说")
        print(f"开始合并小说：{novel_title}")
        target_path = f"小说\\{novel_title}"
        output_path = f"小说\\{novel_title}\\{novel_title}.txt"
        merge_txt.find_and_merge_txt_files(target_path, output_path)

        # 删除重复的标题
        input_path = f"小说\\{novel_title}\\{novel_title}.txt"
        output_path = f"小说\\完整小说\\{novel_title}.txt"
        remove_repetition_titles.remove_repetition_title(input_path, output_path)
        Toolbox_signals.progress_update.emit("删除重复的标题完成")

        Toolbox_signals.progress_update.emit("合并完成！")
        print(f"合并完成！")

    @staticmethod
    def write_result_to_file(cleaned_text, the_novel_name, file_count, plot_name, plot_count, page_count, is_first_page, text_path):
        if not os.path.exists(f"小说\\{the_novel_name}"):
            os.makedirs(f"小说\\{the_novel_name}")
        with open(text_path, 'a', encoding='utf-8') as f:
            f.write(cleaned_text)
            if is_first_page:
                Toolbox_signals.progress_update.emit(f"{file_count} {plot_name} 第{plot_count} 章 第1 页 已保存")
                print(f"{file_count} {plot_name} 第{plot_count} 章 第1 页 已保存")
            else:
                Toolbox_signals.progress_update.emit(f"{file_count} {plot_name} 第{plot_count} 章 第{page_count} 页 已保存")
                print(f"{file_count} {plot_name} 第{plot_count} 章 第{page_count} 页 已保存")
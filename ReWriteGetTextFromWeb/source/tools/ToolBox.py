#如果不使用相对引入的话，那么从外部导入当前文件时，sys.path中不含tools目录，所以会报错。
from . import merge_novel_txt_files as merge_txt
from . import removeRepetitionTitle as remove_repetition_titles

class ToolBox:

    @staticmethod
    def delete_pictures_url(url_list):
        for tup in url_list:
            if '插图' in tup:
                url_list.remove(tup)
        return url_list

    @staticmethod
    def merge_novel_and_remove_repetition_title_of_novel(novel_title):
        print(f"开始合并小说：{novel_title}")
        target_path = f"小说\\{novel_title}"
        output_path = f"小说\\完整小说\\{novel_title}.txt"
        merge_txt.find_and_merge_txt_files(target_path, output_path)
        # 删除重复的标题
        input_and_output_path = f"小说/完整小说"
        remove_repetition_titles.remove_repetition_title(input_and_output_path)

        print(f"合并完成！")


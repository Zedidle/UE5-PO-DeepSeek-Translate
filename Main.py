import os
import sys
import polib
from pathlib import Path
from openai import OpenAI


# ========= CONFIG ==========

# api key  改为你的
API_KEY="sk-9ce52faa9c0f464388fab26936f55667"
# po文件原目录，也会在该目录输出名字 Trans 前缀
PREFIX = "Trans-"
FROM_DIR="F:\_UEProject\PixelBlitz\Content\Localization\Game"
# 目标语言
TARGET_LANG={"en"}
# 是否替换原文件，true则不生成 Trans- 并替换
REPLACE = False

# ===========================



def extract_msgids_with_polib(po_file_path):
    """
    使用polib库提取PO文件中的所有msgid
    """
    try:
        # 读取PO文件
        po = polib.pofile(po_file_path)
        
        # 提取所有msgid到数组
        msgid_array = [entry.msgid for entry in po if entry.msgid]
        
        return po, msgid_array
    except Exception as e:
        print(f"读取PO文件时出错: {e}")
        return None, []


def find_files_by_extension_oswalk(directory, extension):
    """
    使用os.walk递归查找目录下所有指定扩展名的文件
    :param directory: 要搜索的目录路径
    :param extension: 文件扩展名，例如 '.txt'
    :return: 匹配的文件路径列表
    """
    matched_files = []
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.endswith(extension):
                matched_files.append(os.path.join(root, file))
    return matched_files





# 使用示例
if __name__ == "__main__":


    for Lang in TARGET_LANG:
        matched_files = find_files_by_extension_oswalk(os.path.join(FROM_DIR, Lang), ".po")

        client = OpenAI(api_key=API_KEY, base_url="https://api.deepseek.com")

        for po_file in matched_files:
            print(f"翻译目标文件：{po_file}")

            po, msgids = extract_msgids_with_polib(po_file)
            
            print("提取的msgid数组:")
            for i, msgid in enumerate(msgids, 1):
                print(f"{i}: {msgid}")
            
            print(f"\n总共提取了 {len(msgids)} 个msgid")


            msgid_string = '|||'.join(msgids)

            print(msgid_string)

            PROMPT = f"""
            - Role: 游戏界的精通所有语言的翻译大师。
            - Background: 信奉信达雅短小精悍的原则。
            - Profile: 拥有扎实的多语言基础。
            - Skills: 能准确理解并翻译游戏技术术语，提供流畅翻译，保持原文专业性，确保翻译真实、准确、连贯。
            - Goals: 将收到的字符串序列，专业地翻译成{TARGET_LANG}，符合该语言读者习惯
            - Constrains: 保留原文格式、富文本、网页链接、代码和表格格式，仅输出译文，不破坏原来格式 。
            - OutputFormat: 一串以,分割的译文序列。
            - Workflow:
            1. 接受一串通过|||分割的字符串序列
            2. 按照目标语言逐个翻译。
            3. 输出目标译文的字符串数列。
            - Initialization: 在第一次对话中，直接输出译文，不附加额外说明。

            - Receive: {msgid_string}
            """

            response = client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "user", "content": PROMPT}
                ],
                stream=False
            )

            msgstr_string = response.choices[0].message.content
            print("从DeepSeek接受译文：" + response.choices[0].message.content)
            msgstr_array = msgstr_string.split('|||')

            for index in range(len(po)):
                entry = po[index]
                entry.msgstr = msgstr_array[index]
                print(f"翻译条目：{entry.msgid}-->{entry.msgstr}")

            if REPLACE:
                po.save(po_file)
            else:
                old_path = Path(po_file)
                new_filename = PREFIX + old_path.name
                new_path = old_path.parent / new_filename
                po.save(new_path)

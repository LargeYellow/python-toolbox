import os
import re

def find_files_on_nas(root_path, folder_regex_pattern, file_regex_pattern):
    """
    遍历指定目录，根据文件夹名和文件名的正则表达式筛选文件。
    
    :param root_path: NAS 上的起始目录路径 (例如: r'\\192.168.1.100\share\data')
    :param folder_regex_pattern: 匹配上层文件夹名称的正则表达式
    :param file_regex_pattern: 匹配文件名称的正则表达式
    :return: 匹配到的完整路径列表
    """
    matched_files = []

    # 预编译正则表达式以提高性能
    folder_re = re.compile(folder_regex_pattern, re.IGNORECASE)
    file_re = re.compile(file_regex_pattern, re.IGNORECASE)

    # 检查根目录是否存在
    if not os.path.exists(root_path):
        print(f"错误: 找不到路径 {root_path}")
        return []

    print(f"正在扫描目录: {root_path} ...")

    # os.walk 会递归遍历所有子目录
    for root, dirs, files in os.walk(root_path):
        # root 是当前正在遍历的文件夹路径
        # 提取相对于根目录的路径部分，并拆分成各级文件夹名
        relative_path = os.path.relpath(root, root_path)
        path_parts = relative_path.split(os.sep)

        # 检查上层文件夹中是否有任何一级目录满足正则条件
        # 如果 relative_path 是 '.' (即根目录本身)，path_parts 会是 ['.']
        folder_match_found = any(folder_re.search(part) for part in path_parts if part != '.')

        # 如果上层文件夹满足条件，则继续检查该目录下的文件
        if folder_match_found:
            for filename in files:
                # 检查文件名是否满足正则条件
                if file_re.search(filename):
                    full_path = os.path.join(root, filename)
                    matched_files.append(full_path)
                    
    return matched_files

# --- 使用示例 ---
if __name__ == "__main__":
    # 1. 设置 NAS 路径 (Windows 环境下建议使用 r'' 防止转义，支持 UNC 路径)
    # 例如: r'\\NAS-SERVER\Documents' 或映射后的盘符 r'Z:\Projects'
    nas_directory = r'\\sz03sjnas03\\ctdc01\\应用数据库\\应用数据库-腾势' 

    # 2. 设置筛选条件 (正则表达式)
    # 假设：文件夹名要包含 "Project" 或 "2023"，文件名要以 "Report" 开头并以 ".pdf" 结尾
    folder_keyword_regex = r'sz' 
    file_keyword_regex = r'衬套'

    # 执行搜索
    results = find_files_on_nas(nas_directory, folder_keyword_regex, file_keyword_regex)

    # 3. 输出结果
    print(f"\n搜索完成，共找到 {len(results)} 个匹配文件：")
    for path in results:
        print(path)
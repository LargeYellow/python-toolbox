import os
import re
import shutil
import hashlib
import docx
import pandas as pd
import pdfplumber

# ================= 配置区域 =================
NAS_ROOT = r'\\sz03sjnas03\ctdc01\应用数据库\应用数据库-腾势'  # NAS 路径
FOLDER_REGEX = r'sz'                    # 文件夹正则
FILE_REGEX = r'.*衬套'               # 文件名正则

LOCAL_TEMP_DIR = r'E:\个人资料\SZ后副车架衬套塌陷\Nas数据收集'    # 本地暂存路径

# 内容检索关键词 (必须全部包含)
CONTENT_KEYWORDS = [r'衬套']
# ===========================================

def get_file_md5(file_path):
    """计算文件的 MD5 哈希值，用于唯一性识别"""
    hash_md5 = hashlib.md5()
    try:
        # 以二进制分块读取，防止大文件撑爆内存
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    except Exception as e:
        print(f"无法读取文件计算哈希 {file_path}: {e}")
        return None

def find_and_deduplicate():
    """阶段一 & 二：扫描 NAS 并过滤重复文件"""
    print(f"--- 阶段 1: 扫描 NAS 并进行去重检查 ---")
    
    folder_re = re.compile(FOLDER_REGEX, re.IGNORECASE)
    file_re = re.compile(FILE_REGEX, re.IGNORECASE)
    
    unique_files = {} # 格式: { md5: original_path }
    duplicate_count = 0

    for root, dirs, files in os.walk(NAS_ROOT):
        rel_path = os.path.relpath(root, NAS_ROOT)
        path_parts = rel_path.split(os.sep)
        
        # 路径匹配
        if any(folder_re.search(part) for part in path_parts if part != '.'):
            for filename in files:
                # 文件名匹配
                if file_re.search(filename):
                    full_path = os.path.join(root, filename)
                    
                    # 计算 MD5 进行去重
                    file_md5 = get_file_md5(full_path)
                    if file_md5:
                        if file_md5 not in unique_files:
                            unique_files[file_md5] = full_path
                            print(f"[发现新文件] {full_path}")
                        else:
                            duplicate_count += 1
                            # print(f"[跳过重复] {full_path}") # 如果嫌日志太多可以注释掉
    
    print(f"扫描完成：找到 {len(unique_files)} 个唯一文件，跳过了 {duplicate_count} 个重复文件。")
    return list(unique_files.values())

def copy_to_local(file_list):
    """阶段三：将去重后的文件复制到本地"""
    print(f"\n--- 阶段 2: 正在复制唯一文件到本地: {LOCAL_TEMP_DIR} ---")
    if os.path.exists(LOCAL_TEMP_DIR):
        shutil.rmtree(LOCAL_TEMP_DIR)
    os.makedirs(LOCAL_TEMP_DIR)

    local_file_map = {}
    for path in file_list:
        try:
            # 保持相对路径结构防止重名
            rel_name = os.path.relpath(path, NAS_ROOT).replace(os.sep, '_')
            local_path = os.path.join(LOCAL_TEMP_DIR, rel_name)
            shutil.copy2(path, local_path)
            local_file_map[local_path] = path
        except Exception as e:
            print(f"复制失败 {path}: {e}")
            
    return local_file_map

def extract_text(file_path):
    """解析文本内容 (支持 txt, docx, xlsx, pdf)"""
    ext = os.path.splitext(file_path)[1].lower()
    text = ""
    try:
        if ext in ['.txt', '.log', '.md', '.csv']:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                text = f.read()
        elif ext == '.docx':
            doc = docx.Document(file_path)
            text = "\n".join([p.text for p in doc.paragraphs])
        elif ext in ['.xlsx', '.xls']:
            df_dict = pd.read_excel(file_path, sheet_name=None)
            text = "\n".join([df.to_string() for df in df_dict.values()])
        elif ext == '.pdf':
            with pdfplumber.open(file_path) as pdf:
                text = "\n".join([page.extract_text() for page in pdf.pages if page.extract_text()])
    except Exception as e:
        print(f"解析失败 {os.path.basename(file_path)}: {e}")
    return text

def inspect_content(local_file_map):
    """阶段四：多关键词内容检索"""
    print(f"\n--- 阶段 3: 深度内容检索 (关键词需全部存在) ---")
    final_matches = []
    compiled_keywords = [re.compile(k, re.IGNORECASE) for k in CONTENT_KEYWORDS]

    for local_path, nas_path in local_file_map.items():
        content = extract_text(local_path)
        if content and all(k.search(content) for k in compiled_keywords):
            print(f"[命中有效内容] {nas_path}")
            final_matches.append(nas_path)
    
    return final_matches

def main():
    # 1. 扫描 + 去重
    unique_nas_files = find_and_deduplicate()
    if not unique_nas_files:
        print("未找到匹配文件。")
        return

    # 2. 复制
    local_map = copy_to_local(unique_nas_files)

    # 3. 内容检索
    final_list = inspect_content(local_map)

    # 4. 汇总
    print("\n" + "="*50)
    print(f"任务完成！")
    print(f"NAS 匹配总数: {len(unique_nas_files)} (已去重)")
    print(f"内容命中总数: {len(final_list)}")
    for item in final_list:
        print(f"-> {item}")
    print("="*50)

if __name__ == "__main__":
    main()
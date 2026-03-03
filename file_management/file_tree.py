#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
工具名称：目录树生成器 (File Tree Generator)
功能描述：递归遍历指定目录，以树状结构展示文件夹和文件。
使用场景：文档编写、项目结构展示、快速定位文件。

用法：
    python file_tree.py .                 # 扫描当前目录
    python file_tree.py /path/to/dir      # 扫描指定目录
    python file_tree.py -i .git .venv     # 忽略特定文件夹
"""

import argparse
from pathlib import Path

def generate_file_tree(start_path: str, ignore_list: list = None):
    """
    生成并打印文件树
    :param start_path: 目标路径
    :param ignore_list: 需要忽略的目录或文件名列表
    """

    path_obj = Path(start_path)

    if not path_obj.exists():
        print(f"❌ 错误: 路径 '{start_path}' 不存在。")
        return
    
    # 打印根目录（显示绝对路径的最后一部分）
    print(f"📂 {path_obj.resolve().name}")
    
    _print_tree_recursive(path_obj, "", ignore_list)

def _print_tree_recursive(directory: Path, prefix: str, ignore_list: list):
    """递归辅助函数"""
    try:
        # 获取内容并过滤掉忽略名单
        contents = [
            item for item in directory.iterdir() 
            if item.name not in ignore_list
        ]
    except PermissionError:
        print(f"{prefix}└── 🚫 [权限被拒绝]")
        return

    # 排序：文件夹优先，然后按名称排序
    contents.sort(key=lambda x: (not x.is_dir(), x.name.lower()))

    total_items = len(contents)
    for index, item in enumerate(contents):
        is_last = (index == total_items - 1)
        connector = "└── " if is_last else "├── "
        
        if item.is_dir():
            print(f"{prefix}{connector}📁 {item.name}")
            # 计算下一级缩进
            new_prefix = prefix + ("    " if is_last else "│   ")
            _print_tree_recursive(item, new_prefix, ignore_list)
        else:
            print(f"{prefix}{connector}📄 {item.name}")

def main():
    # 使用 argparse 处理命令行参数
    parser = argparse.ArgumentParser(description="Python 目录树生成工具")
    
    # 添加位置参数：目标路径
    parser.add_argument(
        "path", 
        nargs="?", 
        default=".", 
        help="要扫描的目录路径 (默认为当前目录 '.')"
    )
    
    # 添加可选参数：忽略名单
    parser.add_argument(
        "-i", "--ignore", 
        nargs="+", 
        default=[".git", "__pycache__", ".DS_Store"],
        help="忽略的文件或文件夹名称 (空格分隔)"
    )

    args = parser.parse_args()

    # 执行核心逻辑
    generate_file_tree(args.path, args.ignore)

if __name__ == "__main__":
    main()
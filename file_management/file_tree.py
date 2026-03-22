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
from typing import List, Optional


def setup_argparse() -> argparse.ArgumentParser:
    """配置命令行参数解析器"""
    parser = argparse.ArgumentParser(
        description="Python 目录树生成工具",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="要扫描的目录路径 (默认为当前目录 '.')"
    )
    
    parser.add_argument(
        "-i", "--ignore",
        nargs="+",
        default=[".git", "__pycache__", ".DS_Store"],
        help="忽略的文件或文件夹名称 (空格分隔)"
    )
    
    return parser


def generate_file_tree(start_path: str, ignore_list: Optional[List[str]] = None) -> None:
    """
    生成并打印文件树
    
    :param start_path: 目标路径
    :param ignore_list: 需要忽略的目录或文件名列表
    :return: None
    :raises ValueError: 当路径不存在时
    """
    if ignore_list is None:
        ignore_list = [".git", "__pycache__", ".DS_Store"]
    
    path_obj = Path(start_path).expanduser().resolve()
    
    if not path_obj.exists():
        raise ValueError(f"路径 '{start_path}' 不存在")
    
    if not path_obj.is_dir():
        raise ValueError(f"路径 '{start_path}' 不是目录")
    
    print(f"📂 {path_obj.name}")
    _print_tree_recursive(path_obj, "", ignore_list)


def _print_tree_recursive(directory: Path, prefix: str, ignore_list: List[str]) -> None:
    """
    递归打印目录树
    
    :param directory: 当前目录路径
    :param prefix: 前缀字符串（用于缩进）
    :param ignore_list: 忽略列表
    :return: None
    """
    try:
        contents = [
            item for item in directory.iterdir()
            if item.name not in ignore_list
        ]
    except PermissionError:
        print(f"{prefix}└── 🚫 [权限被拒绝]")
        return
    
    contents.sort(key=lambda x: (not x.is_dir(), x.name.lower()))
    
    total_items = len(contents)
    for index, item in enumerate(contents):
        is_last = (index == total_items - 1)
        connector = "└── " if is_last else "├── "
        
        if item.is_dir():
            print(f"{prefix}{connector}📁 {item.name}")
            new_prefix = prefix + ("    " if is_last else "│   ")
            _print_tree_recursive(item, new_prefix, ignore_list)
        else:
            print(f"{prefix}{connector}📄 {item.name}")


def main() -> None:
    """程序主入口函数"""
    parser = setup_argparse()
    args = parser.parse_args()
    
    try:
        generate_file_tree(args.path, args.ignore)
    except ValueError as e:
        print(f"❌ 错误: {e}")
        return
    except KeyboardInterrupt:
        print("\n⚠️  操作已取消")
        return
    except Exception as e:
        print(f"❌ 发生未知错误: {e}")
        return


if __name__ == "__main__":
    main()
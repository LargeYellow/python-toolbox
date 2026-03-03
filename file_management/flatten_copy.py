#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
工具名称：目录扁平化复制工具
功能描述：递归遍历指定目录（包含所有子目录），将所有文件复制到单个目标目录中。
          自动处理文件名冲突，为重复的文件名添加数字后缀（如 file_1.txt）。
使用场景：
  1. 整理分散在多级子目录中的文件（如照片、文档）
  2. 备份项目中的所有源文件
  3. 提取压缩包解压后的所有文件到单层目录
  4. 合并多个文件夹的内容

用法：
  基本用法：python flatten_copy.py --source ./data --target ./output
  简写形式：python flatten_copy.py -s ./data -t ./output
  交互模式：python flatten_copy.py （将提示输入源目录和目标目录）

参数说明：
  --source, -s: 源目录路径（必填）
  --target, -t: 目标目录路径（必填）
  --verbose, -v: 显示详细输出（可选）
  --quiet, -q: 静默模式，只显示最终结果（可选）

示例：
  1. 将 Downloads 文件夹中的所有文件复制到 Desktop/all_files：
     python flatten_copy.py -s ~/Downloads -t ~/Desktop/all_files
  
  2. 显示详细复制过程：
     python flatten_copy.py -s ./photos -t ./collection -v
  
  3. 静默模式运行：
     python flatten_copy.py -s ./docs -t ./backup -q
"""

import shutil
import argparse
import sys
from pathlib import Path

def copy_files_flattened(source_dir: str, target_dir: str, verbose: bool = True, quiet: bool = False):
    """
    将 source_dir 下所有文件复制到 target_dir。
    如果文件名重复，则自动添加数字后缀 (例如: file_1.txt)。
    
    Args:
        source_dir: 源目录路径
        target_dir: 目标目录路径
        verbose: 是否显示详细输出（默认True）
        quiet: 静默模式，只显示最终结果（默认False）
    """
    src_path = Path(source_dir)
    dst_path = Path(target_dir)

    # 1. 检查源目录是否存在
    if not src_path.exists():
        print(f"❌ 错误: 源目录 '{source_dir}' 不存在。")
        return False

    # 2. 如果目标目录不存在，则创建
    if not dst_path.exists():
        dst_path.mkdir(parents=True, exist_ok=True)
        if not quiet:
            print(f"📁 已创建目标目录: {target_dir}")

    # 防止目标目录在源目录内部导致的死循环 (例如把 /a 复制到 /a/backup)
    # 获取绝对路径进行比较
    abs_src = src_path.resolve()
    abs_dst = dst_path.resolve()
    
    # 检查目标目录是否在源目录内
    if abs_src in abs_dst.parents:
        print(f"❌ 错误: 目标目录不能位于源目录内部。")
        print(f"   源目录: {abs_src}")
        print(f"   目标目录: {abs_dst}")
        return False
    
    success_count = 0
    skipped_count = 0
    renamed_count = 0

    if not quiet:
        print(f"🚀 开始从 '{source_dir}' 复制文件到 '{target_dir}' ...")

    # 3. 递归遍历源目录 (rglob('*') 会匹配所有子文件和子文件夹)
    for file_path in src_path.rglob('*'):
        # 只处理文件，跳过文件夹
        if file_path.is_file():
            
            # 安全检查：如果目标目录在源目录里面，跳过目标目录内的文件，防止无限复制
            if abs_dst in file_path.resolve().parents:
                continue

            # 获取原始文件名
            original_name = file_path.name
            target_file_path = dst_path / original_name
            
            # 4. 处理重名逻辑
            counter = 1
            # 如果目标路径已经存在，就一直循环直到找到一个不存在的名字
            while target_file_path.exists():
                # 分离文件名和扩展名 (例如: data.csv -> stem='data', suffix='.csv')
                stem = file_path.stem
                suffix = file_path.suffix
                
                # 构造新名字: data_1.csv, data_2.csv ...
                new_name = f"{stem}_{counter}{suffix}"
                target_file_path = dst_path / new_name
                counter += 1

            # 5. 执行复制
            try:
                # copy2 会保留文件的元数据（如创建时间、修改时间）
                shutil.copy2(file_path, target_file_path)
                
                # 记录重命名统计
                renamed = target_file_path.name != original_name
                if renamed:
                    renamed_count += 1
                
                # 打印日志
                if verbose and not quiet:
                    if renamed:
                        print(f"  ↪ {original_name} → {target_file_path.name}")
                    else:
                        print(f"  ✓ {original_name}")
                
                success_count += 1
                
            except PermissionError as e:
                if not quiet:
                    print(f"❌ 权限错误: {file_path} - {e}")
                skipped_count += 1
            except Exception as e:
                if not quiet:
                    print(f"❌ 复制失败: {file_path} - {e}")
                skipped_count += 1

    # 6. 输出统计信息
    if not quiet:
        print(f"\n{'='*50}")
        print("📊 复制完成！统计信息：")
        print(f"  ✅ 成功复制: {success_count} 个文件")
        if renamed_count > 0:
            print(f"  🔄 重命名处理: {renamed_count} 个文件")
        if skipped_count > 0:
            print(f"  ⚠️  跳过: {skipped_count} 个文件")
        print(f"  📁 目标目录: {abs_dst}")
        print(f"{'='*50}")
    
    return True

def main():
    """主函数：解析命令行参数并执行复制操作"""
    parser = argparse.ArgumentParser(
        description="将源目录下所有文件（包含子目录）复制到单层目标目录，自动处理重名文件",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  %(prog)s -s ./source -t ./output
  %(prog)s --source ~/Downloads --target ~/Desktop/all_files --verbose
  %(prog)s -s ./photos -t ./collection -q
        """
    )
    
    # 必需参数
    parser.add_argument(
        "--source", "-s",
        required=False,  # 非必需，因为可以提供交互模式
        help="源目录路径（包含要复制的文件）"
    )
    
    parser.add_argument(
        "--target", "-t",
        required=False,  # 非必需，因为可以提供交互模式
        help="目标目录路径（所有文件将被复制到此目录）"
    )
    
    # 可选参数
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="显示详细的复制过程"
    )
    
    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="静默模式，只显示最终结果"
    )
    
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="交互模式，将提示输入源目录和目标目录"
    )
    
    # 解析参数
    args = parser.parse_args()
    
    # 处理交互模式
    if args.interactive or (not args.source and not args.target):
        print("📂 目录扁平化复制工具 - 交互模式")
        print("-" * 40)
        
        if not args.source:
            source = input("请输入源目录路径: ").strip()
            if not source:
                source = "."  # 默认当前目录
        else:
            source = args.source
            
        if not args.target:
            target = input("请输入目标目录路径: ").strip()
            if not target:
                print("❌ 错误: 目标目录不能为空")
                sys.exit(1)
        else:
            target = args.target
            
        # 确认操作
        print(f"\n即将从 '{source}' 复制所有文件到 '{target}'")
        confirm = input("是否继续？(y/N): ").strip().lower()
        if confirm not in ['y', 'yes']:
            print("操作已取消")
            sys.exit(0)
            
    else:
        # 检查必需参数
        if not args.source or not args.target:
            parser.error("必须提供源目录和目标目录参数，或使用 --interactive 模式")
        source = args.source
        target = args.target
    
    # 执行复制操作
    success = copy_files_flattened(
        source_dir=source,
        target_dir=target,
        verbose=args.verbose,
        quiet=args.quiet
    )
    
    # 根据执行结果退出
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
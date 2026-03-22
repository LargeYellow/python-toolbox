import pandas as pd
import os

def process_csv_files(input_folder, output_folder, target_columns):
    """
    遍历文件夹，保留指定列，并详细打印列的匹配状态。
    """
    # 确保输出目录存在
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
        print(f"已创建输出文件夹: {output_folder}\n")

    # 获取所有csv文件
    files = [f for f in os.listdir(input_folder) if f.endswith('.csv')]
    
    if not files:
        print("未在输入文件夹中找到 CSV 文件。")
        return

    print(f"开始处理，目标列为: {target_columns}")
    print("-" * 50)

    for filename in files:
        file_path = os.path.join(input_folder, filename)
        
        try:
            # 1. 仅读取表头以进行比对
            df_sample = pd.read_csv(file_path, nrows=0)
            actual_columns = df_sample.columns.tolist()

            # 2. 计算列的交集和差集
            existing_cols = [col for col in target_columns if col in actual_columns]
            missing_cols = [col for col in target_columns if col not in actual_columns]

            # 3. 打印匹配状态
            print(f"文件: {filename}")
            
            if len(missing_cols) == 0:
                print(f"  [状态]: 完整 (所有指定列均存在)")
            elif len(existing_cols) > 0:
                print(f"  [状态]: 部分缺失")
                print(f"  - 缺失列: {missing_cols}")
                print(f"  - 保留列: {existing_cols}")
            else:
                print(f"  [状态]: 跳过 (指定的列在文件中完全不存在)")
                print("-" * 50)
                continue

            # 4. 读取并保存
            # 只读取存在的列
            df_filtered = pd.read_csv(file_path, usecols=existing_cols)
            
            output_path = os.path.join(output_folder, f"copy_{filename}")
            df_filtered.to_csv(output_path, index=False, encoding='utf-8-sig')
            
            print(f"  [结果]: 已保存至 {output_folder}/copy_{filename}")
            print("-" * 50)

        except Exception as e:
            print(f"处理文件 {filename} 时发生错误: {e}")
            print("-" * 50)

if __name__ == "__main__":
    # --- 配置区域 ---
    INPUT_DIR = r'E:\LocalCode\新建文件夹\GCY-CCMS-16877'      # 原始CSV文件夹路径
    OUTPUT_DIR = r'E:\LocalCode\新建文件夹\精简16877'  # 处理后存放的路径
    # 在这里输入你想要保留的列名
    COLUMNS_TO_KEEP = ['数据时间', '车速', '实际悬架高度模式', '左前悬架实际高度_(195)', '右前悬架实际高度_(195)', '左后悬架实际高度_(195)', '右后悬架实际高度_(195)'] 
    # ----------------

    process_csv_files(INPUT_DIR, OUTPUT_DIR, COLUMNS_TO_KEEP)
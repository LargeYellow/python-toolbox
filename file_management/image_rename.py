import os

def rename_images_in_subfolders(root_dir):
    """
    将根目录下各子文件夹内的图片按 '文件夹名_序号' 格式重命名
    :param root_dir: 根目录路径
    """
    # 支持的图片后缀名（可以根据需要添加）
    image_extensions = ('.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp', '.tiff')

    # 检查根目录是否存在
    if not os.path.exists(root_dir):
        print(f"错误: 找不到目录 '{root_dir}'")
        return

    print(f"开始处理目录: {root_dir}")

    # 1. 遍历根目录下的所有项
    for folder_name in os.listdir(root_dir):
        # 构建子文件夹的完整路径
        folder_path = os.path.join(root_dir, folder_name)

        # 2. 确保当前项是一个文件夹
        if os.path.isdir(folder_path):
            print(f"正在处理文件夹: {folder_name}")
            
            # 获取文件夹内所有文件并排序（保证序号有一定的逻辑顺序）
            files = sorted(os.listdir(folder_path))
            
            # 初始化计数器
            counter = 1
            
            # 3. 遍历文件夹内的文件
            for file_name in files:
                # 获取文件后缀
                file_ext = os.path.splitext(file_name)[1].lower()
                
                # 4. 判断是否为图片文件
                if file_ext in image_extensions:
                    # 构建新的文件名：文件夹名称_序号.原后缀
                    new_name = f"{folder_name}_{counter}{file_ext}"
                    
                    # 构建旧文件和新文件的完整路径
                    old_file_path = os.path.join(folder_path, file_name)
                    new_file_path = os.path.join(folder_path, new_name)
                    
                    try:
                        # 5. 执行重命名
                        os.rename(old_file_path, new_file_path)
                        print(f"  已重命名: {file_name} -> {new_name}")
                        counter += 1
                    except Exception as e:
                        print(f"  重命名失败 {file_name}: {e}")
            
            print(f"文件夹 '{folder_name}' 处理完成，共重命名 {counter - 1} 张图片。\n")

if __name__ == "__main__":
    # --- 请在此处修改你的根目录路径 ---
    # Windows 示例: r"C:\Users\Photos\MyAlbum"
    # Linux/Mac 示例: "/Users/name/Pictures/MyAlbum"
    target_root_directory = "E:\\个人资料\\SZ后副车架衬套塌陷\\图片" 
    
    rename_images_in_subfolders(target_root_directory)
    print("所有任务已完成！")
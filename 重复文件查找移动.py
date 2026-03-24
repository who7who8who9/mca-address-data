# 导入必要的模块
import os
# 导入文件操作模块
import shutil
# 导入路径处理模块
from pathlib import Path

# 定义支持的图片文件扩展名
IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp', '.svg'}
# 定义支持的视频文件扩展名
VIDEO_EXTENSIONS = {'.mp4', '.avi', '.mov', '.wmv', '.flv', '.mkv', '.webm', '.mpeg'}
# 合并所有支持的文件扩展名
SUPPORTED_EXTENSIONS = IMAGE_EXTENSIONS.union(VIDEO_EXTENSIONS)

# 计算目录的级数函数
def count_directory_levels(path):
    # 返回路径的层级数量
    return len(Path(path).parts)

# 主函数
def main():
    # 获取用户输入的目录路径
    search_dir = input("请输入要搜索的目录路径: ")
    
    # 获取目录的绝对路径
    search_dir = os.path.abspath(search_dir)
    
    # 验证搜索目录是否存在
    if not os.path.isdir(search_dir):
        # 如果目录不存在，输出错误信息并返回
        print(f"错误：目录 '{search_dir}' 不存在")
        return
    
    # 创建重复文件目录
    duplicate_dir = os.path.join(search_dir, '重复')
    # 创建目录，如果已存在则不报错
    os.makedirs(duplicate_dir, exist_ok=True)
    
    # 创建记录文件路径
    record_file_path = os.path.join(duplicate_dir, '原目录记录.txt')
    
    # 存储文件名到路径的映射字典
    file_name_to_paths = {}
    
    # 遍历目录及其所有子目录
    for root, _, files in os.walk(search_dir):
        # 跳过重复目录本身，避免处理已移动的文件
        if root == duplicate_dir:
            continue
        
        # 遍历当前目录下的所有文件
        for file in files:
            # 获取文件扩展名
            _, ext = os.path.splitext(file)
            # 检查文件扩展名是否为支持的图片或视频格式
            if ext.lower() in SUPPORTED_EXTENSIONS:
                # 构建完整的文件路径
                file_path = os.path.join(root, file)
                
                # 按文件名分组记录路径
                if file not in file_name_to_paths:
                    # 如果文件名第一次出现，创建新的路径列表
                    file_name_to_paths[file] = []
                # 将当前文件路径添加到对应文件名的列表中
                file_name_to_paths[file].append(file_path)
    
    # 打开记录文件，准备写入原目录信息
    with open(record_file_path, 'w', encoding='utf-8') as record_file:
        # 写入记录文件标题
        record_file.write("重复文件原目录记录：\n\n")
        
        # 遍历所有文件名及其对应的路径列表
        for file_name, paths in file_name_to_paths.items():
            # 只处理有重复的文件（路径数量大于1）
            if len(paths) > 1:
                # 写入文件名到记录文件
                record_file.write(f"文件名: {file_name}\n")
                
                # 按目录级数排序（从深到浅）
                paths.sort(key=lambda p: count_directory_levels(os.path.dirname(p)), reverse=True)
                
                # 处理第一个文件（目录级数最多的那个）
                first_path = paths[0]
                # 构建重命名后的目标路径
                first_dest = os.path.join(duplicate_dir, f"{os.path.splitext(file_name)[0]}重{os.path.splitext(file_name)[1]}")
                # 移动文件（不再保留原文件）
                shutil.move(first_path, first_dest)
                # 记录移动信息
                record_file.write(f"  - 重命名移动: {first_path} -> {first_dest}\n")
                
                # 处理其他重复文件
                for i, path in enumerate(paths[1:], 1):
                    # 构建带有索引的目标路径
                    dest_path = os.path.join(duplicate_dir, f"{os.path.splitext(file_name)[0]}重{i}{os.path.splitext(file_name)[1]}")
                    # 移动文件（不再保留原文件）
                    shutil.move(path, dest_path)
                    # 记录移动信息
                    record_file.write(f"  - 移动: {path} -> {dest_path}\n")
                
                # 写入空行分隔不同文件的记录
                record_file.write("\n")
    
    # 输出完成信息
    print(f"处理完成！重复文件已移动到 '{duplicate_dir}'")
    # 输出记录文件保存位置
    print(f"原目录记录已保存到 '{record_file_path}'")

# 程序入口
if __name__ == "__main__":
    # 调用主函数
    main()
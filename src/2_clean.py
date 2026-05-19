#!/usr/bin/env python3
"""
Clean markdown files by removing extra blank lines and adding breadcrumb metadata.
Save cleaned files to docs/markdown_clean directory.
清理 markdown 文件，删除多余空行并添加面包屑元数据。
保存清理后的文件到 docs/markdown_clean 目录。
"""

import os
import re
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from tqdm import tqdm


def generate_breadcrumb(relative_path: Path) -> str:
    """
    Generate breadcrumb path from relative directory path.
    从相对目录路径生成面包屑路径。
    
    Args:
        relative_path: Relative path of the markdown file / markdown 文件的相对路径
        
    Returns:
        Breadcrumb string like "Parent > Child > File" / 面包屑字符串
    """
    parts = list(relative_path.parts[:-1])
    
    if not parts:
        return "Root"
    
    # Convert path parts to readable format (capitalize each part)
    # 将路径部分转换为可读格式（每个部分首字母大写）
    breadcrumb_parts = [part.replace('_', ' ').replace('-', ' ').title() for part in parts]
    
    return ' > '.join(breadcrumb_parts)


def clean_markdown_content(content: str, breadcrumb: str) -> str:
    """
    Clean markdown content by removing extra blank lines and adding metadata.
    清理 markdown 内容，删除多余空行并添加元数据。
    
    Args:
        content: Raw markdown content / 原始 markdown 内容
        breadcrumb: Breadcrumb path / 面包屑路径
        
    Returns:
        Cleaned markdown content / 清理后的 markdown 内容
    """
    # Add breadcrumb metadata at the top
    # 在顶部添加面包屑元数据
    metadata = f"<!-- Breadcrumb: {breadcrumb} -->\n\n"
    
    # Clean excessive blank lines: keep max 2 consecutive newlines (1 blank line)
    # 清理多余空行：最多保留连续2个换行符（1个空行）
    cleaned = re.sub(r'\n{3,}', '\n\n', content)
    
    # Remove trailing whitespace on each line
    # 删除每行末尾的空格
    lines = cleaned.split('\n')
    cleaned_lines = [line.rstrip() for line in lines]
    cleaned = '\n'.join(cleaned_lines)
    
    # Remove leading/trailing whitespace
    # 删除首尾空白字符
    cleaned = cleaned.strip()
    
    return metadata + cleaned


def clean_single_file(markdown_file: Path, markdown_dir: Path, clean_dir: Path) -> tuple[Path, bool, str]:
    """
    Clean a single markdown file.
    清理单个 markdown 文件。
    
    Args:
        markdown_file: Path to markdown file / markdown 文件路径
        markdown_dir: Source directory / 源目录
        clean_dir: Target directory / 目标目录
        
    Returns:
        Tuple of (relative_path, success, error_message)
        (相对路径, 是否成功, 错误信息) 的元组
    """
    try:
        # Calculate relative path
        # 计算相对路径
        relative_path = markdown_file.relative_to(markdown_dir)
        clean_path = clean_dir / relative_path
        
        # Create target directory
        # 创建目标目录
        clean_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Read content
        # 读取内容
        content = markdown_file.read_text(encoding='utf-8')
        
        # Generate breadcrumb
        # 生成面包屑
        breadcrumb = generate_breadcrumb(relative_path)
        
        # Clean content
        # 清理内容
        cleaned_content = clean_markdown_content(content, breadcrumb)
        
        # Save cleaned file
        # 保存清理后的文件
        clean_path.write_text(cleaned_content, encoding='utf-8')
        
        return (relative_path, True, "")
        
    except Exception as e:
        return (markdown_file.relative_to(markdown_dir), False, str(e))


def process_directory(markdown_dir: Path, clean_dir: Path, max_workers: int = 18) -> tuple[int, int, float]:
    """
    Process all markdown files in directory and clean them using multithreading.
    使用多线程处理目录下的所有 markdown 文件并清理。
    
    Args:
        markdown_dir: Source directory containing markdown files / 包含 markdown 文件的源目录
        clean_dir: Target directory for cleaned files / 清理后文件的目标目录
        max_workers: Maximum number of threads / 最大线程数
        
    Returns:
        Tuple of (success_count, error_count, elapsed_time)
        (成功数量, 错误数量, 耗时) 的元组
    """
    success_count = 0
    error_count = 0
    
    # Find all markdown files
    # 查找所有 markdown 文件
    markdown_files = list(markdown_dir.rglob('*.md'))
    total_files = len(markdown_files)
    print(f"Found {total_files} markdown files")
    print(f"找到 {total_files} 个 markdown 文件")
    print(f"Using {max_workers} threads for processing")
    print(f"使用 {max_workers} 个线程进行处理")
    print("-" * 60)
    
    start_time = time.time()
    
    # Process files using thread pool with progress bar
    # 使用线程池和进度条处理文件
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submit all tasks
        # 提交所有任务
        future_to_file = {
            executor.submit(clean_single_file, markdown_file, markdown_dir, clean_dir): markdown_file
            for markdown_file in markdown_files
        }
        
        # Create progress bar
        # 创建进度条
        with tqdm(
            total=total_files,
            desc="Cleaning",
            unit="file",
            bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}, {rate_fmt}{postfix}]"
        ) as pbar:
            # Collect results
            # 收集结果
            for future in as_completed(future_to_file):
                relative_path, success, error_msg = future.result()
                
                if success:
                    success_count += 1
                else:
                    error_count += 1
                    pbar.set_postfix_str(f"Error: {relative_path.name}")
                
                pbar.update(1)
    
    elapsed_time = time.time() - start_time
    
    return success_count, error_count, elapsed_time


def main():
    """Main entry point / 主入口点"""
    # Get project root directory
    # 获取项目根目录
    project_root = Path(__file__).parent.parent
    markdown_dir = project_root / 'docs' / 'markdown'
    clean_dir = project_root / 'docs' / 'markdown_clean'
    
    # Validate source directory
    # 验证源目录
    if not markdown_dir.exists():
        print(f"Error: Source directory not found: {markdown_dir}")
        print(f"错误: 源目录不存在: {markdown_dir}")
        return
    
    # Create target directory
    # 创建目标目录
    clean_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"Cleaning markdown files from: {markdown_dir}")
    print(f"Saving cleaned files to: {clean_dir}")
    print(f"正在清理 {markdown_dir} 下的 markdown 文件")
    print(f"保存清理后的文件到: {clean_dir}")
    print("-" * 60)
    
    # Process files
    # 处理文件
    success_count, error_count, elapsed_time = process_directory(markdown_dir, clean_dir)
    
    # Print summary
    # 打印摘要
    print("-" * 60)
    print(f"Cleaning complete!")
    print(f"Success: {success_count}, Errors: {error_count}")
    print(f"Time elapsed: {elapsed_time:.2f}s")
    print(f"清理完成!")
    print(f"成功: {success_count}, 错误: {error_count}")
    print(f"耗时: {elapsed_time:.2f}秒")


if __name__ == '__main__':
    main()

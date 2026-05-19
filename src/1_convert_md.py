#!/usr/bin/env python3
"""
Convert HTML files from docs/html to markdown format in docs/markdown.
Preserves original directory structure.
将 docs/html 下的 HTML 文件转换为 markdown 格式并保存到 docs/markdown。
保留原始目录结构。
"""

import os
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from tqdm import tqdm
from bs4 import BeautifulSoup
from markdownify import markdownify as md


def convert_html_to_markdown(html_content: str) -> str:
    """
    Convert HTML content to markdown format.
    将 HTML 内容转换为 markdown 格式。
    
    Args:
        html_content: Raw HTML string / 原始 HTML 字符串
        
    Returns:
        Markdown formatted string / Markdown 格式字符串
    """
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # Remove script and style elements
    # 移除 script 和 style 元素
    for element in soup(['script', 'style', 'nav', 'footer', 'header']):
        element.decompose()
    
    # Convert to markdown
    # 转换为 markdown
    markdown_text = md(str(soup), heading_style="ATX", strip=['a'])
    
    # Clean up excessive whitespace
    # 清理多余的空格
    lines = markdown_text.split('\n')
    cleaned_lines = []
    for line in lines:
        cleaned_lines.append(line.rstrip())
    
    # Remove multiple consecutive blank lines
    # 移除连续的多个空行
    result = '\n'.join(cleaned_lines)
    while '\n\n\n' in result:
        result = result.replace('\n\n\n', '\n\n')
    
    return result.strip()


def convert_single_file(html_file: Path, html_dir: Path, markdown_dir: Path) -> tuple[Path, bool, str]:
    """
    Convert a single HTML file to markdown.
    转换单个 HTML 文件为 markdown。
    
    Args:
        html_file: Path to HTML file / HTML 文件路径
        html_dir: Source directory / 源目录
        markdown_dir: Target directory / 目标目录
        
    Returns:
        Tuple of (relative_path, success, error_message)
        (相对路径, 是否成功, 错误信息) 的元组
    """
    try:
        # Calculate relative path
        # 计算相对路径
        relative_path = html_file.relative_to(html_dir)
        markdown_path = markdown_dir / relative_path.with_suffix('.md')
        
        # Create target directory
        # 创建目标目录
        markdown_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Read and convert
        # 读取并转换
        html_content = html_file.read_text(encoding='utf-8')
        markdown_content = convert_html_to_markdown(html_content)
        
        # Save markdown file
        # 保存 markdown 文件
        markdown_path.write_text(markdown_content, encoding='utf-8')
        
        return (relative_path, True, "")
        
    except Exception as e:
        return (html_file.relative_to(html_dir), False, str(e))


def process_directory(html_dir: Path, markdown_dir: Path, max_workers: int = 36) -> tuple[int, int]:
    """
    Process all HTML files in directory and convert to markdown using multithreading.
    使用多线程处理目录下的所有 HTML 文件并转换为 markdown。
    
    Args:
        html_dir: Source directory containing HTML files / 包含 HTML 文件的源目录
        markdown_dir: Target directory for markdown files / markdown 文件的目标目录
        max_workers: Maximum number of threads / 最大线程数
        
    Returns:
        Tuple of (success_count, error_count) / (成功数量, 错误数量) 的元组
    """
    success_count = 0
    error_count = 0
    
    # Find all HTML files
    # 查找所有 HTML 文件
    html_files = list(html_dir.rglob('*.html'))
    total_files = len(html_files)
    print(f"Found {total_files} HTML files")
    print(f"找到 {total_files} 个 HTML 文件")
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
            executor.submit(convert_single_file, html_file, html_dir, markdown_dir): html_file
            for html_file in html_files
        }
        
        # Create progress bar
        # 创建进度条
        with tqdm(
            total=total_files,
            desc="Converting",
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
    html_dir = project_root / 'docs' / 'html'
    markdown_dir = project_root / 'docs' / 'markdown'
    
    # Validate source directory
    # 验证源目录
    if not html_dir.exists():
        print(f"Error: Source directory not found: {html_dir}")
        print(f"错误: 源目录不存在: {html_dir}")
        return
    
    # Create target directory
    # 创建目标目录
    markdown_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"Converting HTML files from: {html_dir}")
    print(f"Saving markdown files to: {markdown_dir}")
    print(f"正在从 {html_dir} 转换 HTML 文件")
    print(f"保存 markdown 文件到: {markdown_dir}")
    print("-" * 60)
    
    # Process files
    # 处理文件
    success_count, error_count, elapsed_time = process_directory(html_dir, markdown_dir)
    
    # Print summary
    # 打印摘要
    print("-" * 60)
    print(f"Conversion complete!")
    print(f"Success: {success_count}, Errors: {error_count}")
    print(f"Time elapsed: {elapsed_time:.2f}s")
    print(f"转换完成!")
    print(f"成功: {success_count}, 错误: {error_count}")
    print(f"耗时: {elapsed_time:.2f}秒")


if __name__ == '__main__':
    main()

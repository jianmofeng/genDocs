#!/usr/bin/env python3
import os
import re

def fix_paragraphs(input_file):
    """修复文件中的段落格式，将连续的短行合并成段落"""
    print(f"处理文件: {input_file}")
    
    with open(input_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    fixed_lines = []
    current_paragraph = []
    
    for line in lines:
        line = line.strip()
        
        # 如果是空行，处理当前段落并添加空行
        if not line:
            if current_paragraph:
                # 合并当前段落的所有行
                merged_paragraph = ' '.join(current_paragraph)
                fixed_lines.append(merged_paragraph)
                fixed_lines.append('')  # 添加空行
                current_paragraph = []
        else:
            # 如果是标题行（以#开头），处理当前段落并添加标题
            if line.startswith('#'):
                if current_paragraph:
                    merged_paragraph = ' '.join(current_paragraph)
                    fixed_lines.append(merged_paragraph)
                    fixed_lines.append('')  # 添加空行
                    current_paragraph = []
                fixed_lines.append(line)
                fixed_lines.append('')  # 标题后添加空行
            else:
                # 否则添加到当前段落
                current_paragraph.append(line)
    
    # 处理最后一个段落
    if current_paragraph:
        merged_paragraph = ' '.join(current_paragraph)
        fixed_lines.append(merged_paragraph)
    
    # 移除结尾的空行
    while fixed_lines and not fixed_lines[-1]:
        fixed_lines.pop()
    
    # 写回文件
    with open(input_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(fixed_lines))
    
    print(f"已修复: {input_file}")

def main():
    """主函数"""
    # 处理 Markdown 文件
    volume_dir = "/Users/admin/Documents/trae_projects/genDocs/novel-writer/output/novel/volume_1"
    
    print(f"处理目录: {volume_dir}")
    
    if not os.path.exists(volume_dir):
        print(f"目录不存在: {volume_dir}")
        return
    
    # 列出目录中的文件
    files = os.listdir(volume_dir)
    print(f"目录中的文件: {files}")
    
    for i in range(1, 10):  # 处理第一章到第九章
        chapter_num = f"{i:03d}"
        
        # 处理 Markdown 文件
        md_file = os.path.join(volume_dir, f"chapter_{chapter_num}.md")
        if os.path.exists(md_file):
            fix_paragraphs(md_file)
        else:
            print(f"文件不存在: {md_file}")
        
        # 处理 TXT 文件
        txt_file = os.path.join(volume_dir, f"chapter_{chapter_num}.txt")
        if os.path.exists(txt_file):
            fix_paragraphs(txt_file)
        else:
            print(f"文件不存在: {txt_file}")
    
    print("所有文件修复完成！")

if __name__ == "__main__":
    main()

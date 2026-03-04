#!/usr/bin/env python3
import os
import re

def fix_newlines(input_file, output_file):
    """修复文件中的多余回车"""
    with open(input_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 移除连续的空行，保留最多一个空行
    fixed_content = re.sub(r'\n{3,}', '\n\n', content)
    
    # 移除行尾的空格和制表符
    fixed_content = '\n'.join(line.rstrip() for line in fixed_content.split('\n'))
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(fixed_content)
    
    print(f"已修复: {input_file} -> {output_file}")

def main():
    """主函数"""
    # 处理 Markdown 文件
    volume_dir = "/Users/admin/Documents/trae_projects/genDocs/output/novel/volume_1"
    
    for i in range(1, 10):  # 处理第一章到第九章
        chapter_num = f"{i:03d}"
        input_file = os.path.join(volume_dir, f"chapter_{chapter_num}.md")
        output_file = os.path.join(volume_dir, f"chapter_{chapter_num}_fixed.md")
        
        if os.path.exists(input_file):
            fix_newlines(input_file, output_file)
            # 替换原文件
            os.replace(output_file, input_file)
        
        # 同时处理 TXT 文件
        input_txt = os.path.join(volume_dir, f"chapter_{chapter_num}.txt")
        output_txt = os.path.join(volume_dir, f"chapter_{chapter_num}_fixed.txt")
        
        if os.path.exists(input_txt):
            fix_newlines(input_txt, output_txt)
            # 替换原文件
            os.replace(output_txt, input_txt)
    
    print("所有文件修复完成！")

if __name__ == "__main__":
    main()

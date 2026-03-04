#!/usr/bin/env python3
import os

def fix_paragraphs(input_file, output_file):
    """修复文件中的段落格式，将连续的短行合并成段落"""
    with open(input_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    fixed_lines = []
    current_paragraph = []
    
    for line in lines:
        line = line.strip()
        
        # 如果是空行，处理当前段落并添加空行
        if not line:
            if current_paragraph:
                fixed_lines.append(' '.join(current_paragraph))
                fixed_lines.append('')
                current_paragraph = []
        else:
            # 如果是标题行（以#开头），处理当前段落并添加标题
            if line.startswith('#'):
                if current_paragraph:
                    fixed_lines.append(' '.join(current_paragraph))
                    fixed_lines.append('')
                    current_paragraph = []
                fixed_lines.append(line)
                fixed_lines.append('')
            else:
                # 否则添加到当前段落
                current_paragraph.append(line)
    
    # 处理最后一个段落
    if current_paragraph:
        fixed_lines.append(' '.join(current_paragraph))
    
    # 移除结尾的空行
    while fixed_lines and not fixed_lines[-1]:
        fixed_lines.pop()
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(fixed_lines))
    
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
            fix_paragraphs(input_file, output_file)
            # 替换原文件
            os.replace(output_file, input_file)
        
        # 同时处理 TXT 文件
        input_txt = os.path.join(volume_dir, f"chapter_{chapter_num}.txt")
        output_txt = os.path.join(volume_dir, f"chapter_{chapter_num}_fixed.txt")
        
        if os.path.exists(input_txt):
            fix_paragraphs(input_txt, output_txt)
            # 替换原文件
            os.replace(output_txt, input_txt)
    
    print("所有文件修复完成！")

if __name__ == "__main__":
    main()

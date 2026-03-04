#!/usr/bin/env python3
import os

def fix_paragraphs(input_file, output_file):
    """修复文件中的段落格式，将连续的短行合并成段落"""
    with open(input_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 按空行分割成段落
    raw_paragraphs = content.split('\n\n')
    
    fixed_paragraphs = []
    
    for para in raw_paragraphs:
        # 移除段落中的换行符，将所有句子合并成一个段落
        lines = para.strip().split('\n')
        if lines and lines[0]:  # 确保段落不为空
            # 合并所有非空行
            merged_lines = ' '.join(line.strip() for line in lines if line.strip())
            # 如果是标题行，保持原样
            if merged_lines.startswith('#'):
                fixed_paragraphs.append(merged_lines)
            else:
                # 确保段落有意义
                if len(merged_lines) > 10:  # 过滤掉太短的段落
                    fixed_paragraphs.append(merged_lines)
                else:
                    # 对于太短的段落，可能是对话或特殊格式，保持原样
                    fixed_paragraphs.append(merged_lines)
    
    # 重新组合成完整文件
    fixed_content = '\n\n'.join(fixed_paragraphs)
    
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

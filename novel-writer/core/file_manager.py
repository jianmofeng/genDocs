import os
import json
from datetime import datetime

class FileManager:
    def __init__(self, config):
        self.config = config
        self.output_dir = config['settings']['output_dir']
        self.novel_dir = os.path.join(self.output_dir, 'novel')
        os.makedirs(self.novel_dir, exist_ok=True)
    
    def save_chapter(self, chapter_content, chapter_info, metadata):
        """保存章节内容"""
        volume = chapter_info['volume']
        chapter = chapter_info['chapter']
        chapter_title = chapter_info['chapter_title']
        
        # 创建卷目录
        volume_dir = os.path.join(self.novel_dir, f'volume_{volume}')
        os.makedirs(volume_dir, exist_ok=True)
        
        # 保存为TXT格式
        txt_path = os.path.join(volume_dir, f'chapter_{chapter:03d}.txt')
        self._save_txt(txt_path, chapter_content, chapter_title)
        
        # 保存为Markdown格式
        md_path = os.path.join(volume_dir, f'chapter_{chapter:03d}.md')
        self._save_markdown(md_path, chapter_content, chapter_title)
        
        # 保存元数据
        meta_path = os.path.join(volume_dir, f'chapter_{chapter:03d}_metadata.json')
        self._save_metadata(meta_path, chapter_info, metadata)
        
        return {
            'txt_path': txt_path,
            'md_path': md_path,
            'meta_path': meta_path
        }
    
    def _save_txt(self, path, content, title):
        """保存为TXT格式"""
        try:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(f"# {title}\n\n")
                f.write(content)
            print(f"✓ 章节已保存为TXT: {path}")
        except Exception as e:
            print(f"✗ 保存TXT失败: {e}")
    
    def _save_markdown(self, path, content, title):
        """保存为Markdown格式"""
        try:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(f"# {title}\n\n")
                # 简单的Markdown格式处理
                content = content.replace('\n\n', '\n\n')
                f.write(content)
            print(f"✓ 章节已保存为Markdown: {path}")
        except Exception as e:
            print(f"✗ 保存Markdown失败: {e}")
    
    def _save_metadata(self, path, chapter_info, metadata):
        """保存元数据"""
        meta_data = {
            'chapter_info': chapter_info,
            'metadata': metadata,
            'generated_at': datetime.now().isoformat(),
            'word_count': len(metadata.get('content', '').split()),
            'token_usage': metadata.get('token_usage', {})
        }
        
        try:
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(meta_data, f, ensure_ascii=False, indent=2)
            print(f"✓ 元数据已保存: {path}")
        except Exception as e:
            print(f"✗ 保存元数据失败: {e}")
    
    def save_version(self, chapter_content, chapter_info, version_num):
        """保存章节的历史版本"""
        volume = chapter_info['volume']
        chapter = chapter_info['chapter']
        
        # 创建版本目录
        version_dir = os.path.join(self.novel_dir, f'volume_{volume}', 'versions')
        os.makedirs(version_dir, exist_ok=True)
        
        # 保存版本
        version_path = os.path.join(version_dir, f'chapter_{chapter:03d}_v{version_num}.txt')
        try:
            with open(version_path, 'w', encoding='utf-8') as f:
                f.write(f"# 版本 {version_num}\n\n")
                f.write(chapter_content)
            print(f"✓ 版本已保存: {version_path}")
        except Exception as e:
            print(f"✗ 保存版本失败: {e}")
    
    def get_chapter_path(self, volume, chapter, format='txt'):
        """获取章节文件路径"""
        volume_dir = os.path.join(self.novel_dir, f'volume_{volume}')
        if format == 'txt':
            return os.path.join(volume_dir, f'chapter_{chapter:03d}.txt')
        elif format == 'md':
            return os.path.join(volume_dir, f'chapter_{chapter:03d}.md')
        elif format == 'meta':
            return os.path.join(volume_dir, f'chapter_{chapter:03d}_metadata.json')
        return None
    
    def list_chapters(self, volume):
        """列出某卷的所有章节"""
        volume_dir = os.path.join(self.novel_dir, f'volume_{volume}')
        chapters = []
        
        if os.path.exists(volume_dir):
            for file in os.listdir(volume_dir):
                if file.startswith('chapter_') and file.endswith('.txt'):
                    chapter_num = int(file.split('_')[1].split('.')[0])
                    chapters.append(chapter_num)
        
        chapters.sort()
        return chapters
    
    def list_volumes(self):
        """列出所有卷"""
        volumes = []
        
        if os.path.exists(self.novel_dir):
            for item in os.listdir(self.novel_dir):
                if item.startswith('volume_'):
                    try:
                        volume_num = int(item.split('_')[1])
                        volumes.append(volume_num)
                    except ValueError:
                        pass
        
        volumes.sort()
        return volumes
    
    def read_chapter(self, volume, chapter, format='txt'):
        """读取章节内容"""
        path = self.get_chapter_path(volume, chapter, format)
        if path and os.path.exists(path):
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    return f.read()
            except Exception as e:
                print(f"✗ 读取章节失败: {e}")
                return None
        return None
    
    def delete_chapter(self, volume, chapter):
        """删除章节"""
        # 删除TXT文件
        txt_path = self.get_chapter_path(volume, chapter, 'txt')
        if txt_path and os.path.exists(txt_path):
            try:
                os.remove(txt_path)
                print(f"✓ 删除TXT文件: {txt_path}")
            except Exception as e:
                print(f"✗ 删除TXT失败: {e}")
        
        # 删除Markdown文件
        md_path = self.get_chapter_path(volume, chapter, 'md')
        if md_path and os.path.exists(md_path):
            try:
                os.remove(md_path)
                print(f"✓ 删除Markdown文件: {md_path}")
            except Exception as e:
                print(f"✗ 删除Markdown失败: {e}")
        
        # 删除元数据文件
        meta_path = self.get_chapter_path(volume, chapter, 'meta')
        if meta_path and os.path.exists(meta_path):
            try:
                os.remove(meta_path)
                print(f"✓ 删除元数据文件: {meta_path}")
            except Exception as e:
                print(f"✗ 删除元数据失败: {e}")
    
    def backup_novel(self, backup_dir):
        """备份小说"""
        import shutil
        try:
            backup_path = os.path.join(backup_dir, f'novel_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}')
            shutil.copytree(self.novel_dir, backup_path)
            print(f"✓ 小说已备份到: {backup_path}")
            return backup_path
        except Exception as e:
            print(f"✗ 备份小说失败: {e}")
            return None
import re
import json
import os
from datetime import datetime

class ContentParser:
    def __init__(self, config, knowledge_base):
        self.config = config
        self.knowledge_base = knowledge_base
        self.summaries_dir = os.path.join(config['settings']['output_dir'], 'summaries')
        os.makedirs(self.summaries_dir, exist_ok=True)
    
    def extract_entities(self, chapter_content):
        """从章节内容中提取实体信息"""
        extracted = {
            'characters': [],
            'items': [],
            'events': [],
            'contract_beast': []
        }
        
        # 提取人物信息（简单的基于关键词的提取）
        characters = self._extract_characters(chapter_content)
        extracted['characters'] = characters
        
        # 提取契约兽信息
        contract_beasts = self._extract_contract_beasts(chapter_content)
        extracted['contract_beast'] = contract_beasts
        
        # 提取物品信息
        items = self._extract_items(chapter_content)
        extracted['items'] = items
        
        # 提取事件信息
        events = self._extract_events(chapter_content)
        extracted['events'] = events
        
        return extracted
    
    def _extract_characters(self, content):
        """提取人物信息"""
        # 简单的人物提取（基于知识库中的人物名称）
        characters = []
        existing_chars = self.knowledge_base.entities.get('characters', {})
        
        for char_id, char_data in existing_chars.items():
            char_name = char_data.get('name', '')
            if char_name and char_name in content:
                # 提取人物状态变化
                status_changes = self._extract_character_status(content, char_name)
                if status_changes:
                    characters.append({
                        'id': char_id,
                        'name': char_name,
                        'status_changes': status_changes
                    })
        
        return characters
    
    def _extract_character_status(self, content, char_name):
        """提取人物状态变化"""
        status_changes = {}
        
        # 提取修为变化
        cultivation_pattern = r'{0}的修为(提升|突破|达到)了(.+?)'.format(re.escape(char_name))
        cultivation_matches = re.findall(cultivation_pattern, content)
        if cultivation_matches:
            status_changes['cultivation'] = cultivation_matches[0][1]
        
        # 提取情绪变化
        emotion_pattern = r'{0}感到(.*?)'.format(re.escape(char_name))
        emotion_matches = re.findall(emotion_pattern, content)
        if emotion_matches:
            status_changes['emotion'] = emotion_matches[0]
        
        # 提取动作
        action_pattern = r'{0}(做了|进行了|开始).*?(.+?)'.format(re.escape(char_name))
        action_matches = re.findall(action_pattern, content)
        if action_matches:
            status_changes['action'] = action_matches[0][1]
        
        return status_changes
    
    def _extract_contract_beasts(self, content):
        """提取契约兽信息"""
        contract_beasts = []
        existing_beasts = self.knowledge_base.entities.get('contract_beast', {})
        
        for beast_id, beast_data in existing_beasts.items():
            beast_name = beast_data.get('name', '')
            if beast_name and beast_name in content:
                # 提取契约兽状态变化
                status_changes = self._extract_beast_status(content, beast_name)
                if status_changes:
                    contract_beasts.append({
                        'id': beast_id,
                        'name': beast_name,
                        'status_changes': status_changes
                    })
        
        return contract_beasts
    
    def _extract_beast_status(self, content, beast_name):
        """提取契约兽状态变化"""
        status_changes = {}
        
        # 提取修为变化
        cultivation_pattern = r'{0}的修为(提升|突破|达到)了(.+?)'.format(re.escape(beast_name))
        cultivation_matches = re.findall(cultivation_pattern, content)
        if cultivation_matches:
            status_changes['cultivation'] = cultivation_matches[0][1]
        
        # 提取能力变化
        ability_pattern = r'{0}获得了(.*?)能力'.format(re.escape(beast_name))
        ability_matches = re.findall(ability_pattern, content)
        if ability_matches:
            status_changes['ability'] = ability_matches[0]
        
        # 提取动作
        action_pattern = r'{0}(做了|进行了|开始).*?(.+?)'.format(re.escape(beast_name))
        action_matches = re.findall(action_pattern, content)
        if action_matches:
            status_changes['action'] = action_matches[0][1]
        
        return status_changes
    
    def _extract_items(self, content):
        """提取物品信息"""
        items = []
        
        # 简单的物品提取模式
        item_patterns = [
            r'获得了(.*?)',
            r'得到了(.*?)',
            r'拿起了(.*?)',
            r'使用了(.*?)',
            r'发现了(.*?)'
        ]
        
        for pattern in item_patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                item_name = match.strip()
                if item_name and len(item_name) > 1:
                    items.append({
                        'name': item_name,
                        'type': 'item',
                        'discovery_context': content[:100] + '...' if len(content) > 100 else content
                    })
        
        return items
    
    def _extract_events(self, content):
        """提取事件信息"""
        events = []
        
        # 简单的事件提取
        event_patterns = [
            r'(发生了.*?)',
            r'(出现了.*?)',
            r'(遭遇了.*?)',
            r'(经历了.*?)'
        ]
        
        for pattern in event_patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                event_desc = match.strip()
                if event_desc and len(event_desc) > 5:
                    events.append({
                        'description': event_desc,
                        'timestamp': datetime.now().isoformat(),
                        'importance': 'medium'
                    })
        
        return events
    
    def generate_summary(self, chapter_content, chapter_info):
        """生成章节摘要"""
        # 简单的摘要生成（取开头和结尾）
        lines = chapter_content.split('\n')
        if len(lines) < 3:
            summary = chapter_content[:200] + '...' if len(chapter_content) > 200 else chapter_content
        else:
            # 取开头2行和结尾1行
            beginning = ' '.join(lines[:2]).strip()
            ending = lines[-1].strip() if lines[-1].strip() else lines[-2].strip()
            summary = f"{beginning}... {ending}"
        
        # 限制摘要长度
        if len(summary) > 300:
            summary = summary[:300] + '...'
        
        # 保存摘要
        self._save_summary(chapter_info['volume'], chapter_info['chapter'], summary)
        
        return summary
    
    def _save_summary(self, volume, chapter, summary):
        """保存章节摘要"""
        summaries_path = os.path.join(self.summaries_dir, 'chapter_summaries.json')
        
        # 加载现有摘要
        summaries = {}
        if os.path.exists(summaries_path):
            try:
                with open(summaries_path, 'r', encoding='utf-8') as f:
                    summaries = json.load(f)
            except Exception as e:
                print(f"✗ 加载摘要失败: {e}")
        
        # 更新摘要
        volume_key = f"volume_{volume}"
        if volume_key not in summaries:
            summaries[volume_key] = {}
        summaries[volume_key][f"chapter_{chapter}"] = {
            'summary': summary,
            'timestamp': datetime.now().isoformat()
        }
        
        # 保存摘要
        try:
            with open(summaries_path, 'w', encoding='utf-8') as f:
                json.dump(summaries, f, ensure_ascii=False, indent=2)
            print(f"✓ 章节摘要已保存: 第{volume}卷 第{chapter}章")
        except Exception as e:
            print(f"✗ 保存摘要失败: {e}")
    
    def detect_conflicts(self, chapter_content):
        """检测内容与知识库的冲突"""
        # 调用知识库的一致性检查
        return self.knowledge_base.check_consistency(chapter_content)
    
    def update_knowledge_base(self, extracted_entities):
        """根据提取的实体更新知识库"""
        # 更新人物信息
        for char in extracted_entities['characters']:
            if 'status_changes' in char and char['status_changes']:
                self.knowledge_base.update_entity('characters', char['id'], {
                    'status_changes': char['status_changes'],
                    'last_updated': datetime.now().isoformat()
                })
        
        # 更新契约兽信息
        for beast in extracted_entities['contract_beast']:
            if 'status_changes' in beast and beast['status_changes']:
                self.knowledge_base.update_entity('contract_beast', beast['id'], {
                    'status_changes': beast['status_changes'],
                    'last_updated': datetime.now().isoformat()
                })
        
        # 添加新物品
        for item in extracted_entities['items']:
            item_id = f"item_{len(self.knowledge_base.entities['items']) + 1}"
            self.knowledge_base.add_entity('items', item_id, item)
        
        # 添加新事件
        for event in extracted_entities['events']:
            event_id = f"event_{len(self.knowledge_base.entities['events']) + 1}"
            self.knowledge_base.add_entity('events', event_id, event)
    
    def get_recent_context(self, volume, chapter, n=3):
        """获取最近N章的上下文"""
        summaries_path = os.path.join(self.summaries_dir, 'chapter_summaries.json')
        
        if not os.path.exists(summaries_path):
            return "暂无上下文"
        
        try:
            with open(summaries_path, 'r', encoding='utf-8') as f:
                summaries = json.load(f)
        except Exception as e:
            print(f"✗ 加载摘要失败: {e}")
            return "暂无上下文"
        
        context = []
        
        # 获取当前卷的前几章
        volume_key = f"volume_{volume}"
        if volume_key in summaries:
            for i in range(max(1, chapter - n), chapter):
                chapter_key = f"chapter_{i}"
                if chapter_key in summaries[volume_key]:
                    context.append(f"第{volume}卷 第{i}章: {summaries[volume_key][chapter_key]['summary']}")
        
        # 如果不够，获取上一卷的最后几章
        if len(context) < n and volume > 1:
            prev_volume_key = f"volume_{volume - 1}"
            if prev_volume_key in summaries:
                prev_chapters = list(summaries[prev_volume_key].keys())
                prev_chapters.sort(key=lambda x: int(x.split('_')[1]))
                for chapter_key in prev_chapters[-max(0, n - len(context)):]:
                    chapter_num = chapter_key.split('_')[1]
                    context.append(f"第{volume - 1}卷 第{chapter_num}章: {summaries[prev_volume_key][chapter_key]['summary']}")
        
        return "\n".join(context) if context else "暂无上下文"
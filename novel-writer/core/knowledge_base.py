import json
import os
from datetime import datetime

class KnowledgeBase:
    def __init__(self, config, data_manager):
        self.config = config
        self.data_manager = data_manager
        self.kb_dir = os.path.join(config['settings']['output_dir'], 'knowledge_base')
        os.makedirs(self.kb_dir, exist_ok=True)
        
        # 知识库数据
        self.entities = {
            'characters': {},
            'locations': {},
            'items': {},
            'factions': {},
            'events': {},
            'contract_beast': {}
        }
        
        # 一致性日志
        self.consistency_log = []
    
    def initialize(self, initial_data):
        """从初始数据初始化知识库"""
        # 初始化人物
        if 'characters' in initial_data:
            for char_id, char_data in initial_data['characters'].items():
                self.entities['characters'][char_id] = char_data
        
        # 初始化契约兽
        if 'characters' in initial_data:
            for char_id, char_data in initial_data['characters'].items():
                if 'contract_beast' in char_data:
                    beast_data = char_data['contract_beast']
                    if 'name' in beast_data:
                        beast_id = beast_data['name']
                        self.entities['contract_beast'][beast_id] = beast_data
        
        # 初始化地点
        if 'world' in initial_data and 'locations' in initial_data['world']:
            for loc_id, loc_data in initial_data['world']['locations'].items():
                self.entities['locations'][loc_id] = loc_data
        
        # 初始化势力
        if 'world' in initial_data and 'factions' in initial_data['world']:
            for fac_id, fac_data in initial_data['world']['factions'].items():
                self.entities['factions'][fac_id] = fac_data
        
        print("✓ 知识库初始化完成")
        self.save_knowledge_base()
    
    def update_entity(self, entity_type, entity_id, updates):
        """更新实体信息"""
        if entity_type in self.entities and entity_id in self.entities[entity_type]:
            # 递归更新实体属性
            self._deep_update(self.entities[entity_type][entity_id], updates)
            print(f"✓ 更新实体: {entity_type}.{entity_id}")
            self.save_knowledge_base()
        else:
            print(f"✗ 实体不存在: {entity_type}.{entity_id}")
    
    def add_entity(self, entity_type, entity_id, entity_data):
        """添加新实体"""
        if entity_type in self.entities:
            if entity_id not in self.entities[entity_type]:
                self.entities[entity_type][entity_id] = entity_data
                print(f"✓ 添加新实体: {entity_type}.{entity_id}")
                self.save_knowledge_base()
            else:
                print(f"✗ 实体已存在: {entity_type}.{entity_id}")
        else:
            print(f"✗ 实体类型不存在: {entity_type}")
    
    def get_entity(self, entity_type, entity_id):
        """获取实体信息"""
        if entity_type in self.entities and entity_id in self.entities[entity_type]:
            return self.entities[entity_type][entity_id]
        return None
    
    def query_related_entities(self, chapter_goal):
        """根据章节目标查询相关实体"""
        related_entities = {
            'characters': [],
            'locations': [],
            'items': [],
            'factions': [],
            'contract_beast': []
        }
        
        # 简单的关键词匹配
        goal_text = str(chapter_goal).lower()
        
        # 查找相关人物
        for char_id, char_data in self.entities['characters'].items():
            if 'name' in char_data:
                if char_data['name'].lower() in goal_text:
                    related_entities['characters'].append(char_data)
        
        # 查找相关契约兽
        if 'contract_beast' in self.entities:
            for beast_id, beast_data in self.entities['contract_beast'].items():
                if 'name' in beast_data:
                    if beast_data['name'].lower() in goal_text or '风狐' in goal_text or '契约' in goal_text:
                        related_entities['contract_beast'].append(beast_data)
        
        # 查找相关地点
        for loc_id, loc_data in self.entities['locations'].items():
            if 'name' in loc_data:
                if loc_data['name'].lower() in goal_text:
                    related_entities['locations'].append(loc_data)
        
        # 查找相关势力
        for fac_id, fac_data in self.entities['factions'].items():
            if 'name' in fac_data:
                if fac_data['name'].lower() in goal_text:
                    related_entities['factions'].append(fac_data)
        
        return related_entities
    
    def check_consistency(self, chapter_content):
        """检查内容与知识库的一致性"""
        conflicts = []
        content_lower = chapter_content.lower()
        
        # 检查人物一致性
        for char_id, char_data in self.entities['characters'].items():
            if 'name' in char_data:
                char_name = char_data['name']
                if char_name in chapter_content:
                    # 简单检查人物属性是否一致
                    if 'attributes' in char_data:
                        if 'age' in char_data['attributes']:
                            age_str = str(char_data['attributes']['age'])
                            if f"{char_name}今年{age_str}" not in content_lower and f"{char_name}已经{age_str}" not in content_lower:
                                conflicts.append(f"人物年龄可能不一致: {char_name}")
        
        # 检查契约兽一致性
        for beast_id, beast_data in self.entities['contract_beast'].items():
            if 'name' in beast_data:
                beast_name = beast_data['name']
                # 检查契约兽名称是否在内容中
                if beast_name not in chapter_content:
                    # 检查是否使用了其他名称
                    for word in chapter_content.split():
                        # 简单检查是否有其他可能的契约兽名称
                        if '狐' in word or '契约' in word:
                            conflicts.append(f"契约兽名称不一致: 发现可能的契约兽名称 '{word}'，但知识库中为 '{beast_name}'")
        
        # 记录冲突
        if conflicts:
            self.consistency_log.extend([{
                'timestamp': datetime.now().isoformat(),
                'conflicts': conflicts
            }])
            self.save_consistency_log()
        
        return conflicts
    
    def save_knowledge_base(self):
        """保存知识库到文件"""
        # 保存人物
        chars_path = os.path.join(self.kb_dir, 'characters.json')
        with open(chars_path, 'w', encoding='utf-8') as f:
            json.dump(self.entities['characters'], f, ensure_ascii=False, indent=2)
        
        # 保存契约兽
        beasts_path = os.path.join(self.kb_dir, 'contract_beasts.json')
        with open(beasts_path, 'w', encoding='utf-8') as f:
            json.dump(self.entities['contract_beast'], f, ensure_ascii=False, indent=2)
        
        # 保存地点
        locs_path = os.path.join(self.kb_dir, 'locations.json')
        with open(locs_path, 'w', encoding='utf-8') as f:
            json.dump(self.entities['locations'], f, ensure_ascii=False, indent=2)
        
        # 保存势力
        facs_path = os.path.join(self.kb_dir, 'factions.json')
        with open(facs_path, 'w', encoding='utf-8') as f:
            json.dump(self.entities['factions'], f, ensure_ascii=False, indent=2)
        
        # 保存物品
        items_path = os.path.join(self.kb_dir, 'items.json')
        with open(items_path, 'w', encoding='utf-8') as f:
            json.dump(self.entities['items'], f, ensure_ascii=False, indent=2)
        
        # 保存事件
        events_path = os.path.join(self.kb_dir, 'timeline.json')
        with open(events_path, 'w', encoding='utf-8') as f:
            json.dump(self.entities['events'], f, ensure_ascii=False, indent=2)
        
        print("✓ 知识库已保存")
    
    def save_consistency_log(self):
        """保存一致性检查日志"""
        log_path = os.path.join(self.kb_dir, 'consistency_log.txt')
        with open(log_path, 'a', encoding='utf-8') as f:
            for entry in self.consistency_log[-1:]:  # 只保存最新的
                f.write(f"[{entry['timestamp']}] 冲突: {entry['conflicts']}\n")
    
    def _deep_update(self, target, updates):
        """深度更新字典"""
        for key, value in updates.items():
            if key in target and isinstance(target[key], dict) and isinstance(value, dict):
                self._deep_update(target[key], value)
            else:
                target[key] = value
    
    def get_entities(self):
        """获取所有实体"""
        return self.entities
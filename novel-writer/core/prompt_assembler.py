import os

class PromptAssembler:
    def __init__(self, config):
        self.config = config
        self.templates_dir = os.path.dirname(config['templates']['chapter_generation'])
        self.chapter_template = self._load_template(config['templates']['chapter_generation'])
    
    def _load_template(self, template_path):
        """加载模板文件"""
        try:
            with open(template_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return content
        except Exception as e:
            print(f"✗ 加载模板失败: {e}")
            # 返回默认模板
            return "# 系统提示\n你是一名专业的玄幻小说作家，擅长创作东方玄幻题材的故事。\n\n# 用户模板\n## 章节写作指令\n\n**故事标题**：{title}\n**当前章节**：第{volume}卷 第{chapter}章 《{chapter_title}》\n**章节目标**：{chapter_goal}\n**关键场景**：{key_scene}\n**关键人物**：{key_characters}\n**关键地点**：{key_locations}\n**章节情绪**：{mood}\n**节奏要求**：{pacing}\n**目标字数**：{wordcount}字\n\n## 相关事实\n{relevant_facts}\n\n## 近期上下文\n{recent_context}\n\n## 写作要求\n1. 保持情节与之前章节的连贯性\n2. 严格遵循人物设定和世界观设定\n3. 描写细腻，场景生动\n4. 对话自然，符合人物性格\n5. 情节发展合理，有张力\n6. 结尾留有悬念，为下一章做铺垫\n\n## 输出格式\n请直接输出章节内容，不要添加任何引言或注释。"
    
    def assemble_prompt(self, chapter_info, related_entities, recent_context):
        """组装提示词"""
        # 准备模板变量
        variables = {
            'title': chapter_info.get('title', '未知标题'),
            'volume': chapter_info.get('volume', 1),
            'chapter': chapter_info.get('chapter', 1),
            'chapter_title': chapter_info.get('chapter_title', '未知章节'),
            'chapter_goal': chapter_info.get('chapter_goal', ''),
            'key_scene': chapter_info.get('key_scene', ''),
            'key_characters': self._format_characters(chapter_info.get('key_characters', [])),
            'key_locations': self._format_locations(chapter_info.get('key_locations', [])),
            'mood': chapter_info.get('mood', '中性'),
            'pacing': chapter_info.get('pacing', '中速'),
            'wordcount': chapter_info.get('wordcount', 2500),
            'relevant_facts': self._format_relevant_facts(related_entities),
            'recent_context': recent_context or '暂无上下文'
        }
        
        # 填充模板
        prompt = self.chapter_template
        for key, value in variables.items():
            prompt = prompt.replace(f"{{{key}}}", str(value))
        
        # 根据情绪调整提示词
        prompt = self._adjust_for_mood(prompt, variables['mood'])
        
        return prompt
    
    def _format_characters(self, characters):
        """格式化人物列表"""
        if not characters:
            return "无"
        return "、".join(characters)
    
    def _format_locations(self, locations):
        """格式化地点列表"""
        if not locations:
            return "无"
        return "、".join(locations)
    
    def _format_relevant_facts(self, related_entities):
        """格式化相关事实"""
        facts = []
        
        # 格式化人物信息
        if related_entities.get('characters'):
            facts.append("### 人物信息")
            for char in related_entities['characters']:
                char_info = f"- {char.get('name', '未知人物')}"
                if 'attributes' in char:
                    age = char['attributes'].get('age', '')
                    appearance = char['attributes'].get('appearance', '')
                    if age:
                        char_info += f"，{age}岁"
                    if appearance:
                        char_info += f"，{appearance}"
                facts.append(char_info)
        
        # 格式化契约兽信息
        if related_entities.get('contract_beast'):
            facts.append("\n### 契约兽信息")
            for beast in related_entities['contract_beast']:
                beast_info = f"- {beast.get('name', '未知契约兽')}（{beast.get('species', '未知种族')}）"
                if 'attributes' in beast:
                    appearance = beast['attributes'].get('appearance', '')
                    if appearance:
                        beast_info += f"，{appearance}"
                facts.append(beast_info)
        
        # 格式化地点信息
        if related_entities.get('locations'):
            facts.append("\n### 地点信息")
            for loc in related_entities['locations']:
                loc_info = f"- {loc.get('name', '未知地点')}"
                if 'attributes' in loc:
                    features = loc['attributes'].get('features', [])
                    if features:
                        loc_info += f"，{features[0]}"
                facts.append(loc_info)
        
        # 格式化势力信息
        if related_entities.get('factions'):
            facts.append("\n### 势力信息")
            for fac in related_entities['factions']:
                fac_info = f"- {fac.get('name', '未知势力')}"
                if 'strength' in fac:
                    strength = fac['strength']
                    if strength == 'local_dominant':
                        strength = '地方霸主'
                    fac_info += f"，实力：{strength}"
                facts.append(fac_info)
        
        return "\n".join(facts) if facts else "暂无相关事实"
    
    def _adjust_for_mood(self, prompt, mood):
        """根据情绪调整提示词"""
        mood_adjustments = {
            '压抑': "\n## 情绪要求\n- 描写要沉重、阴郁\n- 环境描写要灰暗\n- 人物内心活动要压抑\n- 情节发展缓慢，充满无力感",
            '希望': "\n## 情绪要求\n- 描写要明亮、温暖\n- 环境描写要充满生机\n- 人物内心活动要积极\n- 情节发展有向上的趋势",
            '爆发': "\n## 情绪要求\n- 描写要激烈、紧张\n- 动作场景要详细\n- 人物情绪要高涨\n- 情节发展快速，充满冲突",
            '危机': "\n## 情绪要求\n- 描写要紧张、压抑\n- 环境描写要危险\n- 人物内心活动要焦虑\n- 情节发展紧凑，充满不确定性",
            '决意': "\n## 情绪要求\n- 描写要坚定、有力\n- 人物内心活动要明确\n- 情节发展有明确的方向\n- 结尾要留下坚定的信念"
        }
        
        if mood in mood_adjustments:
            prompt += mood_adjustments[mood]
        
        return prompt
    
    def get_template(self):
        """获取当前模板"""
        return self.chapter_template
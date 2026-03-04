import json
import os
import time
from datetime import datetime

class DataManager:
    def __init__(self, config):
        self.config = config
        self.output_dir = config['settings']['output_dir']
        self.checkpoint_frequency = config['settings']['checkpoint_frequency']
        self.current_state = {}
        self.initial_data = {}
    
    def load_initial_data(self, data_path):
        """加载初始故事数据"""
        try:
            with open(data_path, 'r', encoding='utf-8') as f:
                self.initial_data = json.load(f)
            print(f"✓ 成功加载初始数据: {data_path}")
            return self.initial_data
        except Exception as e:
            print(f"✗ 加载初始数据失败: {e}")
            raise
    
    def save_state(self, state, chapter_index, volume_index):
        """保存当前状态"""
        state_path = os.path.join(self.output_dir, 'system', 'current_state.json')
        os.makedirs(os.path.dirname(state_path), exist_ok=True)
        
        # 添加元数据
        state['metadata'] = {
            'last_updated': datetime.now().isoformat(),
            'current_volume': volume_index,
            'current_chapter': chapter_index,
            'total_chapters_generated': chapter_index + (volume_index - 1) * 25  # 假设每卷25章
        }
        
        try:
            with open(state_path, 'w', encoding='utf-8') as f:
                json.dump(state, f, ensure_ascii=False, indent=2)
            print(f"✓ 状态已保存到: {state_path}")
        except Exception as e:
            print(f"✗ 保存状态失败: {e}")
    
    def load_state(self):
        """加载保存的状态"""
        state_path = os.path.join(self.output_dir, 'system', 'current_state.json')
        if os.path.exists(state_path):
            try:
                with open(state_path, 'r', encoding='utf-8') as f:
                    state = json.load(f)
                print(f"✓ 成功加载状态: {state_path}")
                return state
            except Exception as e:
                print(f"✗ 加载状态失败: {e}")
                return None
        return None
    
    def create_checkpoint(self, state, chapter_index, volume_index):
        """创建检查点"""
        if chapter_index % self.checkpoint_frequency == 0:
            checkpoint_dir = os.path.join(self.output_dir, 'system', 'checkpoints')
            os.makedirs(checkpoint_dir, exist_ok=True)
            
            checkpoint_path = os.path.join(
                checkpoint_dir, 
                f"checkpoint_v{volume_index}_c{chapter_index}.json"
            )
            
            # 添加检查点元数据
            checkpoint_state = state.copy()
            checkpoint_state['checkpoint_info'] = {
                'created_at': datetime.now().isoformat(),
                'volume': volume_index,
                'chapter': chapter_index,
                'checkpoint_id': f"v{volume_index}_c{chapter_index}"
            }
            
            try:
                with open(checkpoint_path, 'w', encoding='utf-8') as f:
                    json.dump(checkpoint_state, f, ensure_ascii=False, indent=2)
                print(f"✓ 检查点已创建: {checkpoint_path}")
            except Exception as e:
                print(f"✗ 创建检查点失败: {e}")
    
    def load_checkpoint(self, checkpoint_path):
        """加载检查点"""
        if os.path.exists(checkpoint_path):
            try:
                with open(checkpoint_path, 'r', encoding='utf-8') as f:
                    state = json.load(f)
                print(f"✓ 成功加载检查点: {checkpoint_path}")
                return state
            except Exception as e:
                print(f"✗ 加载检查点失败: {e}")
                return None
        return None
    
    def get_initial_data(self):
        """获取初始数据"""
        return self.initial_data
    
    def update_state(self, key, value):
        """更新状态"""
        self.current_state[key] = value
    
    def get_state(self):
        """获取当前状态"""
        return self.current_state
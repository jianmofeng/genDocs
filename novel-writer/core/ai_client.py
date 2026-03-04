import asyncio
import aiohttp
import time
import json
import os
from datetime import datetime

class AIClient:
    def __init__(self, config):
        self.config = config
        self.api_key = config['ai']['api_key']
        self.model = config['ai']['model']
        self.temperature = config['ai']['temperature']
        self.top_p = config['ai']['top_p']
        self.max_tokens = config['ai']['max_tokens']
        self.max_retries = config['settings']['max_retries']
        self.timeout = config['settings']['timeout']
        
        # API端点
        self.api_endpoint = "https://api.deepseek.com/chat/completions"
        
        # 统计信息
        self.token_usage = {
            'total_prompt_tokens': 0,
            'total_completion_tokens': 0,
            'total_tokens': 0,
            'cost_estimate': 0.0
        }
        
        # 成本计算（假设价格，实际以API提供商为准）
        self.token_price = {
            'prompt': 0.0015 / 1000,  # $0.0015 per 1K tokens
            'completion': 0.002 / 1000  # $0.002 per 1K tokens
        }
    
    async def generate_text(self, prompt, stream=False):
        """生成文本"""
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {self.api_key}'
        }
        
        payload = {
            'model': self.model,
            'messages': [
                {'role': 'user', 'content': prompt}
            ],
            'temperature': self.temperature,
            'top_p': self.top_p,
            'max_tokens': self.max_tokens,
            'stream': stream
        }
        
        retries = 0
        while retries < self.max_retries:
            try:
                async with aiohttp.ClientSession() as session:
                    if stream:
                        return await self._streaming_request(session, headers, payload)
                    else:
                        return await self._non_streaming_request(session, headers, payload)
            except Exception as e:
                retries += 1
                print(f"✗ API调用失败 (尝试 {retries}/{self.max_retries}): {e}")
                if retries < self.max_retries:
                    wait_time = min(2 ** retries, 30)
                    print(f"等待 {wait_time} 秒后重试...")
                    await asyncio.sleep(wait_time)
                else:
                    print("✗ 达到最大重试次数，生成失败")
                    return "生成失败，请稍后重试"
    
    async def _non_streaming_request(self, session, headers, payload):
        """非流式请求"""
        start_time = time.time()
        async with session.post(self.api_endpoint, headers=headers, json=payload, timeout=self.timeout) as response:
            if response.status == 200:
                result = await response.json()
                content = result['choices'][0]['message']['content']
                
                # 更新token使用统计
                if 'usage' in result:
                    self._update_token_usage(result['usage'])
                
                end_time = time.time()
                print(f"✓ API调用成功，耗时: {end_time - start_time:.2f}秒")
                return content
            else:
                error_text = await response.text()
                raise Exception(f"API错误: {response.status} - {error_text}")
    
    async def _streaming_request(self, session, headers, payload):
        """流式请求"""
        start_time = time.time()
        content = ""
        async with session.post(self.api_endpoint, headers=headers, json=payload, timeout=self.timeout) as response:
            if response.status == 200:
                async for chunk in response.content:
                    if chunk:
                        chunk_data = chunk.decode('utf-8')
                        # 处理SSE格式
                        for line in chunk_data.split('\n'):
                            line = line.strip()
                            if line.startswith('data:'):
                                data_str = line[5:]
                                if data_str == '[DONE]':
                                    break
                                try:
                                    data = json.loads(data_str)
                                    if 'choices' in data and data['choices']:
                                        delta = data['choices'][0].get('delta', {})
                                        if 'content' in delta:
                                            content += delta['content']
                                            print(delta['content'], end='', flush=True)
                                except json.JSONDecodeError:
                                    pass
                
                end_time = time.time()
                print(f"\n✓ 流式生成完成，耗时: {end_time - start_time:.2f}秒")
                return content
            else:
                error_text = await response.text()
                raise Exception(f"API错误: {response.status} - {error_text}")
    
    def _update_token_usage(self, usage):
        """更新token使用统计"""
        prompt_tokens = usage.get('prompt_tokens', 0)
        completion_tokens = usage.get('completion_tokens', 0)
        total_tokens = usage.get('total_tokens', 0)
        
        self.token_usage['total_prompt_tokens'] += prompt_tokens
        self.token_usage['total_completion_tokens'] += completion_tokens
        self.token_usage['total_tokens'] += total_tokens
        
        # 计算成本
        cost = (prompt_tokens * self.token_price['prompt']) + (completion_tokens * self.token_price['completion'])
        self.token_usage['cost_estimate'] += cost
        
        print(f"Token使用: 提示词={prompt_tokens}, 完成={completion_tokens}, 总计={total_tokens}, 估计成本=${cost:.4f}")
    
    def get_token_usage(self):
        """获取token使用统计"""
        return self.token_usage
    
    def save_token_usage(self):
        """保存token使用统计"""
        stats_path = os.path.join(self.config['settings']['output_dir'], 'system', 'stats.json')
        os.makedirs(os.path.dirname(stats_path), exist_ok=True)
        
        stats = {
            'token_usage': self.token_usage,
            'last_updated': datetime.now().isoformat()
        }
        
        try:
            with open(stats_path, 'w', encoding='utf-8') as f:
                json.dump(stats, f, ensure_ascii=False, indent=2)
            print("✓ Token使用统计已保存")
        except Exception as e:
            print(f"✗ 保存Token使用统计失败: {e}")
    
    def check_budget(self, budget_limit):
        """检查预算"""
        if self.token_usage['cost_estimate'] >= budget_limit:
            print(f"⚠️  预算预警: 当前估计成本 ${self.token_usage['cost_estimate']:.2f} 已接近或超过预算限制 ${budget_limit:.2f}")
            return False
        return True
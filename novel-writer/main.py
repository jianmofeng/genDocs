import asyncio
import argparse
import yaml
import os
from core.data_manager import DataManager
from core.knowledge_base import KnowledgeBase
from core.prompt_assembler import PromptAssembler
from core.ai_client import AIClient
from core.content_parser import ContentParser
from core.file_manager import FileManager

async def main():
    """主函数"""
    # 解析命令行参数
    parser = argparse.ArgumentParser(description='自动化玄幻小说写作系统')
    parser.add_argument('--story-data', type=str, required=True, help='初始故事数据文件路径')
    parser.add_argument('--output-dir', type=str, default='./output', help='输出目录')
    parser.add_argument('--resume', action='store_true', help='恢复之前的进度')
    parser.add_argument('--checkpoint', type=str, help='检查点文件路径')
    args = parser.parse_args()
    
    # 加载配置
    with open('config.yaml', 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    # 覆盖输出目录
    if args.output_dir:
        config['settings']['output_dir'] = args.output_dir
    
    # 初始化模块
    data_manager = DataManager(config)
    knowledge_base = KnowledgeBase(config, data_manager)
    prompt_assembler = PromptAssembler(config)
    ai_client = AIClient(config)
    content_parser = ContentParser(config, knowledge_base)
    file_manager = FileManager(config)
    
    # 加载初始数据或恢复进度
    if args.resume and args.checkpoint:
        # 从检查点恢复
        state = data_manager.load_checkpoint(args.checkpoint)
        if state:
            print("从检查点恢复成功")
            initial_data = state.get('initial_data', {})
        else:
            print("检查点加载失败，使用初始数据")
            initial_data = data_manager.load_initial_data(args.story_data)
    else:
        # 加载初始数据
        initial_data = data_manager.load_initial_data(args.story_data)
    
    # 初始化知识库
    knowledge_base.initialize(initial_data)
    
    # 获取故事信息
    meta = initial_data.get('meta', {})
    plot_outline = initial_data.get('plot_outline', {})
    total_volumes = meta.get('total_volumes', 1)
    total_chapters = meta.get('total_chapters', 20)
    
    print(f"开始生成小说: {meta.get('title', '未知标题')}")
    print(f"目标字数: {meta.get('target_wordcount', 500000)}字")
    print(f"总卷数: {total_volumes}, 总章节数: {total_chapters}")
    print("=" * 50)
    
    # 主生成循环
    for volume in range(1, total_volumes + 1):
        volume_key = f"volume_{volume}"
        if volume_key not in plot_outline:
            print(f"警告: 卷 {volume} 未在大纲中定义，跳过")
            continue
        
        volume_info = plot_outline[volume_key]
        volume_title = volume_info.get('title', f'第{volume}卷')
        # 处理chapters字段，可能是列表或整数
        chapters_data = volume_info.get('chapters', [])
        if isinstance(chapters_data, list):
            chapters_in_volume = len(chapters_data)
        else:
            chapters_in_volume = chapters_data
        
        print(f"\n开始生成第 {volume} 卷: {volume_title}")
        print(f"本卷章节数: {chapters_in_volume}")
        print("-" * 50)
        
        for chapter in range(1, chapters_in_volume + 1):
            # 检查是否已生成
            chapter_path = file_manager.get_chapter_path(volume, chapter)
            if os.path.exists(chapter_path):
                print(f"章节 {volume}-{chapter} 已存在，跳过")
                continue
            
            # 获取章节信息
            chapters_list = volume_info.get('chapters', [])
            chapter_data = {} if not isinstance(chapters_list, list) or chapter - 1 >= len(chapters_list) else chapters_list[chapter - 1]
            chapter_info = {
                'title': meta.get('title', '未知标题'),
                'volume': volume,
                'chapter': chapter,
                'chapter_title': chapter_data.get('title', f'第{chapter}章'),
                'chapter_goal': chapter_data.get('goal', ''),
                'key_scene': chapter_data.get('key_scene', ''),
                'key_characters': chapter_data.get('key_characters', []),
                'key_locations': chapter_data.get('key_locations', []),
                'mood': chapter_data.get('mood', '中性'),
                'pacing': chapter_data.get('pacing', '中速'),
                'wordcount': chapter_data.get('target_wordcount', 2500)
            }
            
            print(f"\n生成第 {volume} 卷 第 {chapter} 章: {chapter_info['chapter_title']}")
            print(f"章节目标: {chapter_info['chapter_goal']}")
            print(f"情绪: {chapter_info['mood']}, 节奏: {chapter_info['pacing']}")
            
            # 查询相关实体
            related_entities = knowledge_base.query_related_entities(chapter_info['chapter_goal'])
            
            # 获取近期上下文
            recent_context = content_parser.get_recent_context(volume, chapter)
            
            # 组装提示词
            prompt = prompt_assembler.assemble_prompt(chapter_info, related_entities, recent_context)
            
            # 生成章节内容
            print("正在生成章节内容...")
            chapter_content = await ai_client.generate_text(prompt, stream=True)
            
            # 提取实体信息
            extracted_entities = content_parser.extract_entities(chapter_content)
            
            # 更新知识库
            content_parser.update_knowledge_base(extracted_entities)
            
            # 生成摘要
            summary = content_parser.generate_summary(chapter_content, chapter_info)
            
            # 检测冲突
            conflicts = content_parser.detect_conflicts(chapter_content)
            if conflicts:
                print(f"⚠️  检测到冲突: {conflicts}")
            
            # 保存章节
            metadata = {
                'content': chapter_content,
                'summary': summary,
                'token_usage': ai_client.get_token_usage(),
                'extracted_entities': extracted_entities,
                'conflicts': conflicts
            }
            file_manager.save_chapter(chapter_content, chapter_info, metadata)
            
            # 创建检查点
            state = {
                'initial_data': initial_data,
                'current_volume': volume,
                'current_chapter': chapter,
                'knowledge_base': knowledge_base.get_entities(),
                'token_usage': ai_client.get_token_usage()
            }
            data_manager.save_state(state, chapter, volume)
            data_manager.create_checkpoint(state, chapter, volume)
            
            # 保存token使用统计
            ai_client.save_token_usage()
            
            print(f"✓ 章节生成完成: 第{volume}卷 第{chapter}章")
            print(f"摘要: {summary}")
            print("-" * 50)
    
    # 完成
    print("\n" + "=" * 50)
    print("小说生成完成！")
    print(f"总Token使用: {ai_client.token_usage['total_tokens']}")
    print(f"估计成本: ${ai_client.token_usage['cost_estimate']:.2f}")
    print("输出目录:", config['settings']['output_dir'])

if __name__ == "__main__":
    asyncio.run(main())
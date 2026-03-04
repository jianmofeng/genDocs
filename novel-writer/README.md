# 自动化玄幻小说写作系统

一个基于AI的自动化玄幻小说写作系统，能够根据预设的大纲和设定，自动生成长篇玄幻小说。

## 功能特性

- **智能生成**：基于DeepSeek API生成高质量的小说内容
- **知识库管理**：动态维护故事状态，确保情节一致性
- **多格式输出**：支持TXT、Markdown等多种格式
- **检查点机制**：自动保存进度，支持中断恢复
- **成本控制**：实时记录Token使用和成本估计
- **冲突检测**：自动检测内容与设定的冲突

## 系统架构

系统由以下核心模块组成：

1. **数据管理模块**：负责加载初始数据、状态持久化和检查点管理
2. **知识库引擎**：管理人物、地点、物品等实体及其关系
3. **提示词组装器**：根据章节目标和上下文生成精准的提示词
4. **AI客户端**：调用大模型API生成内容
5. **内容解析器**：提取信息、生成摘要、检测冲突
6. **文件管理器**：处理文件存储和版本控制

## 安装与配置

### 环境要求

- Python 3.9+
- pip 20.0+

### 安装步骤

1. **克隆项目**

2. **安装依赖**
   ```bash
   cd novel-writer
   pip3 install -r requirements.txt
   ```

3. **配置API密钥**
   - 复制 `config.example.yaml` 为 `config.yaml`
   - 编辑 `config.yaml` 文件，填入DeepSeek API密钥

### 配置说明

- `settings`：系统基本设置
- `ai`：AI模型配置
- `templates`：提示词模板配置
- `knowledge_base`：知识库配置
- `parser`：解析器配置

## 使用方法

### 准备初始数据

创建 `initial_story_data.json` 文件，包含以下内容：

```json
{
  "meta": {
    "title": "小说标题",
    "author": "作者名",
    "core_concept": "核心概念",
    "total_volumes": 8,
    "total_chapters": 200,
    "target_wordcount": 500000,
    "genre": "东方玄幻",
    "audience": "青少年",
    "style_guide": "热血、细腻、快节奏"
  },
  "plot_outline": {
    "volume_1": {
      "title": "第一卷标题",
      "chapters": [
        {
          "id": 1,
          "title": "第一章标题",
          "goal": "章节目标",
          "key_scene": "关键场景",
          "key_characters": ["人物1", "人物2"],
          "key_locations": ["地点1", "地点2"],
          "target_wordcount": 2500,
          "mood": "压抑",
          "pacing": "中速"
        }
      ]
    }
  },
  "characters": {
    "protagonist": {
      "id": "lin_feng",
      "name": "林风",
      "type": "main",
      "attributes": {
        "age": 16,
        "appearance": "黑发瘦削，左眼有疤",
        "personality": ["坚韧", "隐忍"],
        "secrets": ["能听懂兽语"],
        "goals": ["获得自由"]
      },
      "abilities": {
        "soul_contract": {
          "level": 0,
          "description": "可与妖兽建立灵魂契约"
        }
      },
      "relationships": {
        "lin_yuan": "仇恨"
      },
      "inventory": []
    }
  },
  "world": {
    "locations": {
      "qingyun_town": {
        "id": "loc_001",
        "name": "青云镇",
        "type": "town",
        "attributes": {
          "size": "small",
          "climate": "temperate",
          "features": ["背靠迷雾山脉"]
        },
        "connections": ["lin_family_compound"]
      }
    },
    "factions": {
      "lin_family": {
        "id": "fac_001",
        "name": "青云林家",
        "strength": "local_dominant",
        "attitude_to_protagonist": "hostile"
      }
    }
  }
}
```

### 运行系统

#### 使用脚本运行
```bash
chmod +x run.sh
./run.sh ../initial_story_data.json
```

#### 直接运行
```bash
python3 main.py --story-data ../initial_story_data.json --output-dir ./output
```

### 恢复进度
```bash
python3 main.py --resume --checkpoint ./output/system/checkpoints/checkpoint_v1_c10.json
```

## 输出结构

生成的文件将保存在 `output` 目录中：

```
output/
├── novel/              # 小说正文
│   ├── volume_1/       # 第一卷
│   │   ├── chapter_001.txt         # 章节内容（TXT）
│   │   ├── chapter_001.md          # 章节内容（Markdown）
│   │   └── chapter_001_metadata.json # 章节元数据
├── summaries/          # 章节摘要
│   └── chapter_summaries.json
├── knowledge_base/     # 知识库
│   ├── characters.json  # 人物信息
│   ├── locations.json   # 地点信息
│   ├── items.json       # 物品信息
│   ├── timeline.json    # 事件时间线
│   └── consistency_log.txt # 一致性检查日志
└── system/             # 系统文件
    ├── checkpoints/     # 检查点
    └── stats.json       # 生成统计
```

## 常见问题

### API密钥配置
- 请确保在 `config.yaml` 中正确配置DeepSeek API密钥
- 可以在 [DeepSeek官网](https://deepseek.com) 获取API密钥

### 生成速度
- 生成速度取决于网络状况和API响应速度
- 每章生成时间约为1-3分钟

### 内容质量
- 系统会自动检测内容与设定的冲突
- 建议定期检查生成内容，必要时进行人工调整

## 扩展与定制

### 自定义提示词模板
- 修改 `templates/chapter_generation.txt` 文件
- 支持自定义提示词结构和要求

### 支持其他模型
- 在 `config.yaml` 中修改 `ai` 配置
- 目前支持DeepSeek，可扩展支持其他模型

## 性能优化

- **内存使用**：对于大型项目，建议使用6GB以上内存
- **磁盘空间**：每50万字小说约占用50-100MB磁盘空间
- **网络带宽**：需要稳定的网络连接以调用API

## 许可证

本项目仅供学习和研究使用。

## 联系方式

如有问题或建议，请联系项目维护者。

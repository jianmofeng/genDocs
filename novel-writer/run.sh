#!/bin/bash

# 运行脚本

echo "=== 自动化玄幻小说写作系统 ==="
echo ""

# 检查Python版本
echo "检查Python版本..."
python3 --version

# 检查依赖
echo ""
echo "检查依赖..."
if [ ! -f "requirements.txt" ]; then
    echo "错误: requirements.txt 文件不存在"
    exit 1
fi

# 安装依赖
echo ""
echo "安装依赖..."
pip3 install -r requirements.txt

# 检查配置文件
echo ""
echo "检查配置文件..."
if [ ! -f "config.yaml" ]; then
    echo "配置文件不存在，从示例文件复制..."
    if [ -f "config.example.yaml" ]; then
        cp config.example.yaml config.yaml
        echo "请编辑 config.yaml 文件，填入API密钥"
    else
        echo "错误: config.example.yaml 文件不存在"
        exit 1
    fi
fi

# 运行系统
echo ""
echo "运行系统..."
echo "使用方法: ./run.sh <初始故事数据文件> [输出目录]"
echo ""

if [ $# -eq 0 ]; then
    echo "错误: 请提供初始故事数据文件"
    echo "示例: ./run.sh ../initial_story_data.json"
    exit 1
fi

STORY_DATA=$1
OUTPUT_DIR=${2:-./output}

echo "开始生成小说..."
echo "初始数据: $STORY_DATA"
echo "输出目录: $OUTPUT_DIR"
echo ""

python3 main.py --story-data "$STORY_DATA" --output-dir "$OUTPUT_DIR"

#!/bin/bash
# fix_ssot_links.sh
# 强制建立物理 SSOT 链接：将 Z-Core/L0-Genome 下的 MD 文件替换为指向 Z-Spore/dna 的相对符号链接。

set -e

DNA_DIR="nucleus/Z-Spore/dna"
GENOME_DIR="nucleus/Z-Core/L0-Genome"

echo "🔄 开始建立物理 SSOT 链接..."

if [ ! -d "$DNA_DIR" ]; then
    echo "❌ 错误: 源 DNA 目录不存在: $DNA_DIR"
    exit 1
fi

if [ ! -d "$GENOME_DIR" ]; then
    echo "📁 创建 L0-Genome 目录..."
    mkdir -p "$GENOME_DIR"
fi

# 遍历 DNA 目录下的所有 md 文件
for dna_file in "$DNA_DIR"/*.md; do
    filename=$(basename "$dna_file")
    target_link="$GENOME_DIR/$filename"
    
    # 删除现有的物理文件或旧链接
    if [ -f "$target_link" ] || [ -L "$target_link" ]; then
        rm "$target_link"
    fi
    
    # 建立相对符号链接
    # 从 nucleus/Z-Core/L0-Genome 链接到 ../../Z-Spore/dna/filename
    ln -s "../../Z-Spore/dna/$filename" "$target_link"
    echo "✅ 链接完成: $filename -> ../../Z-Spore/dna/$filename"
done

echo "🎉 物理 SSOT 链接建立成功。"

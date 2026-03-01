# 文件管理工具 (File Manager)

一个 Python 命令行工具，帮助你批量整理、重命名、搜索和管理文件。

## 功能

| 命令 | 说明 |
|------|------|
| `organize` | 按文件类型（文档、图片、视频等）自动整理到对应文件夹 |
| `rename` | 批量重命名：支持文本替换和顺序编号两种模式 |
| `search` | 按文件名或文件内容搜索 |
| `duplicates` | 基于文件哈希查找重复文件 |
| `stats` | 显示目录的文件类型统计和大小分布 |

## 使用方法

```bash
# 按文件类型整理目录（先预览）
python file_manager.py organize ~/Downloads --dry-run

# 确认后执行整理
python file_manager.py organize ~/Downloads

# 批量替换文件名中的文本
python file_manager.py rename ~/Photos --replace "IMG_" "旅行_"

# 按序号重命名文件
python file_manager.py rename ~/Photos --sequence "照片_" --start 1

# 搜索文件名
python file_manager.py search ~/Documents "报告"

# 搜索文件内容
python file_manager.py search ~/Documents "关键词" --content

# 查找重复文件
python file_manager.py duplicates ~/Downloads

# 查看目录统计
python file_manager.py stats ~/Documents
```

## 环境要求

- Python 3.8+
- 无需安装额外依赖，仅使用 Python 标准库

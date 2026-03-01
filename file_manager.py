#!/usr/bin/env python3
"""
文件管理工具 - File Manager
帮助你批量整理、重命名、搜索和管理文件。

用法:
    python file_manager.py <命令> [选项]

命令:
    organize   - 按文件类型自动整理文件到对应文件夹
    rename     - 批量重命名文件
    search     - 搜索文件（按名称或内容）
    duplicates - 查找重复文件
    stats      - 显示目录统计信息
"""

import argparse
import hashlib
import os
import shutil
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

# 文件类型分类映射
FILE_CATEGORIES = {
    "文档": [".pdf", ".doc", ".docx", ".txt", ".odt", ".rtf", ".xls", ".xlsx", ".csv", ".ppt", ".pptx", ".md"],
    "图片": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico", ".tiff"],
    "视频": [".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm"],
    "音频": [".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma"],
    "压缩包": [".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz"],
    "代码": [".py", ".js", ".ts", ".java", ".c", ".cpp", ".h", ".go", ".rs", ".html", ".css", ".json", ".xml", ".yaml", ".yml"],
    "可执行文件": [".exe", ".msi", ".deb", ".rpm", ".dmg", ".AppImage", ".sh", ".bat"],
}


def get_category(ext: str) -> str:
    """根据文件扩展名返回文件类别。"""
    ext = ext.lower()
    for category, extensions in FILE_CATEGORIES.items():
        if ext in extensions:
            return category
    return "其他"


def organize_files(directory: str, dry_run: bool = False) -> None:
    """按文件类型将文件整理到对应的子文件夹中。"""
    path = Path(directory)
    if not path.is_dir():
        print(f"错误: '{directory}' 不是有效目录")
        sys.exit(1)

    moved = 0
    for item in path.iterdir():
        if item.is_file():
            category = get_category(item.suffix)
            target_dir = path / category
            target_path = target_dir / item.name

            # 处理同名文件
            if target_path.exists():
                stem = item.stem
                suffix = item.suffix
                counter = 1
                while target_path.exists():
                    target_path = target_dir / f"{stem}_{counter}{suffix}"
                    counter += 1

            if dry_run:
                print(f"  [预览] {item.name} -> {category}/")
            else:
                target_dir.mkdir(exist_ok=True)
                shutil.move(str(item), str(target_path))
                print(f"  已移动: {item.name} -> {category}/")
            moved += 1

    if moved == 0:
        print("没有需要整理的文件。")
    else:
        action = "将被整理" if dry_run else "已整理"
        print(f"\n共 {moved} 个文件{action}。")


def batch_rename(directory: str, pattern: str, replacement: str, dry_run: bool = False) -> None:
    """批量重命名文件。"""
    path = Path(directory)
    if not path.is_dir():
        print(f"错误: '{directory}' 不是有效目录")
        sys.exit(1)

    renamed = 0
    for item in sorted(path.iterdir()):
        if item.is_file() and pattern in item.name:
            new_name = item.name.replace(pattern, replacement)
            new_path = item.parent / new_name
            if dry_run:
                print(f"  [预览] {item.name} -> {new_name}")
            else:
                item.rename(new_path)
                print(f"  已重命名: {item.name} -> {new_name}")
            renamed += 1

    if renamed == 0:
        print(f"没有找到包含 '{pattern}' 的文件。")
    else:
        action = "将被重命名" if dry_run else "已重命名"
        print(f"\n共 {renamed} 个文件{action}。")


def rename_with_sequence(directory: str, prefix: str, start: int = 1, dry_run: bool = False) -> None:
    """按顺序编号重命名文件。"""
    path = Path(directory)
    if not path.is_dir():
        print(f"错误: '{directory}' 不是有效目录")
        sys.exit(1)

    files = sorted([f for f in path.iterdir() if f.is_file()])
    if not files:
        print("目录中没有文件。")
        return

    width = len(str(start + len(files) - 1))
    renamed = 0
    for i, item in enumerate(files, start=start):
        new_name = f"{prefix}{str(i).zfill(width)}{item.suffix}"
        new_path = item.parent / new_name
        if dry_run:
            print(f"  [预览] {item.name} -> {new_name}")
        else:
            item.rename(new_path)
            print(f"  已重命名: {item.name} -> {new_name}")
        renamed += 1

    action = "将被重命名" if dry_run else "已重命名"
    print(f"\n共 {renamed} 个文件{action}。")


def search_files(directory: str, keyword: str, search_content: bool = False) -> None:
    """搜索文件（按文件名或文件内容）。"""
    path = Path(directory)
    if not path.is_dir():
        print(f"错误: '{directory}' 不是有效目录")
        sys.exit(1)

    found = 0
    keyword_lower = keyword.lower()

    for root, _, files in os.walk(str(path)):
        for name in files:
            filepath = Path(root) / name

            # 按文件名搜索
            if keyword_lower in name.lower():
                rel = filepath.relative_to(path)
                print(f"  [文件名匹配] {rel}")
                found += 1
                continue

            # 按内容搜索
            if search_content:
                try:
                    text = filepath.read_text(encoding="utf-8", errors="ignore")
                    if keyword_lower in text.lower():
                        rel = filepath.relative_to(path)
                        print(f"  [内容匹配]   {rel}")
                        found += 1
                except (PermissionError, IsADirectoryError):
                    pass

    if found == 0:
        print(f"没有找到匹配 '{keyword}' 的文件。")
    else:
        print(f"\n共找到 {found} 个匹配的文件。")


def file_hash(filepath: Path, chunk_size: int = 8192) -> str:
    """计算文件的 MD5 哈希值。"""
    md5 = hashlib.md5()
    with open(filepath, "rb") as f:
        while chunk := f.read(chunk_size):
            md5.update(chunk)
    return md5.hexdigest()


def find_duplicates(directory: str) -> None:
    """查找重复文件（基于文件大小和哈希值）。"""
    path = Path(directory)
    if not path.is_dir():
        print(f"错误: '{directory}' 不是有效目录")
        sys.exit(1)

    # 先按文件大小分组
    size_map = defaultdict(list)
    for root, _, files in os.walk(str(path)):
        for name in files:
            filepath = Path(root) / name
            try:
                size = filepath.stat().st_size
                size_map[size].append(filepath)
            except OSError:
                pass

    # 对大小相同的文件计算哈希
    duplicates = defaultdict(list)
    for size, files in size_map.items():
        if len(files) < 2:
            continue
        for f in files:
            try:
                h = file_hash(f)
                duplicates[h].append(f)
            except OSError:
                pass

    found_groups = 0
    for h, files in duplicates.items():
        if len(files) < 2:
            continue
        found_groups += 1
        print(f"\n重复文件组 #{found_groups}:")
        for f in files:
            rel = f.relative_to(path)
            size_kb = f.stat().st_size / 1024
            print(f"  - {rel} ({size_kb:.1f} KB)")

    if found_groups == 0:
        print("没有找到重复文件。")
    else:
        total = sum(len(files) - 1 for files in duplicates.values() if len(files) >= 2)
        print(f"\n共发现 {found_groups} 组重复文件，{total} 个可清理的副本。")


def show_stats(directory: str) -> None:
    """显示目录统计信息。"""
    path = Path(directory)
    if not path.is_dir():
        print(f"错误: '{directory}' 不是有效目录")
        sys.exit(1)

    total_files = 0
    total_size = 0
    type_count = defaultdict(int)
    type_size = defaultdict(int)
    largest_files = []

    for root, dirs, files in os.walk(str(path)):
        for name in files:
            filepath = Path(root) / name
            try:
                size = filepath.stat().st_size
                ext = filepath.suffix.lower() or "(无扩展名)"
                total_files += 1
                total_size += size
                type_count[ext] += 1
                type_size[ext] += size
                largest_files.append((size, filepath.relative_to(path)))
            except OSError:
                pass

    if total_files == 0:
        print("目录为空。")
        return

    print(f"目录: {path.resolve()}")
    print(f"文件总数: {total_files}")
    print(f"总大小: {format_size(total_size)}")
    print()

    # 按数量排序的文件类型
    print("文件类型统计:")
    print(f"  {'扩展名':<12} {'数量':>6} {'大小':>12}")
    print(f"  {'-'*12} {'-'*6} {'-'*12}")
    for ext, count in sorted(type_count.items(), key=lambda x: x[1], reverse=True)[:15]:
        print(f"  {ext:<12} {count:>6} {format_size(type_size[ext]):>12}")

    # 最大文件
    print(f"\n最大的 5 个文件:")
    largest_files.sort(reverse=True)
    for size, rel_path in largest_files[:5]:
        print(f"  {format_size(size):>10}  {rel_path}")


def format_size(size_bytes: int) -> str:
    """将字节数转为可读的文件大小。"""
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} PB"


def main():
    parser = argparse.ArgumentParser(
        description="文件管理工具 - 帮助你整理、重命名、搜索和管理文件",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # organize 命令
    org_parser = subparsers.add_parser("organize", help="按文件类型自动整理文件")
    org_parser.add_argument("directory", help="要整理的目录路径")
    org_parser.add_argument("--dry-run", action="store_true", help="仅预览，不实际移动文件")

    # rename 命令
    ren_parser = subparsers.add_parser("rename", help="批量重命名文件")
    ren_parser.add_argument("directory", help="目标目录路径")
    ren_parser.add_argument("--dry-run", action="store_true", help="仅预览，不实际重命名")
    ren_group = ren_parser.add_mutually_exclusive_group(required=True)
    ren_group.add_argument("--replace", nargs=2, metavar=("查找", "替换"), help="替换文件名中的文本")
    ren_group.add_argument("--sequence", metavar="前缀", help="按顺序编号重命名 (例: 照片_)")
    ren_parser.add_argument("--start", type=int, default=1, help="编号起始值（默认1）")

    # search 命令
    search_parser = subparsers.add_parser("search", help="搜索文件")
    search_parser.add_argument("directory", help="搜索目录路径")
    search_parser.add_argument("keyword", help="搜索关键词")
    search_parser.add_argument("--content", action="store_true", help="同时搜索文件内容")

    # duplicates 命令
    dup_parser = subparsers.add_parser("duplicates", help="查找重复文件")
    dup_parser.add_argument("directory", help="目标目录路径")

    # stats 命令
    stats_parser = subparsers.add_parser("stats", help="显示目录统计信息")
    stats_parser.add_argument("directory", help="目标目录路径")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    print(f"{'='*50}")
    print(f" 文件管理工具")
    print(f"{'='*50}")
    print()

    if args.command == "organize":
        print(f"正在整理目录: {args.directory}")
        print()
        organize_files(args.directory, dry_run=args.dry_run)

    elif args.command == "rename":
        if args.replace:
            pattern, replacement = args.replace
            print(f"批量替换: '{pattern}' -> '{replacement}'")
            print()
            batch_rename(args.directory, pattern, replacement, dry_run=args.dry_run)
        elif args.sequence:
            print(f"按序号重命名: {args.sequence}1, {args.sequence}2, ...")
            print()
            rename_with_sequence(args.directory, args.sequence, start=args.start, dry_run=args.dry_run)

    elif args.command == "search":
        mode = "文件名 + 内容" if args.content else "文件名"
        print(f"搜索 '{args.keyword}' (模式: {mode})")
        print()
        search_files(args.directory, args.keyword, search_content=args.content)

    elif args.command == "duplicates":
        print(f"查找重复文件: {args.directory}")
        print()
        find_duplicates(args.directory)

    elif args.command == "stats":
        show_stats(args.directory)


if __name__ == "__main__":
    main()

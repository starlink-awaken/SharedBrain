#!/usr/bin/env python3
"""
SharedBrain 备份恢复脚本

功能:
- 列出可用备份
- 从备份恢复数据
- 支持选择性恢复
- 恢复前验证备份完整性

使用方法:
    python3 restore_backup.py --list                    # 列出所有备份
    python3 restore_backup.py --latest                  # 恢复最新备份
    python3 restore_backup.py --backup-file <path>      # 恢复指定备份
    python3 restore_backup.py --dry-run                 # 模拟运行
"""

import os
import sys
import tarfile
import json
import logging
import argparse
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional, Tuple
import hashlib

# 配置常量
DEFAULT_BACKUP_DIR = os.path.expanduser('~/SharedBrain-Backup')
SCRIPT_DIR = Path(__file__).parent.resolve()
SHARED_BRAIN_ROOT = SCRIPT_DIR.parent.parent

# 恢复目标路径映射
RESTORE_TARGETS = {
    'event_log_db': SHARED_BRAIN_ROOT / '07-memory' / '02-state' / 'event_log.db',
    'sqlite_dir': SHARED_BRAIN_ROOT / '07-memory' / '04-sqlite',
    'context_dir': SHARED_BRAIN_ROOT / '06-context',
}

VERSION = '1.0.0'


def setup_logging(verbose: bool = False) -> logging.Logger:
    """配置日志记录"""
    logger = logging.getLogger('sharedbrain_restore')
    logger.setLevel(logging.DEBUG if verbose else logging.INFO)

    # 清除已有处理器
    logger.handlers = []

    # 控制台处理器
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.DEBUG if verbose else logging.INFO)
    formatter = logging.Formatter(
        '%(asctime)s [%(levelname)s] %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    return logger


def list_available_backups(backup_dir: str) -> List[Dict]:
    """
    列出所有可用备份

    Returns:
        备份信息列表，按创建时间倒序排列
    """
    backup_path = Path(backup_dir)
    if not backup_path.exists():
        return []

    backups = []
    for backup_file in sorted(backup_path.glob('sharedbrain_backup_*.tar.gz'), reverse=True):
        manifest_file = Path(f"{backup_file}.manifest.json")

        backup_info = {
            'filename': backup_file.name,
            'path': str(backup_file),
            'size': backup_file.stat().st_size,
            'size_formatted': format_size(backup_file.stat().st_size),
            'created': datetime.fromtimestamp(backup_file.stat().st_mtime),
            'created_formatted': datetime.fromtimestamp(
                backup_file.stat().st_mtime
            ).strftime('%Y-%m-%d %H:%M:%S'),
            'manifest_exists': manifest_file.exists(),
            'manifest': None
        }

        # 读取清单信息
        if manifest_file.exists():
            try:
                with open(manifest_file, 'r', encoding='utf-8') as f:
                    manifest = json.load(f)
                    backup_info['manifest'] = manifest
                    backup_info['file_count'] = manifest.get('file_count', 'N/A')
                    backup_info['total_size'] = manifest.get('total_size_bytes', 0)
                    backup_info['version'] = manifest.get('version', 'unknown')
            except Exception as e:
                backup_info['manifest_error'] = str(e)

        backups.append(backup_info)

    return backups


def verify_backup_integrity(backup_path: str, logger: logging.Logger) -> Tuple[bool, Optional[str]]:
    """
    验证备份文件完整性

    Returns:
        (是否有效, 错误信息)
    """
    backup_file = Path(backup_path)

    # 检查文件是否存在
    if not backup_file.exists():
        return False, f"备份文件不存在: {backup_path}"

    # 检查是否为有效的 tar.gz 文件
    try:
        with tarfile.open(backup_file, 'r:gz') as tar:
            # 尝试读取文件列表
            members = tar.getmembers()
            if not members:
                return False, "备份文件为空"

            logger.info(f"备份包含 {len(members)} 个条目")

            # 验证每个成员
            for member in members:
                if not member.isfile() and not member.isdir():
                    continue

            return True, None

    except tarfile.TarError as e:
        return False, f"备份文件损坏或格式错误: {e}"
    except Exception as e:
        return False, f"验证失败: {e}"


def restore_backup(
    backup_path: str,
    target_dir: Optional[str] = None,
    dry_run: bool = False,
    logger: Optional[logging.Logger] = None,
    force: bool = False
) -> bool:
    """
    从备份恢复数据

    Args:
        backup_path: 备份文件路径
        target_dir: 恢复目标目录（默认为原始位置）
        dry_run: 如果为True，仅模拟不实际恢复
        logger: 日志记录器
        force: 如果为True，覆盖现有文件

    Returns:
        是否成功
    """
    if logger is None:
        logger = logging.getLogger('sharedbrain_restore')

    backup_file = Path(backup_path)

    # 验证备份完整性
    logger.info(f"验证备份: {backup_file.name}")
    is_valid, error_msg = verify_backup_integrity(backup_path, logger)
    if not is_valid:
        logger.error(f"备份验证失败: {error_msg}")
        return False

    logger.info("备份验证通过")

    # 确定恢复目标
    if target_dir:
        restore_root = Path(target_dir)
    else:
        restore_root = SHARED_BRAIN_ROOT

    if dry_run:
        logger.info(f"[模拟运行] 将恢复备份到: {restore_root}")
        return True

    # 创建恢复目录
    restore_root.mkdir(parents=True, exist_ok=True)

    # 执行恢复
    try:
        with tarfile.open(backup_file, 'r:gz') as tar:
            # 检查是否有冲突
            if not force:
                conflicts = check_conflicts(tar, restore_root, logger)
                if conflicts:
                    logger.warning("发现以下文件冲突:")
                    for conflict in conflicts:
                        logger.warning(f"  - {conflict}")
                    logger.warning("使用 --force 选项覆盖现有文件")
                    return False

            # 执行恢复
            logger.info("开始恢复文件...")
            tar.extractall(path=restore_root)

        logger.info(f"恢复完成: {restore_root}")
        return True

    except Exception as e:
        logger.error(f"恢复失败: {e}")
        return False


def check_conflicts(tar: tarfile.TarFile, target_dir: Path, logger: logging.Logger) -> List[str]:
    """检查恢复时可能产生的文件冲突"""
    conflicts = []

    for member in tar.getmembers():
        if not member.isfile():
            continue

        target_path = target_dir / member.name
        if target_path.exists():
            conflicts.append(str(target_path))

    return conflicts


def restore_specific_paths(
    backup_path: str,
    paths_to_restore: List[str],
    target_dir: Optional[str] = None,
    dry_run: bool = False,
    logger: Optional[logging.Logger] = None
) -> bool:
    """
    选择性恢复特定路径

    Args:
        backup_path: 备份文件路径
        paths_to_restore: 要恢复的路径列表
        target_dir: 恢复目标目录
        dry_run: 如果为True，仅模拟不实际恢复
        logger: 日志记录器

    Returns:
        是否成功
    """
    if logger is None:
        logger = logging.getLogger('sharedbrain_restore')

    backup_file = Path(backup_path)

    if not backup_file.exists():
        logger.error(f"备份文件不存在: {backup_path}")
        return False

    if target_dir:
        restore_root = Path(target_dir)
    else:
        restore_root = SHARED_BRAIN_ROOT

    if dry_run:
        logger.info(f"[模拟运行] 将选择性恢复以下路径:")
        for path in paths_to_restore:
            logger.info(f"  - {path}")
        return True

    try:
        with tarfile.open(backup_file, 'r:gz') as tar:
            for member in tar.getmembers():
                # 检查成员是否在要恢复的路径中
                for path_pattern in paths_to_restore:
                    if path_pattern in member.name:
                        tar.extract(member, path=restore_root)
                        logger.info(f"已恢复: {member.name}")
                        break

        logger.info("选择性恢复完成")
        return True

    except Exception as e:
        logger.error(f"恢复失败: {e}")
        return False


def format_size(size_bytes: int) -> str:
    """格式化文件大小显示"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.2f} TB"


def print_backup_list(backups: List[Dict]):
    """打印备份列表"""
    if not backups:
        print("\n没有找到备份文件")
        print(f"备份目录: {DEFAULT_BACKUP_DIR}")
        return

    print(f"\n找到 {len(backups)} 个备份:\n")
    print(f"{'序号':<6} {'文件名':<40} {'大小':<12} {'文件数':<8} {'创建时间'}")
    print("-" * 90)

    for i, backup in enumerate(backups, 1):
        size_str = backup['size_formatted']
        count = backup.get('file_count', 'N/A')
        created = backup['created_formatted']
        print(f"{i:<6} {backup['filename']:<40} {size_str:<12} {count:<8} {created}")


def interactive_restore(backups: List[Dict], logger: logging.Logger) -> bool:
    """交互式恢复流程"""
    print_backup_list(backups)

    if not backups:
        return False

    print("\n请输入要恢复的备份序号 (1-{}), 或输入 'q' 退出: ".format(len(backups)))
    choice = input("> ").strip()

    if choice.lower() == 'q':
        return False

    try:
        index = int(choice) - 1
        if index < 0 or index >= len(backups):
            print("无效的选择")
            return False

        selected_backup = backups[index]
        print(f"\n已选择: {selected_backup['filename']}")
        print(f"大小: {selected_backup['size_formatted']}")
        print(f"创建时间: {selected_backup['created_formatted']}")

        print("\n确认恢复此备份? (yes/no): ")
        confirm = input("> ").strip().lower()

        if confirm != 'yes':
            print("已取消")
            return False

        return restore_backup(
            backup_path=selected_backup['path'],
            logger=logger
        )

    except ValueError:
        print("无效的输入")
        return False


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='SharedBrain 备份恢复工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s --list                           # 列出所有备份
  %(prog)s --latest                         # 恢复最新备份
  %(prog)s --backup-file ~/SharedBrain-Backup/sharedbrain_backup_20240101_120000.tar.gz
  %(prog)s --interactive                    # 交互式恢复
  %(prog)s --dry-run --latest               # 模拟恢复最新备份
        """
    )
    parser.add_argument('--list', '-l', action='store_true',
                        help='列出所有可用备份')
    parser.add_argument('--latest', action='store_true',
                        help='恢复最新的备份')
    parser.add_argument('--backup-file', type=str,
                        help='指定要恢复的备份文件路径')
    parser.add_argument('--backup-dir', type=str, default=DEFAULT_BACKUP_DIR,
                        help=f'备份目录（默认: {DEFAULT_BACKUP_DIR}）')
    parser.add_argument('--target-dir', type=str,
                        help='恢复目标目录（默认: 原始位置）')
    parser.add_argument('--dry-run', action='store_true',
                        help='模拟运行，不实际恢复')
    parser.add_argument('--verbose', '-v', action='store_true',
                        help='显示详细日志')
    parser.add_argument('--force', '-f', action='store_true',
                        help='强制覆盖现有文件')
    parser.add_argument('--interactive', '-i', action='store_true',
                        help='交互式恢复模式')

    args = parser.parse_args()

    # 设置日志
    logger = setup_logging(verbose=args.verbose)

    logger.info("=" * 60)
    logger.info("SharedBrain 备份恢复工具 v" + VERSION)
    logger.info("=" * 60)

    # 列出备份
    if args.list:
        backups = list_available_backups(args.backup_dir)
        print_backup_list(backups)
        return

    # 获取备份列表
    backups = list_available_backups(args.backup_dir)

    if not backups:
        logger.error(f"在 {args.backup_dir} 中没有找到备份文件")
        sys.exit(1)

    # 交互式模式
    if args.interactive:
        success = interactive_restore(backups, logger)
        sys.exit(0 if success else 1)

    # 确定要恢复的备份
    backup_path = None
    if args.latest:
        backup_path = backups[0]['path']
        logger.info(f"选择最新备份: {backups[0]['filename']}")
    elif args.backup_file:
        backup_path = args.backup_file
        if not os.path.exists(backup_path):
            logger.error(f"备份文件不存在: {backup_path}")
            sys.exit(1)
    else:
        parser.print_help()
        print("\n错误: 请指定 --latest, --backup-file 或 --interactive")
        sys.exit(1)

    # 执行恢复
    success = restore_backup(
        backup_path=backup_path,
        target_dir=args.target_dir,
        dry_run=args.dry_run,
        logger=logger,
        force=args.force
    )

    if success:
        logger.info("=" * 60)
        logger.info("恢复操作完成")
        logger.info("=" * 60)
        sys.exit(0)
    else:
        logger.error("恢复操作失败")
        sys.exit(1)


if __name__ == '__main__':
    main()

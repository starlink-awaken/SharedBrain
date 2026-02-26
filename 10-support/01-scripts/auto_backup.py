#!/usr/bin/env python3
"""
SharedBrain 自动备份脚本

功能:
- 备份关键数据文件和目录
- 自动清理旧备份（保留7天）
- 生成备份清单
- 支持进度显示和日志记录

使用方法:
    python3 auto_backup.py                    # 执行备份
    python3 auto_backup.py --dry-run          # 模拟运行
    python3 auto_backup.py --verbose          # 详细输出
    python3 auto_backup.py --cleanup-only     # 仅清理旧备份
"""

import argparse
import getpass
import hashlib
import json
import logging
import os
import socket
import sys
import tarfile
from datetime import datetime, timedelta
from pathlib import Path

# 配置常量
BACKUP_DIR = os.path.expanduser('~/SharedBrain-Backup')
BACKUP_RETENTION_DAYS = 7
SCRIPT_DIR = Path(__file__).parent.resolve()
SHARED_BRAIN_ROOT = SCRIPT_DIR.parent.parent

# 备份源路径配置
SOURCE_PATHS = {
    'event_log_db': SHARED_BRAIN_ROOT / '07-memory' / '02-state' / 'event_log.db',
    'sqlite_dir': SHARED_BRAIN_ROOT / '07-memory' / '04-sqlite',
    'context_dir': SHARED_BRAIN_ROOT / '06-context',
}

# 版本信息
VERSION = '1.0.0'


def setup_logging(verbose: bool = False) -> logging.Logger:
    """配置日志记录"""
    logger = logging.getLogger('sharedbrain_backup')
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

    # 文件处理器
    log_dir = Path(BACKUP_DIR) / 'logs'
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / f"backup_{datetime.now().strftime('%Y%m%d')}.log"
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger


def generate_backup_filename() -> str:
    """生成带时间戳的备份文件名"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    return f"sharedbrain_backup_{timestamp}.tar.gz"


def generate_manifest(
    backup_file: str,
    source_paths: list[str],
    file_count: int,
    total_size: int
) -> dict:
    """生成备份清单"""
    return {
        'backup_file': backup_file,
        'created_at': datetime.now().isoformat(),
        'version': VERSION,
        'source_paths': source_paths,
        'file_count': file_count,
        'total_size_bytes': total_size,
        'hostname': socket.gethostname(),
        'username': getpass.getuser(),
        'backup_dir': BACKUP_DIR
    }


def get_file_size(path: Path) -> int:
    """获取文件或目录大小"""
    path = Path(path)
    if path.is_file():
        return path.stat().st_size
    elif path.is_dir():
        total = 0
        for item in path.rglob('*'):
            if item.is_file():
                total += item.stat().st_size
        return total
    return 0


def count_files(path: Path) -> int:
    """统计文件数量"""
    path = Path(path)
    if path.is_file():
        return 1
    elif path.is_dir():
        return sum(1 for item in path.rglob('*') if item.is_file())
    return 0


def validate_source_paths(paths: dict[str, Path]) -> tuple[list[Path], list[str]]:
    """验证源路径是否存在"""
    valid_paths = []
    missing_paths = []

    for name, path in paths.items():
        if path.exists():
            valid_paths.append(path)
        else:
            missing_paths.append(f"{name}: {path}")

    return valid_paths, missing_paths


def create_backup(
    source_paths: list[Path],
    backup_dir: str,
    dry_run: bool = False,
    logger: logging.Logger | None = None
) -> str | None:
    """
    创建备份

    Args:
        source_paths: 要备份的路径列表
        backup_dir: 备份存储目录
        dry_run: 如果为True，仅模拟不实际创建
        logger: 日志记录器

    Returns:
        备份文件路径，如果dry_run则为None
    """
    if logger is None:
        logger = logging.getLogger('sharedbrain_backup')

    # Normalize all paths to Path objects
    source_paths = [Path(p) for p in source_paths]

    # 确保备份目录存在
    backup_path = Path(backup_dir)
    if not dry_run:
        backup_path.mkdir(parents=True, exist_ok=True)

    backup_filename = generate_backup_filename()
    backup_file = backup_path / backup_filename
    manifest_file = backup_path / f"{backup_filename}.manifest.json"

    # 统计信息
    total_files = 0
    total_size = 0
    for path in source_paths:
        total_files += count_files(path)
        total_size += get_file_size(path)

    logger.info(f"开始备份 ({total_files} 个文件, {format_size(total_size)})")
    logger.info(f"备份文件: {backup_filename}")

    if dry_run:
        logger.info("[模拟运行] 将备份以下路径:")
        for path in source_paths:
            logger.info(f"  - {path}")
        return None

    # 创建 tar.gz 备份
    try:
        with tarfile.open(backup_file, 'w:gz') as tar:
            for i, path in enumerate(source_paths, 1):
                logger.info(f"[{i}/{len(source_paths)}] 添加: {path.name}")
                arcname = f"sharedbrain/{path.name}" if len(source_paths) == 1 else f"sharedbrain/{path.parent.name}/{path.name}"
                tar.add(path, arcname=arcname)

        # 生成清单文件
        manifest = generate_manifest(
            backup_file=backup_filename,
            source_paths=[str(p) for p in source_paths],
            file_count=total_files,
            total_size=total_size
        )
        with open(manifest_file, 'w', encoding='utf-8') as f:
            json.dump(manifest, f, indent=2, ensure_ascii=False)

        # 计算备份文件哈希
        backup_hash = calculate_file_hash(backup_file)
        logger.info(f"备份完成: {backup_file}")
        logger.info(f"文件大小: {format_size(backup_file.stat().st_size)}")
        logger.info(f"文件哈希: {backup_hash[:16]}...")

        return str(backup_file)

    except Exception as e:
        logger.error(f"备份失败: {e}")
        # 清理失败的备份文件
        if backup_file.exists():
            backup_file.unlink()
        if manifest_file.exists():
            manifest_file.unlink()
        raise


def calculate_file_hash(filepath: Path, algorithm: str = 'sha256') -> str:
    """计算文件哈希值"""
    hash_obj = hashlib.new(algorithm)
    with open(filepath, 'rb') as f:
        for chunk in iter(lambda: f.read(8192), b''):
            hash_obj.update(chunk)
    return hash_obj.hexdigest()


def format_size(size_bytes: int) -> str:
    """格式化文件大小显示"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.2f} TB"


def cleanup_old_backups(
    backup_dir: str,
    retention_days: int = BACKUP_RETENTION_DAYS,
    dry_run: bool = False,
    logger: logging.Logger | None = None
) -> int:
    """
    清理旧备份

    Args:
        backup_dir: 备份目录
        retention_days: 保留天数
        dry_run: 如果为True，仅模拟不实际删除
        logger: 日志记录器

    Returns:
        删除的备份数量
    """
    if logger is None:
        logger = logging.getLogger('sharedbrain_backup')

    backup_path = Path(backup_dir)
    if not backup_path.exists():
        logger.info("备份目录不存在，无需清理")
        return 0

    cutoff_date = datetime.now() - timedelta(days=retention_days)
    deleted_count = 0

    # 查找备份文件
    backup_files = list(backup_path.glob('sharedbrain_backup_*.tar.gz'))

    for backup_file in backup_files:
        # 获取文件修改时间
        mtime = datetime.fromtimestamp(backup_file.stat().st_mtime)

        if mtime < cutoff_date:
            manifest_file = Path(f"{backup_file}.manifest.json")

            if dry_run:
                logger.info(f"[模拟] 将删除旧备份: {backup_file.name} (创建于 {mtime.strftime('%Y-%m-%d')})")
            else:
                try:
                    backup_file.unlink()
                    if manifest_file.exists():
                        manifest_file.unlink()
                    logger.info(f"已删除旧备份: {backup_file.name}")
                    deleted_count += 1
                except Exception as e:
                    logger.error(f"删除失败 {backup_file.name}: {e}")

    if deleted_count == 0:
        logger.info("没有需要清理的旧备份")
    else:
        logger.info(f"共清理 {deleted_count} 个旧备份")

    return deleted_count


def list_backups(backup_dir: str) -> list[dict]:
    """列出所有可用备份"""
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
            'created': datetime.fromtimestamp(backup_file.stat().st_mtime).isoformat(),
            'manifest_exists': manifest_file.exists()
        }

        if manifest_file.exists():
            try:
                with open(manifest_file) as f:
                    manifest = json.load(f)
                    backup_info['file_count'] = manifest.get('file_count', 'N/A')
                    backup_info['total_size'] = manifest.get('total_size_bytes', 0)
            except Exception:
                pass

        backups.append(backup_info)

    return backups


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='SharedBrain 自动备份工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s                           # 执行完整备份流程
  %(prog)s --dry-run                 # 模拟运行，查看将要备份的内容
  %(prog)s --verbose                 # 显示详细日志
  %(prog)s --cleanup-only            # 仅清理旧备份
  %(prog)s --list                    # 列出所有备份
        """
    )
    parser.add_argument('--dry-run', action='store_true',
                        help='模拟运行，不实际创建备份')
    parser.add_argument('--verbose', '-v', action='store_true',
                        help='显示详细日志')
    parser.add_argument('--cleanup-only', action='store_true',
                        help='仅执行清理，不创建备份')
    parser.add_argument('--list', '-l', action='store_true',
                        help='列出所有可用备份')
    parser.add_argument('--retention-days', type=int, default=BACKUP_RETENTION_DAYS,
                        help=f'备份保留天数（默认: {BACKUP_RETENTION_DAYS}）')
    parser.add_argument('--backup-dir', type=str, default=BACKUP_DIR,
                        help=f'备份目录（默认: {BACKUP_DIR}）')

    args = parser.parse_args()

    # 设置日志
    logger = setup_logging(verbose=args.verbose)

    logger.info("=" * 60)
    logger.info("SharedBrain 自动备份工具 v" + VERSION)
    logger.info("=" * 60)

    # 列出备份模式
    if args.list:
        backups = list_backups(args.backup_dir)
        if not backups:
            print("没有找到备份文件")
            return

        print(f"\n{'文件名':<40} {'大小':<12} {'文件数':<8} {'创建时间'}")
        print("-" * 80)
        for backup in backups:
            size_str = format_size(backup['size'])
            count = backup.get('file_count', 'N/A')
            created = backup['created'][:19].replace('T', ' ')
            print(f"{backup['filename']:<40} {size_str:<12} {count:<8} {created}")
        return

    # 仅清理模式
    if args.cleanup_only:
        logger.info("执行旧备份清理...")
        deleted = cleanup_old_backups(
            args.backup_dir,
            args.retention_days,
            args.dry_run,
            logger
        )
        logger.info(f"清理完成，删除了 {deleted} 个旧备份")
        return

    # 完整备份流程
    logger.info("验证备份源路径...")
    valid_paths, missing_paths = validate_source_paths(SOURCE_PATHS)

    if missing_paths:
        logger.warning("以下路径不存在，将被跳过:")
        for path in missing_paths:
            logger.warning(f"  - {path}")

    if not valid_paths:
        logger.error("没有有效的备份源路径，退出")
        sys.exit(1)

    logger.info(f"找到 {len(valid_paths)} 个有效备份源")

    # 创建备份
    try:
        backup_file = create_backup(
            source_paths=valid_paths,
            backup_dir=args.backup_dir,
            dry_run=args.dry_run,
            logger=logger
        )

        if not args.dry_run and backup_file:
            # 清理旧备份
            logger.info("清理旧备份...")
            deleted = cleanup_old_backups(
                args.backup_dir,
                args.retention_days,
                False,
                logger
            )

            logger.info("=" * 60)
            logger.info("备份流程完成")
            logger.info(f"备份文件: {backup_file}")
            logger.info("=" * 60)
        else:
            logger.info("[模拟运行] 备份流程模拟完成")

    except Exception as e:
        logger.error(f"备份失败: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()

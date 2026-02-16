#!/usr/bin/env python3
"""
SharedBrain 统一命令行工具

用法:
    sharedbrain check governance    # 治理检查
    sharedbrain health              # 系统健康报告
    sharedbrain graph build         # 构建知识图谱
    sharedbrain --help              # 查看所有命令
"""

import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
ROOT_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT_DIR))

try:
    import click
except ImportError:
    print("❌ Error: click library not found.")
    print("Please install: pip install click>=8.1.0")
    sys.exit(1)


@click.group()
@click.version_option(version='0.4.2', prog_name='sharedbrain')
def cli():
    """
    🧠 SharedBrain 统一命令行工具
    
    宪政化的个人 AI 基础设施管理工具
    """
    pass


# ============================================================================
# check 命令组 - 检查相关
# ============================================================================

@cli.group()
def check():
    """运行各类检查"""
    pass


@check.command()
@click.option('--fix', is_flag=True, help='自动修复问题(如可能)')
def governance(fix):
    """运行治理合规检查"""
    from governance_check import main as gov_main
    try:
        gov_main()
    except Exception as e:
        click.echo(f"❌ 治理检查失败: {e}", err=True)
        sys.exit(1)


@check.command()
@click.option('--verbose', is_flag=True, help='显示详细信息')
def links(verbose):
    """检查链接完整性"""
    from link_check import main as link_main
    try:
        link_main()
    except Exception as e:
        click.echo(f"❌ 链接检查失败: {e}", err=True)
        sys.exit(1)


@check.command()
def naming():
    """检查命名规范"""
    from importlib import import_module
    try:
        # naming-governance.py 使用短横线,需要特殊导入
        spec = import_module('naming-governance')
        sys.exit(0)
    except Exception as e:
        click.echo(f"❌ 命名检查失败: {e}", err=True)
        sys.exit(1)


# ============================================================================
# graph 命令组 - 知识图谱
# ============================================================================

@cli.group()
def graph():
    """知识图谱操作"""
    pass


@graph.command()
@click.option('--force', is_flag=True, help='强制重新构建')
def build(force):
    """构建知识图谱"""
    click.echo("🔨 构建知识图谱...")
    from synapse import build_graph
    try:
        build_graph(force=force)
        click.echo("✅ 知识图谱构建完成!")
    except Exception as e:
        click.echo(f"❌ 构建失败: {e}", err=True)
        sys.exit(1)


@graph.command()
@click.option('--file', help='查询特定文件')
@click.option('--limit', default=10, help='结果数量限制')
def query(file, limit):
    """查询知识图谱"""
    from synapse import query_graph
    try:
        results = query_graph(file=file, limit=limit)
        for result in results:
            click.echo(result)
    except Exception as e:
        click.echo(f"❌ 查询失败: {e}", err=True)
        sys.exit(1)


# ============================================================================
# health 命令 - 系统健康
# ============================================================================

@cli.command()
@click.option('--verbose', is_flag=True, help='显示详细信息')
@click.option('--json', 'output_json', is_flag=True, help='输出JSON格式')
def health(verbose, output_json):
    """系统健康报告"""
    from synapse import health_report
    try:
        health_report(verbose=verbose, json_output=output_json)
    except Exception as e:
        click.echo(f"❌ 健康检查失败: {e}", err=True)
        sys.exit(1)


# ============================================================================
# lpp 命令组 - 层级晋升协议
# ============================================================================

@cli.group()
def lpp():
    """层级晋升协议 (Layer Promotion Protocol)"""
    pass


@lpp.command()
@click.option('--layer', help='扫描特定层级')
def scan(layer):
    """扫描可晋升文件"""
    from lpp import scan_promotable
    try:
        scan_promotable(layer=layer)
    except Exception as e:
        click.echo(f"❌ LPP扫描失败: {e}", err=True)
        sys.exit(1)


@lpp.command()
@click.argument('file_path')
@click.option('--to-layer', required=True, help='目标层级')
def promote(file_path, to_layer):
    """晋升文件到指定层级"""
    from lpp import promote_file
    try:
        promote_file(file_path, to_layer)
        click.echo(f"✅ 文件已晋升到 {to_layer}")
    except Exception as e:
        click.echo(f"❌ 晋升失败: {e}", err=True)
        sys.exit(1)


# ============================================================================
# rfc 命令组 - RFC 管理
# ============================================================================

@cli.group()
def rfc():
    """RFC (Request for Comments) 管理"""
    pass


@rfc.command()
@click.option('--status', help='按状态过滤')
def list(status):
    """列出所有 RFC"""
    from rfc_check import list_rfcs
    try:
        list_rfcs(status=status)
    except Exception as e:
        click.echo(f"❌ RFC列表失败: {e}", err=True)
        sys.exit(1)


@rfc.command()
@click.argument('rfc_path')
def validate(rfc_path):
    """验证 RFC 格式"""
    from rfc_check import validate_rfc
    try:
        validate_rfc(rfc_path)
        click.echo("✅ RFC 格式正确")
    except Exception as e:
        click.echo(f"❌ RFC验证失败: {e}", err=True)
        sys.exit(1)


# ============================================================================
# fix 命令组 - 自动修复
# ============================================================================

@cli.group()
def fix():
    """自动修复工具"""
    pass


@fix.command()
@click.option('--dry-run', is_flag=True, help='仅显示将要修复的内容')
def links(dry_run):
    """自动修复断链"""
    from link_fixer import fix_broken_links
    try:
        fix_broken_links(dry_run=dry_run)
        if not dry_run:
            click.echo("✅ 断链修复完成!")
    except Exception as e:
        click.echo(f"❌ 修复失败: {e}", err=True)
        sys.exit(1)


@fix.command()
@click.option('--dry-run', is_flag=True, help='仅显示将要修复的内容')
def metadata(dry_run):
    """自动修复元数据"""
    from metadata_fixer import fix_metadata
    try:
        fix_metadata(dry_run=dry_run)
        if not dry_run:
            click.echo("✅ 元数据修复完成!")
    except Exception as e:
        click.echo(f"❌ 修复失败: {e}", err=True)
        sys.exit(1)


# ============================================================================
# test 命令 - 测试
# ============================================================================

@cli.command()
@click.option('--coverage', is_flag=True, help='显示覆盖率报告')
@click.option('--verbose', '-v', is_flag=True, help='详细输出')
def test(coverage, verbose):
    """运行测试套件"""
    import subprocess
    
    cmd = ['pytest']
    if verbose:
        cmd.append('-v')
    if coverage:
        cmd.extend(['--cov=10-support/01-scripts', '--cov-report=term-missing'])
    
    cmd.append('tests/')
    
    try:
        result = subprocess.run(cmd, cwd=ROOT_DIR)
        sys.exit(result.returncode)
    except Exception as e:
        click.echo(f"❌ 测试失败: {e}", err=True)
        sys.exit(1)


# ============================================================================
# info 命令 - 系统信息
# ============================================================================

@cli.command()
def info():
    """显示系统信息"""
    import yaml
    
    click.echo("🧠 SharedBrain 系统信息\n")
    
    # 读取 pyproject.toml
    try:
        with open(ROOT_DIR / 'pyproject.toml') as f:
            import tomli
            config = tomli.loads(f.read())
            version = config.get('project', {}).get('version', 'Unknown')
    except:
        version = '0.4.2'
    
    click.echo(f"版本: {version}")
    click.echo(f"根目录: {ROOT_DIR}")
    click.echo(f"Python: {sys.version.split()[0]}")
    
    # 统计信息
    md_files = list(ROOT_DIR.glob('**/*.md'))
    py_files = list((ROOT_DIR / '10-support' / '01-scripts').glob('*.py'))
    
    click.echo(f"\n📊 文件统计:")
    click.echo(f"  Markdown 文件: {len(md_files)}")
    click.echo(f"  Python 脚本: {len(py_files)}")
    
    # 层级分布
    click.echo(f"\n🏗️ 目录结构:")
    for d in sorted(ROOT_DIR.glob('[0-1][0-9]-*')):
        if d.is_dir():
            count = len(list(d.glob('**/*.md')))
            click.echo(f"  {d.name}: {count} 文件")


# ============================================================================
# Main
# ============================================================================

def main():
    """主入口"""
    cli()


if __name__ == '__main__':
    main()

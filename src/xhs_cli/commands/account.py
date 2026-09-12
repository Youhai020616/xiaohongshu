"""
xhs account — 多账号管理命令。
"""
from __future__ import annotations

import click
from rich import box
from rich.table import Table

from xhs_cli.engines.cdp_client import CDPClient
from xhs_cli.utils import config
from xhs_cli.utils.output import XhsCliError, console, info, print_json, success


@click.group("account", help="多账号管理")
def account_group():
    pass


def _parse_accounts(output: str) -> list[dict]:
    """解析 account_manager.py list-accounts 的文本输出。"""
    if not output.strip() or "No accounts" in output:
        return []
    accounts = []
    for line in output.strip().split("\n"):
        line = line.strip()
        if not line or line.startswith("-") or line.startswith("Name"):
            continue
        parts = line.split()
        if parts:
            accounts.append({
                "name": parts[0],
                "alias": parts[1] if len(parts) >= 2 else None,
                "is_default": len(parts) >= 3 and parts[2] == "*",
            })
    return accounts


@account_group.command("list", help="列出所有账号")
@click.option("--json-output", "as_json", is_flag=True, help="输出 JSON")
def list_accounts(as_json):
    """列出已配置的账号。"""
    cfg = config.load_config()
    client = CDPClient(host=cfg["cdp"]["host"], port=cfg["cdp"]["port"])

    accounts = _parse_accounts(client.list_accounts())

    if as_json:
        print_json(accounts)
        return

    if not accounts:
        info("暂无配置账号")
        info("使用 [bold]xhs account add <name>[/] 添加账号")
        return

    table = Table(title="📱 账号列表", box=box.ROUNDED)
    table.add_column("名称", style="bold")
    table.add_column("别名")
    table.add_column("默认", justify="center")
    for a in accounts:
        table.add_row(a["name"], a["alias"] or "-", "⭐" if a["is_default"] else "")
    console.print(table)


@account_group.command("add", help="添加新账号")
@click.argument("name")
@click.option("--alias", "-a", default=None, help="显示名称")
def add_account(name, alias):
    """添加新账号。"""
    cfg = config.load_config()
    client = CDPClient(host=cfg["cdp"]["host"], port=cfg["cdp"]["port"])

    output = client.add_account(name, alias)
    if not ("added" in output.lower() or "Account" in output):
        raise XhsCliError("cdp_error", f"添加失败: {output}")
    success(f"账号 '{name}' 已添加")
    info(f"使用 [bold]xhs login --cdp --account {name}[/] 登录此账号")


@account_group.command("remove", help="删除账号")
@click.argument("name")
@click.option("--delete-profile", is_flag=True, help="同时删除 Chrome 配置目录")
@click.confirmation_option(prompt="确认删除此账号?")
def remove_account(name, delete_profile):
    """删除账号。"""
    cfg = config.load_config()
    client = CDPClient(host=cfg["cdp"]["host"], port=cfg["cdp"]["port"])

    output = client.remove_account(name, delete_profile)
    if "removed" not in output.lower():
        raise XhsCliError("cdp_error", f"删除失败: {output}")
    success(f"账号 '{name}' 已删除")


@account_group.command("default", help="设置默认账号")
@click.argument("name")
def set_default(name):
    """设置默认账号。"""
    config.set_value("default.account", name)
    success(f"默认账号已设为: {name}")

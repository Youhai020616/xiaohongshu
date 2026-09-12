"""
xhs me / profile — 用户信息命令。
"""

from __future__ import annotations

import click

from xhs_cli.engines.mcp_client import MCPClient, MCPError
from xhs_cli.utils import config
from xhs_cli.utils.output import (
    XhsCliError,
    console,
    info,
    print_json,
    print_profile,
    success,
)


@click.command("me", help="查看自己的账号信息")
@click.option("--json-output", "as_json", is_flag=True, help="输出 JSON")
def me(as_json):
    """获取当前登录账号信息（通过 check_login_status + user_profile）。"""
    cfg = config.load_config()
    host = cfg["mcp"]["host"]
    port = cfg["mcp"]["port"]

    # 先检查 MCP 服务是否运行
    if not MCPClient.is_running(host=host, port=port):
        raise XhsCliError(
            "mcp_error",
            "MCP 服务未运行",
            hints=["请先启动服务: [bold]xhs server start[/]", "或直接运行: [bold]xhs login[/] （会自动启动服务）"],
        )

    client = MCPClient(host=host, port=port)

    info("正在获取账号信息...")
    try:
        login_result = client.get_self_info()
    except MCPError as e:
        err_msg = str(e)
        if "无法连接" in err_msg or "Connection" in err_msg:
            raise XhsCliError("mcp_error", "MCP 服务连接失败", hints=["请检查服务状态: [bold]xhs server status[/]"])
        raise XhsCliError("mcp_error", f"获取信息失败: {e}", hints=["请确保已登录: [bold]xhs login[/]"])

    if as_json:
        print_json(login_result)
        return

    # 解析 check_login_status 的文本
    text = _extract_text(login_result)
    if "已登录" not in text:
        raise XhsCliError("not_authenticated", "未登录", hints=["请运行: [bold]xhs login[/]"])

    success("已登录小红书")
    # 提取用户名
    for line in text.split("\n"):
        line = line.strip()
        if line and not line.startswith("✅") and "可以使用" not in line:
            console.print(f"  {line}")


def _extract_text(result) -> str:
    """从 MCP 结果中提取文本。"""
    if isinstance(result, dict):
        content = result.get("content", [])
        if isinstance(content, list):
            parts = []
            for item in content:
                if isinstance(item, dict) and item.get("type") == "text":
                    parts.append(item.get("text", ""))
            return "\n".join(parts)
        # 尝试直接取 text
        return result.get("text", str(result))
    return str(result)


@click.command("profile", help="查看用户主页")
@click.argument("user_id")
@click.option("--token", "-t", required=True, help="xsec_token")
@click.option("--json-output", "as_json", is_flag=True, help="输出 JSON")
def profile(user_id, token, as_json):
    """查看任意用户的主页信息和笔记。"""
    cfg = config.load_config()
    host = cfg["mcp"]["host"]
    port = cfg["mcp"]["port"]

    # 先检查 MCP 服务是否运行，避免直接报连接错误
    if not MCPClient.is_running(host=host, port=port):
        raise XhsCliError("mcp_error", "MCP 服务未运行", hints=["请先启动服务: [bold]xhs server start[/]"])

    client = MCPClient(host=host, port=port)

    info(f"正在获取用户资料: {user_id}")
    try:
        result = client.user_profile(user_id, token)
    except MCPError as e:
        raise XhsCliError("mcp_error", f"获取用户资料失败: {e}")

    if as_json:
        print_json(result)
    else:
        print_profile(result)

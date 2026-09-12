"""
xhs like / comment / favorite / reply / feeds — 互动命令 (支持短索引)。

双引擎模式: MCP 优先，CDP 自动回退。
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import click

from xhs_cli.engines.cdp_client import CDPClient, CDPError
from xhs_cli.engines.mcp_client import MCPClient, MCPError
from xhs_cli.utils import config
from xhs_cli.utils.index_cache import get_by_index, resolve_id
from xhs_cli.utils.output import XhsCliError, info, print_json, success, warning


def _resolve_feed(feed_id_or_index: str, token: str = ""):
    """解析 feed_id 和 token (支持短索引)。"""
    try:
        resolved = resolve_id(feed_id_or_index)
    except ValueError as e:
        raise XhsCliError("invalid_argument", str(e))

    if resolved != feed_id_or_index and not token:
        entry = get_by_index(int(feed_id_or_index))
        if entry:
            token = entry.get("xsec_token", "")

    if not token:
        raise XhsCliError("invalid_argument", "需要 xsec_token，请使用 -t TOKEN 或通过搜索后用短索引")

    return resolved, token


def _get_mcp():
    cfg = config.load_config()
    return MCPClient(host=cfg["mcp"]["host"], port=cfg["mcp"]["port"])


def _get_cdp():
    cfg = config.load_config()
    return CDPClient(
        host=cfg["cdp"]["host"],
        port=cfg["cdp"]["port"],
        headless=True,
        reuse_tab=True,
    )


def _resolve_engine(engine: str) -> str:
    """根据 engine 参数和运行状态决定实际使用的引擎。

    - auto: 先检查用户配置偏好，再做运行时检测（MCP 优先）
    - mcp/cdp: 直接使用指定引擎
    """
    if engine != "auto":
        return engine
    cfg = config.load_config()
    # 先检查用户配置偏好
    preferred = cfg["default"].get("engine", "auto")
    if preferred != "auto":
        return preferred
    # 再做运行时检测
    if MCPClient.is_running(host=cfg["mcp"]["host"], port=cfg["mcp"]["port"]):
        return "mcp"
    return "cdp"


def _extract_result_text(result) -> str:
    """从 MCP 工具返回值中提取文本。

    MCP 结果格式可能是：
    - {"content": [{"type": "text", "text": "..."}]}  (标准 MCP)
    - {"result": {"content": [...]}}                   (JSON-RPC 包装)
    - str                                              (直接字符串)
    """
    if isinstance(result, str):
        return result
    if isinstance(result, dict):
        # 尝试从 content 数组提取
        content = result.get("content", [])
        if isinstance(content, list):
            parts = []
            for item in content:
                if isinstance(item, dict) and item.get("type") == "text":
                    parts.append(item.get("text", ""))
            if parts:
                return "\n".join(parts)
        # 直接取 text
        if "text" in result:
            return result["text"]
        # 嵌套 result
        if "result" in result:
            return _extract_result_text(result["result"])
    return str(result)


ENGINE_OPTION = click.option(
    "--engine",
    "-e",
    type=click.Choice(["auto", "mcp", "cdp"]),
    default="auto",
    help="引擎选择: auto=MCP优先/CDP回退, mcp=仅MCP, cdp=仅CDP",
)
JSON_OPTION = click.option("--json-output", "as_json", is_flag=True, help="输出 JSON")


def _run_dual_engine(
    *,
    label: str,
    emoji: str,
    engine: str,
    mcp_call: Callable[[MCPClient], Any],
    cdp_call: Callable[[CDPClient], dict],
    cdp_ok_key: str | None,
    as_json: bool,
    extra: dict[str, Any],
) -> None:
    """MCP 优先、CDP 回退地执行一次互动，并统一输出结果。

    cdp_ok_key: CDP 返回中表示成功的布尔字段名；None 表示只要不抛错即视为成功。
    extra:      并入 JSON data 的上下文字段（action / feed_id 等）。
    """
    resolved = _resolve_engine(engine)

    if resolved == "mcp":
        try:
            info(f"正在{label} (MCP)...")
            text = _extract_result_text(mcp_call(_get_mcp()))
        except MCPError as e:
            if engine == "mcp":
                # 用户明确指定 MCP，不回退
                raise XhsCliError("mcp_error", f"{label}失败 (MCP): {e}")
            # auto 模式，尝试 CDP 回退
            warning(f"MCP {label}失败，自动切换到 CDP: {e}")
            resolved = "cdp"
        else:
            if "失败" in text:
                raise XhsCliError("action_failed", text)
            success(f"{label}成功 {emoji}")
            if text:
                info(f"服务端: {text}")
            if as_json:
                print_json({**extra, "engine": "mcp", "success": True, "message": text})
            return

    # CDP（直接指定或回退）
    try:
        info(f"正在{label} (CDP)...")
        result = cdp_call(_get_cdp())
    except CDPError as e:
        raise XhsCliError("cdp_error", f"{label}失败 (CDP): {e}")

    msg = result.get("message", "") if isinstance(result, dict) else ""
    ok = bool(result.get(cdp_ok_key)) if (cdp_ok_key and isinstance(result, dict)) else True
    if ok:
        success(f"{label}成功 {emoji} (CDP)")
    else:
        warning(f"CDP: {msg or '操作完成，但结果不确定'}")
    if as_json:
        print_json({**extra, "engine": "cdp", "success": ok, "message": msg})


@click.command("like", help="点赞笔记 (支持短索引: xhs like 1)")
@click.argument("feed_id")
@click.option("--token", "-t", default=None, help="xsec_token")
@click.option("--unlike", is_flag=True, help="取消点赞")
@ENGINE_OPTION
@JSON_OPTION
def like(feed_id, token, unlike, engine, as_json):
    """点赞或取消点赞。"""
    feed_id, token = _resolve_feed(feed_id, token or "")
    _run_dual_engine(
        label="取消点赞" if unlike else "点赞",
        emoji="👍",
        engine=engine,
        mcp_call=lambda c: c.like(feed_id, token, unlike=unlike),
        cdp_call=lambda c: c.like(feed_id, token, unlike=unlike),
        cdp_ok_key="liked",
        as_json=as_json,
        extra={"action": "unlike" if unlike else "like", "feed_id": feed_id},
    )


@click.command("favorite", help="收藏笔记 (支持短索引: xhs fav 1)")
@click.argument("feed_id")
@click.option("--token", "-t", default=None, help="xsec_token")
@click.option("--unfavorite", is_flag=True, help="取消收藏")
@ENGINE_OPTION
@JSON_OPTION
def favorite(feed_id, token, unfavorite, engine, as_json):
    """收藏或取消收藏。"""
    feed_id, token = _resolve_feed(feed_id, token or "")
    _run_dual_engine(
        label="取消收藏" if unfavorite else "收藏",
        emoji="⭐",
        engine=engine,
        mcp_call=lambda c: c.favorite(feed_id, token, unfavorite=unfavorite),
        cdp_call=lambda c: c.favorite(feed_id, token, unfavorite=unfavorite),
        cdp_ok_key="collected",
        as_json=as_json,
        extra={"action": "unfavorite" if unfavorite else "favorite", "feed_id": feed_id},
    )


@click.command("comment", help="评论笔记 (支持短索引: xhs comment 1 -c '好文')")
@click.argument("feed_id")
@click.option("--token", "-t", default=None, help="xsec_token")
@click.option("--content", "-c", required=True, help="评论内容")
@ENGINE_OPTION
@JSON_OPTION
def comment(feed_id, token, content, engine, as_json):
    """发表评论。"""
    feed_id, token = _resolve_feed(feed_id, token or "")
    _run_dual_engine(
        label="评论",
        emoji="💬",
        engine=engine,
        mcp_call=lambda c: c.comment(feed_id, token, content),
        cdp_call=lambda c: c.comment(feed_id, token, content),
        cdp_ok_key=None,
        as_json=as_json,
        extra={"action": "comment", "feed_id": feed_id, "content": content},
    )


@click.command("reply", help="回复评论 (支持短索引)")
@click.argument("feed_id")
@click.option("--token", "-t", default=None, help="xsec_token")
@click.option("--comment-id", required=True, help="评论 ID")
@click.option("--user-id", required=True, help="被回复用户 ID")
@click.option("--content", "-c", required=True, help="回复内容")
@JSON_OPTION
def reply(feed_id, token, comment_id, user_id, content, as_json):
    """回复某条评论（仅 MCP，CDP 暂不支持）。"""
    feed_id, token = _resolve_feed(feed_id, token or "")
    info("正在回复...")

    try:
        text = _extract_result_text(_get_mcp().reply(feed_id, token, comment_id, user_id, content))
    except MCPError as e:
        raise XhsCliError("mcp_error", f"回复失败: {e}")
    if "失败" in text:
        raise XhsCliError("action_failed", text)
    success("回复成功 💬")
    if text:
        info(f"服务端: {text}")
    if as_json:
        print_json({
            "action": "reply", "feed_id": feed_id, "comment_id": comment_id, "user_id": user_id,
            "engine": "mcp", "success": True, "message": text,
        })


@click.command("feeds", help="获取首页推荐")
@JSON_OPTION
def feeds(as_json):
    """获取首页推荐 Feed。"""
    import json as json_mod

    from xhs_cli.utils.output import print_feeds

    # 先检查 MCP 服务是否运行
    cfg = config.load_config()
    host = cfg["mcp"]["host"]
    port = cfg["mcp"]["port"]
    if not MCPClient.is_running(host=host, port=port):
        raise XhsCliError("mcp_error", "MCP 服务未运行", hints=["请先启动服务: [bold]xhs server start[/]"])

    client = _get_mcp()
    info("正在获取首页推荐...")

    try:
        result = client.list_feeds()
    except MCPError as e:
        raise XhsCliError("mcp_error", f"获取推荐失败: {e}")

    if as_json:
        print_json(result)
        return

    feed_list = []
    if isinstance(result, dict):
        content = result.get("content", [])
        if isinstance(content, list):
            for item in content:
                if isinstance(item, dict) and item.get("type") == "text":
                    try:
                        parsed = json_mod.loads(item.get("text", ""))
                        if isinstance(parsed, list):
                            feed_list = parsed
                        elif isinstance(parsed, dict) and "feeds" in parsed:
                            feed_list = parsed["feeds"]
                    except Exception:
                        pass
    print_feeds(feed_list, keyword="首页推荐")

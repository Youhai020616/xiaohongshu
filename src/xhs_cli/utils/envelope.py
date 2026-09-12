"""
统一输出信封 — Agent 友好的结构化输出。

所有 --json-output 输出使用此信封格式:
  成功: {ok: true, schema_version: "1", data: ...}
  失败: {ok: false, schema_version: "1", error: {code: ..., message: ...}}

本模块只定义数据结构，不做 I/O；输出逻辑见 xhs_cli.utils.output。
"""
from __future__ import annotations

from typing import Any

SCHEMA_VERSION = "1"

# 约定的 error.code 取值（与 SCHEMA.md 保持同步）
ERROR_CODES = (
    "not_authenticated",  # 未登录 / Cookie 失效
    "invalid_argument",   # 参数无效、短索引越界、缺少 xsec_token、文件不存在
    "mcp_error",          # MCP 服务调用失败 / 未运行 / 启动失败
    "cdp_error",          # CDP (Chrome DevTools) 调用失败
    "action_failed",      # 服务端返回操作失败（点赞/评论/发布等）
    "not_found",          # 资源不存在（配置项、账号）
    "docker_error",       # Docker 不可用或容器操作失败
    "missing_dependency", # 缺少外部依赖（Go、uvicorn、MCP 二进制、源码）
)


def success_envelope(data: Any) -> dict:
    return {"ok": True, "schema_version": SCHEMA_VERSION, "data": data}


def error_envelope(code: str, message: str) -> dict:
    return {
        "ok": False,
        "schema_version": SCHEMA_VERSION,
        "error": {"code": code, "message": message},
    }

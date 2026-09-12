# 结构化输出约定

`redbook-cli` 在 `--json-output` 模式下使用统一信封，便于 AI Agent 与脚本解析。

## 输出通道

- **stdout** 只承载数据：TTY 模式下是表格，`--json-output` 模式下是且仅是一个 JSON 文档
- **stderr** 承载进度、状态与错误提示（`ℹ` / `✓` / `⚠` / `✗`）
- 因此 `xhs search "AI" --json-output | jq .data` 可直接使用

## 成功

```json
{
  "ok": true,
  "schema_version": "1",
  "data": ...
}
```

## 失败

退出码为 `1`。`--json-output` 模式下 stdout 输出错误信封（操作提示去除样式标记后并入 `message`），否则 stderr 输出 `✗ message` 并逐行打印提示：

```json
{
  "ok": false,
  "schema_version": "1",
  "error": { "code": "mcp_error", "message": "MCP 服务未运行（请先启动服务: xhs server start）" }
}
```

| `error.code` | 含义 |
|---|---|
| `not_authenticated` | 未登录 / Cookie 失效 |
| `invalid_argument` | 参数无效、短索引越界、缺少 xsec_token、文件不存在 |
| `mcp_error` | MCP 服务调用失败 / 未运行 / 启动失败 |
| `cdp_error` | CDP（Chrome DevTools）调用失败 |
| `action_failed` | 服务端返回操作失败（点赞 / 评论 / 发布等） |
| `not_found` | 资源不存在（配置项、账号） |
| `docker_error` | Docker 不可用或容器操作失败 |
| `missing_dependency` | 缺少外部依赖（Go、uvicorn、MCP 二进制、源码） |

代码中的定义：`xhs_cli.utils.envelope.ERROR_CODES`。

## 支持 `--json-output` 的命令

| 类别 | 命令 | `data` 形态 |
|---|---|---|
| 查询 | `search` `detail` `feeds` `profile` `me` `analytics` `notifications` | 引擎原始结果（MCP 为 `{content: [...]}` 结构，CDP 为解析后的 dict） |
| 状态 | `status` | `{authenticated, mcp: {running, authenticated}, cdp: {available, authenticated}}`；`authenticated` 以 MCP 登录态为准 |
| | `server status` | `{running, mode, port, url, pid, container}`，`mode` ∈ `binary` / `docker` / `external` / `null` |
| | `account list` | `[{name, alias, is_default}]` |
| | `logout` | `{engine, mcp_cleared, cdp_cleared}`，`mcp_cleared` 为 `null` 表示未尝试 |
| 变更 | `publish` | `{title, type, engine, status, message}`，`status` ∈ `published` / `ready_to_publish` / `unknown`；`--dry-run` 时为预览参数 |
| | `like` `favorite` `comment` | `{action, feed_id, engine, success, message}`；CDP 引擎下 `success: false` 表示"已执行但未能确认" |
| | `reply` | `{action: "reply", feed_id, comment_id, user_id, engine, success, message}` |

## 尚无 `--json-output` 的命令

`login`（扫码交互）、`reset-login`、`init`、`server install / start / stop / log`、`account add / remove / default`、`config *`、`api start` — 均为交互式或纯本地操作。Agent 判断登录态请用 `xhs status --json-output`。

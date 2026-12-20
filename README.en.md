<p align="center">
  <h1 align="center">📕 redbook-cli</h1>
  <p align="center">Xiaohongshu (小红书/RED) CLI — search, publish, engage, and analyze. Agent-friendly.</p>
</p>

<p align="center">
  <a href="https://pypi.org/project/redbook-cli/"><img src="https://img.shields.io/pypi/v/redbook-cli.svg" alt="PyPI"></a>
  <a href="https://github.com/Youhai020616/xiaohongshu/actions"><img src="https://github.com/Youhai020616/xiaohongshu/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://pypi.org/project/redbook-cli/"><img src="https://img.shields.io/badge/python-≥3.10-blue.svg" alt="Python"></a>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/license-MIT-green.svg" alt="License"></a>
</p>

<p align="center">
  <a href="#install">Install</a> •
  <a href="#quick-start">Quick Start</a> •
  <a href="#commands">Commands</a> •
  <a href="#agent-friendly-structured-output">Agent Output</a> •
  <a href="#docker">Docker</a> •
  <a href="#rest-api">REST API</a> •
  <a href="./README.md">中文</a>
</p>

---

> **Recommended Duo — Local Research CLI + Hosted 22-Platform Publishing:**
> Keep using `redbook-cli` (MIT open source) for local Xiaohongshu search (`xhs search --json-output`), short-index reading, and creator analytics CSV exports. When you need **multi-account isolation, laptop-closed 24/7 scheduling, hard draft-only OAuth 2.1 scope locks, or cross-posting across 22 Chinese & global platforms (Xiaohongshu, Douyin, WeChat Channels, X, Instagram, TikTok, Reddit)**, pair it with the author's hosted platform **[Freepost](https://freepost.io/channels/xiaohongshu)**:
> - **Permanent `$0` Free plan**: 2 accounts (same-platform multi-account supported), 30 monthly post creations, free Desktop execution, and unlimited API/MCP/CLI access to **13 core publishing, validation, scheduling & media MCP tools** (plus read-only warm-up status); **Pro (`$29/mo`)** unlocks the full **29-tool MCP catalog** (read-only warm-up, `PENDING_APPROVAL` Comment Inbox, analytics & profile decoration); optional **24/7 Cloud Hosting Seats** start at **`$5/acct/mo` (`$4/mo` yearly)** on any plan.
> - **Guides & Free Tools**: [redbook-cli + Freepost MCP Research-to-Publish Guide](https://freepost.io/blog/redbook-cli-freepost-mcp-xiaohongshu-research-to-publish) · [7 Best xiaohongshu-mcp Alternatives](https://freepost.io/alternatives/xiaohongshu-mcp) · [xiaohongshu-mcp Kickout & Docker Fixes](https://freepost.io/blog/xiaohongshu-mcp-cookie-expire-kickout-docker-fix) · [Claude Code & OpenClaw Xiaohongshu MCP Recipe](https://freepost.io/blog/claude-code-openclaw-xiaohongshu-mcp-workflow) · [Free Xiaohongshu Title Previewer](https://freepost.io/tools/xiaohongshu-title-preview) · Open-source client [Youhai020616/freepost-agent](https://github.com/Youhai020616/freepost-agent).

<p align="center">
  <img src="./demo.gif" alt="redbook-cli demo" width="800">
</p>

## Install

```bash
pip install redbook-cli
xhs init                    # guided setup: env check → proxy → start MCP → QR login (one time)
```

From source:

```bash
git clone https://github.com/Youhai020616/xiaohongshu.git
cd xiaohongshu && bash setup.sh
```

With Docker (no local Go / binary / Chrome needed — see [Docker](#docker)):

```bash
docker compose up -d && docker compose exec cli xhs login
```

> **Requirements**
> - Python ≥ 3.10
> - MCP server binary — auto-downloaded from upstream releases by `xhs init` / `xhs server start` (darwin-arm64, linux-amd64, windows-amd64)
> - Google Chrome — only for CDP features (analytics, notifications, `xhs login --cdp`)
> - Optional: `pip install 'redbook-cli[api]'` for the REST API server

## Quick Start

```bash
xhs init                                 # Guided setup (first time)
xhs search "美食"                         # Search → results cached
xhs read 1                               # Read 1st result (short index)
xhs like 1                               # Like 1st result
xhs fav 2                                # Favorite 2nd result
xhs comment 1 -c "好文!"                  # Comment on 1st result
xhs publish -t "标题" -c "内容" -i img.jpg  # Publish image post
```

## Features

- 🔍 **Search** — keyword search with sort/type/time/scope/location filters, export to CSV/JSON
- 📝 **Publish** — image & video posts with tags, scheduling, visibility, original declaration, product links
- 💬 **Interact** — like, favorite, comment, reply (short index support)
- 📊 **Analytics** — creator dashboard data export (CDP)
- 🔔 **Notifications** — mentions and interaction notifications
- 👤 **Profile** — user info and post listing
- 🔢 **Short Index** — `xhs search → xhs read 1 → xhs like 1`, no copy-pasting IDs
- 📦 **Export** — `xhs search "AI" -o results.csv`
- 🔐 **Login** — MCP QR scan + CDP browser login
- 👥 **Multi-Account** — isolated Chrome profiles per account
- 🏗️ **Dual Engine** — MCP server (fast) with automatic CDP fallback
- 🤖 **Agent-friendly** — `--json-output` envelope on success *and* failure; stdout carries data only, progress goes to stderr
- 🌐 **REST API** — `xhs api start` exposes everything over HTTP (FastAPI)
- 🐳 **Docker** — one `docker compose up` for MCP + Chrome + CLI on Linux

## Commands

### Search & Read

```bash
xhs search "关键词"                        # Basic search
xhs search "旅行" --sort 最多点赞          # Sort by likes
xhs search "穿搭" --type 图文             # Filter by type
xhs search "AI" -o results.csv           # Export to CSV
xhs search "咖啡" --engine cdp            # CDP engine (also returns suggested keywords)
xhs read 1                               # Read by short index
xhs detail 1 --comments                  # With comments
xhs detail FEED_ID -t TOKEN              # Read by ID + xsec_token
xhs feeds                                # Home recommendation feed
```

### Publish

```bash
xhs publish -t "标题" -c "正文" -i photo.jpg                       # Image post
xhs publish -t "标题" -c "正文" -v video.mp4                       # Video post
xhs publish -t "标题" -c "正文" -i img.jpg --tags 旅行 --tags 美食  # With tags
xhs publish -t "测试" -c "内容" -i img.jpg --visibility 仅自己可见   # Private
xhs publish -t "标题" -c "正文" -i img.jpg --schedule "2026-05-01T10:00:00+08:00"  # Scheduled
xhs pub -t "标题" -c "正文" -i img.jpg --dry-run                    # Preview only
```

### Interact

```bash
xhs like 1                               # Like (short index)
xhs like FEED_ID -t TOKEN --unlike       # Unlike
xhs fav 1                                # Favorite
xhs comment 1 -c "写得好!"               # Comment
xhs reply 1 --comment-id X --user-id Y -c "回复"  # Reply
```

### Analytics & Profile

```bash
xhs analytics                            # Creator dashboard (CDP)
xhs analytics --csv data.csv             # Export CSV
xhs notifications                        # Mentions / interactions (CDP)
xhs me                                   # My info
xhs profile USER_ID -t TOKEN             # User profile
```

### Server, Account & Config

```bash
xhs login                                # MCP QR scan (auto-starts MCP server)
xhs login --cdp                          # CDP browser login
xhs status                               # Login status of both engines
xhs server start                         # Start MCP server (binary, auto-installs)
xhs server start --docker                # Start MCP server in Docker
xhs server status | stop | log           # Manage MCP server
xhs account list                         # List accounts
xhs config show                          # Show config
xhs config set mcp.proxy http://...      # Set proxy
```

### Aliases

| Short | Command | | Short | Command |
|-------|---------|---|-------|---------|
| `xhs s` | `search` | | `xhs r` / `xhs read` | `detail` |
| `xhs pub` | `publish` | | `xhs fav` | `favorite` |
| `xhs cfg` | `config` | | `xhs acc` | `account` |
| `xhs srv` | `server` | | `xhs noti` | `notifications` |

## Agent-friendly structured output

Almost every command accepts `--json-output`. stdout then contains **exactly one JSON envelope**; progress and hints go to stderr, so output can be piped straight into `jq` or parsed by an agent:

```bash
xhs status --json-output | jq '.data.authenticated'
xhs search "AI" --json-output | jq '.data'
xhs like 1 --json-output               # mutating commands return structured results too
```

```json
{ "ok": true,  "schema_version": "1", "data": ... }
{ "ok": false, "schema_version": "1", "error": { "code": "mcp_error", "message": "..." } }
```

Failures exit with code 1. `error.code` is a fixed set (`not_authenticated`, `invalid_argument`, `mcp_error`, `cdp_error`, `action_failed`, …). Full contract in [SCHEMA.md](./SCHEMA.md); usage as an agent skill in [SKILL.md](./SKILL.md).

## REST API

```bash
pip install 'redbook-cli[api]'
xhs api start --port 8080              # Swagger UI at http://127.0.0.1:8080/docs
```

Endpoints under `/api/v1`: `login/status` · `login/qrcode` · `search` · `publish` · `feeds/detail` · `feeds/list` · `feeds/like` · `feeds/favorite` · `feeds/comment` · `feeds/comment/reply` · `user/me` · `user/profile` · `analytics` · `notifications` · `/health`.

## Docker

The image layers the Python CLI and Chrome on top of the upstream `xpzouying/xiaohongshu-mcp` image, so MCP runs on Linux amd64 without installing Go or a binary:

```bash
docker compose up -d                                  # Build + start (MCP :18060, CDP :9222)
docker compose exec cli xhs login                     # QR login
docker compose exec cli xhs search "美食"
docker compose exec cli xhs publish -t "标题" -c "正文" -i /app/data/images/photo.jpg
docker compose logs -f                                # Logs
docker compose down                                   # Stop
```

Persistent data lives in `./docker/data/` (`cookies/` for login state, `images/` for media to publish). Details in [docker/README.md](./docker/README.md).

## Configuration

| Path | Purpose |
|------|---------|
| `~/.xhs/config.json` | Global config |
| `~/.xhs/index_cache.json` | Short-index cache from the last search |

Defaults (`xhs config show`):

```json
{
  "mcp":     { "host": "127.0.0.1", "port": 18060, "proxy": "", "auto_start": true },
  "cdp":     { "host": "127.0.0.1", "port": 9222,  "headless": false },
  "default": { "account": "default", "engine": "auto", "output": "table" }
}
```

```bash
xhs config set mcp.proxy http://127.0.0.1:7897   # Proxy for MCP
xhs config set default.engine cdp                # Force engine: auto | mcp | cdp
xhs config set cdp.headless true                 # Headless Chrome for CDP
xhs config get mcp.port
xhs config reset
```

## Architecture

| Engine | Used for | Technology |
|--------|----------|------------|
| **MCP Server** | Search, publish, like, favorite, comment, reply, profile, feeds | Go binary (upstream [xiaohongshu-mcp](https://github.com/xpzouying/xiaohongshu-mcp)), JSON-RPC over HTTP |
| **CDP Scripts** | Analytics, notifications, multi-account, fallback for search/like/comment/publish | Python + Chrome DevTools Protocol |

```mermaid
flowchart LR
    CLI[xhs command] --> MCP[MCP Server<br/>Go · :18060]
    CLI --> CDP[CDP Scripts<br/>Chrome · :9222]
    MCP -->|search / publish / interact| XHS[xiaohongshu.com]
    CDP -->|analytics / notifications| XHS
    MCP -.->|unavailable → fallback| CDP
    API[xhs api · FastAPI] --> CLI
```

Engine selection is automatic: MCP when its server is running, otherwise CDP. Override with `--engine` or `default.engine`.

## Platform Support

| Component | macOS ARM64 | macOS x86 | Linux amd64 | Windows amd64 |
|-----------|:-----------:|:---------:|:-----------:|:-------------:|
| **xhs CLI** | ✅ | ✅ | ✅ | ✅ |
| MCP Server (auto-install binary) | ✅ | ❌ | ✅ | ✅ |
| MCP Server (Docker) | ✅ | ✅ | ✅ | ✅ |
| CDP Scripts | ✅ | ✅ | ✅ | ✅ |

Binaries come from upstream releases; macOS x86 has no upstream build — use Docker or CDP-only mode there. WSL is supported with extended timeouts.

## Development

```bash
git clone https://github.com/Youhai020616/xiaohongshu.git && cd xiaohongshu
python3 -m venv .venv && source .venv/bin/activate
pip install -e . && pip install pytest ruff
ruff check src/ tests/
pytest tests/ -v
```

CI runs lint and tests on Python 3.10 / 3.12.

## Documentation

- [README.md](./README.md) — 中文说明
- [SCHEMA.md](./SCHEMA.md) — structured output contract
- [SKILL.md](./SKILL.md) — usage as an AI agent skill
- [docker/README.md](./docker/README.md) — Docker deployment

## Disclaimer

This project drives the Xiaohongshu web UI through an MCP server and Chrome automation. It is in **Alpha** and intended for learning and research. Selectors and APIs may break when the platform changes; automated actions carry account-risk. Follow Xiaohongshu's terms of service; use at your own risk.

## License

[MIT](./LICENSE)

## 🔗 Ecosystem

| Project | Description |
|---------|-------------|
| [AgentMind](https://github.com/Youhai020616/Agentmind) | Self-learning memory system for AI agents |
| [stealth-cli](https://github.com/Youhai020616/stealth-cli) | Anti-detection browser CLI powered by Camoufox |
| [stealth-x](https://github.com/Youhai020616/stealth-x) | Stealth X/Twitter automation |
| [dy-cli](https://github.com/Youhai020616/douyin) | Douyin/TikTok CLI |
| [Freepost](https://freepost.io/channels/xiaohongshu) | AI social media publishing workbench across 22 Chinese & global platforms |
| [freepost-agent](https://github.com/Youhai020616/freepost-agent) | Official Freepost CLI, remote MCP server (13 core / 29 Pro tools) & Agent Skill |

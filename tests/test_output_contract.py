"""stdout/stderr 输出契约测试：stdout 只承载数据，错误在 --json-output 下走信封。"""
from __future__ import annotations

import json
import os

import pytest
from click.testing import CliRunner

from xhs_cli.engines.mcp_client import MCPClient
from xhs_cli.main import cli
from xhs_cli.utils import config, index_cache
from xhs_cli.utils.envelope import ERROR_CODES

runner = CliRunner()


@pytest.fixture(autouse=True)
def isolated_env(tmp_path, monkeypatch):
    """~/.xhs 指向临时目录；MCP 视为未运行，避免任何网络访问。"""
    cfg_dir = str(tmp_path / ".xhs")
    monkeypatch.setattr(config, "CONFIG_DIR", cfg_dir)
    monkeypatch.setattr(config, "CONFIG_FILE", os.path.join(cfg_dir, "config.json"))
    monkeypatch.setattr(index_cache, "INDEX_FILE", os.path.join(cfg_dir, "index_cache.json"))
    monkeypatch.setattr(MCPClient, "is_running", staticmethod(lambda host=None, port=None: False))
    return cfg_dir


def _parse_stdout(result) -> dict:
    """stdout 必须是且仅是一个 JSON 文档。"""
    return json.loads(result.stdout)


class TestErrorEnvelope:
    def test_json_mode_emits_error_envelope_on_stdout(self):
        # publish 参数校验在任何引擎调用之前触发
        result = runner.invoke(cli, ["publish", "-t", "x", "-c", "y", "--json-output"])
        assert result.exit_code == 1
        env = _parse_stdout(result)
        assert env["ok"] is False
        assert env["schema_version"] == "1"
        assert env["error"]["code"] == "invalid_argument"
        assert env["error"]["code"] in ERROR_CODES
        assert "--images" in env["error"]["message"]

    def test_tty_mode_prints_to_stderr_only(self):
        result = runner.invoke(cli, ["publish", "-t", "x", "-c", "y"])
        assert result.exit_code == 1
        assert result.stdout == ""
        assert "✗" in result.stderr
        assert "--images" in result.stderr

    def test_hints_folded_into_json_message_without_markup(self):
        result = runner.invoke(cli, ["feeds", "--json-output"])
        assert result.exit_code == 1
        env = _parse_stdout(result)
        assert env["error"]["code"] == "mcp_error"
        assert "xhs server start" in env["error"]["message"]
        assert "[bold]" not in env["error"]["message"]

    def test_hints_printed_as_info_lines_in_tty(self):
        result = runner.invoke(cli, ["feeds"])
        assert result.exit_code == 1
        assert result.stdout == ""
        assert "✗ MCP 服务未运行" in result.stderr
        assert "xhs server start" in result.stderr

    def test_short_index_without_cache(self):
        result = runner.invoke(cli, ["like", "1", "--json-output"])
        assert result.exit_code == 1
        env = _parse_stdout(result)
        assert env["error"]["code"] == "invalid_argument"

    def test_config_get_missing_key(self):
        result = runner.invoke(cli, ["config", "get", "no.such.key"])
        assert result.exit_code == 1
        assert result.stdout == ""
        assert "配置项不存在" in result.stderr


class TestSuccessEnvelope:
    def test_publish_dry_run_json(self, tmp_path):
        img = tmp_path / "a.jpg"
        img.write_bytes(b"\xff\xd8")
        result = runner.invoke(
            cli,
            ["publish", "-t", "标题", "-c", "正文", "-i", str(img), "--tags", "AI", "--dry-run", "--json-output"],
        )
        assert result.exit_code == 0, result.output
        env = _parse_stdout(result)
        assert env["ok"] is True
        assert env["data"]["dry_run"] is True
        assert env["data"]["title"] == "标题"
        assert env["data"]["tags"] == ["AI"]
        assert env["data"]["images"] == [str(img)]

    def test_server_status_json_not_running(self):
        result = runner.invoke(cli, ["server", "status", "--json-output"])
        assert result.exit_code == 0, result.output
        env = _parse_stdout(result)
        assert env["data"]["running"] is False
        assert env["data"]["mode"] is None
        assert env["data"]["port"] == 18060

    def test_status_json_shape(self, monkeypatch):
        from xhs_cli.commands import auth

        class FakeCDP:
            def __init__(self, **_):
                pass

            def check_login(self):
                return False

        monkeypatch.setattr(auth, "CDPClient", FakeCDP)
        result = runner.invoke(cli, ["status", "--json-output"])
        assert result.exit_code == 0, result.output
        env = _parse_stdout(result)
        assert env["data"]["authenticated"] is False
        assert env["data"]["mcp"] == {"running": False, "authenticated": False}
        assert env["data"]["cdp"] == {"available": True, "authenticated": False}

    def test_search_mcp_json_output_populates_index_cache(self, monkeypatch):
        from xhs_cli.commands import search as search_cmd

        class FakeMCP:
            def __init__(self, **_):
                pass

            def search(self, keyword, filters=None):
                return {
                    "feeds": [
                        {
                            "id": "note_mcp_1",
                            "xsecToken": "tok_mcp_1",
                            "noteCard": {"displayTitle": f"{keyword} 笔记", "user": {"nickname": "alice"}},
                        }
                    ]
                }

        monkeypatch.setattr(search_cmd, "MCPClient", FakeMCP)
        result = runner.invoke(cli, ["search", "AI", "--engine", "mcp", "--json-output"])
        assert result.exit_code == 0, result.output
        env = _parse_stdout(result)
        assert env["ok"] is True
        assert env["data"]["feeds"][0]["id"] == "note_mcp_1"
        cached = index_cache.get_by_index(1)
        assert cached is not None
        assert cached["note_id"] == "note_mcp_1"
        assert cached["xsec_token"] == "tok_mcp_1"

    def test_search_cdp_json_output_populates_index_cache(self, monkeypatch):
        from xhs_cli.commands import search as search_cmd

        class FakeCDP:
            def __init__(self, **_):
                pass

            def search(self, **_):
                return {
                    "feeds": [
                        {
                            "id": "note_cdp_1",
                            "xsecToken": "tok_cdp_1",
                            "noteCard": {"displayTitle": "CDP 笔记", "user": {"nickname": "bob"}},
                        }
                    ],
                    "recommended_keywords": ["AI 工具"],
                }

        monkeypatch.setattr(search_cmd, "CDPClient", FakeCDP)
        result = runner.invoke(cli, ["search", "AI", "--engine", "cdp", "--json-output"])
        assert result.exit_code == 0, result.output
        env = _parse_stdout(result)
        assert env["ok"] is True
        assert env["data"]["feeds"][0]["id"] == "note_cdp_1"
        cached = index_cache.get_by_index(1)
        assert cached is not None
        assert cached["note_id"] == "note_cdp_1"
        assert cached["xsec_token"] == "tok_cdp_1"


class TestStderrForProgress:
    def test_info_goes_to_stderr(self):
        result = runner.invoke(cli, ["logout", "--engine", "cdp"])
        assert result.exit_code == 0
        assert result.stdout == ""
        assert "CDP 登录态" in result.stderr


class TestJsonOutputCoverage:
    """账号态 / 变更类命令也应提供 --json-output。"""

    @pytest.mark.parametrize(
        "args",
        [
            ["status"],
            ["logout"],
            ["publish"],
            ["like"],
            ["favorite"],
            ["comment"],
            ["reply"],
            ["detail"],
            ["me"],
            ["account", "list"],
            ["server", "status"],
        ],
    )
    def test_has_json_output_flag(self, args):
        result = runner.invoke(cli, [*args, "--help"])
        assert result.exit_code == 0
        assert "--json-output" in result.output, f"{' '.join(args)} lacks --json-output"

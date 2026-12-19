"""The offline CLI check: how a result is read, and that its environment cannot reach out."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import agent_eval_cli_check as cli  # noqa: E402


def test_only_a_blocked_connection_counts_as_accepted():
    blocked = json.dumps({"is_error": True, "result": "API Error: Unable to connect to API"})
    assert cli.verdict(1, blocked) == "accepted"
    assert cli.verdict(1, "") == "rejected"  # the second live run's failure: no envelope
    assert cli.verdict(0, json.dumps({"is_error": False, "result": "{}"})) == "unexpected"
    assert cli.verdict(1, json.dumps({"is_error": True, "result": "usage limit"})) == "unexpected"


def test_the_check_environment_has_no_usable_network_or_keys(monkeypatch):
    monkeypatch.setenv("NO_PROXY", "*")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "DUMMY_NOT_REAL")
    monkeypatch.setenv("HTTPS_PROXY", "http://proxy.invalid:8080")
    env = cli.blocked_env()
    assert not any(n.upper().startswith("ANTHROPIC_") or n.upper() == "NO_PROXY" for n in env)
    assert {env[n] for n in ("HTTPS_PROXY", "https_proxy", "HTTP_PROXY", "ALL_PROXY")} == {cli.CLOSED}


def test_main_fails_if_any_command_is_rejected(monkeypatch, capsys):
    class Done:
        returncode, stdout = 1, ""
    monkeypatch.setattr(cli.investigators, "resolve_claude_executable", lambda: "claude")
    monkeypatch.setattr(cli.subprocess, "run", lambda *_a, **_k: Done())
    assert cli.main() == 1
    assert capsys.readouterr().out.count("rejected") == 4

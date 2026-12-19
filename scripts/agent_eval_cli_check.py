"""Check that the installed Claude CLI accepts every live command, without any AI call.

    uv run --locked python scripts/agent_eval_cli_check.py

Each real command runs with every network route pointed at a closed local port, so no request
can leave this machine. A command the CLI accepts fails later with a connection error inside
its JSON envelope. A command it rejects (for example an unsupported schema keyword, as in the
second live run) exits with no envelope. Exit 0 means all were accepted. This does not show
that the model service accepts them or that answers will be good.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sentinel import investigators  # noqa: E402
from sentinel.agents import adapters  # noqa: E402

CLOSED = "http://127.0.0.1:9"  # discard port: nothing listens


def blocked_env() -> dict[str, str]:
    """The live environment without host-application settings, and with no usable network."""
    env = {name: value for name, value in investigators.subscription_env().items()
           if not name.upper().startswith("CLAUDE")
           and name.upper() not in ("NO_PROXY", "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY")}
    for name in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY"):
        env[name] = env[name.lower()] = CLOSED
    return {**env, "CLAUDE_CODE_MAX_RETRIES": "0"}


def verdict(returncode: int, stdout: str) -> str:
    """accepted: the CLI took the command and only the blocked connection failed."""
    try:
        envelope = json.loads(stdout)
    except ValueError:
        return "rejected"
    if not isinstance(envelope, dict) or returncode == 0 or not envelope.get("is_error"):
        return "unexpected"  # an answer without a network would mean the block failed
    return "accepted" if "connect" in str(envelope.get("result", "")).lower() else "unexpected"


def main() -> int:
    executable = investigators.resolve_claude_executable()
    if executable is None:
        print("no Claude CLI found")
        return 2
    agents = {"single": investigators.ClaudeCliInvestigator(),
              **{role: adapters.ClaudeCliRoleAdapter(role) for role in adapters.OUTPUT_MODELS}}
    results = []
    for name, agent in agents.items():
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as cwd:
            try:
                done = subprocess.run(agent.command(executable), input="{}", cwd=cwd,
                                      capture_output=True, text=True, encoding="utf-8",
                                      timeout=60, env=blocked_env())
                result = verdict(done.returncode, done.stdout)
            except subprocess.TimeoutExpired:
                result = "unexpected"
        results.append(result)
        print(f"{name} ({agent.config.version}): {result}")
    return 0 if set(results) == {"accepted"} else 1


if __name__ == "__main__":
    raise SystemExit(main())

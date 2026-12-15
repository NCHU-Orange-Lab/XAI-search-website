"""Read Codex quota from the signed-in CLI without starting a model turn."""

import json
import os
import shutil
import subprocess
import threading


def _minimum(result: dict) -> float:
    limits = (result.get("rateLimitsByLimitId") or {}).get("codex")
    if limits is None:
        limits = result.get("rateLimits")
    if not isinstance(limits, dict) or limits.get("limitId") != "codex":
        raise RuntimeError("Codex limits unavailable")
    values = []
    for name in ("primary", "secondary"):
        if name not in limits:
            raise RuntimeError(f"Missing Codex {name} quota")
        window = limits[name]
        if window is None:  # The CLI explicitly reports an inapplicable window.
            continue
        used = window.get("usedPercent") if isinstance(window, dict) else None
        if type(used) not in (int, float) or not 0 <= used <= 100:
            raise RuntimeError(f"Invalid Codex {name} quota")
        values.append(100.0 - used)
    if not values:
        raise RuntimeError("No Codex quota windows")
    return min(values)


def _request(proc, method, request_id=None, params=None):
    message = {"method": method}
    if request_id is not None:
        message.update(id=request_id, params=params)
    proc.stdin.write(json.dumps(message) + "\n")
    proc.stdin.flush()
    if request_id is None:
        return
    for line in proc.stdout:
        reply = json.loads(line)
        if reply.get("id") == request_id and "method" not in reply:
            if "error" in reply or not isinstance(reply.get("result"), dict):
                raise RuntimeError(f"Codex {method} failed")
            return reply["result"]
    raise RuntimeError("Codex app-server disconnected or timed out")


def remaining() -> float:
    """Return the lowest remaining percentage across active Codex windows."""
    exe = shutil.which("codex.exe" if os.name == "nt" else "codex")
    if not exe:
        raise RuntimeError("Codex CLI unavailable")
    with subprocess.Popen(
        [exe, "app-server", "--listen", "stdio://"],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        encoding="utf-8", creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    ) as proc:
        timer = threading.Timer(30, proc.kill)
        timer.start()
        try:
            _request(proc, "initialize", 1, {
                "clientInfo": {"name": "backfill_quota", "version": "1.0"},
            })
            _request(proc, "initialized")
            return _minimum(_request(proc, "account/rateLimits/read", 2))
        finally:
            timer.cancel()
            timer.join()
            try:
                proc.stdin.close()
                proc.wait(timeout=2)
            except (OSError, subprocess.TimeoutExpired):
                proc.kill()


if __name__ == "__main__":
    try:
        print(f"Codex remaining: {remaining():g}%")
    except Exception:
        raise SystemExit("Codex quota unavailable") from None

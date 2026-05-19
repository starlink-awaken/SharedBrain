from __future__ import annotations

#!/usr/bin/env python3
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Run Fault Stress Checks ≡ Module
# 内涵 ≝ {Run, Fault, Stress, Checks}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, RunFaultStressChecks)}
# 功能 ⊢ {Run_Fault, Fault_Stress, Stress_Init}
# =============================================================================


import json
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path


@dataclass
class ScenarioResult:
    name: str
    status: str
    detail: str


class FaultStressRunner:
    def __init__(self, repo_root: Path) -> None:
        self.repo_root = repo_root
        self.sandbox_root = repo_root / ".runtime" / "fault_stress"
        self.sandbox_root.mkdir(parents=True, exist_ok=True)
        self.results: list[ScenarioResult] = []

    def run(self) -> int:
        self._record(self._scenario_port_conflict())
        self._record(self._scenario_clean_boot_db_recovery())
        self._record(self._scenario_daemon_restart_stability())

        failed = [r for r in self.results if r.status == "FAIL"]
        summary = {
            "results": [r.__dict__ for r in self.results],
            "summary": {
                "total": len(self.results),
                "passed": len(self.results) - len(failed),
                "failed": len(failed),
            },
        }
        print(json.dumps(summary, indent=2, ensure_ascii=False))
        return 1 if failed else 0

    def _record(self, result: ScenarioResult) -> None:
        self.results.append(result)

    def _base_env(self, bos_root: Path, api_port: int, health_port: int, mcp_port: int) -> dict[str, str]:
        env = dict(**os.environ)
        env["PYTHONPATH"] = str(self.repo_root)
        env["TERM"] = "dumb"
        env["BOS_NON_INTERACTIVE"] = "1"
        env["BOS_ROOT"] = str(bos_root)
        env["BOS_API_PORT"] = str(api_port)
        env["BOS_HEALTH_PORT"] = str(health_port)
        env["BOS_MCP_PORT"] = str(mcp_port)
        env["BOS_DAEMON_URL"] = f"http://127.0.0.1:{api_port}"
        return env

    def _run_cmd(self, env: dict[str, str], *args: str, timeout: int = 90) -> subprocess.CompletedProcess[str]:
        cmd = [sys.executable, "-m", "bin.bos_cli.main", *args]
        return subprocess.run(
            cmd,
            cwd=str(self.repo_root),
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout,
        )

    def _run_clean_boot(self, env: dict[str, str], timeout: int = 60) -> subprocess.CompletedProcess[str]:
        cmd = [sys.executable, "bin/ops/clean_boot.py"]
        return subprocess.run(
            cmd,
            cwd=str(self.repo_root),
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout,
        )

    @staticmethod
    def _pick_free_port() -> int:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.bind(("127.0.0.1", 0))
            return int(sock.getsockname()[1])

    @staticmethod
    def _wait_for_http_health(port: int, timeout_s: float = 15.0) -> tuple[bool, str]:
        deadline = time.time() + timeout_s
        url = f"http://127.0.0.1:{port}/health"
        last_err = ""
        while time.time() < deadline:
            try:
                with urllib.request.urlopen(url, timeout=1.0) as response:
                    payload = json.loads(response.read().decode("utf-8"))
                    return True, json.dumps(payload, ensure_ascii=False)
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
                last_err = str(exc)
                time.sleep(0.3)
        return False, last_err or "health timeout"

    def _scenario_port_conflict(self) -> ScenarioResult:
        name = "端口占用 => daemon 启动失败语义"
        sandbox = self.sandbox_root / f"port-conflict-{int(time.time() * 1000)}"
        sandbox.mkdir(parents=True, exist_ok=True)
        api_port = self._pick_free_port()
        health_port = self._pick_free_port()
        mcp_port = self._pick_free_port()
        env = self._base_env(sandbox, api_port, health_port, mcp_port)

        occupied = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        occupied.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        occupied.bind(("127.0.0.1", api_port))
        occupied.listen(1)

        try:
            result = self._run_cmd(env, "daemon", "start")
            output = f"{result.stdout}\n{result.stderr}".strip()
            lowered = output.lower()
            is_port_error = "already in use" in lowered and "port" in lowered
            if is_port_error:
                return ScenarioResult(name=name, status="PASS", detail=output[:500])
            return ScenarioResult(
                name=name,
                status="FAIL",
                detail=f"unexpected response(rc={result.returncode}): {output[:500]}",
            )
        except (OSError, subprocess.SubprocessError) as exc:
            return ScenarioResult(name=name, status="FAIL", detail=f"command error: {exc}")
        finally:
            occupied.close()
            self._safe_rmtree(sandbox)

    def _scenario_clean_boot_db_recovery(self) -> ScenarioResult:
        name = "DB 缺失( clean_boot ) => 初始化与 health 语义"
        sandbox = self.sandbox_root / f"clean-boot-{int(time.time() * 1000)}"
        sandbox.mkdir(parents=True, exist_ok=True)
        api_port = self._pick_free_port()
        health_port = self._pick_free_port()
        mcp_port = self._pick_free_port()
        env = self._base_env(sandbox, api_port, health_port, mcp_port)
        discovery_db = sandbox / "data" / "db" / "core" / "discovery.db"

        try:
            clean = self._run_clean_boot(env)
            if clean.returncode != 0:
                return ScenarioResult(
                    name=name,
                    status="FAIL",
                    detail=f"clean_boot failed rc={clean.returncode}: {(clean.stdout + clean.stderr)[:500]}",
                )

            pre_missing = not discovery_db.exists()
            start = self._run_cmd(env, "daemon", "start")
            if start.returncode != 0:
                return ScenarioResult(
                    name=name,
                    status="FAIL",
                    detail=f"daemon start failed: {(start.stdout + start.stderr)[:500]}",
                )

            db_healthy = False
            observed_status = ""
            deadline = time.time() + 35.0
            while time.time() < deadline:
                ok, payload_or_err = self._wait_for_http_health(api_port, timeout_s=1.5)
                if ok:
                    try:
                        payload = json.loads(payload_or_err)
                        db_status = (
                            payload.get("components", {}).get("database", {}).get("status", "unknown")
                        )
                        overall = payload.get("status", "unknown")
                        observed_status = f"overall={overall}, database={db_status}"
                        if db_status == "healthy":
                            db_healthy = True
                            break
                    except json.JSONDecodeError:
                        observed_status = "health json decode failed"
                else:
                    observed_status = payload_or_err
                time.sleep(0.5)

            if db_healthy and discovery_db.exists():
                return ScenarioResult(
                    name=name,
                    status="PASS",
                    detail=f"pre_missing={pre_missing}, post_db_exists=True, {observed_status}",
                )
            return ScenarioResult(
                name=name,
                status="FAIL",
                detail=(
                    f"DB did not recover after clean_boot; pre_missing={pre_missing}, "
                    f"db_exists={discovery_db.exists()}, observed={observed_status}"
                ),
            )
        except (OSError, subprocess.SubprocessError) as exc:
            return ScenarioResult(name=name, status="FAIL", detail=f"command error: {exc}")
        finally:
            self._run_cmd(env, "daemon", "stop", timeout=30)
            self._safe_rmtree(sandbox)

    def _scenario_daemon_restart_stability(self) -> ScenarioResult:
        name = "daemon stop/start 重启稳定性"
        sandbox = self.sandbox_root / f"daemon-restart-{int(time.time() * 1000)}"
        sandbox.mkdir(parents=True, exist_ok=True)
        api_port = self._pick_free_port()
        health_port = self._pick_free_port()
        mcp_port = self._pick_free_port()
        env = self._base_env(sandbox, api_port, health_port, mcp_port)

        try:
            start1 = self._run_cmd(env, "daemon", "start")
            if start1.returncode != 0:
                return ScenarioResult(
                    name=name,
                    status="FAIL",
                    detail=f"first start failed: {(start1.stdout + start1.stderr)[:500]}",
                )
            h1_ok, h1_detail = self._wait_for_http_health(api_port, timeout_s=12.0)
            if not h1_ok:
                return ScenarioResult(name=name, status="FAIL", detail=f"first health failed: {h1_detail}")

            stop = self._run_cmd(env, "daemon", "stop", timeout=30)
            if stop.returncode != 0:
                return ScenarioResult(
                    name=name,
                    status="FAIL",
                    detail=f"stop failed: {(stop.stdout + stop.stderr)[:500]}",
                )

            off_ok = self._daemon_offline(api_port, timeout_s=10.0)
            if not off_ok:
                return ScenarioResult(name=name, status="FAIL", detail="daemon still reachable after stop")

            start2 = self._run_cmd(env, "daemon", "start")
            if start2.returncode != 0:
                return ScenarioResult(
                    name=name,
                    status="FAIL",
                    detail=f"second start failed: {(start2.stdout + start2.stderr)[:500]}",
                )
            h2_ok, h2_detail = self._wait_for_http_health(api_port, timeout_s=12.0)
            if not h2_ok:
                return ScenarioResult(name=name, status="FAIL", detail=f"second health failed: {h2_detail}")

            return ScenarioResult(name=name, status="PASS", detail="start→stop→start health checks all passed")
        except (OSError, subprocess.SubprocessError, json.JSONDecodeError) as exc:
            return ScenarioResult(name=name, status="FAIL", detail=f"command error: {exc}")
        finally:
            self._run_cmd(env, "daemon", "stop", timeout=30)
            self._safe_rmtree(sandbox)

    @staticmethod
    def _daemon_offline(port: int, timeout_s: float) -> bool:
        deadline = time.time() + timeout_s
        url = f"http://127.0.0.1:{port}/health"
        while time.time() < deadline:
            try:
                with urllib.request.urlopen(url, timeout=0.8):
                    time.sleep(0.25)
            except (urllib.error.URLError, TimeoutError, OSError):
                return True
        return False

    @staticmethod
    def _safe_rmtree(path: Path) -> None:
        try:
            if path.exists():
                shutil.rmtree(path)
        except OSError:
            pass


def main() -> int:
    repo_root = Path(__file__).resolve().parents[1]
    runner = FaultStressRunner(repo_root=repo_root)
    return runner.run()


if __name__ == "__main__":
    raise SystemExit(main())

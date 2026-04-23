from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from app.agents.core.base_agent import BaseAgent

try:
    import paramiko  # type: ignore
except ImportError:  # pragma: no cover - optional dependency
    paramiko = None


@dataclass
class SSHPlan:
    host: str
    username: str
    service_name: str
    port: int = 22
    timeout_seconds: int = 10


class SSHAgent(BaseAgent):
    name = "ssh"

    def can_handle(self, context: dict) -> bool:
        return bool(context.get("host") and context.get("username") and context.get("service_name"))

    def plan(self, context: dict) -> dict:
        plan = SSHPlan(
            host=str(context["host"]),
            username=str(context["username"]),
            service_name=str(context["service_name"]),
            port=int(context.get("port") or 22),
            timeout_seconds=int(context.get("timeout_seconds") or 10),
        )
        return {
            "agent": self.name,
            "action": "restart_service",
            "risk": context.get("risk", "medium"),
            "approved": bool(context.get("approved", False)),
            "plan": asdict(plan),
        }

    def execute(self, plan: dict, *, password: str | None = None, key_filename: str | None = None) -> dict:
        if not plan.get("approved"):
            raise PermissionError("SSH action is not approved")

        plan_data = plan.get("plan") or {}
        host = str(plan_data.get("host") or "")
        username = str(plan_data.get("username") or "")
        service_name = str(plan_data.get("service_name") or "")
        port = int(plan_data.get("port") or 22)
        timeout_seconds = int(plan_data.get("timeout_seconds") or 10)

        if not host or not username or not service_name:
            raise ValueError("SSH plan is missing required fields")

        command = f"systemctl restart {service_name}"
        if paramiko is None:
            raise RuntimeError("paramiko is not installed; SSH execution is unavailable")

        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(
            hostname=host,
            port=port,
            username=username,
            password=password,
            key_filename=key_filename,
            timeout=timeout_seconds,
        )
        try:
            _, stdout, stderr = client.exec_command(command, timeout=timeout_seconds)
            exit_status = stdout.channel.recv_exit_status()
            output = stdout.read().decode("utf-8", errors="replace").strip()
            error_output = stderr.read().decode("utf-8", errors="replace").strip()
        finally:
            client.close()

        return {
            "host": host,
            "username": username,
            "service_name": service_name,
            "command": command,
            "exit_status": exit_status,
            "stdout": output,
            "stderr": error_output,
            "success": exit_status == 0,
        }

    def verify(self, result: dict) -> bool:
        return bool(result.get("success")) and int(result.get("exit_status", 1)) == 0

    def process(self, event: dict) -> dict:
        payload = event.get("payload", {}) if isinstance(event, dict) else {}
        if not self.can_handle(payload):
            return {"status": "skipped", "reason": "missing ssh context"}

        plan = self.plan(payload)
        if not plan.get("approved"):
            return {"status": "blocked", "plan": plan}

        result = self.execute(
            plan,
            password=payload.get("password"),
            key_filename=payload.get("key_filename"),
        )
        verified = self.verify(result)
        return {
            "status": "completed" if verified else "failed",
            "plan": plan,
            "result": result,
            "verified": verified,
        }

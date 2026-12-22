"""Métricas agregadas y de solo lectura del entorno Linux del backend."""

import os
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock
from time import monotonic
from typing import Literal

from pydantic import BaseModel

PROC = Path("/proc")
_cpu_lock = Lock()
_cpu_sample: tuple[int, int, float] | None = None
_cpu_percent: float | None = None


class MemoryMetrics(BaseModel):
    total_bytes: int
    available_bytes: int


class TcpMetrics(BaseModel):
    listening: int
    established: int
    other: int
    includes_ipv6: bool


class SystemMetrics(BaseModel):
    measured_at: datetime
    environment: Literal["linux", "wsl"]
    deployment: Literal["development", "evaluation", "caddy", "backend"]
    cpu_percent: float | None
    memory: MemoryMetrics | None
    processes_visible: int | None
    backend_rss_bytes: int | None
    tcp: TcpMetrics | None


def read_proc(path: str) -> str:
    """Devuelve texto vacío cuando el recurso no está disponible en este entorno."""
    try:
        return (PROC / path).read_text(encoding="ascii", errors="replace")
    except OSError:
        return ""


def memory_values(path: str) -> dict[str, int]:
    values = {}
    for line in read_proc(path).splitlines():
        key, _, content = line.partition(":")
        fields = content.split()
        if len(fields) == 2 and fields[0].isdigit() and fields[1] == "kB":
            values[key] = int(fields[0]) * 1024
    return values


def cpu_percent() -> float | None:
    """Mide la diferencia entre muestras de CPU, sin bloquear la petición."""
    global _cpu_sample, _cpu_percent
    with _cpu_lock:
        now = monotonic()
        if _cpu_sample and now - _cpu_sample[2] < 1:
            return _cpu_percent
        label, *fields = read_proc("stat").partition("\n")[0].split() or [""]
        if label != "cpu" or len(fields) < 4 or not all(v.isdigit() for v in fields[:8]):
            return None
        ticks = [int(value) for value in fields[:8]]
        total = sum(ticks)
        idle = sum(ticks[3:5])
        _cpu_percent = None
        if _cpu_sample:
            previous_total, previous_idle, _ = _cpu_sample
            elapsed = total - previous_total
            if elapsed > 0:
                _cpu_percent = round(max(0, min(100, 100 * (elapsed - idle + previous_idle) / elapsed)), 1)
        _cpu_sample = (total, idle, now)
        return _cpu_percent


def tcp_metrics() -> TcpMetrics | None:
    """Cuenta sockets TCP visibles por estado y descarta sus direcciones."""
    ipv4 = read_proc("net/tcp")
    ipv6 = read_proc("net/tcp6")
    if not ipv4 and not ipv6:
        return None
    states = []
    for table in (ipv4, ipv6):
        for line in table.splitlines()[1:]:
            columns = line.split()
            if len(columns) >= 4:
                states.append(columns[3])
    return TcpMetrics(
        listening=states.count("0A"), established=states.count("01"),
        other=sum(state not in {"0A", "01"} for state in states),
        includes_ipv6=bool(ipv6),
    )


def collect_system_metrics() -> SystemMetrics:
    """No ejecuta comandos ni devuelve IP, nombres de procesos o argumentos."""
    mem = memory_values("meminfo")
    memory = None
    if "MemTotal" in mem and "MemAvailable" in mem:
        memory = MemoryMetrics(total_bytes=mem["MemTotal"], available_bytes=mem["MemAvailable"])
    try:
        processes = sum(path.name.isdecimal() for path in PROC.iterdir())
    except OSError:
        processes = None
    mode = os.getenv("KARMA_RUNTIME_MODE")
    if os.getenv("KARMA_SERVE_FRONTEND") == "1":
        deployment = "evaluation"
    elif mode == "development":
        deployment = "development"
    elif mode == "caddy":
        deployment = "caddy"
    else:
        deployment = "backend"
    return SystemMetrics(
        measured_at=datetime.now(timezone.utc),
        environment="wsl" if "microsoft" in read_proc("sys/kernel/osrelease").lower() else "linux",
        deployment=deployment,
        cpu_percent=cpu_percent(), memory=memory, processes_visible=processes,
        backend_rss_bytes=memory_values("self/status").get("VmRSS"),
        tcp=tcp_metrics(),
    )

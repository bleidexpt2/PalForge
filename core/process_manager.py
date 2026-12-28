"""
=============================================
PalForge
Palworld Server Manager

Arquivo: process_manager.py
Versão: 1.1.3
Autor: Bleidex Games & OpenAI
=============================================
"""

from pathlib import Path
import subprocess
import os
import time
from datetime import datetime


SERVER_PROCESS_NAMES = [
    "PalServer-Win64-Shipping-Cmd.exe",
    "PalServer.exe",
]


_PROCESS_START_TIME = None


def _run_command(command):
    return subprocess.run(
        command,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="ignore",
        shell=False,
    )


def _format_bytes(value):
    try:
        value = float(value)
    except Exception:
        return "--"

    gb = value / (1024 ** 3)

    if gb >= 1:
        return f"{gb:.2f} GB"

    mb = value / (1024 ** 2)
    return f"{mb:.0f} MB"


def _get_psutil():
    try:
        import psutil
        return psutil
    except Exception:
        return None


def encontrar_processo():
    psutil = _get_psutil()

    if not psutil:
        return None

    encontrados = []

    for proc in psutil.process_iter(["pid", "name", "create_time", "memory_info"]):
        try:
            nome = proc.info.get("name") or ""

            for esperado in SERVER_PROCESS_NAMES:
                if nome.lower() == esperado.lower():
                    encontrados.append(proc)
                    break
        except Exception:
            continue

    if not encontrados:
        return None

    for proc in encontrados:
        try:
            if proc.name().lower() == "palserver-win64-shipping-cmd.exe":
                return proc
        except Exception:
            pass

    encontrados.sort(
        key=lambda p: p.memory_info().rss if p.is_running() else 0,
        reverse=True,
    )

    return encontrados[0]


def listar_processos_palworld():
    proc = encontrar_processo()

    if not proc:
        return []

    try:
        return [f"{proc.name()} PID={proc.pid}"]
    except Exception:
        return ["PalServer"]

    result = _run_command(["ps", "aux"])
    linhas = []

    for linha in result.stdout.splitlines():
        if "palserver" in linha.lower():
            linhas.append(linha)

    return linhas


def processo_rodando():
    if encontrar_processo():
        return True

    return len(listar_processos_palworld()) > 0


def obter_status_processo():
    """
    Retorna status completo do servidor.
    Usa psutil quando disponível.
    """

    proc = encontrar_processo()

    if proc:
        try:
            create_time = datetime.fromtimestamp(proc.create_time())
            diff = datetime.now() - create_time
            total = int(diff.total_seconds())

            horas = total // 3600
            minutos = (total % 3600) // 60
            segundos = total % 60

            uptime = f"{horas:02d}:{minutos:02d}:{segundos:02d}"

            try:
                cpu = proc.cpu_percent(interval=0.1)
            except Exception:
                cpu = 0.0

            try:
                mem = proc.memory_info().rss
            except Exception:
                mem = 0

            return {
                "online": True,
                "pid": proc.pid,
                "processo": proc.name(),
                "cpu": f"{cpu:.1f}%",
                "ram": _format_bytes(mem),
                "uptime": uptime,
                "processos": [proc.name()],
                "psutil": True,
            }
        except Exception:
            pass

    linhas = listar_processos_palworld()
    online = len(linhas) > 0

    return {
        "online": online,
        "pid": "--",
        "processo": "PalServer" if online else "--",
        "cpu": "--",
        "ram": "--",
        "uptime": obter_uptime_formatado() if online else "00:00:00",
        "processos": linhas,
        "psutil": False,
    }


def iniciar_servidor(pasta_servidor, argumentos_extra=None):
    """
    Inicia o servidor usando PalServer.exe.
    """

    global _PROCESS_START_TIME

    pasta_servidor = Path(pasta_servidor)
    exe = pasta_servidor / "PalServer.exe"

    if not exe.exists():
        raise FileNotFoundError(f"PalServer.exe não encontrado em:\n{exe}")

    if processo_rodando():
        return True

    args = [str(exe)]

    if argumentos_extra:
        args.extend(argumentos_extra)

    subprocess.Popen(
        args,
        cwd=str(pasta_servidor),
        creationflags=subprocess.CREATE_NEW_CONSOLE if hasattr(subprocess, "CREATE_NEW_CONSOLE") else 0,
    )

    _PROCESS_START_TIME = datetime.now()

    time.sleep(2)

    return True


def parar_servidor():
    """
    Para o servidor matando os processos conhecidos.
    Futuramente será substituído por RCON shutdown.
    """

    global _PROCESS_START_TIME

    if os.name == "nt":
        encontrou = False

        for name in SERVER_PROCESS_NAMES:
            result = subprocess.run(
                ["taskkill", "/IM", name, "/F"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="ignore",
            )

            if result.returncode == 0:
                encontrou = True

        if encontrou:
            _PROCESS_START_TIME = None

        return encontrou

    subprocess.run(["pkill", "-f", "PalServer"], capture_output=True)
    _PROCESS_START_TIME = None
    return True


def reiniciar_servidor(pasta_servidor, argumentos_extra=None):
    parar_servidor()
    time.sleep(3)
    iniciar_servidor(pasta_servidor, argumentos_extra=argumentos_extra)
    return True


def obter_uptime_formatado():
    if not _PROCESS_START_TIME:
        return "00:00:00"

    diff = datetime.now() - _PROCESS_START_TIME
    total = int(diff.total_seconds())

    horas = total // 3600
    minutos = (total % 3600) // 60
    segundos = total % 60

    return f"{horas:02d}:{minutos:02d}:{segundos:02d}"

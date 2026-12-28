"""
=============================================
PalForge
Palworld Server Manager

Arquivo: steamcmd_manager.py
Versão: 1.1.0
Autor: Bleidex Games & OpenAI
=============================================
"""

from pathlib import Path
import subprocess
import urllib.request
import zipfile
import shutil


PALWORLD_SERVER_APP_ID = "2394010"

TOOLS_DIR = Path("tools")
STEAMCMD_DIR = TOOLS_DIR / "steamcmd"
STEAMCMD_EXE = STEAMCMD_DIR / "steamcmd.exe"
STEAMCMD_ZIP_URL = "https://steamcdn-a.akamaihd.net/client/installer/steamcmd.zip"


def steamcmd_existe():
    return STEAMCMD_EXE.exists()


def garantir_steamcmd(log_callback=None):
    STEAMCMD_DIR.mkdir(parents=True, exist_ok=True)

    if steamcmd_existe():
        if log_callback:
            log_callback("SteamCMD encontrado.")
        return STEAMCMD_EXE

    zip_path = TOOLS_DIR / "steamcmd.zip"

    if log_callback:
        log_callback("SteamCMD não encontrado. Baixando SteamCMD...")

    TOOLS_DIR.mkdir(parents=True, exist_ok=True)
    urllib.request.urlretrieve(STEAMCMD_ZIP_URL, zip_path)

    if log_callback:
        log_callback("Extraindo SteamCMD...")

    with zipfile.ZipFile(zip_path, "r") as zip_ref:
        zip_ref.extractall(STEAMCMD_DIR)

    try:
        zip_path.unlink()
    except Exception:
        pass

    if not STEAMCMD_EXE.exists():
        raise FileNotFoundError("Não foi possível preparar o SteamCMD.")

    if log_callback:
        log_callback("SteamCMD pronto.")

    return STEAMCMD_EXE


def executar_steamcmd(argumentos, log_callback=None):
    steamcmd = garantir_steamcmd(log_callback)
    comando = [str(steamcmd)] + argumentos

    if log_callback:
        log_callback("Executando:")
        log_callback(" ".join(comando))

    processo = subprocess.Popen(
        comando,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="ignore",
        creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0,
    )

    for linha in processo.stdout:
        if log_callback:
            log_callback(linha.rstrip())

    codigo = processo.wait()

    if codigo != 0:
        raise RuntimeError(f"SteamCMD terminou com erro. Código: {codigo}")

    return True


def instalar_ou_atualizar_servidor(pasta_destino, log_callback=None):
    pasta_destino = Path(pasta_destino)
    pasta_destino.mkdir(parents=True, exist_ok=True)

    argumentos = [
        "+force_install_dir", str(pasta_destino),
        "+login", "anonymous",
        "+app_update", PALWORLD_SERVER_APP_ID,
        "validate",
        "+quit",
    ]

    executar_steamcmd(argumentos, log_callback=log_callback)

    return pasta_destino


def verificar_instalacao(pasta_servidor):
    pasta_servidor = Path(pasta_servidor)

    checks = {
        "pasta_servidor": pasta_servidor.exists(),
        "palserver_exe": (pasta_servidor / "PalServer.exe").exists(),
        "pasta_pal": (pasta_servidor / "Pal").exists(),
        "pasta_config": (pasta_servidor / "Pal" / "Saved" / "Config").exists(),
        "ini_windows": (pasta_servidor / "Pal" / "Saved" / "Config" / "WindowsServer" / "PalWorldSettings.ini").exists(),
        "ini_linux": (pasta_servidor / "Pal" / "Saved" / "Config" / "LinuxServer" / "PalWorldSettings.ini").exists(),
    }

    checks["ini_encontrado"] = checks["ini_windows"] or checks["ini_linux"]

    return checks


def desinstalar_servidor(pasta_servidor, manter_saves=True, manter_configs=True, manter_backups=True):
    pasta_servidor = Path(pasta_servidor)

    if not pasta_servidor.exists():
        raise FileNotFoundError("Pasta do servidor não encontrada.")

    itens_preservados = []

    temp_preserve = pasta_servidor.parent / "_palforge_preserve_temp"
    if temp_preserve.exists():
        shutil.rmtree(temp_preserve)

    temp_preserve.mkdir(parents=True, exist_ok=True)

    saved_dir = pasta_servidor / "Pal" / "Saved"
    config_dir = pasta_servidor / "Pal" / "Saved" / "Config"
    backup_dir = Path("backups")

    if manter_saves and saved_dir.exists():
        destino = temp_preserve / "Saved"
        shutil.copytree(saved_dir, destino)
        itens_preservados.append(("Saved", destino))

    if manter_configs and config_dir.exists():
        destino = temp_preserve / "Config"
        if destino.exists():
            shutil.rmtree(destino)
        shutil.copytree(config_dir, destino)
        itens_preservados.append(("Config", destino))

    if manter_backups and backup_dir.exists():
        destino = temp_preserve / "PalForgeBackups"
        if destino.exists():
            shutil.rmtree(destino)
        shutil.copytree(backup_dir, destino)
        itens_preservados.append(("PalForgeBackups", destino))

    shutil.rmtree(pasta_servidor)
    pasta_servidor.mkdir(parents=True, exist_ok=True)

    for nome, origem in itens_preservados:
        if nome == "Saved":
            destino = pasta_servidor / "Pal" / "Saved"
        elif nome == "Config":
            destino = pasta_servidor / "Pal" / "Saved" / "Config"
        else:
            destino = backup_dir

        destino.parent.mkdir(parents=True, exist_ok=True)

        if destino.exists():
            shutil.rmtree(destino)

        shutil.copytree(origem, destino)

    shutil.rmtree(temp_preserve, ignore_errors=True)

    return True

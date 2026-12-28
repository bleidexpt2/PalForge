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

from core.paths import TOOLS_DIR


PALWORLD_SERVER_APP_ID = "2394010"

# O SteamCMD fecha com este código quando acabou de se atualizar (sempre
# acontece na primeira execução). Basta executar o comando de novo.
CODIGO_REINICIAR = 7
MAX_TENTATIVAS = 3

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

    return processo.wait()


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

    for tentativa in range(1, MAX_TENTATIVAS + 1):
        codigo = executar_steamcmd(argumentos, log_callback=log_callback)

        if codigo != CODIGO_REINICIAR or tentativa == MAX_TENTATIVAS:
            break

        if log_callback:
            log_callback("O SteamCMD precisou reiniciar. Continuando a instalação...")

    if codigo != 0:
        raise RuntimeError(
            f"O SteamCMD terminou com erro (código {codigo}).\n\n"
            "Confira a internet e o espaço em disco e tente novamente. "
            "Os detalhes estão no painel Atividade."
        )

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


def validar_pasta_desinstalacao(pasta_servidor):
    """
    Só aceita pastas que são comprovadamente um servidor Palworld.
    """

    pasta_servidor = Path(pasta_servidor)

    if not pasta_servidor.exists():
        raise FileNotFoundError("Pasta do servidor não encontrada.")

    if not (pasta_servidor / "PalServer.exe").is_file() or not (pasta_servidor / "Pal").is_dir():
        raise ValueError(
            "Esta pasta não é uma instalação válida do servidor Palworld "
            f"(PalServer.exe e pasta Pal não encontrados):\n{pasta_servidor}\n\n"
            "Nada foi apagado."
        )

    return pasta_servidor


def _remover(caminho):
    if caminho.is_dir():
        shutil.rmtree(caminho)
    else:
        caminho.unlink(missing_ok=True)


def desinstalar_servidor(pasta_servidor):
    """
    Remove somente os arquivos instalados pelo SteamCMD.

    Pal/Saved (mundo, jogadores e configurações) nunca é movido nem apagado,
    e arquivos desconhecidos na pasta do servidor são mantidos. Se a remoção
    falhar no meio, basta executar de novo.
    """

    pasta_servidor = validar_pasta_desinstalacao(pasta_servidor)

    for item in (pasta_servidor / "Pal").iterdir():
        if item.name.lower() != "saved":
            _remover(item)

    # A pasta pode ser uma biblioteca Steam com outros jogos: remove apenas
    # o que pertence ao servidor Palworld.
    steamapps = pasta_servidor / "steamapps"

    alvos = [
        pasta_servidor / "Engine",
        steamapps / f"appmanifest_{PALWORLD_SERVER_APP_ID}.acf",
        steamapps / "downloading" / PALWORLD_SERVER_APP_ID,
        pasta_servidor / "DefaultPalWorldSettings.ini",
    ]
    alvos.extend(pasta_servidor.glob("Manifest_*_Win64.txt"))

    for alvo in alvos:
        _remover(alvo)

    # Por último: enquanto ele existir, a desinstalação pode ser repetida.
    _remover(pasta_servidor / "PalServer.exe")

    return True

"""
PalForge - caminhos de dados do programa.

Programa instalado: %LOCALAPPDATA%\\PalForge (Program Files não permite
gravação sem administrador).
Rodando pelo código-fonte: pasta do projeto.
"""

import os
import shutil
import sys
from pathlib import Path


def _instalado():
    return bool(getattr(sys, "frozen", False))


def _raiz_dados():
    if not _instalado():
        return Path(__file__).resolve().parent.parent

    base = os.environ.get("LOCALAPPDATA")
    base = Path(base) if base else Path.home() / "AppData" / "Local"
    return base / "PalForge"


APP_DATA_DIR = _raiz_dados()

DATA_DIR = APP_DATA_DIR / "data"
BACKUP_DIR = APP_DATA_DIR / "backups"
LOG_DIR = APP_DATA_DIR / "logs"
TOOLS_DIR = APP_DATA_DIR / "tools"

# Imagens que acompanham o programa (somente leitura).
ASSETS_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent)) / "assets"


def migrar_dados_antigos(origem, destino):
    """
    Copia data/ e backups/ de versões antigas, que gravavam ao lado do .exe.
    Nunca sobrescreve arquivos existentes nem apaga os originais.
    """

    origem = Path(origem)
    destino = Path(destino)

    for nome in ("data", "backups"):
        pasta = origem / nome

        if not pasta.is_dir():
            continue

        for arquivo in pasta.iterdir():
            novo = destino / nome / arquivo.name

            if not arquivo.is_file() or novo.exists():
                continue

            try:
                novo.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(arquivo, novo)
            except OSError:
                # A migração é uma conveniência: não pode impedir a abertura.
                continue


if _instalado():
    migrar_dados_antigos(Path(sys.executable).resolve().parent, APP_DATA_DIR)

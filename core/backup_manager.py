"""
=============================================
PalForge
Palworld Server Manager

Arquivo: backup_manager.py
Versão: 0.2.0
Autor: Bleidex Games & OpenAI
=============================================
"""

from pathlib import Path
from datetime import datetime
import shutil

from core.paths import BACKUP_DIR
from core.preferences_manager import carregar_preferencias


def garantir_pasta_backup():
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    return BACKUP_DIR


def criar_backup_ini(ini_path):
    ini_path = Path(ini_path)

    if not ini_path.exists():
        raise FileNotFoundError("Arquivo INI não encontrado para backup.")

    garantir_pasta_backup()

    data = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    destino = BACKUP_DIR / f"PalWorldSettings_backup_{data}.ini"

    # Sem copiar a data do INI: a do backup é a de quando ele foi criado.
    shutil.copyfile(ini_path, destino)

    for antigo in listar_backups()[carregar_preferencias()["backup_limit"]:]:
        antigo.unlink(missing_ok=True)

    return destino


def listar_backups():
    garantir_pasta_backup()

    backups = list(BACKUP_DIR.glob("PalWorldSettings_backup_*.ini"))

    return sorted(
        backups,
        key=lambda arquivo: arquivo.name,  # O nome contém a data de criação.
        reverse=True
    )


def restaurar_backup(backup_path, destino_ini):
    backup_path = Path(backup_path)
    destino_ini = Path(destino_ini)

    if not backup_path.exists():
        raise FileNotFoundError("Backup não encontrado.")

    if not destino_ini.parent.exists():
        raise FileNotFoundError("Pasta do INI de destino não encontrada.")

    shutil.copy2(backup_path, destino_ini)

    return destino_ini


def excluir_backup(backup_path):
    backup_path = Path(backup_path)

    if not backup_path.exists():
        raise FileNotFoundError("Backup não encontrado.")

    backup_path.unlink()

    return True


def formatar_tamanho(arquivo):
    tamanho = Path(arquivo).stat().st_size

    if tamanho < 1024:
        return f"{tamanho} B"

    if tamanho < 1024 * 1024:
        return f"{tamanho / 1024:.1f} KB"

    return f"{tamanho / (1024 * 1024):.1f} MB"


def formatar_data(arquivo):
    timestamp = Path(arquivo).stat().st_mtime
    return datetime.fromtimestamp(timestamp).strftime("%d/%m/%Y %H:%M:%S")

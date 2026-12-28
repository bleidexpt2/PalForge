"""
PalForge - backup e restauração do mundo (Pal/Saved/SaveGames).
"""

import hashlib
import os
import re
import shutil
import zipfile
from datetime import datetime
from pathlib import Path, PurePosixPath

from core.paths import BACKUP_DIR


WORLD_BACKUP_DIR = BACKUP_DIR / "mundos"
RAIZ_ZIP = "SaveGames"
AUTOMATICO = "automatico"


def pasta_mundo(server_path):
    return Path(server_path) / "Pal" / "Saved" / RAIZ_ZIP


def tem_mundo(pasta):
    return pasta.is_dir() and any(pasta.rglob("Level.sav"))


def listar_backups_mundo():
    if not WORLD_BACKUP_DIR.is_dir():
        return []

    return sorted(
        WORLD_BACKUP_DIR.glob("*.zip"), key=lambda a: a.stat().st_mtime, reverse=True
    )


def _nome_servidor(server_path, unico=False):
    nome = re.sub(r"[^\w-]+", "_", Path(server_path).name) or "servidor"

    if unico:
        # Servidores diferentes podem estar em pastas com o mesmo nome.
        caminho = str(Path(server_path).resolve()).lower().encode("utf-8")
        nome += "-" + hashlib.sha256(caminho).hexdigest()[:6]

    return nome


def listar_automaticos(server_path):
    """Backups automáticos somente deste servidor, do mais novo ao mais antigo."""

    prefixo = f"{_nome_servidor(server_path, unico=True)}_{AUTOMATICO}_"
    return [a for a in listar_backups_mundo() if a.name.startswith(prefixo)]


def criar_backup_mundo(server_path, motivo="manual"):
    origem = pasta_mundo(server_path)

    if not tem_mundo(origem):
        raise FileNotFoundError(
            "Nenhum mundo salvo foi encontrado neste servidor.\n"
            "Inicie o servidor uma vez para criá-lo."
        )

    WORLD_BACKUP_DIR.mkdir(parents=True, exist_ok=True)

    nome = _nome_servidor(server_path, unico=motivo == AUTOMATICO)
    base = f"{nome}_{motivo}_{datetime.now():%Y-%m-%d_%H-%M-%S}"
    destino = WORLD_BACKUP_DIR / f"{base}.zip"
    contador = 2

    while destino.exists():
        destino = WORLD_BACKUP_DIR / f"{base}_{contador}.zip"
        contador += 1

    parcial = destino.with_suffix(".parcial")

    try:
        with zipfile.ZipFile(parcial, "w", zipfile.ZIP_DEFLATED, strict_timestamps=False) as pacote:
            for arquivo in sorted(origem.rglob("*")):
                if arquivo.is_file():
                    pacote.write(arquivo, PurePosixPath(RAIZ_ZIP, arquivo.relative_to(origem).as_posix()))

        _validar(parcial)
        os.replace(parcial, destino)
    finally:
        parcial.unlink(missing_ok=True)

    return destino


def _validar(caminho):
    try:
        with zipfile.ZipFile(caminho) as pacote:
            nomes = pacote.namelist()
            danificado = pacote.testzip()
    except zipfile.BadZipFile as erro:
        raise ValueError("O arquivo de backup está danificado.") from erro

    if danificado:
        raise ValueError(f"O backup está danificado: {danificado}")

    for nome in nomes:
        partes = PurePosixPath(nome).parts
        if not partes or partes[0] != RAIZ_ZIP or ".." in partes or "\\" in nome or ":" in nome:
            raise ValueError("Este arquivo não é um backup de mundo do PalForge.")

    if not any(PurePosixPath(nome).name == "Level.sav" for nome in nomes):
        raise ValueError("O backup não contém um mundo (Level.sav).")


def restaurar_backup_mundo(backup, server_path):
    """
    Troca o mundo atual pelo do backup. O servidor precisa estar parado.

    O mundo atual ganha um backup antes, e só sai do lugar depois que o novo
    foi extraído por inteiro. Retorna o backup de segurança (ou None).
    """

    from core.process_manager import processo_rodando

    if processo_rodando():
        raise RuntimeError("Pare o servidor antes de restaurar o mundo.")

    _validar(backup)

    atual = pasta_mundo(server_path)

    if not atual.parent.parent.is_dir():
        raise FileNotFoundError("Pasta do servidor não encontrada.")

    seguranca = criar_backup_mundo(server_path, "antes-de-restaurar") if tem_mundo(atual) else None

    marca = f"{datetime.now():%Y%m%d%H%M%S%f}"
    extraido = atual.parent / f"_palforge_novo_{marca}"
    anterior = atual.parent / f"_palforge_anterior_{marca}"

    try:
        with zipfile.ZipFile(backup) as pacote:
            pacote.extractall(extraido)

        if atual.exists():
            atual.rename(anterior)

        try:
            (extraido / RAIZ_ZIP).rename(atual)
        except OSError:
            if anterior.exists():
                anterior.rename(atual)
            raise
    finally:
        shutil.rmtree(extraido, ignore_errors=True)

    shutil.rmtree(anterior, ignore_errors=True)
    return seguranca


def mundo_ativo_ausente(server_path):
    """
    True se o servidor está configurado para abrir um mundo que não existe em
    SaveGames (ex.: backup de outro servidor). Nesse caso ele criaria um novo.
    """

    config = Path(server_path) / "Pal/Saved/Config/WindowsServer/GameUserSettings.ini"

    try:
        texto = config.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return False

    achado = re.search(r"^DedicatedServerName=(\w+)", texto, re.MULTILINE)
    return bool(achado) and not (pasta_mundo(server_path) / "0" / achado.group(1)).is_dir()

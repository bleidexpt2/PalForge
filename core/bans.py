"""
PalForge - lembra quem foi banido por aqui, para permitir desbanir depois.
"""

import json
from pathlib import Path

from core.paths import DATA_DIR


ARQUIVO = DATA_DIR / "banidos.json"


def _ler():
    try:
        dados = json.loads(ARQUIVO.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return dados if isinstance(dados, dict) else {}


def _gravar(dados):
    ARQUIVO.parent.mkdir(parents=True, exist_ok=True)
    ARQUIVO.write_text(json.dumps(dados, indent=4, ensure_ascii=False), encoding="utf-8")


def _chave(servidor):
    return str(Path(servidor)).lower()


def listar_banidos(servidor):
    """Retorna {id do usuário: nome}."""
    return dict(_ler().get(_chave(servidor), {}))


def registrar_ban(servidor, userid, nome):
    dados = _ler()
    dados.setdefault(_chave(servidor), {})[userid] = nome
    _gravar(dados)


def remover_ban(servidor, userid):
    dados = _ler()
    dados.get(_chave(servidor), {}).pop(userid, None)
    _gravar(dados)

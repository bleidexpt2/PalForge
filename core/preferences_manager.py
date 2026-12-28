"""
PalForge - preferências do usuário.
"""

import json

from core.paths import DATA_DIR


PREFERENCES_FILE = DATA_DIR / "preferences.json"

DEFAULT_PREFERENCES = {
    "auto_backup_before_save": True,
    "backup_limit": 30,
    "open_last_server": True,
    "world_backup_enabled": True,
    "world_backup_hours": 2,
    "world_backup_limit": 12,
}


def carregar_preferencias():
    """Lê as preferências, trocando valores ausentes ou inválidos pelo padrão."""

    try:
        dados = json.loads(PREFERENCES_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        dados = {}

    if not isinstance(dados, dict):
        dados = {}

    resultado = {}

    for chave, padrao in DEFAULT_PREFERENCES.items():
        valor = dados.get(chave, padrao)
        valido = type(valor) is type(padrao) and (type(valor) is bool or valor >= 1)
        resultado[chave] = valor if valido else padrao

    return resultado


def salvar_preferencias(dados):
    PREFERENCES_FILE.parent.mkdir(parents=True, exist_ok=True)
    PREFERENCES_FILE.write_text(
        json.dumps(dados, indent=4, ensure_ascii=False), encoding="utf-8"
    )


def resetar_preferencias():
    salvar_preferencias(DEFAULT_PREFERENCES)
    return dict(DEFAULT_PREFERENCES)

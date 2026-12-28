"""
=============================================
PalForge
Palworld Server Manager

Arquivo: preferences_manager.py
Versão: 1.0.0
Autor: Bleidex Games & OpenAI
=============================================
"""

import json

from core.paths import DATA_DIR


PREFERENCES_FILE = DATA_DIR / "preferences.json"


DEFAULT_PREFERENCES = {
    "theme": "Dark",
    "language": "pt-BR",
    "auto_backup_before_save": True,
    "backup_limit": 30,
    "open_last_server": True,
    "dashboard_auto_refresh": False,
    "check_updates": False,
}


def garantir_arquivo():
    PREFERENCES_FILE.parent.mkdir(parents=True, exist_ok=True)

    if not PREFERENCES_FILE.exists():
        salvar_preferencias(DEFAULT_PREFERENCES.copy())


def carregar_preferencias():
    garantir_arquivo()

    try:
        with open(PREFERENCES_FILE, "r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
    except Exception:
        dados = DEFAULT_PREFERENCES.copy()

    for chave, valor in DEFAULT_PREFERENCES.items():
        dados.setdefault(chave, valor)

    return dados


def salvar_preferencias(dados):
    PREFERENCES_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(PREFERENCES_FILE, "w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, indent=4, ensure_ascii=False)


def atualizar_preferencia(chave, valor):
    dados = carregar_preferencias()
    dados[chave] = valor
    salvar_preferencias(dados)
    return dados


def resetar_preferencias():
    salvar_preferencias(DEFAULT_PREFERENCES.copy())
    return DEFAULT_PREFERENCES.copy()

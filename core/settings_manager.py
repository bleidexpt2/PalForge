import json

from core.paths import DATA_DIR


SETTINGS_FILE = DATA_DIR / "app_settings.json"


def carregar_configuracoes():
    if not SETTINGS_FILE.exists():
        SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
        salvar_configuracoes({
            "server_path": "",
            "theme": "Dark",
            "language": "pt-BR",
            "last_version": "0.1.0"
        })

    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as arquivo:
            return json.load(arquivo)
    except json.JSONDecodeError:
        return {
            "server_path": "",
            "theme": "Dark",
            "language": "pt-BR",
            "last_version": "0.1.0"
        }


def salvar_configuracoes(dados):
    SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(SETTINGS_FILE, "w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, indent=4, ensure_ascii=False)


def salvar_server_path(caminho):
    dados = carregar_configuracoes()
    dados["server_path"] = str(caminho)
    salvar_configuracoes(dados)


def obter_server_path():
    dados = carregar_configuracoes()
    return dados.get("server_path", "")
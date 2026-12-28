"""
=============================================
PalForge
Palworld Server Manager

Arquivo: log_manager.py
Versão: 1.1.1
Autor: Bleidex Games & OpenAI
=============================================

Suporta:
- logs internos do PalForge;
- logs reais do servidor Palworld;
- leitura incremental para evitar travamentos;
- descoberta automática do arquivo de log mais recente.
"""

from pathlib import Path
from datetime import datetime

from core.paths import LOG_DIR


LOG_FILE = LOG_DIR / "palforge.log"


def garantir_pasta_logs():
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    return LOG_DIR


def escrever_log(tipo, mensagem):
    garantir_pasta_logs()

    agora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    linha = f"[{agora}] [{tipo.upper()}] {mensagem}\n"

    with open(LOG_FILE, "a", encoding="utf-8") as arquivo:
        arquivo.write(linha)

    return linha


def log_info(mensagem):
    return escrever_log("INFO", mensagem)


def log_warn(mensagem):
    return escrever_log("WARN", mensagem)


def log_error(mensagem):
    return escrever_log("ERROR", mensagem)


def ler_logs():
    garantir_pasta_logs()

    if not LOG_FILE.exists():
        LOG_FILE.write_text("", encoding="utf-8")

    with open(LOG_FILE, "r", encoding="utf-8", errors="ignore") as arquivo:
        return arquivo.readlines()


def limpar_logs():
    garantir_pasta_logs()
    LOG_FILE.write_text("", encoding="utf-8")
    return True


def filtrar_logs(texto="", tipo="Todos"):
    linhas = ler_logs()

    texto = (texto or "").strip().lower()
    tipo = tipo or "Todos"

    resultado = []

    for linha in linhas:
        linha_limpa = linha.strip()

        if not linha_limpa:
            continue

        if tipo != "Todos" and f"[{tipo.upper()}]" not in linha_limpa:
            continue

        if texto and texto not in linha_limpa.lower():
            continue

        resultado.append(linha_limpa)

    return resultado


def encontrar_pasta_logs_servidor(server_path):
    if not server_path:
        return None

    server_path = Path(server_path)

    candidatos = [
        server_path / "Pal" / "Saved" / "Logs",
        server_path / "Pal" / "Saved" / "Log",
        server_path / "Saved" / "Logs",
    ]

    for pasta in candidatos:
        if pasta.exists() and pasta.is_dir():
            return pasta

    return None


def listar_logs_servidor(server_path):
    pasta = encontrar_pasta_logs_servidor(server_path)

    if not pasta:
        return []

    arquivos = []

    for padrao in ("*.log", "*.txt"):
        arquivos.extend(pasta.glob(padrao))

    arquivos = [
        arquivo
        for arquivo in arquivos
        if arquivo.is_file()
    ]

    arquivos.sort(
        key=lambda arquivo: arquivo.stat().st_mtime,
        reverse=True,
    )

    return arquivos


def encontrar_log_servidor(server_path):
    arquivos = listar_logs_servidor(server_path)
    return arquivos[0] if arquivos else None


def ler_final_arquivo(caminho, max_bytes=300_000):
    """
    Lê somente o final do arquivo para não carregar logs enormes.
    """

    caminho = Path(caminho)

    if not caminho.exists():
        return []

    tamanho = caminho.stat().st_size
    inicio = max(0, tamanho - max_bytes)

    with open(caminho, "rb") as arquivo:
        arquivo.seek(inicio)
        dados = arquivo.read()

    texto = dados.decode("utf-8", errors="ignore")

    if inicio > 0:
        primeira_quebra = texto.find("\n")
        if primeira_quebra >= 0:
            texto = texto[primeira_quebra + 1:]

    return texto.splitlines()


def ler_novas_linhas(caminho, posicao=0):
    """
    Lê apenas o conteúdo adicionado após a posição anterior.
    Retorna: linhas, nova_posicao.
    """

    caminho = Path(caminho)

    if not caminho.exists():
        return [], 0

    tamanho = caminho.stat().st_size

    if posicao > tamanho:
        posicao = 0

    with open(caminho, "r", encoding="utf-8", errors="ignore") as arquivo:
        arquivo.seek(posicao)
        linhas = arquivo.readlines()
        nova_posicao = arquivo.tell()

    return [linha.rstrip("\r\n") for linha in linhas], nova_posicao

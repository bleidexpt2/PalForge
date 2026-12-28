"""
PalForge - desligamento seguro do servidor.
"""

import secrets
import time

from core.backup_manager import criar_backup_ini
from core.parser_ini import PalworldConfigParser
from core.process_manager import processo_rodando


def aguardar_parada(segundos, intervalo=1.0):
    limite = time.monotonic() + segundos

    while processo_rodando():
        if time.monotonic() >= limite:
            return False
        time.sleep(intervalo)

    return True


def parar_com_seguranca(api, log=lambda mensagem: None, tolerancia=60):
    """
    Salva o mundo, avisa os jogadores e pede para o servidor se desligar.
    Se salvar falhar, o desligamento nem é pedido.
    """

    jogadores = int(api.metricas().get("currentplayernum") or 0)
    espera = 30 if jogadores else 5

    log("Salvando o mundo...")
    api.salvar_mundo()

    log(f"Mundo salvo. Desligando em {espera}s ({jogadores} jogador(es) online)...")
    api.desligar(espera, f"O servidor vai desligar em {espera} segundos.")

    if not aguardar_parada(espera + tolerancia):
        raise TimeoutError("O mundo foi salvo, mas o servidor não terminou de desligar.")


def ativar_desligamento_seguro(ini_path):
    """
    Liga a REST API no INI (com backup antes).
    Retorna True se foi preciso gerar uma senha de administrador.
    """

    parser = PalworldConfigParser()
    parser.load(ini_path)

    sem_senha = not str(parser.get("AdminPassword", "")).strip('"')

    if sem_senha:
        parser.set_text("AdminPassword", secrets.token_urlsafe(12))

    if not str(parser.get("RESTAPIPort", "")).isdigit():
        parser.set("RESTAPIPort", "8212")

    parser.set("RESTAPIEnabled", "True")

    criar_backup_ini(ini_path)
    parser.save(ini_path)

    return sem_senha

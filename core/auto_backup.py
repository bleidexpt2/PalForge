"""
PalForge - backup automático do mundo enquanto o servidor está ligado.
"""

import time

from core.process_manager import processo_rodando
from core.rest_api import RestApiError, api_do_ini
from core.world_backup import (
    AUTOMATICO,
    criar_backup_mundo,
    listar_automaticos,
    pasta_mundo,
    tem_mundo,
)


def backup_devido(servidor, horas):
    if not processo_rodando() or not tem_mundo(pasta_mundo(servidor)):
        return False

    anteriores = listar_automaticos(servidor)
    return not anteriores or time.time() - anteriores[0].stat().st_mtime >= horas * 3600


def fazer_backup(servidor, ini, limite):
    """Cria o backup e apaga só os automáticos deste servidor além do limite."""

    try:
        api = api_do_ini(ini)
        if api:
            api.salvar_mundo()
    except RestApiError:
        pass  # Sem a REST API, vale o último salvamento automático do jogo.

    arquivo = criar_backup_mundo(servidor, AUTOMATICO)

    # O recém-criado nunca é apagado, mesmo que o relógio do PC tenha mudado.
    anteriores = [item for item in listar_automaticos(servidor) if item != arquivo]

    for antigo in anteriores[limite - 1:]:
        antigo.unlink(missing_ok=True)

    return arquivo

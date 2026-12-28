"""
PalForge - validação das configurações antes de salvar.
"""

import re

from core.config_schema import get_field


PORTAS = ("PublicPort", "RCONPort", "RESTAPIPort")


def validar_alteracoes(alteracoes, config):
    """
    Confere os valores digitados pelo usuário.

    alteracoes: {chave: texto digitado}; config: valores atuais do INI.
    Retorna (valores normalizados, {chave: mensagem de erro}).
    """

    valores = {}
    erros = {}

    for chave, texto in alteracoes.items():
        campo = get_field(chave) or {}
        tipo = campo.get("type", "text")
        nome = campo.get("label", chave)
        valor = str(texto).strip()

        if tipo == "float":
            valor = valor.replace(",", ".")
            if not re.fullmatch(r"[0-9]+(\.[0-9]+)?", valor):
                erros[chave] = f"{nome}: digite um número, como 1.5"
                continue

        elif tipo == "int":
            if not re.fullmatch(r"[0-9]+", valor):
                erros[chave] = f"{nome}: digite um número inteiro"
                continue
            if chave in PORTAS and not 1 <= int(valor) <= 65535:
                erros[chave] = f"{nome}: use um número entre 1 e 65535"
                continue
            if chave == "ServerPlayerMaxNum" and int(valor) < 1:
                erros[chave] = f"{nome}: precisa ser pelo menos 1"
                continue

        elif tipo == "select":
            opcoes = {opcao.lower(): opcao for opcao in campo["options"]}
            if valor.lower() not in opcoes:
                erros[chave] = f"{nome}: use uma destas opções: {', '.join(campo['options'])}"
                continue
            valor = opcoes[valor.lower()]

        elif campo.get("quote") and (
            any(ch in valor for ch in '"\r\n') or valor.endswith("\\")
        ):
            erros[chave] = f'{nome}: não use aspas (") nem termine com barra invertida (\\)'
            continue

        valores[chave] = valor

    final = {**config, **valores}

    if final.get("RCONPort") and final.get("RCONPort") == final.get("RESTAPIPort"):
        for chave in ("RCONPort", "RESTAPIPort"):
            if chave in valores:
                erros[chave] = "A porta RCON e a porta REST API precisam ser diferentes"

    return valores, erros

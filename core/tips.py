"""
PalForge - Palworld Server Manager
Arquivo: tips.py
Versão: 0.1.0

Dicas amigáveis para explicar as configurações ao usuário.
"""

TIPS = {
    "ServerName": "Escolha um nome fácil de reconhecer. Ele ajuda os jogadores a identificarem seu servidor.",
    "ServerPassword": "Use senha se quiser servidor privado. Deixe vazio se quiser aberto.",
    "AdminPassword": "Nunca use uma senha fraca. Essa senha pode liberar comandos administrativos.",
    "PublicPort": "Porta padrão: 8211. Se usar Radmin/Hamachi, normalmente ainda é essa porta.",
    "ServerPlayerMaxNum": "Mais jogadores exigem mais CPU, RAM e internet. Para começar, 16 a 32 é uma boa faixa.",
    "ExpRate": "1.0 é o padrão. 2.0 a 5.0 deixa a progressão mais rápida sem exagerar muito.",
    "PalCaptureRate": "Aumentar facilita capturar Pals. Valores muito altos podem tirar o desafio.",
    "PalSpawnNumRate": "Aumentar demais pode pesar o servidor e causar lag.",
    "PalEggDefaultHatchingTime": "Use 0 para ovos instantâneos, se quiser um servidor mais casual.",
    "WorkSpeedRate": "Aumenta a velocidade de trabalho dos Pals na base.",
    "DeathPenalty": "Para servidores casuais, 'Não perde nada' evita frustração. Para hardcore, use 'Perde tudo'.",
    "bIsPvP": "Ative somente se o servidor for focado em combate entre jogadores.",
    "bEnableFriendlyFire": "Cuidado: fogo amigo pode gerar confusão em servidores casuais.",
    "RCONEnabled": "Útil para administração avançada, mas não é necessário para iniciantes.",
}


def get_tip(key: str, default: str = ""):
    return TIPS.get(key, default)


def has_tip(key: str):
    return key in TIPS

"""
=============================================
PalForge
Palworld Server Manager

Arquivo: config_schema.py
Versão: 0.2.0
Autor: Bleidex Games & OpenAI
=============================================
"""

CATEGORY_ORDER = [
    "Servidor",
    "Acesso e Rede",
    "Gameplay",
    "Mundo",
    "Jogador",
    "Pals",
    "Bases",
    "Drops e Recursos",
    "Guildas",
    "PvP",
    "Avançado",
]

BEGINNER_KEYS = {
    "ServerName",
    "ServerDescription",
    "ServerPassword",
    "AdminPassword",
    "ServerPlayerMaxNum",
    "PublicPort",
    "ExpRate",
    "PalCaptureRate",
    "PalSpawnNumRate",
    "DeathPenalty",
    "bEnableFastTravel",
    "PalEggDefaultHatchingTime",
    "WorkSpeedRate",
    "EnemyDropItemRate",
    "CollectionDropRate",
    "bIsPvP",
    "bEnableFriendlyFire",
}

CONFIG_SCHEMA = [
    # Servidor
    {"key": "ServerName", "label": "Nome do servidor", "category": "Servidor", "type": "text", "default": "Default Palworld Server", "quote": True, "description": "Nome exibido para os jogadores na lista do servidor."},
    {"key": "ServerDescription", "label": "Descrição do servidor", "category": "Servidor", "type": "text", "default": "", "quote": True, "description": "Texto de descrição do servidor."},
    {"key": "ServerPlayerMaxNum", "label": "Máximo de jogadores", "category": "Servidor", "type": "int", "default": 32, "description": "Quantidade máxima de jogadores simultâneos."},
    {"key": "PublicIP", "label": "IP público", "category": "Servidor", "type": "text", "default": "", "quote": True, "description": "IP público do servidor. Normalmente pode ficar vazio."},
    {"key": "PublicPort", "label": "Porta pública", "category": "Servidor", "type": "int", "default": 8211, "description": "Porta usada pelos jogadores para entrar no servidor."},
    {"key": "Region", "label": "Região", "category": "Servidor", "type": "text", "default": "", "quote": True, "description": "Região exibida para o servidor, quando usada."},

    # Acesso e Rede
    {"key": "ServerPassword", "label": "Senha do servidor", "category": "Acesso e Rede", "type": "password", "default": "", "quote": True, "description": "Senha exigida para jogadores entrarem no servidor."},
    {"key": "AdminPassword", "label": "Senha de administrador", "category": "Acesso e Rede", "type": "password", "default": "", "quote": True, "description": "Senha usada para comandos administrativos."},
    {"key": "bUseAuth", "label": "Usar autenticação", "category": "Acesso e Rede", "type": "bool", "default": True, "description": "Ativa o sistema de autenticação do servidor."},
    {"key": "bShowPlayerList", "label": "Mostrar lista de jogadores", "category": "Acesso e Rede", "type": "bool", "default": False, "description": "Permite mostrar a lista de jogadores."},
    {"key": "bIsShowJoinLeftMessage", "label": "Mostrar entrada e saída", "category": "Acesso e Rede", "type": "bool", "default": True, "description": "Mostra mensagens quando jogadores entram ou saem."},
    {"key": "bAllowClientMod", "label": "Permitir mods no cliente", "category": "Acesso e Rede", "type": "bool", "default": True, "description": "Permite clientes usando mods compatíveis."},
    {"key": "RCONEnabled", "label": "Ativar RCON", "category": "Acesso e Rede", "type": "bool", "default": False, "description": "Ativa administração remota por RCON."},
    {"key": "RCONPort", "label": "Porta RCON", "category": "Acesso e Rede", "type": "int", "default": 25575, "description": "Porta usada pelo RCON."},
    {"key": "RESTAPIEnabled", "label": "Ativar REST API", "category": "Acesso e Rede", "type": "bool", "default": False, "description": "Ativa a REST API do servidor."},
    {"key": "RESTAPIPort", "label": "Porta REST API", "category": "Acesso e Rede", "type": "int", "default": 8212, "description": "Porta usada pela REST API."},
    {"key": "ChatPostLimitPerMinute", "label": "Limite de chat por minuto", "category": "Acesso e Rede", "type": "int", "default": 30, "description": "Limite de mensagens por minuto no chat."},

    # Gameplay
    {"key": "Difficulty", "label": "Dificuldade", "category": "Gameplay", "type": "select", "default": "None", "options": ["None", "Easy", "Normal", "Hard"], "description": "Dificuldade base do mundo."},
    {"key": "ExpRate", "label": "Experiência", "category": "Gameplay", "type": "float", "default": 1.0, "description": "Multiplicador de experiência recebida."},
    {"key": "PalCaptureRate", "label": "Chance de captura", "category": "Gameplay", "type": "float", "default": 1.0, "description": "Multiplicador da facilidade para capturar Pals."},
    {"key": "PalSpawnNumRate", "label": "Quantidade de Pals no mapa", "category": "Gameplay", "type": "float", "default": 1.0, "description": "Multiplicador de quantidade de Pals que aparecem no mundo."},
    {"key": "DeathPenalty", "label": "Penalidade ao morrer", "category": "Gameplay", "type": "select", "default": "All", "options": ["None", "Item", "ItemAndEquipment", "All"], "description": "Define o que o jogador perde ao morrer."},
    {"key": "WorkSpeedRate", "label": "Velocidade de trabalho", "category": "Gameplay", "type": "float", "default": 1.0, "description": "Multiplicador da velocidade de trabalho."},
    {"key": "PalEggDefaultHatchingTime", "label": "Tempo para chocar ovos", "category": "Gameplay", "type": "float", "default": 72.0, "description": "Tempo padrão para incubação de ovos, em horas."},
    {"key": "bEnableFastTravel", "label": "Ativar viagem rápida", "category": "Gameplay", "type": "bool", "default": True, "description": "Permite viagem rápida no mapa."},
    {"key": "bEnableFastTravelOnlyBaseCamp", "label": "Viagem rápida só por base", "category": "Gameplay", "type": "bool", "default": False, "description": "Restringe viagem rápida ao acampamento/base."},
    {"key": "bIsStartLocationSelectByMap", "label": "Escolher local inicial no mapa", "category": "Gameplay", "type": "bool", "default": True, "description": "Permite escolher o local inicial pelo mapa."},
    {"key": "bHardcore", "label": "Modo Hardcore", "category": "Gameplay", "type": "bool", "default": False, "description": "Ativa regras de hardcore."},
    {"key": "bPalLost", "label": "Perder Pal no hardcore", "category": "Gameplay", "type": "bool", "default": False, "description": "Define se Pals podem ser perdidos em regras hardcore."},
    {"key": "bCharacterRecreateInHardcore", "label": "Recriar personagem no hardcore", "category": "Gameplay", "type": "bool", "default": False, "description": "Permite recriar personagem em modo hardcore."},

    # Mundo
    {"key": "DayTimeSpeedRate", "label": "Velocidade do dia", "category": "Mundo", "type": "float", "default": 1.0, "description": "Multiplicador da velocidade do dia."},
    {"key": "NightTimeSpeedRate", "label": "Velocidade da noite", "category": "Mundo", "type": "float", "default": 1.0, "description": "Multiplicador da velocidade da noite."},
    {"key": "AutoSaveSpan", "label": "Intervalo do autosave", "category": "Mundo", "type": "float", "default": 30.0, "description": "Intervalo do salvamento automático."},
    {"key": "DropItemAliveMaxHours", "label": "Tempo de itens no chão", "category": "Mundo", "type": "float", "default": 1.0, "description": "Tempo em horas para itens dropados permanecerem no mundo."},
    {"key": "DropItemMaxNum", "label": "Máximo de itens dropados", "category": "Mundo", "type": "int", "default": 3000, "description": "Quantidade máxima de itens dropados no mundo."},
    {"key": "SupplyDropSpan", "label": "Intervalo de supply drop", "category": "Mundo", "type": "int", "default": 180, "description": "Intervalo de queda de suprimentos."},
    {"key": "EnablePredatorBossPal", "label": "Ativar Predator Boss Pal", "category": "Mundo", "type": "bool", "default": True, "description": "Ativa Pals chefes predadores, quando disponível."},

    {"key": "bEnableInvaderEnemy", "label": "Ativar invasões", "category": "Mundo", "type": "bool", "default": True, "description": "Permite que inimigos ataquem as bases."},

    # Jogador
    {"key": "PlayerDamageRateAttack", "label": "Dano causado pelo jogador", "category": "Jogador", "type": "float", "default": 1.0, "description": "Multiplicador de dano causado por jogadores."},
    {"key": "PlayerDamageRateDefense", "label": "Dano recebido pelo jogador", "category": "Jogador", "type": "float", "default": 1.0, "description": "Multiplicador de dano recebido por jogadores."},
    {"key": "PlayerStomachDecreaceRate", "label": "Fome do jogador", "category": "Jogador", "type": "float", "default": 1.0, "description": "Velocidade com que a fome do jogador diminui."},
    {"key": "PlayerStaminaDecreaceRate", "label": "Gasto de stamina do jogador", "category": "Jogador", "type": "float", "default": 1.0, "description": "Velocidade de consumo de stamina do jogador."},
    {"key": "PlayerAutoHPRegeneRate", "label": "Regeneração de HP do jogador", "category": "Jogador", "type": "float", "default": 1.0, "description": "Taxa de regeneração automática de HP do jogador."},
    {"key": "PlayerAutoHpRegeneRateInSleep", "label": "Regeneração dormindo", "category": "Jogador", "type": "float", "default": 1.0, "description": "Taxa de regeneração de HP enquanto dorme."},
    {"key": "ItemWeightRate", "label": "Peso dos itens", "category": "Jogador", "type": "float", "default": 1.0, "description": "Multiplicador de peso dos itens."},

    # Pals
    {"key": "PalDamageRateAttack", "label": "Dano causado por Pals", "category": "Pals", "type": "float", "default": 1.0, "description": "Multiplicador de dano causado por Pals."},
    {"key": "PalDamageRateDefense", "label": "Dano recebido por Pals", "category": "Pals", "type": "float", "default": 1.0, "description": "Multiplicador de dano recebido por Pals."},
    {"key": "PalStomachDecreaceRate", "label": "Fome dos Pals", "category": "Pals", "type": "float", "default": 1.0, "description": "Velocidade com que a fome dos Pals diminui."},
    {"key": "PalStaminaDecreaceRate", "label": "Gasto de stamina dos Pals", "category": "Pals", "type": "float", "default": 1.0, "description": "Velocidade de consumo de stamina dos Pals."},
    {"key": "PalAutoHPRegeneRate", "label": "Regeneração de HP dos Pals", "category": "Pals", "type": "float", "default": 1.0, "description": "Regeneração automática de HP dos Pals."},
    {"key": "PalAutoHpRegeneRateInSleep", "label": "Regeneração de Pals dormindo", "category": "Pals", "type": "float", "default": 1.0, "description": "Regeneração de HP dos Pals enquanto dormem."},
    {"key": "bAllowGlobalPalboxExport", "label": "Permitir exportar Palbox global", "category": "Pals", "type": "bool", "default": True, "description": "Permite exportar Pals pela Palbox global."},
    {"key": "bAllowGlobalPalboxImport", "label": "Permitir importar Palbox global", "category": "Pals", "type": "bool", "default": False, "description": "Permite importar Pals pela Palbox global."},

    # Bases
    {"key": "BaseCampMaxNum", "label": "Máximo de bases", "category": "Bases", "type": "int", "default": 128, "description": "Quantidade máxima total de bases."},
    {"key": "BaseCampWorkerMaxNum", "label": "Trabalhadores por base", "category": "Bases", "type": "int", "default": 15, "description": "Quantidade máxima de Pals trabalhando por base."},
    {"key": "BaseCampMaxNumInGuild", "label": "Bases por guilda", "category": "Bases", "type": "int", "default": 4, "description": "Quantidade máxima de bases por guilda."},
    {"key": "BuildObjectHpRate", "label": "HP das construções", "category": "Bases", "type": "float", "default": 1.0, "description": "Multiplicador de HP de construções."},
    {"key": "BuildObjectDamageRate", "label": "Dano em construções", "category": "Bases", "type": "float", "default": 1.0, "description": "Multiplicador de dano em construções."},
    {"key": "BuildObjectDeteriorationDamageRate", "label": "Deterioração de construções", "category": "Bases", "type": "float", "default": 1.0, "description": "Multiplicador de deterioração de construções."},
    {"key": "bBuildAreaLimit", "label": "Limitar área de construção", "category": "Bases", "type": "bool", "default": False, "description": "Ativa limite de área de construção."},
    {"key": "MaxBuildingLimitNum", "label": "Limite máximo de construções", "category": "Bases", "type": "int", "default": 0, "description": "Limite máximo de construções. 0 normalmente indica sem limite customizado."},

    # Drops e recursos
    {"key": "CollectionDropRate", "label": "Drop de coleta", "category": "Drops e Recursos", "type": "float", "default": 1.0, "description": "Multiplicador de quantidade de recursos coletados."},
    {"key": "CollectionObjectHpRate", "label": "HP dos recursos", "category": "Drops e Recursos", "type": "float", "default": 1.0, "description": "HP dos objetos coletáveis."},
    {"key": "CollectionObjectRespawnSpeedRate", "label": "Respawn de recursos", "category": "Drops e Recursos", "type": "float", "default": 1.0, "description": "Velocidade de respawn de recursos."},
    {"key": "EnemyDropItemRate", "label": "Drop dos inimigos", "category": "Drops e Recursos", "type": "float", "default": 1.0, "description": "Multiplicador de itens dropados por inimigos."},
    {"key": "ItemCorruptionMultiplier", "label": "Multiplicador de corrupção de item", "category": "Drops e Recursos", "type": "float", "default": 1.0, "description": "Multiplicador relacionado à corrupção/deterioração de itens."},
    {"key": "EquipmentDurabilityDamageRate", "label": "Dano na durabilidade", "category": "Drops e Recursos", "type": "float", "default": 1.0, "description": "Multiplicador de perda de durabilidade dos equipamentos."},

    # Guildas
    {"key": "GuildPlayerMaxNum", "label": "Jogadores por guilda", "category": "Guildas", "type": "int", "default": 20, "description": "Quantidade máxima de jogadores em uma guilda."},
    {"key": "bAutoResetGuildNoOnlinePlayers", "label": "Resetar guilda sem jogadores online", "category": "Guildas", "type": "bool", "default": False, "description": "Ativa reset automático de guildas sem jogadores online."},
    {"key": "AutoResetGuildTimeNoOnlinePlayers", "label": "Tempo para resetar guilda", "category": "Guildas", "type": "float", "default": 72.0, "description": "Tempo sem jogadores online para resetar guilda."},
    {"key": "GuildRejoinCooldownMinutes", "label": "Cooldown para voltar à guilda", "category": "Guildas", "type": "int", "default": 0, "description": "Tempo de espera para voltar a uma guilda."},

    # PvP
    {"key": "bIsPvP", "label": "Ativar PvP", "category": "PvP", "type": "bool", "default": False, "description": "Ativa modo PvP."},
    {"key": "bEnablePlayerToPlayerDamage", "label": "Dano jogador contra jogador", "category": "PvP", "type": "bool", "default": False, "description": "Permite dano entre jogadores."},
    {"key": "bEnableFriendlyFire", "label": "Fogo amigo", "category": "PvP", "type": "bool", "default": False, "description": "Permite dano em aliados."},
    {"key": "bCanPickupOtherGuildDeathPenaltyDrop", "label": "Pegar loot de outra guilda", "category": "PvP", "type": "bool", "default": False, "description": "Permite pegar itens dropados por jogadores de outra guilda."},
    {"key": "bEnableDefenseOtherGuildPlayer", "label": "Defesa contra outra guilda", "category": "PvP", "type": "bool", "default": False, "description": "Ativa defesa relacionada a jogadores de outras guildas."},
    {"key": "bDisplayPvPItemNumOnWorldMap_BaseCamp", "label": "Mostrar itens PvP da base no mapa", "category": "PvP", "type": "bool", "default": False, "description": "Mostra número de itens PvP da base no mapa."},
    {"key": "bDisplayPvPItemNumOnWorldMap_Player", "label": "Mostrar itens PvP do jogador no mapa", "category": "PvP", "type": "bool", "default": False, "description": "Mostra número de itens PvP do jogador no mapa."},

    # Avançado
    {"key": "RandomizerType", "label": "Tipo de randomizer", "category": "Avançado", "type": "text", "default": "None", "description": "Configuração avançada do randomizer."},
    {"key": "RandomizerSeed", "label": "Seed do randomizer", "category": "Avançado", "type": "text", "default": "", "quote": True, "description": "Seed usada pelo randomizer."},
    {"key": "bIsMultiplay", "label": "Multiplayer", "category": "Avançado", "type": "bool", "default": False, "description": "Define se o mundo usa multiplayer."},
    {"key": "CoopPlayerMaxNum", "label": "Máximo no coop", "category": "Avançado", "type": "int", "default": 4, "description": "Máximo de jogadores no modo coop."},
    {"key": "BanListURL", "label": "URL da banlist", "category": "Avançado", "type": "text", "default": "https://b.palworldgame.com/api/banlist.txt", "quote": True, "description": "URL da lista de banimentos."},
    {"key": "CrossplayPlatforms", "label": "Plataformas crossplay", "category": "Avançado", "type": "text", "default": "(Steam,Xbox,PS5,Mac)", "description": "Lista de plataformas permitidas no crossplay."},
    {"key": "LogFormatType", "label": "Formato de log", "category": "Avançado", "type": "select", "default": "Text", "options": ["Text", "Json"], "description": "Formato dos logs do servidor."},
    {"key": "ServerReplicatePawnCullDistance", "label": "Distância de replicação", "category": "Avançado", "type": "float", "default": 15000.0, "description": "Distância de replicação de entidades."},
]


def get_categories():
    existing = {field["category"] for field in CONFIG_SCHEMA}
    return [category for category in CATEGORY_ORDER if category in existing]


def get_fields_by_category(category, beginner=False, search_text=""):
    text = (search_text or "").strip().lower()
    result = []

    for field in CONFIG_SCHEMA:
        if field["category"] != category:
            continue

        if beginner and field["key"] not in BEGINNER_KEYS:
            continue

        if text:
            haystack = f'{field["key"]} {field["label"]} {field.get("description", "")}'.lower()
            if text not in haystack:
                continue

        result.append(field)

    return result


def get_field(key):
    for field in CONFIG_SCHEMA:
        if field["key"] == key:
            return field
    return None

"""
PalForge - Palworld Server Manager
Arquivo: validator.py
Versão: 0.1.0

Valida configurações antes de salvar, para evitar erros comuns.
"""

from core.config_schema import get_schema


class ValidationResult:
    def __init__(self):
        self.errors = []
        self.warnings = []

    @property
    def ok(self):
        return not self.errors

    def add_error(self, message):
        self.errors.append(message)

    def add_warning(self, message):
        self.warnings.append(message)

    def summary(self):
        if self.errors:
            return f"{len(self.errors)} erro(s), {len(self.warnings)} aviso(s)"
        if self.warnings:
            return f"{len(self.warnings)} aviso(s)"
        return "Tudo OK"


def _to_number(value):
    if value is None:
        return None
    value = str(value).strip().strip('"')
    if value == "":
        return None
    try:
        if "." in value:
            return float(value)
        return int(value)
    except ValueError:
        return None


def _clean(value):
    if value is None:
        return ""
    return str(value).strip().strip('"')


def validate_config(config: dict) -> ValidationResult:
    result = ValidationResult()
    schema = get_schema()

    for key, meta in schema.items():
        if key not in config:
            continue

        value = config.get(key)
        field_type = meta.get("type")
        label = meta.get("label", key)

        if field_type in ("int", "float"):
            number = _to_number(value)
            if number is None:
                result.add_error(f"{label}: valor numérico inválido.")
                continue

            if "min" in meta and number < meta["min"]:
                result.add_error(f"{label}: valor abaixo do mínimo ({meta['min']}).")

            if "max" in meta and number > meta["max"]:
                result.add_error(f"{label}: valor acima do máximo ({meta['max']}).")

            if "recommended_max" in meta and number > meta["recommended_max"]:
                result.add_warning(
                    f"{label}: valor alto. Recomendado até {meta['recommended_max']} para evitar desequilíbrio."
                )

        if field_type == "combo":
            clean = _clean(value)
            options = meta.get("options", [])
            if options and clean not in options:
                result.add_warning(f"{label}: valor '{clean}' não está entre as opções conhecidas.")

    public_port = _to_number(config.get("PublicPort"))
    rcon_port = _to_number(config.get("RCONPort"))
    rest_port = _to_number(config.get("RESTAPIPort"))

    if public_port and rcon_port and public_port == rcon_port:
        result.add_error("Porta Pública e Porta RCON não podem ser iguais.")

    if public_port and rest_port and public_port == rest_port:
        result.add_error("Porta Pública e Porta REST API não podem ser iguais.")

    if rcon_port and rest_port and rcon_port == rest_port:
        result.add_warning("Porta RCON e Porta REST API estão iguais.")

    server_name = _clean(config.get("ServerName"))
    if not server_name:
        result.add_warning("Nome do Servidor está vazio.")

    admin_password = _clean(config.get("AdminPassword"))
    if not admin_password:
        result.add_warning("Senha de Admin está vazia. Recomenda-se definir uma senha forte.")

    max_players = _to_number(config.get("ServerPlayerMaxNum"))
    if max_players and max_players > 32:
        result.add_warning("Máximo de jogadores acima de 32 pode exigir boa máquina e boa conexão.")

    return result

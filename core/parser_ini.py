from pathlib import Path


class PalworldConfigParser:
    def __init__(self):
        self.config = {}

    def load(self, ini_path: str | Path):
        """
        Lê o arquivo PalWorldSettings.ini
        """

        ini_path = Path(ini_path)

        if not ini_path.exists():
            raise FileNotFoundError(
                f"Arquivo não encontrado:\n{ini_path}"
            )

        texto = ini_path.read_text(
            encoding="utf-8",
            errors="ignore"
        )

        self.config = self.parse_option_settings(texto)

        return self.config

    def parse_option_settings(self, texto: str):

        inicio = texto.find("OptionSettings=(")

        if inicio == -1:
            raise ValueError(
                "OptionSettings não encontrado."
            )

        inicio += len("OptionSettings=(")

        fim = texto.rfind(")")

        bloco = texto[inicio:fim]

        config = {}

        partes = []

        atual = ""

        dentro_aspas = False

        nivel_parenteses = 0

        for caractere in bloco:

            if caractere == '"':
                dentro_aspas = not dentro_aspas

            elif caractere == "(" and not dentro_aspas:
                nivel_parenteses += 1

            elif caractere == ")" and not dentro_aspas:
                nivel_parenteses -= 1

            if (
                caractere == ","
                and not dentro_aspas
                and nivel_parenteses == 0
            ):
                partes.append(atual)
                atual = ""

            else:
                atual += caractere

        if atual:
            partes.append(atual)

        for parte in partes:

            if "=" not in parte:
                continue

            chave, valor = parte.split("=", 1)

            config[chave.strip()] = valor.strip()

        return config

    def save(self, destino: str | Path):

        destino = Path(destino)

        conteudo = ",".join(
            f"{k}={v}"
            for k, v in self.config.items()
        )

        texto = (
            "[/Script/Pal.PalGameWorldSettings]\n"
            f"OptionSettings=({conteudo})"
        )

        destino.write_text(
            texto,
            encoding="utf-8"
        )

    def get(self, chave, default=""):

        return self.config.get(chave, default)

    def set(self, chave, valor):

        self.config[chave] = valor

    def has(self, chave):

        return chave in self.config

    def keys(self):

        return self.config.keys()

    def values(self):

        return self.config.values()

    def items(self):

        return self.config.items()
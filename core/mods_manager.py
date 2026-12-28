from pathlib import Path
import shutil


def encontrar_pasta_mods(server_path: Path) -> Path:
    caminhos = [
        server_path / "Pal" / "Content" / "Paks" / "LogicMods",
        server_path / "Pal" / "Content" / "Paks" / "~mods",
        server_path / "Pal" / "Content" / "Paks",
    ]

    for caminho in caminhos:
        if caminho.exists():
            return caminho

    pasta = server_path / "Pal" / "Content" / "Paks" / "LogicMods"
    pasta.mkdir(parents=True, exist_ok=True)
    return pasta


def listar_mods(pasta_mods: Path):
    if not pasta_mods.exists():
        return []

    return sorted([
        arquivo.name
        for arquivo in pasta_mods.glob("*.pak")
    ])


def importar_mod(arquivo_pak: Path, pasta_mods: Path):
    pasta_mods.mkdir(parents=True, exist_ok=True)
    destino = pasta_mods / arquivo_pak.name
    shutil.copy2(arquivo_pak, destino)
    return destino


def desativar_mod(nome_mod: str, pasta_mods: Path):
    origem = pasta_mods / nome_mod

    if not origem.exists():
        raise FileNotFoundError("Mod não encontrado.")

    pasta_disabled = pasta_mods.parent / "DisabledMods"
    pasta_disabled.mkdir(exist_ok=True)

    destino = pasta_disabled / nome_mod
    shutil.move(str(origem), str(destino))

    return destino
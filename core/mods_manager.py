"""
PalForge - mods .pak do servidor.

A Unreal carrega qualquer .pak dentro de Paks, inclusive em subpastas. Por
isso os mods desativados ficam fora dela, guardando a pasta de origem.
"""

import re
import shutil
from dataclasses import dataclass
from pathlib import Path


EXTENSOES = (".pak", ".ucas", ".utoc")
ORIGENS = ("LogicMods", "~mods", "Paks")
PAK_DO_JOGO = re.compile(r"^(pal|pakchunk[0-9])-windows(server)?\.|^global\.", re.IGNORECASE)


@dataclass(frozen=True)
class Mod:
    caminho: Path
    origem: str
    relativo: Path
    ativo: bool

    @property
    def nome(self):
        return self.caminho.name

    def arquivos(self):
        """O .pak e os arquivos .ucas/.utoc que fazem parte dele."""
        candidatos = (self.caminho.with_suffix(ext) for ext in EXTENSOES)
        return [arquivo for arquivo in candidatos if arquivo.is_file()]


def pasta_paks(servidor):
    return Path(servidor) / "Pal" / "Content" / "Paks"


def pasta_desativados(servidor):
    return Path(servidor) / "PalForge_ModsDesativados"


def _base(servidor, origem, ativo):
    if not ativo:
        return pasta_desativados(servidor) / origem

    paks = pasta_paks(servidor)
    return paks if origem == "Paks" else paks / origem


def eh_pak_do_jogo(nome):
    return bool(PAK_DO_JOGO.match(nome))


def listar_mods(servidor):
    mods = []

    for ativo in (True, False):
        for origem in ORIGENS:
            base = _base(servidor, origem, ativo)
            # Em Paks, só o primeiro nível: as subpastas têm origem própria.
            achados = base.glob("*.pak") if origem == "Paks" else base.rglob("*.pak")

            for caminho in sorted(achados, key=lambda p: p.name.lower()):
                if not eh_pak_do_jogo(caminho.name):
                    mods.append(Mod(caminho, origem, caminho.relative_to(base), ativo))

    return mods


def pasta_importacao(servidor):
    for origem in ORIGENS:
        base = _base(servidor, origem, True)
        if base.is_dir():
            return base

    return _base(servidor, "LogicMods", True)


def importar_mod(arquivo, servidor):
    arquivo = Path(arquivo)

    if arquivo.suffix.lower() != ".pak" or eh_pak_do_jogo(arquivo.name):
        raise ValueError("Escolha o arquivo .pak de um mod, não um arquivo do jogo.")

    destino = pasta_importacao(servidor)
    destino.mkdir(parents=True, exist_ok=True)

    for ext in EXTENSOES:
        parte = arquivo.with_suffix(ext)
        if parte.is_file():
            shutil.copy2(parte, destino / parte.name)

    return destino / arquivo.name


def alternar_mod(servidor, mod):
    """Ativa ou desativa. Se um arquivo falhar, os já movidos voltam."""

    destino = (_base(servidor, mod.origem, not mod.ativo) / mod.relativo).parent
    pares = [(arquivo, destino / arquivo.name) for arquivo in mod.arquivos()]

    for _, novo in pares:
        if novo.exists():
            raise FileExistsError(f"Já existe um mod com este nome em:\n{novo.parent}")

    destino.mkdir(parents=True, exist_ok=True)
    movidos = []

    try:
        for antigo, novo in pares:
            shutil.move(antigo, novo)
            movidos.append((antigo, novo))
    except OSError:
        for antigo, novo in reversed(movidos):
            shutil.move(novo, antigo)
        raise


def remover_mod(mod):
    for arquivo in mod.arquivos():
        arquivo.unlink()


def migrar_desativados_antigos(servidor):
    """
    Versões antigas guardavam os desativados em Paks/DisabledMods, onde o
    servidor ainda podia carregá-los. Retorna quantos arquivos foram movidos.
    """

    paks = pasta_paks(servidor)
    origem = "LogicMods" if (paks / "LogicMods").is_dir() else "~mods"
    movidos = 0

    for antiga, origem in ((paks / "DisabledMods", origem), (paks.parent / "DisabledMods", "Paks")):
        if not antiga.is_dir():
            continue

        destino = _base(servidor, origem, False)

        for arquivo in list(antiga.iterdir()):
            novo = destino / arquivo.name
            if arquivo.suffix.lower() in EXTENSOES and not novo.exists():
                destino.mkdir(parents=True, exist_ok=True)
                shutil.move(arquivo, novo)
                movidos += 1

        if not any(antiga.iterdir()):
            antiga.rmdir()

    return movidos

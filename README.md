<p align="center"><img src="assets/logo.png" alt="Logo do PalForge" width="64"></p>
<h1 align="center">PalForge</h1>
<p align="center">Gerenciador de servidores dedicados de Palworld para Windows, em português.</p>
<p align="center"><a href="https://github.com/bleidexpt2/PalForge/releases"><b>⬇ Baixar o PalForge</b></a></p>

![Dashboard do PalForge](docs/dashboard.png)

> **Versão beta.** Faça backup do seu mundo antes de usar em um servidor importante.

## O que ele faz

- **Instala e atualiza** o servidor pelo SteamCMD, sem linha de comando.
- **Desliga com segurança:** salva o mundo e avisa os jogadores antes de parar ou reiniciar.
- **Faz backup do mundo**, manual ou automático, e restaura com um clique.
- **Mostra os jogadores online** e permite mandar mensagem, expulsar, banir e desbanir.
- **Edita as principais configurações** do servidor e avisa quando um valor está errado.
- **Gerencia mods** `.pak`: importar, ativar, desativar e remover.

| Jogadores | Backups |
| --- | --- |
| ![Tela de jogadores](docs/jogadores.png) | ![Tela de backups](docs/backups.png) |

## Como instalar

1. Baixe o arquivo `PalForge_Setup` mais recente em [Releases](https://github.com/bleidexpt2/PalForge/releases).
2. Abra o arquivo e siga o instalador.

O Windows pode mostrar o alerta "O Windows protegeu o computador", porque o instalador não tem assinatura digital. Para continuar, clique em **Mais informações** e em **Executar assim mesmo**.

## Primeiros passos

1. No Dashboard, clique em **Instalar servidor** e escolha uma pasta vazia. Se já tiver um servidor, use **Localizar servidor**. O download tem vários GB.
2. Clique em **Iniciar**, espere o servidor abrir e clique em **Parar**. Nesta primeira vez, aceite parar à força.
3. Abra a aba **Servidor** e, se o botão aparecer, clique em **Criar Configuração Inicial**.
4. No Dashboard, clique em **Ativar** ao lado de "Desligamento seguro".
5. Clique em **Iniciar** e pronto.

O desligamento seguro e a tela Jogadores usam a REST API oficial do Palworld. **Não libere a porta dela (8212) no roteador:** ela dá controle sobre o servidor.

## Onde ficam os dados

As preferências e os backups ficam em `%LOCALAPPDATA%\PalForge` e continuam lá se você desinstalar o programa. Não compartilhe os backups das configurações, porque eles contêm as senhas do servidor.

O backup automático funciona com o servidor ligado e o PalForge aberto.

## Rodar pelo código

Você precisa do Windows e do Python 3.14 ou mais recente.

```powershell
git clone https://github.com/bleidexpt2/PalForge.git
cd PalForge
python -m pip install -r requirements.txt
python main.py
```

Para rodar os testes:

```powershell
python -m unittest discover -s tests
```

Para gerar o instalador, use o PyInstaller e depois abra `palforge.iss` no [Inno Setup 6](https://jrsoftware.org/isinfo.php):

```powershell
python -m pip install pyinstaller
python -m PyInstaller --noconfirm PalForge.spec
```

## Problemas e sugestões

Abra uma [issue](https://github.com/bleidexpt2/PalForge/issues) com um print do painel **Atividade**. Antes de enviar, confira se não aparecem senhas ou dados pessoais.

## Aviso

O PalForge é um projeto de fã, feito por Bleidex Games. Não tem ligação com a Pocketpair, Inc. nem é aprovado por ela. Palworld é marca de seus respectivos donos. As ilustrações do programa são originais e não usam imagens do jogo.

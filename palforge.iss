[Setup]
AppName=PalForge
AppVersion=1.2.0 Beta
AppPublisher=Bleidex Games
DefaultDirName={autopf}\PalForge
DefaultGroupName=PalForge
OutputDir=Installer
OutputBaseFilename=PalForge_Setup_1.2.0_Beta
UninstallDisplayIcon={app}\PalForge.exe
CloseApplications=yes
Compression=lzma
SolidCompression=yes
WizardStyle=modern
SetupIconFile=assets\palforge.ico

[Languages]
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

; Ao atualizar, remove as bibliotecas da versão anterior.
[InstallDelete]
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "dist\PalForge\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs

[Icons]
Name: "{group}\PalForge"; Filename: "{app}\PalForge.exe"
Name: "{autodesktop}\PalForge"; Filename: "{app}\PalForge.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Criar atalho na Área de Trabalho"; GroupDescription: "Atalhos:"

[Run]
Filename: "{app}\PalForge.exe"; Description: "Executar PalForge"; Flags: nowait postinstall skipifsilent
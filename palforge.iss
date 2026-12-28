[Setup]
AppName=PalForge
AppVersion=1.2.0 Beta
AppPublisher=Bleidex Games
DefaultDirName={autopf}\PalForge
DefaultGroupName=PalForge
OutputDir=Installer
OutputBaseFilename=PalForge_Setup
Compression=lzma
SolidCompression=yes
WizardStyle=modern
SetupIconFile=assets\palforge.ico

[Files]
Source: "dist\PalForge\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs

[Icons]
Name: "{group}\PalForge"; Filename: "{app}\PalForge.exe"
Name: "{autodesktop}\PalForge"; Filename: "{app}\PalForge.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Criar atalho na Área de Trabalho"; GroupDescription: "Atalhos:"

[Run]
Filename: "{app}\PalForge.exe"; Description: "Executar PalForge"; Flags: nowait postinstall skipifsilent
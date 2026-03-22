; Dota2TimerSuite.iss
[Setup]
AppName=Dota 2 Timer Suite
AppVersion=1.0
DefaultDirName={pf}\Dota2TimerSuite
DefaultGroupName=Dota 2 Timer Suite
UninstallDisplayIcon={app}\Dota2TimerSuite.exe
Compression=lzma2
SolidCompression=yes
OutputDir=installer
OutputBaseFilename=Dota2TimerSuite_Setup

[Files]
Source: "dist\Dota2TimerSuite.exe"; DestDir: "{app}"; Flags: ignoreversion
; Если есть звуки, раскомментируйте строку ниже и укажите папку
; Source: "sounds\*"; DestDir: "{app}\sounds"; Flags: recursesubdirs

[Icons]
Name: "{group}\Dota 2 Timer Suite"; Filename: "{app}\Dota2TimerSuite.exe"
Name: "{group}\Uninstall"; Filename: "{uninstallexe}"
Name: "{commondesktop}\Dota 2 Timer Suite"; Filename: "{app}\Dota2TimerSuite.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Создать значок на рабочем столе"; GroupDescription: "Дополнительные значки:"; Flags: unchecked

[Run]
Filename: "{app}\Dota2TimerSuite.exe"; Description: "Запустить Dota 2 Timer Suite"; Flags: postinstall nowait skipifsilent
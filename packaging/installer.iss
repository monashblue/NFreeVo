; Inno Setup 6.3 or newer. Per-user install, no administrator rights needed.
; Compile with: ISCC.exe packaging\installer.iss   (after PyInstaller has built dist\NFreeVo.exe)

#define AppName "NFreeVo"
<<<<<<< HEAD
#define AppVersion "0.9.1"
=======
#define AppVersion "0.9.0"
>>>>>>> bc84f0dd8a41a3be3f0477d9bf5e9687b1f4934b
#define AppPublisher "NFreeVo contributors"
#define AppExe "NFreeVo.exe"

[Setup]
AppId={{C06320F0-7EDE-47ED-B0AD-096E0FF2065A}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher={#AppPublisher}
; Installs to C:\Users\<user>\AppData\Local\Programs\NFreeVo
DefaultDirName={localappdata}\Programs\{#AppName}
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
; Fewer pages for non-technical users: install progress, then Finish.
DisableDirPage=yes
DisableReadyPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\dist_installer
OutputBaseFilename=NFreeVo-Setup-{#AppVersion}
SetupIconFile=..\src\qdapp\assets\nfreevo.ico
UninstallDisplayIcon={app}\{#AppExe}
UninstallDisplayName={#AppName}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes
RestartApplications=no

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
; No optional tasks: the desktop shortcut is always created.

[Files]
Source: "..\dist\NFreeVo.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\{#AppExe}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"

[Run]
Filename: "{app}\{#AppExe}"; Description: "Launch {#AppName}"; Flags: nowait postinstall skipifsilent

; Uninstall removes only what the installer put in {app}.
; Project files (.qdaproj) live where the user saved them and are never touched.

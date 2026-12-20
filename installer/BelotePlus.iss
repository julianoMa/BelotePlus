; Inno Setup script for BelotePlus
; Built by .github/workflows/build-installer.yml - paths are relative to this file.

#ifndef MyAppVersion
  #define MyAppVersion "0.0.0"
#endif

#define MyAppName      "BelotePlus"
#define MyAppPublisher "Un Ange pour Juliano"
#define MyAppURL       "https://github.com/julianoMa/BelotePlus"
#define MyAppExeName   "BelotePlus.exe"

[Setup]
; IMPORTANT: if you already shipped an installer, replace this AppId with the one
; from your old .iss file, otherwise updates will install next to the old version.
AppId={{2F825E6B-5E2E-4CD5-846F-2BCA07F97955}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}/issues
AppUpdatesURL={#MyAppURL}/releases
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
LicenseFile=..\LICENSE.txt
SetupIconFile=..\static\img\icon.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
OutputDir=..\Output
OutputBaseFilename=beloteplus-setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

[Languages]
Name: "french";  MessagesFile: "compiler:Languages\French.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
; Everything PyInstaller produced: BelotePlus.exe + the _internal folder
Source: "..\dist\BelotePlus\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}";  Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent

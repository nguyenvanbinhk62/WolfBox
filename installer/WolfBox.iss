; Script Inno Setup 6 đóng gói WolfBox cho Windows x64
; Bản quyền © 2026 Vietdroid.com

#ifndef MyAppVersion
  #define MyAppVersion "1.0.0"
#endif
#ifndef MyAppWinVersion
  #define MyAppWinVersion "1.0.0.0"
#endif

#define MyAppName "WolfBox"
#define MyAppPublisher "WolfBox"
#define MyAppCopyright "© 2026 Vietdroid.com; bản sửa đổi WolfBox"
#define MyAppExeName "WolfBox.exe"

[Setup]
AppId={{C3D1F0B7-52E6-4A9D-8E14-6B0F7A93D25C}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppCopyright={#MyAppCopyright}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
LicenseFile=LICENSE_VI.txt
OutputDir=..
OutputBaseFilename=WolfBox-Setup
SetupIconFile=..\WolfBox.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
UninstallDisplayName={#MyAppName}
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog commandline
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes
RestartApplications=no
VersionInfoVersion={#MyAppWinVersion}
VersionInfoCompany={#MyAppPublisher}
VersionInfoDescription=Trình cài đặt WolfBox cho Windows
VersionInfoCopyright={#MyAppCopyright}
VersionInfoProductName={#MyAppName}
VersionInfoProductVersion={#MyAppVersion}

[Languages]
Name: "vietnamese"; MessagesFile: "compiler:Default.isl,Vietnamese.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[InstallDelete]
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "..\.installer-build\dist\WolfBox\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\{#MyAppName}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Comment: "WolfBox - Trình quản lý máy ảo Android 14 & 16 ({#MyAppCopyright})"
Name: "{autoprograms}\{#MyAppName}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"; Comment: "Gỡ cài đặt WolfBox"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon; Comment: "WolfBox - Trình quản lý máy ảo Android 14 & 16 ({#MyAppCopyright})"

[Run]
Filename: "{app}\{#MyAppExeName}"; Parameters: "--auto-setup"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent
Filename: "{app}\{#MyAppExeName}"; Parameters: "--auto-setup"; Flags: nowait skipifnotsilent; Check: ShouldLaunchAfterSilentUpdate

[Code]
function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  ResultCode: Integer;
begin
  { Close running WolfBox.exe ONLY (never use /T, which would kill this installer when launched by WolfBox auto-update!) }
  Exec(ExpandConstant('{sys}\taskkill.exe'), '/F /IM WolfBox.exe', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
  Sleep(450);
  Result := '';
end;

function ShouldLaunchAfterSilentUpdate: Boolean;
begin
  Result := ExpandConstant('{param:LAUNCHAFTERUPDATE|0}') <> '0';
  if not Result then
    Result := Pos('/LAUNCHAFTERUPDATE', Uppercase(GetCmdTail)) > 0;
end;

#define AppName "Pic-Thumbnailgrabber"
#define AppVersion "1.0.0"
#define AppUrl "https://github.com/mosasomo/Pic-Thumbnailgrabber"

[Setup]
AppId=mosasomo.Pic-Thumbnailgrabber
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher=mosasomo
AppPublisherURL={#AppUrl}
AppSupportURL={#AppUrl}/issues
DefaultDirName={localappdata}\Programs\Pic-Thumbnailgrabber
DisableDirPage=yes
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ChangesEnvironment=yes
UninstallDisplayIcon={app}\pic.exe
OutputDir=release
OutputBaseFilename=Pic-Thumbnailgrabber-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Files]
Source: "dist\pic\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "build\notices\*.txt"; DestDir: "{app}\licenses"; Flags: ignoreversion

[Code]
const
  EnvironmentKey = 'Environment';
  InstallKey = 'Software\mosasomo\Pic-Thumbnailgrabber';
  PathMarker = 'AddedPath';

function FindPathEntry(const Path, Directory: String; var EntryStart, EntryEnd: Integer): Boolean;
var
  I: Integer;
begin
  Result := False;
  EntryStart := 1;
  for I := 1 to Length(Path) + 1 do
    if (I > Length(Path)) or (Path[I] = ';') then
    begin
      if CompareText(RemoveBackslashUnlessRoot(Trim(Copy(Path, EntryStart, I - EntryStart))), Directory) = 0 then
      begin
        EntryEnd := I;
        Result := True;
        Exit;
      end;
      EntryStart := I + 1;
    end;
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  Directory, UserPath: String;
  EntryStart, EntryEnd: Integer;
begin
  if CurStep <> ssPostInstall then
    Exit;

  Directory := ExpandConstant('{app}');
  if not RegQueryStringValue(HKCU, EnvironmentKey, 'Path', UserPath) then
    UserPath := '';
  if FindPathEntry(UserPath, Directory, EntryStart, EntryEnd) then
    Exit;

  if UserPath <> '' then
    UserPath := UserPath + ';';
  if not RegWriteStringValue(HKCU, InstallKey, PathMarker, Directory) then
    RaiseException('Could not record the user PATH entry.');
  if not RegWriteExpandStringValue(HKCU, EnvironmentKey, 'Path', UserPath + Directory) then
  begin
    RegDeleteValue(HKCU, InstallKey, PathMarker);
    RaiseException('Could not update user PATH.');
  end;
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  Directory, UserPath: String;
  EntryStart, EntryEnd: Integer;
begin
  if CurUninstallStep <> usPostUninstall then
    Exit;
  if not RegQueryStringValue(HKCU, InstallKey, PathMarker, Directory) then
    Exit;

  if RegQueryStringValue(HKCU, EnvironmentKey, 'Path', UserPath) and
     FindPathEntry(UserPath, Directory, EntryStart, EntryEnd) then
  begin
    if EntryEnd <= Length(UserPath) then
      EntryEnd := EntryEnd + 1
    else if EntryStart > 1 then
      EntryStart := EntryStart - 1;
    Delete(UserPath, EntryStart, EntryEnd - EntryStart);
    if not RegWriteExpandStringValue(HKCU, EnvironmentKey, 'Path', UserPath) then
      Exit;
  end;
  RegDeleteValue(HKCU, InstallKey, PathMarker);
  RegDeleteKeyIfEmpty(HKCU, InstallKey);
end;

; Instalador de discargar para Windows (Inno Setup 6).
;
; Instalación POR USUARIO, sin privilegios de administrador: no aparece el
; aviso de UAC. Entrada en el menú de inicio, acceso directo opcional en el
; escritorio, y desinstalador registrado en "Configuración > Aplicaciones".
;
; El ejecutable NO se firma: Windows SmartScreen mostrará "Editor
; desconocido" en el primer arranque. Es una decisión tomada (ver README).
;
; Requiere que dist\discargar\ (salida de PyInstaller) y vendor\ffmpeg\bin\
; existan. Construir con:  ISCC packaging\installer.iss
; Salida:  installer\Output\discargar-<version>-setup.exe

#define AppName "discargar"
#define AppVersion "0.1.0"
#define AppPublisher "disca_japon"
#define AppExeName "discargar.exe"
#define AppUrl "https://discajapon.com"

[Setup]
; AppId fijo: no cambiar nunca (identifica la app para actualizar/desinstalar).
AppId={{1F55ECD8-23DF-41D2-822F-E7DA049DD760}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher={#AppPublisher}
AppPublisherURL={#AppUrl}
VersionInfoVersion={#AppVersion}

; --- Instalación por usuario, sin admin ---
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
UsePreviousAppDir=yes

; --- Solo x64 ---
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

; --- Salida ---
OutputDir=..\installer\Output
OutputBaseFilename=discargar-{#AppVersion}-setup
SetupIconFile=discargar.ico
UninstallDisplayIcon={app}\{#AppExeName}
UninstallDisplayName={#AppName}
WizardStyle=modern
Compression=lzma2/max
SolidCompression=yes

[Languages]
Name: "en"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
; App empaquetada por PyInstaller (onedir).
Source: "..\dist\discargar\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion
; ffmpeg empaquetado: paths.bundled_ffmpeg_dir() lo busca en {app}\ffmpeg\
; cuando la app corre congelada (ver src\discargar\paths.py).
Source: "..\vendor\ffmpeg\bin\*"; DestDir: "{app}\ffmpeg"; Flags: recursesubdirs ignoreversion

[Icons]
; AppUserModelID debe coincidir con el que fija la app en tiempo de ejecución
; (app.py: SetCurrentProcessExplicitAppUserModelID) para que la ventana se
; agrupe en la barra de tareas bajo este acceso directo.
Name: "{group}\{#AppName}"; Filename: "{app}\{#AppExeName}"; AppUserModelID: "discajapon.discargar"
Name: "{group}\{cm:UninstallProgram,{#AppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExeName}"; AppUserModelID: "discajapon.discargar"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExeName}"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent

[Code]
// Al terminar de desinstalar, decir EXPLÍCITAMENTE qué pasa con los datos
// del usuario (config, motor descargado, logs) y ofrecer borrarlos.
// discargar nunca los borra por su cuenta sin preguntar.
procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  DataDir: string;
begin
  if CurUninstallStep = usPostUninstall then
  begin
    DataDir := ExpandConstant('{localappdata}\discargar');
    if DirExists(DataDir) then
    begin
      if MsgBox(
           'discargar deja tus datos de usuario en:' + #13#10#13#10 +
           DataDir + #13#10#13#10 +
           'Ahí están tu tema (theme.toml), la copia privada de yt-dlp, deno y '
           + 'ffmpeg, y los logs.' + #13#10#13#10 +
           '¿Borrar también esa carpeta?' + #13#10 +
           '  Sí  = se elimina todo.' + #13#10 +
           '  No  = se conserva (podrás reinstalar sin volver a descargar el motor).',
           mbConfirmation, MB_YESNO or MB_DEFBUTTON2) = IDYES then
      begin
        DelTree(DataDir, True, True, True);
        MsgBox('Carpeta de datos eliminada.', mbInformation, MB_OK);
      end
      else
        MsgBox('Se conservó la carpeta de datos:' + #13#10 + DataDir,
               mbInformation, MB_OK);
    end;
  end;
end;

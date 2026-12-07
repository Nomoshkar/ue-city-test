<#
.SYNOPSIS
  Build a one-click Windows installer from a staged UE packaged build.

.DESCRIPTION
  Generates an Inno Setup script for the staged game folder and compiles it.
  Inno Setup 6.5+ removed the 2 GB per-file limit; installers larger than 4 GB
  are emitted as a small setup EXE plus numbered slices (setup-1.bin, ...).

  The installer is per-user (no UAC), defaults to
  %LOCALAPPDATA%\Programs\CitySample, and offers to launch the game when done.

.EXAMPLE
  powershell -File build_installer.ps1 -StagedDir F:\Builds\CitySample\Windows
#>
param(
  [Parameter(Mandatory = $true)]
  [string]$StagedDir,

  [string]$OutDir = "F:\Builds\Installer",
  [string]$AppName = "City Sample",
  [string]$ExeName = "CitySample.exe",
  [string]$Version = "1.0.0",
  [string]$Publisher = "Nomoshkar",
  [long]$SliceSize = 3900000000
)

$ErrorActionPreference = "Stop"

$iscc = @(
  "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe",
  "C:\Program Files (x86)\Inno Setup 6\ISCC.exe",
  "C:\Program Files\Inno Setup 6\ISCC.exe"
) | Where-Object { Test-Path $_ } | Select-Object -First 1

if (-not $iscc) { throw "Inno Setup 6 not found. Install it with: winget install JRSoftware.InnoSetup" }
if (-not (Test-Path (Join-Path $StagedDir $ExeName))) {
  throw "Staged build not found: $(Join-Path $StagedDir $ExeName)"
}

$StagedDir = (Resolve-Path $StagedDir).Path
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$OutDir = (Resolve-Path $OutDir).Path

$files = Get-ChildItem -LiteralPath $StagedDir -Recurse -File
$bytes = ($files | Measure-Object Length -Sum).Sum
Write-Host ("Staged build: {0:N1} GB in {1:N0} files" -f ($bytes / 1GB), $files.Count)

$safeName = ($AppName -replace '[^A-Za-z0-9]', '')
$baseName = "${safeName}Setup"
$issPath = Join-Path $OutDir "$baseName.iss"

# Stable AppId so a newer installer upgrades instead of installing side by side.
$md5 = [System.Security.Cryptography.MD5]::Create()
$hash = $md5.ComputeHash([System.Text.Encoding]::UTF8.GetBytes("CitySampleInstaller|$AppName"))
$appId = "{{" + ([System.Guid]::new([byte[]]$hash)).ToString().ToUpper() + "}}"

$iss = @"
[Setup]
AppId=$appId
AppName=$AppName
AppVersion=$Version
AppPublisher=$Publisher
DefaultDirName={localappdata}\Programs\$safeName
DefaultGroupName=$AppName
DisableProgramGroupPage=yes
DisableWelcomePage=no
OutputDir=$OutDir
OutputBaseFilename=$baseName
Compression=none
SolidCompression=no
DiskSpanning=yes
DiskSliceSize=$SliceSize
SlicesPerDisk=1
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0.19041
WizardStyle=modern
SetupLogging=yes
UninstallDisplayName=$AppName
UninstallDisplayIcon={app}\$ExeName
VersionInfoVersion=$Version
VersionInfoCompany=$Publisher
VersionInfoDescription=$AppName Installer

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional icons:"

[Files]
Source: "$StagedDir\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\$AppName"; Filename: "{app}\$ExeName"; WorkingDir: "{app}"
Name: "{autodesktop}\$AppName"; Filename: "{app}\$ExeName"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\Engine\Extras\Redist\en-us\vc_redist.x64.exe"; Parameters: "/quiet /norestart"; StatusMsg: "Installing Microsoft Visual C++ runtime..."; Flags: waituntilterminated skipifdoesntexist
Filename: "{app}\$ExeName"; Description: "Launch $AppName"; WorkingDir: "{app}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}\Saved"
"@

Set-Content -LiteralPath $issPath -Value $iss -Encoding UTF8
Write-Host "Compiling installer (this copies the payload; expect it to take a while)..."
& $iscc $issPath
if ($LASTEXITCODE -ne 0) { throw "ISCC failed with exit code $LASTEXITCODE" }

$outputs = Get-ChildItem -LiteralPath $OutDir -Filter "$baseName*" |
  Sort-Object Name |
  Select-Object Name, @{N = 'GB'; E = { [math]::Round($_.Length / 1GB, 2) } }
$outputs | Format-Table -AutoSize
Write-Host "Installer written to $OutDir"

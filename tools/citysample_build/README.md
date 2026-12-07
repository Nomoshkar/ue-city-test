# City Sample — Windows build

Packages the full **City Sample** project (Fab / Epic Games Launcher) as a Windows
Shipping build, then wraps the staged build in a one-click Inno Setup installer.

## Prerequisites

- Unreal Engine **5.9** at `D:\Tools\UE_5.9`
- Visual Studio 2022 **Build Tools** with the C++ workload
  (`winget install Microsoft.VisualStudio.2022.BuildTools --override "--add Microsoft.VisualStudio.Workload.VCTools --includeRecommended"`)
- .NET Framework 4.8 **Developer Pack** (UBT builds `SwarmInterface`)
- Inno Setup 6.5+ (`winget install JRSoftware.InnoSetup`) — 6.5 removed the 2 GB
  setup/slice limit, so large installers are possible.
- City Sample project at `F:\Projects\Unreal Projects\CitySample`

## 1. Point the project at 5.9

The Fab project ships with `"EngineAssociation": "5.8"`. Change it to `5.9`
(a backup is kept as `CitySample.uproject.5.8.bak`).

## 2. Patch the 5.9 API break

UE 5.9 changed `FMassRepresentationSubsystemSharedFragment::RepresentationSubsystem`
from a raw pointer to `TWeakObjectPtr`. Nine assignment sites in City Sample
implicitly converted it; 5.9 rejects that. Each now ends in `.Get()`:

- `Plugins/Traffic/.../MassTrafficDriverVisualizationProcessor.cpp`
- `Plugins/Traffic/.../MassTrafficLightRepresentationActorManagement.cpp`
- `Plugins/Traffic/.../MassTrafficLightVisualizationProcessor.cpp`
- `Plugins/Traffic/.../MassTrafficParkedVehicleVisualizationProcessor.cpp`
- `Plugins/Traffic/.../MassTrafficTrailerVisualizationProcessor.cpp`
- `Plugins/Traffic/.../MassTrafficVehicleRepresentationActorManagement.cpp`
- `Plugins/Traffic/.../MassTrafficVehicleVisualizationProcessor.cpp`
- `Source/CitySample/Crowd/CrowdVisualizationCustomDataProcessor.cpp`
- `Plugins/CitySampleMassCrowd/.../MassCrowdUpdateISMVertexAnimationProcessor.cpp`

## 3. Build the editor target

```
"D:\Tools\UE_5.9\Engine\Build\BatchFiles\Build.bat" CitySampleEditor Win64 Development ^
  -project="F:\Projects\Unreal Projects\CitySample\CitySample.uproject" -WaitMutex -NoHotReload
```

This is required before cooking: `BuildCookRun` uses `UnrealEditor-Cmd.exe`.

## 4. Package

```
tools\citysample_build\package_windows.bat
```

Equivalent UAT call:

```
RunUAT.bat BuildCookRun -project=... -noP4 -platform=Win64 -clientconfig=Shipping ^
  -build -cook -map=Big_City_LVL+Small_City_LVL -stage -pak -iostore -compressed ^
  -prereqs -archive -archivedirectory=F:\Builds\CitySample -unattended -utf8output ^
  -nodebuginfo -distribution
```

Output lands in `F:\Builds\CitySample\Windows`.

Measured on this machine (Ryzen 9 7900X, 32 GB RAM, RTX 4080 Super):

- Cook + stage + archive: **2h 14m**
- Cooked packages: ~20k
- Staged build: **18.1 GiB** (17.65 GB `CitySample-Windows.ucas`, 54,501 files in the pak manifest)
- `Big_City_LVL` renders correctly in the packaged build.

City Sample is memory-hungry but the full cook fits in 32 GB + the system-managed
page file.

## 5. Installer

```
powershell -File tools\citysample_build\build_installer.ps1 ^
  -StagedDir F:\Builds\CitySample\Windows -OutDir F:\Builds\Installer
```

Builds a per-user installer (`%LOCALAPPDATA%\Programs\CitySample`) and emits
`CitySampleSetup.exe` plus `-1.bin` ... `-5.bin` slices of ~3.63 GiB each
(18.1 GiB total). Inno Setup 6.5+ allows slices near 4 GB; keep all six files
in one folder and Setup picks them up automatically.

The compile takes ~2 minutes; the payload is stored uncompressed because UE
paks are already Oodle-compressed. Install takes ~2 minutes; silent install:

```
CitySampleSetup.exe /VERYSILENT /SUPPRESSMSGBOXES /NORESTART /DIR=D:\Games\CitySample
```

Verified: silent install → launch → uninstall on this machine.

## 6. Publishing

The installer is 6 files / 18.1 GiB. Free hosting options:

- **GitHub Releases**: needs re-slicing to <2 GiB (10 parts + setup).
- **Cloudflare R2**: 18 GB costs about $0.27/month, egress free; the 3.63 GiB
  slices can be uploaded as-is.
- **Local/external drive**: the slices are already in `F:\Builds\Installer`.

Public redistribution of the packaged build should be checked against the Fab
listing license; do not publish the raw project or assets.

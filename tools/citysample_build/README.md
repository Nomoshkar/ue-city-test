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

City Sample is enormous (104 GB source project). The cook is memory-hungry;
on a 32 GB machine keep the page file large and expect a long run.

## 5. Installer

```
powershell -File tools\citysample_build\build_installer.ps1 ^
  -StagedDir F:\Builds\CitySample\Windows -OutDir F:\Builds\Installer
```

Builds a per-user installer (`%LOCALAPPDATA%\Programs\CitySample`) and emits
`<name>Setup.exe` plus `-1.bin`, `-2.bin`, ... slices of ~3.9 GB each.
Inno Setup can produce a single EXE up to ~4 GB; anything larger must be sliced.

## Licensing

City Sample content is Epic Games content under the Unreal Engine EULA / Fab
license. A packaged, non-extractable game build may be shared, but redistributing
the raw project or its assets is not permitted. Review the Fab listing before
publishing the installer publicly.

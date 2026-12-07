# City Sample downloader / one-click installer

A small Windows app (45.7 MB, self-contained .NET 9) that turns a multi-part
GitHub release into a one-click install.

- Downloads each `CitySampleSetup-*.bin` part from the GitHub release into a
  folder of the user's choosing, resuming partial parts with HTTP Range.
- Verifies every part against SHA-256 hashes compiled in from `Assets.cs`.
- Runs `CitySampleSetup.exe /SILENT` from the same folder (all slices sit next
  to the setup file, so Inno Setup never asks for another "disk").
- Optionally launches the game and optionally deletes the 18 GiB of downloads.

`Assets.cs` is generated from the real installer files and is the only file that
changes between releases:

```powershell
$rows = foreach ($f in Get-ChildItem F:\Builds\Installer -File |
    Where-Object { $_.Name -eq 'CitySampleSetup.exe' -or $_.Name -like 'CitySampleSetup-*.bin' } |
    Sort-Object Name) {
    '    new("{0}", {1}L, "{2}"),' -f $f.Name, $f.Length,
        (Get-FileHash $f.FullName -Algorithm SHA256).Hash
}
"internal static readonly Asset[] Files = {`n$($rows -join "`n")`n};"
```

Build:

```powershell
dotnet publish -c Release -r win-x64 --self-contained true `
  -p:PublishSingleFile=true -p:EnableCompressionInSingleFile=true `
  -o F:\Builds\Downloader
```

Test the whole chain without re-downloading the payload by pointing the app at
the folder that already holds the installer files:

```powershell
F:\Builds\Downloader\CitySampleInstaller.exe `
  --download-dir F:\Builds\Installer `
  --install-dir  F:\Builds\InstallTest `
  --auto
```

`--auto` runs verification and installation unattended (exit 0 on success), and
writes `auto-error.txt` with details on failure. This is how the release pieces
are validated before publishing.

## Publish

```powershell
$gh = 'C:\Program Files\GitHub CLI\gh.exe'
& $gh release create citysample-windows-v1 --repo Nomoshkar/ue-city-test `
    --title "City Sample - Windows" --notes-file F:\Builds\Release\notes.md `
    --draft --target main

& $gh release upload citysample-windows-v1 --repo Nomoshkar/ue-city-test `
    --clobber F:\Builds\Installer\CitySampleSetup.exe `
               F:\Builds\Release\SHA256SUMS.txt `
               F:\Builds\Downloader\CitySampleInstaller.exe

# payload last, it takes hours
& $gh release upload citysample-windows-v1 --repo Nomoshkar/ue-city-test `
    --clobber (Get-ChildItem F:\Builds\Installer -Filter 'CitySampleSetup-*.bin').FullName

& $gh release edit citysample-windows-v1 --repo Nomoshkar/ue-city-test --draft=false
```

Guidance baked in from earlier testing:

- Slices must stay under 2 GiB for GitHub (the build uses 1.9 GB).
- Upload the payload last so the downloader is never published before its parts.
- Release is drafted and only made public once every part is uploaded.
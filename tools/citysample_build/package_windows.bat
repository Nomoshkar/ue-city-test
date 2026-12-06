@echo off
setlocal

REM Package the installed City Sample project as a Windows Shipping build.
REM Usage: package_windows.bat [archive_dir]
REM
REM Requires UE 5.9 and the CitySampleEditor target already built once
REM (Build.bat CitySampleEditor Win64 Development -project=...).

set "UE_ROOT=D:\Tools\UE_5.9"
set "PROJECT=F:\Projects\Unreal Projects\CitySample\CitySample.uproject"
set "ARCHIVE=%~1"
if "%ARCHIVE%"=="" set "ARCHIVE=F:\Builds\CitySample"

if not exist "%UE_ROOT%\Engine\Build\BatchFiles\RunUAT.bat" (
  echo ERROR: RunUAT.bat not found under %UE_ROOT%
  exit /b 1
)
if not exist "%PROJECT%" (
  echo ERROR: project not found: %PROJECT%
  exit /b 1
)

echo Packaging %PROJECT%
echo Archive:  %ARCHIVE%
echo.

call "%UE_ROOT%\Engine\Build\BatchFiles\RunUAT.bat" BuildCookRun ^
  -project="%PROJECT%" ^
  -noP4 ^
  -platform=Win64 ^
  -clientconfig=Shipping ^
  -build ^
  -cook ^
  -map=Big_City_LVL+Small_City_LVL ^
  -stage ^
  -pak ^
  -iostore ^
  -compressed ^
  -prereqs ^
  -archive ^
  -archivedirectory="%ARCHIVE%" ^
  -unattended ^
  -utf8output ^
  -nodebuginfo ^
  -distribution

set "RC=%ERRORLEVEL%"
echo.
echo RunUAT exit code: %RC%
exit /b %RC%

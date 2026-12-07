: << 'CMDBLOCK'
@echo off
setlocal
set "HOOK_DIR=%~dp0"
set "TARGET_SCRIPT=%HOOK_DIR%session_start.py"
if not exist "%TARGET_SCRIPT%" (
    echo {}
    exit /b 0
)

set "PY_EXE="
if defined SystemRoot (
    for /f "delims=" %%P in ('"%SystemRoot%\System32\where.exe" $PATH:python.exe 2^>nul') do (
        if not defined PY_EXE (
            if /i not "%%~dpP"=="%LOCALAPPDATA%\Microsoft\WindowsApps\" set "PY_EXE=%%P"
        )
    )
)
if defined PY_EXE (
    "%PY_EXE%" "%TARGET_SCRIPT%"
    exit /b %ERRORLEVEL%
)

set "PY_LAUNCHER="
if defined SystemRoot (
    for /f "delims=" %%P in ('"%SystemRoot%\System32\where.exe" $PATH:py.exe 2^>nul') do (
        if not defined PY_LAUNCHER set "PY_LAUNCHER=%%P"
    )
)
if defined PY_LAUNCHER (
    "%PY_LAUNCHER%" -3 "%TARGET_SCRIPT%"
    exit /b %ERRORLEVEL%
)

echo {}
exit /b 0
CMDBLOCK

case "$0" in
  */*|*\\*) SCRIPT_DIR="${0%[/\\]*}" ;;
  *) SCRIPT_DIR="." ;;
esac
TARGET_SCRIPT="${SCRIPT_DIR}/session_start.py"
if [ ! -f "$TARGET_SCRIPT" ]; then
  printf '{}\n'
  exit 0
fi

if command -v python3 >/dev/null 2>&1; then
  exec python3 "$TARGET_SCRIPT"
elif command -v python >/dev/null 2>&1; then
  exec python "$TARGET_SCRIPT"
else
  printf '{}\n'
  exit 0
fi

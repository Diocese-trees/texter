: << 'CMDBLOCK'
@echo off
if "%~1"=="" (
    echo {}
    exit /b 0
)
setlocal
set "HOOK_DIR=%~dp0"

where py >nul 2>nul
if %ERRORLEVEL%==0 (
    py -3 "%HOOK_DIR%%~1" %2 %3 %4 %5 %6 %7 %8 %9
    exit /b %ERRORLEVEL%
)

where python >nul 2>nul
if %ERRORLEVEL%==0 (
    python "%HOOK_DIR%%~1" %2 %3 %4 %5 %6 %7 %8 %9
    exit /b %ERRORLEVEL%
)

echo {}
exit /b 0
CMDBLOCK

case "$0" in
  */*|*\*) SCRIPT_DIR="${0%[/\]*}" ;;
  *) SCRIPT_DIR="." ;;
esac
SCRIPT_NAME="$1"
shift

if command -v python3 >/dev/null 2>&1; then
  exec python3 "${SCRIPT_DIR}/${SCRIPT_NAME}" "$@"
elif command -v python >/dev/null 2>&1; then
  exec python "${SCRIPT_DIR}/${SCRIPT_NAME}" "$@"
else
  printf '{}
'
  exit 0
fi

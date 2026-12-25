@echo off
rem Prints the saved account. Usage: tools\export.cmd json  or  tools\export.cmd csv
setlocal
if "%COBOL_HOME%"=="" set "COBOL_HOME=C:\GnuCOBOL32"
if not exist "%~dp0..\build\accountexport.exe" call "%~dp0build.cmd" >&2 || exit /b 1
call "%COBOL_HOME%\set_env.cmd" >nul
if "%ACCOUNT_FILE%"=="" (
  if not exist "%~dp0..\data" mkdir "%~dp0..\data"
  set "ACCOUNT_FILE=%~dp0..\data\account.dat"
)
"%~dp0..\build\accountexport.exe" %1

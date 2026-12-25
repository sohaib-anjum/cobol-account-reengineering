@echo off
rem Builds the program if needed, then runs it with the GnuCOBOL DLLs on the PATH.
setlocal
if "%COBOL_HOME%"=="" set "COBOL_HOME=C:\GnuCOBOL32"
if not exist "%~dp0..\build\accountsystem.exe" call "%~dp0build.cmd" || exit /b 1
call "%COBOL_HOME%\set_env.cmd" >nul
if "%ACCOUNT_FILE%"=="" (
  if not exist "%~dp0..\data" mkdir "%~dp0..\data"
  set "ACCOUNT_FILE=%~dp0..\data\account.dat"
)
"%~dp0..\build\accountsystem.exe"

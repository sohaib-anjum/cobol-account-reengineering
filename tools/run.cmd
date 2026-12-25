@echo off
rem Builds the program if needed, then runs it with the GnuCOBOL DLLs on the PATH.
setlocal
if "%COBOL_HOME%"=="" set "COBOL_HOME=C:\GnuCOBOL32"
if not exist "%~dp0..\build\accountsystem.exe" call "%~dp0build.cmd" || exit /b 1
call "%COBOL_HOME%\set_env.cmd" >nul
"%~dp0..\build\accountsystem.exe"

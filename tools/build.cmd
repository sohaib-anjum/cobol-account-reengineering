@echo off
rem Builds the account system and the export program with GnuCOBOL.
rem Usage: tools\build.cmd [extra cobc flags, e.g. -debug]
rem Set COBOL_HOME if GnuCOBOL is not in C:\GnuCOBOL32.
setlocal
if "%COBOL_HOME%"=="" set "COBOL_HOME=C:\GnuCOBOL32"
if not exist "%COBOL_HOME%\set_env.cmd" (
  echo GnuCOBOL not found in %COBOL_HOME%
  exit /b 1
)
call "%COBOL_HOME%\set_env.cmd" >nul
cd /d "%~dp0.."
if not exist build mkdir build
cobc -x -I copybooks %* main.cob console.cob operations.cob amount.cob account.cob data.cob -o build\accountsystem.exe
if errorlevel 1 (
  echo Build failed. If the program is still open, close it and try again.
  exit /b 1
)
cobc -x -I copybooks %* export.cob data.cob -o build\accountexport.exe
if errorlevel 1 exit /b 1
echo Built build\accountsystem.exe and build\accountexport.exe

@echo off
setlocal
if defined JOB_PYTHON goto custom
where py.exe >nul 2>nul
if errorlevel 1 goto python
py -3 -c "import sys;sys.exit(sys.version_info < (3,10))" >nul 2>nul
if not errorlevel 1 goto launcher
:python
python -c "import sys;sys.exit(sys.version_info < (3,10))" >nul 2>nul
if not errorlevel 1 goto defaultpython
for /f "delims=" %%P in ('powershell.exe -NoProfile -Command "Get-AppxPackage OpenAI.CodexPrimaryRuntime* | Sort-Object Version -Descending | ForEach-Object { Join-Path $_.InstallLocation 'dependencies\python\python.exe' } | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1"') do set "JOB_PYTHON=%%P"
:custom
if not defined JOB_PYTHON (
  echo Install Python 3.10 or newer.
  exit /b 1
)
"%JOB_PYTHON%" "%~dp0tracker.py" %*
exit /b %errorlevel%
:launcher
py -3 "%~dp0tracker.py" %*
exit /b %errorlevel%
:defaultpython
python "%~dp0tracker.py" %*
exit /b %errorlevel%

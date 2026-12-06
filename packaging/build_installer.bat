@echo off
rem Builds dist\NFreeVo.exe (PyInstaller, one file) and dist_installer\NFreeVo-Setup-<version>.exe (Inno Setup).
rem Needs: 64-bit Python 3.10+ (py launcher) and Inno Setup 6.3+.
setlocal
cd /d "%~dp0\.."

if not exist ".venv-build\Scripts\python.exe" (
    py -3 -m venv .venv-build
    if errorlevel 1 goto :fail
)
call ".venv-build\Scripts\activate.bat"

echo [1/3] Installing build dependencies...
python -m pip install --upgrade pip
python -m pip install "PySide6>=6.6" "python-docx>=1.1" "pypdfium2>=4.28" "openpyxl>=3.1" pyinstaller
if errorlevel 1 goto :fail

echo [2/3] Building the single-file app with PyInstaller...
pyinstaller packaging\NFreeVo.spec --noconfirm --clean --distpath dist --workpath build
if errorlevel 1 goto :fail
if not exist "dist\NFreeVo.exe" (
    echo dist\NFreeVo.exe was not created.
    goto :fail
)

echo [3/3] Building the installer with Inno Setup...
set "ISCC="
for %%P in ("%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe" "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" "%ProgramFiles%\Inno Setup 6\ISCC.exe") do (
    if exist "%%~P" set "ISCC=%%~P"
)
if not defined ISCC (
    echo Inno Setup 6 was not found. Install it from https://jrsoftware.org/isdl.php and run this file again.
    echo dist\NFreeVo.exe is already built and can be started on its own.
    goto :fail
)
"%ISCC%" packaging\installer.iss
if errorlevel 1 goto :fail

echo.
<<<<<<< HEAD
echo Done: dist_installer\NFreeVo-Setup-0.9.1.exe
=======
echo Done: dist_installer\NFreeVo-Setup-0.9.0.exe
>>>>>>> bc84f0dd8a41a3be3f0477d9bf5e9687b1f4934b
pause
exit /b 0

:fail
echo.
echo Build stopped. Read the message above this line.
pause
exit /b 1

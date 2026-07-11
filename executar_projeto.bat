@echo off
setlocal
cd /d %~dp0

if not exist .venv (
    echo Criando ambiente virtual...
    py -m venv .venv
)

call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m src.run_all

if errorlevel 1 (
    echo.
    echo O projeto encontrou um erro.
    pause
    exit /b 1
)

echo.
echo Projeto executado com sucesso.
echo Consulte as pastas images, outputs e database.
pause

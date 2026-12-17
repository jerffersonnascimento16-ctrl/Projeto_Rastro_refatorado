@echo off
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Criando ambiente Python...
    py -m venv .venv
)

call .venv\Scripts\activate.bat
python -m pip install -r requirements.txt

echo.
echo Iniciando Projeto Rastro...
echo Acesse: http://127.0.0.1:5000
echo Para outros computadores da rede, use o IP deste computador.
echo Para encerrar, pressione CTRL+C.
echo.
python app.py
pause

@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo === Gestao de Academia - Django ===
if not exist venv (
    echo Criando ambiente virtual...
    python -m venv venv
)
call venv\Scripts\activate
echo Instalando dependencias...
pip install -r requirements.txt -q
python manage.py migrate
python manage.py popular
echo.
echo Abra no navegador: http://127.0.0.1:8000/
python manage.py runserver

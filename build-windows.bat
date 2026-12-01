@echo off
cd /d "%~dp0"
python -m pip install -r requirements-integrations.txt reportlab pyinstaller
if errorlevel 1 exit /b 1
python -m PyInstaller --noconfirm --onefile --windowed --name DataGuard-QA --collect-all sqlalchemy --hidden-import psycopg --hidden-import pymysql --hidden-import pyodbc launch.py

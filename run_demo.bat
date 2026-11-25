@echo off
REM One-command demo setup for Windows
cd /d %~dp0
py -m venv .venv
call .venv\Scripts\activate
pip install -q -r requirements.txt
python manage.py migrate
python manage.py fetch_seed_images
python manage.py seed_demo --reset
python manage.py test
echo.
echo Open http://127.0.0.1:8000  (student: priya_s / Priya#Swap26   admin: admin / Admin#Swap26 - all logins in DEMO_ACCOUNTS.md)
python manage.py runserver

@echo off
cd /d C:\Docs\New_Cameron
C:\Users\dubes\AppData\Local\Programs\Python\Python313\python.exe -m uvicorn server.app:app --host 0.0.0.0 --port 8000
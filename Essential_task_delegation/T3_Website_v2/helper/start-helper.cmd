@echo off
rem The local helper for the website: listens on http://127.0.0.1:8765, this computer only. Close this window to stop it.
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
"%~dp0..\..\..\cse499\Scripts\python.exe" helper.py
pause

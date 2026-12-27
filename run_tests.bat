@echo off
echo ========================================================
echo       LUMORA Research Assistant - Integration Tests
echo ========================================================
python "%~dp0backend\tests\test_api.py"
pause

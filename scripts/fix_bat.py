# scripts/fix_bat.py — запись ОБНОВИТЬ_ЗАПЧАСТИ.bat в чистой кодировке CP1251 с CRLF
import os

content = """@echo off
chcp 1251 >nul
cd /d "%~dp0mirmotorov-astro"

echo ========================================================
echo   ОБНОВЛЕНИЕ И ВЫГРУЗКА САЙТА (МИР МОТОРОВ)
echo ========================================================
echo.
echo 1 - БЫСТРО: Собрать и выгрузить страницы сайта (~30 сек)
echo     Сервис, О нас, Доставка, Лизинг, Акции, Кредит, Главная
echo.
echo 2 - ПОЛНЫЙ ЦИКЛ: Обновить 1С + CSV + Собрать + Выгрузить ВСЕ
echo     Включая 8000 запчастей, с авто-докачкой при сбоях
echo.
echo 3 - Только обновить данные (остатки 1С + YML-фид)
echo.
echo 4 - Только локальная сборка сайта (npm run build)
echo.
set opt=1
set /p opt="Выберите действие [1, 2, 3 или 4] (по умолчанию 1): "

if "%opt%"=="1" goto DO_1
if "%opt%"=="2" goto DO_2
if "%opt%"=="3" goto DO_3
if "%opt%"=="4" goto DO_4
goto DO_1

:DO_1
echo.
echo ========================================================
echo [1/2] Сборка сайта (npm run build)...
echo ========================================================
call npm run build
if errorlevel 1 goto ERR
echo.
echo ========================================================
echo [2/2] Быстрая выгрузка страниц на сервер Reg.ru...
echo ========================================================
node scripts\\deploy-pages.mjs
if errorlevel 1 goto ERR
echo.
echo [OK] Страницы сайта успешно обновлены на сервере!
goto END

:DO_2
echo.
echo ========================================================
echo [1/4] Обновление техники из CSV...
echo ========================================================
call npm run import -- product.csv
if errorlevel 1 goto ERR
echo.
echo ========================================================
echo [2/4] Обновление остатков и цен запчастей...
echo ========================================================
python scripts\\merge_parts.py
if errorlevel 1 goto ERR
echo.
echo ========================================================
echo [3/4] Полная сборка сайта (npm run build)...
echo ========================================================
call npm run build
if errorlevel 1 goto ERR
echo.
echo ========================================================
echo [4/4] Полная выгрузка на сервер по FTP (reg.ru)...
echo ========================================================
node scripts\\ftp-deploy.mjs
if errorlevel 1 goto ERR
echo.
echo [OK] Весь сайт успешно обновлен на сервере!
goto END

:DO_3
echo.
echo [1/1] Обновление остатков и цен...
python scripts\\merge_parts.py
if errorlevel 1 goto ERR
echo [OK] Готово! Данные каталога и YML-фид обновлены.
goto END

:DO_4
echo.
echo [1/1] Сборка сайта (npm run build)...
call npm run build
if errorlevel 1 goto ERR
echo [OK] Сайт успешно собран в папку dist!
goto END

:ERR
echo.
echo [ОШИБКА] Произошел сбой при выполнении операции!
echo.

:END
echo.
echo ========================================================
pause
"""

bat_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'ОБНОВИТЬ_ЗАПЧАСТИ.bat'))
# Нормализуем переносы строк на Windows CRLF (\r\n)
crlf_content = content.replace('\r\n', '\n').replace('\n', '\r\n')
with open(bat_path, 'wb') as f:
    f.write(crlf_content.encode('cp1251'))

print(f"File successfully saved to {bat_path} in CP1251 with CRLF!")

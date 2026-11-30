# scripts/fix_bat.py — запись ОБНОВИТЬ_ЗАПЧАСТИ.bat в чистой кодировке CP1251 с CRLF
import os

content = """@echo off
chcp 1251 >nul
cd /d "%~dp0mirmotorov-astro"

echo ========================================================
echo   БЫСТРОЕ ОБНОВЛЕНИЕ И ВЫГРУЗКА САЙТА (AODES-KRASNOYARSK)
echo ========================================================
echo.
echo 1 - ОБЩИЕ СТРАНИЦЫ (быстро: главная, баннеры, сервис, о нас, доставка)
echo     Собирает сайт и выгружает только общие страницы и стили
echo.
echo 2 - ТЕХНИКА (быстро: квадроциклы, снегоходы, лодки, моторы)
echo     Импорт product.csv + сборка + выгрузка каталога техники и фото
echo.
echo 3 - ЗАПЧАСТИ И ОСТАТКИ (быстро: ostatki.xls + price.xls + фото)
echo     Слияние 1С + сборка + выгрузка изменившихся товаров, цен и фото
echo.
echo 4 - ПОЛНАЯ ПЕРЕЗАПИСЬ ВСЕГО САЙТА (редкий случай)
echo     Импорт техники + остатки 1С + сборка + полная выгрузка всех файлов
echo.
set opt=3
set /p opt="Выберите действие [1, 2, 3 или 4] (по умолчанию 3): "

if "%opt%"=="1" goto DO_1
if "%opt%"=="2" goto DO_2
if "%opt%"=="3" goto DO_3
if "%opt%"=="4" goto DO_4
goto DO_3

:DO_1
echo.
echo ========================================================
echo [1/2] Сборка сайта (npm run build)...
echo ========================================================
call npm run build
if errorlevel 1 goto ERR
echo.
echo ========================================================
echo [2/2] Быстрая выгрузка общих страниц на сервер...
echo ========================================================
node scripts\\deploy-smart.mjs --mode=pages
if errorlevel 1 goto ERR
echo.
echo [OK] Общие страницы сайта успешно обновлены на сервере!
goto END

:DO_2
echo.
echo ========================================================
echo [1/3] Обновление техники из CSV (product.csv)...
echo ========================================================
call npm run import -- product.csv
if errorlevel 1 goto ERR
echo.
echo ========================================================
echo [2/3] Сборка сайта (npm run build)...
echo ========================================================
call npm run build
if errorlevel 1 goto ERR
echo.
echo ========================================================
echo [3/3] Быстрая выгрузка раздела техники и фото...
echo ========================================================
node scripts\\deploy-smart.mjs --mode=technique
if errorlevel 1 goto ERR
echo.
echo [OK] Раздел техники успешно обновлён на сервере!
goto END

:DO_3
echo.
echo ========================================================
echo [1/3] Обновление остатков и цен из 1С (ostatki.xls + price.xls)...
echo ========================================================
python scripts\\merge_parts.py
if errorlevel 1 goto ERR
echo.
echo ========================================================
echo [2/3] Сборка сайта (npm run build)...
echo ========================================================
call npm run build
if errorlevel 1 goto ERR
echo.
echo ========================================================
echo [3/3] Быстрая выгрузка запчастей, аксессуаров, фото и YML...
echo ========================================================
node scripts\\deploy-smart.mjs --mode=parts
if errorlevel 1 goto ERR
echo.
echo [OK] Запчасти, цены, остатки и фото успешно обновлены на сервере!
goto END

:DO_4
echo.
echo ========================================================
echo [1/4] Обновление техники из CSV (product.csv)...
echo ========================================================
call npm run import -- product.csv
if errorlevel 1 goto ERR
echo.
echo ========================================================
echo [2/4] Обновление остатков и цен из 1С (ostatki.xls + price.xls)...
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
echo [4/4] Полная перезапись всего сайта на сервере...
echo ========================================================
node scripts\\deploy-smart.mjs --mode=full
if errorlevel 1 goto ERR
echo.
echo [OK] Весь сайт полностью перезаписан на сервере!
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
crlf_content = content.replace('\r\n', '\n').replace('\n', '\r\n')
with open(bat_path, 'wb') as f:
    f.write(crlf_content.encode('cp1251'))

print(f"File successfully saved to {bat_path} in CP1251 with CRLF!")

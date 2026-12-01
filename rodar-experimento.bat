@echo off
rem ============================================================================
rem  EXPERIMENTO 3D - Habonim Dror Brasil
rem  Roda o visual experimental na porta 8001, ao lado do site normal (porta 8000).
rem  Usa o ambiente Python (.venv) e o .env da pasta original do projeto:
rem  o experimento so muda o visual (templates, CSS e JS); banco e painel sao os mesmos.
rem
rem  Pastas esperadas, lado a lado:
rem    ...\projetos\habonim-dror-brasil      (site normal, branch main)
rem    ...\projetos\habonim-dror-brasil-3d   (este experimento, branch experimento/3d)
rem ============================================================================
cd /d "%~dp0"

set ORIGINAL=..\habonim-dror-brasil
set PYTHON=%ORIGINAL%\.venv\Scripts\python.exe

if not exist "%PYTHON%" (
  echo Nao achei o Python do projeto em %PYTHON%
  echo Crie o ambiente na pasta original primeiro ^(ver GUIA.md^).
  pause
  exit /b 1
)

if not exist ".env" (
  echo Copiando o .env da pasta original...
  copy "%ORIGINAL%\.env" ".env" >nul
)

echo.
echo  Experimento 3D em http://127.0.0.1:8001/
echo  (o site normal continua em http://127.0.0.1:8000/ quando rodado na outra pasta)
echo.
"%PYTHON%" manage.py runserver 8001

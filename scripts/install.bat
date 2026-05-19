@echo off
echo [*] Preparando CPCFI Visualizer...

echo.
echo [*] 1/2 Instalando dependencias de Python...
python -m venv venv
call venv\Scripts\activate
pip install -r requirements.txt

echo.
echo [*] 2/2 Construyendo el frontend (React)...
cd frontend
call npm install
call npm run build
cd ..

echo.
echo ==============================================
echo     !Instalacion completada con exito!        
echo ==============================================
echo Para abrir la aplicacion en el futuro, ejecuta:
echo   call venv\Scripts\activate
echo   python main.py
echo ==============================================
pause

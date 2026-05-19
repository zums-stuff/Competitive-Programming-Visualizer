#!/bin/bash
echo "[*] Preparando CPCFI Visualizer..."

echo "\n[*] 1/2 Instalando dependencias de Python..."
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

echo "\n[*] 2/2 Construyendo el frontend (React)..."
cd frontend
npm install
npm run build
cd ..

echo "\n=============================================="
echo "    ¡Instalación completada con éxito!        "
echo "=============================================="
echo "Para abrir la aplicación, ejecuta:"
echo "  source venv/bin/activate"
echo "  python main.py"
echo "=============================================="

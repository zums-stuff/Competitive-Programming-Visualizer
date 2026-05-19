import webview
import threading
import uvicorn
import os
import sys
from backend.main_api import app

def run_server():
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="error")

if __name__ == '__main__':
    # Verificación de seguridad antes de abrir
    dist_path = os.path.join(os.path.dirname(__file__), "frontend", "dist")
    if not os.path.exists(dist_path):
        print("ERROR: No se encontró el frontend compilado en 'frontend/dist'.")
        print("Por favor, ejecuta el script de instalación primero.")
        sys.exit(1)

    # Iniciamos la API y el servidor de archivos estáticos
    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()
    
    # Creamos la ventana apuntando a nuestro propio servidor Python
    window = webview.create_window(
        title='CPCFI Visualizer',
        url='http://127.0.0.1:8000',
        width=1200,
        height=800,
        min_size=(800, 600)
    )
    webview.start()

import os
import subprocess
import sys
import time
import webbrowser
from pyngrok import ngrok

PUERTO = 8501
ruta_app = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app.py")

proceso = subprocess.Popen([
    sys.executable, "-m", "streamlit", "run", ruta_app,
    "--server.port", str(PUERTO),
    "--server.headless", "true"
])

time.sleep(3)

try:
    tunel = ngrok.connect(PUERTO)
    url_publica = tunel.public_url
    print("\n" + "=" * 60)
    print(f"🌍 ENLACE PÚBLICO: {url_publica}")
    print("=" * 60 + "\n")
    webbrowser.open(url_publica)
except Exception as e:
    print("\n⚠️ No se pudo abrir el túnel de ngrok:", e)
    print(f"👉 Abre localmente en: http://localhost:{PUERTO}\n")

try:
    proceso.wait()
except KeyboardInterrupt:
    print("\nCerrando aplicación...")
    try:
        ngrok.kill()
    except Exception:
        pass
    proceso.terminate()

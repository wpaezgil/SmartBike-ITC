import sys
import os

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    
    return os.path.join(base_path, relative_path)

sys.path.insert(0, resource_path(""))

from gui.ventana_login import VentanaLogin

if __name__ == "__main__":
    app = VentanaLogin()
    app.ejecutar()
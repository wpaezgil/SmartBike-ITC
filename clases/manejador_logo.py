import os
import sys
from PIL import Image, ImageTk  # Esto es para trabajar con imágenes en tkinter

def resource_path(relative_path):
    try:
        # Si el programa está empaquetado, usa la carpeta temporal
        base_path = sys._MEIPASS
    except Exception:
        # Si no, usa la carpeta actual
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# Clase sencilla para manejar el logo del programa
class ManejadorLogo:
    
    def __init__(self):
        self.logo = None  # Acá se guarda la imagen cargada
        self.ruta_logo = resource_path("imagenes/logo.png") 
    
    # Carga el logo y lo redimensiona al tamaño que le digan
    def cargar_logo(self, tamaño=(50, 50)):
        try:
            if os.path.exists(self.ruta_logo):
                img = Image.open(self.ruta_logo)
                img = img.resize(tamaño, Image.Resampling.LANCZOS)
                self.logo = ImageTk.PhotoImage(img)
                return self.logo
        except Exception as error_imagen:
            print(f"Error cargando logo: {error_imagen}")
        
        return None  
    
    def tiene_logo(self):
        return os.path.exists(self.ruta_logo)
import tkinter as tk
from tkinter import messagebox
from clases.usuario import Usuario
from clases.manejador_logo import ManejadorLogo

# Ventana de inicio de sesión del sistema
class VentanaLogin:
    def __init__(self):
        self.ventana = tk.Tk()  # Ventana principal
        self.ventana.title("SmartBike ITC - Login")
        self.ventana.geometry("1000x600")
        self.ventana.configure(bg='#f0f2f5')
        self.ventana.resizable(False, False)  # Tamaño fijo
        
        self.usuario = Usuario()
        self.logo_manager = ManejadorLogo()
        
        self.centrar_ventana()
        self.crear_interfaz()
    
    # Centra la ventana en la pantalla
    def centrar_ventana(self):
        self.ventana.update_idletasks()
        ancho = 1000
        alto = 600
        x = (self.ventana.winfo_screenwidth() // 2) - (ancho // 2)
        y = (self.ventana.winfo_screenheight() // 2) - (alto // 2)
        self.ventana.geometry(f'{ancho}x{alto}+{x}+{y}')
    
    # Construye toda la interfaz gráfica
    def crear_interfaz(self):
        # Contenedor principal
        frame_principal = tk.Frame(self.ventana, bg='#f0f2f5')
        frame_principal.pack(expand=True, fill=tk.BOTH)

        # Panel izquierdo (azul oscuro) con información del sistema
        frame_info = tk.Frame(frame_principal, bg='#2c3e50', width=400)
        frame_info.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        frame_info.pack_propagate(False)  # Mantiene el tamaño fijo

        # Cargo el logo si existe
        logo = self.logo_manager.cargar_logo((100, 100))
        if logo:
            lbl_logo = tk.Label(frame_info, image=logo, bg='#2c3e50')
            lbl_logo.image = logo  # Guardo referencia para que no se borre
            lbl_logo.pack(pady=(60, 20))
        else:
            # Si no hay logo, muestro un emoji de bicicleta
            lbl_icono = tk.Label(
                frame_info,
                text="🚲",
                font=('Arial', 80),
                bg='#2c3e50',
                fg='white'
            )
            lbl_icono.pack(pady=(80, 20))
        
        # Título del sistema
        lbl_titulo = tk.Label(
            frame_info,
            text="SmartBike ITC",
            font=('Arial', 24, 'bold'),
            bg='#2c3e50',
            fg='white'
        )
        lbl_titulo.pack()
        
        lbl_subtitulo = tk.Label(
            frame_info,
            text="Sistema de Gestión Universitaria",
            font=('Arial', 12),
            bg='#2c3e50',
            fg='#ecf0f1'
        )
        lbl_subtitulo.pack(pady=(10, 40))

        # Lista de características del sistema
        caracteristicas = [
            "Gestión de estudiantes",
            "Control de bicicletas",
            "Registro de ingresos/salidas",
            "Reportes en PDF",
            "Seguridad por roles"
        ]
        
        for caracteristica in caracteristicas:
            tk.Label(
                frame_info,
                text=caracteristica,
                font=('Arial', 11),
                bg='#2c3e50',
                fg='#bdc3c7'
            ).pack(pady=5)

        # Panel derecho (blanco) con el formulario de login
        frame_form = tk.Frame(frame_principal, bg='white')
        frame_form.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        tk.Label(
            frame_form,
            text="Bienvenido",
            font=('Arial', 28, 'bold'),
            bg='white',
            fg='#2c3e50'
        ).pack(pady=(80, 10))
        
        tk.Label(
            frame_form,
            text="Inicie sesión para continuar",
            font=('Arial', 12),
            bg='white',
            fg='#7f8c8d'
        ).pack(pady=(0, 40))

        # Campos de usuario y contraseña
        frame_campos = tk.Frame(frame_form, bg='white')
        frame_campos.pack(pady=20)

        tk.Label(
            frame_campos,
            text="Usuario",
            font=('Arial', 11),
            bg='white',
            fg='#2c3e50'
        ).pack(anchor=tk.W, pady=(0, 5))
        
        self.entry_usuario = tk.Entry(
            frame_campos,
            font=('Arial', 12),
            bg='#f8f9fa',
            fg='#2c3e50',
            relief=tk.FLAT,
            width=30,
            highlightthickness=1,
            highlightcolor='#3498db',
            highlightbackground='#dcdde1'
        )
        self.entry_usuario.pack(pady=(0, 20), ipady=8)

        tk.Label(
            frame_campos,
            text="Contraseña",
            font=('Arial', 11),
            bg='white',
            fg='#2c3e50'
        ).pack(anchor=tk.W, pady=(0, 5))
        
        self.entry_password = tk.Entry(
            frame_campos,
            font=('Arial', 12),
            bg='#f8f9fa',
            fg='#2c3e50',
            relief=tk.FLAT,
            width=30,
            show="•",  # Muestra puntos en lugar del texto
            highlightthickness=1,
            highlightcolor='#3498db',
            highlightbackground='#dcdde1'
        )
        self.entry_password.pack(pady=(0, 30), ipady=8)

        # Botón de inicio de sesión
        btn_login = tk.Button(
            frame_campos,
            text="INICIAR SESIÓN",
            command=self.login,
            bg='#3498db',
            fg='white',
            font=('Arial', 12, 'bold'),
            relief=tk.FLAT,
            cursor='hand2',
            width=25,
            height=2
        )
        btn_login.pack(pady=10)

        # Enter navega entre campos y hace login
        self.entry_usuario.bind('<Return>', lambda event: self.entry_password.focus())
        self.entry_password.bind('<Return>', lambda event: self.login())
        
        # Pongo el foco en el campo de usuario al iniciar
        self.entry_usuario.focus()
    
    # Verifica las credenciales y autentica al usuario
    def login(self):
        username = self.entry_usuario.get().strip()
        password = self.entry_password.get()
        
        if not username or not password:
            messagebox.showwarning("Advertencia", "Por favor ingrese usuario y contraseña")
            return
        
        if self.usuario.login(username, password):
            messagebox.showinfo("Éxito", f"¡Bienvenido {self.usuario.usuario_actual['nombre']}!")
            self.ventana.destroy()  # Cierro la ventana de login
            self.abrir_ventana_principal()
        else:
            messagebox.showerror("Error", "Usuario o contraseña incorrectos")
            self.entry_password.delete(0, tk.END)  # Limpio la contraseña
            self.entry_usuario.focus()
    
    # Abre la ventana principal del sistema
    def abrir_ventana_principal(self):
        from gui.ventana_principal import VentanaPrincipal
        app = VentanaPrincipal(self.usuario)
        app.ejecutar()
    
    # Inicia el loop principal de la aplicación
    def ejecutar(self):
        self.ventana.mainloop()
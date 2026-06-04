import tkinter as tk
from tkinter import ttk, messagebox
from gui.registro_unificado import VentanaRegistroUnificado
from gui.ingresar_bicicleta import VentanaIngresarBicicleta
from gui.retirar_bicicleta import VentanaRetirarBicicleta
from gui.listados import VentanaListados
from gui.gestion_usuarios import VentanaGestionUsuarios
from clases.manejador_logo import ManejadorLogo

# Ventana principal del sistema después del login
class VentanaPrincipal:
    def __init__(self, usuario):
        self.usuario = usuario  # Usuario que inició sesión
        self.ventana = tk.Tk()
        self.ventana.title("SmartBike ITC")
        self.ventana.geometry("1100x700")
        self.ventana.configure(bg='#f0f2f5')

        self.logo_manager = ManejadorLogo()
        
        self.centrar_ventana()
        self.crear_interfaz()
    
    # Centra la ventana en la pantalla
    def centrar_ventana(self):
        self.ventana.update_idletasks()
        ancho = 1100
        alto = 700
        x = (self.ventana.winfo_screenwidth() // 2) - (ancho // 2)
        y = (self.ventana.winfo_screenheight() // 2) - (alto // 2)
        self.ventana.geometry(f'{ancho}x{alto}+{x}+{y}')
    
    # Construye toda la interfaz principal
    def crear_interfaz(self):
        # Cabecera azul oscuro
        frame_header = tk.Frame(self.ventana, bg='#2c3e50', height=120)
        frame_header.pack(fill=tk.X)
        frame_header.pack_propagate(False)

        # Título y logo del sistema
        frame_titulo = tk.Frame(frame_header, bg='#2c3e50')
        frame_titulo.pack(side=tk.LEFT, padx=30, pady=20)

        # Cargo el logo si existe
        logo = self.logo_manager.cargar_logo((50, 50))
        if logo:
            lbl_logo = tk.Label(frame_titulo, image=logo, bg='#2c3e50')
            lbl_logo.image = logo
            lbl_logo.pack(side=tk.LEFT, padx=(0, 15))
        else:
            # Si no hay logo, no muestro nada (espacio vacío)
            tk.Label(
                frame_titulo,
                text="",
                font=('Arial', 40),
                bg='#2c3e50',
                fg='white'
            ).pack(side=tk.LEFT, padx=(0, 15))
        
        # Nombre del sistema
        tk.Label(
            frame_titulo,
            text="SmartBike ITC",
            font=('Arial', 18, 'bold'),
            bg='#2c3e50',
            fg='white'
        ).pack(side=tk.LEFT)
        
        tk.Label(
            frame_titulo,
            text="\nSistema de Gestión Universitaria",
            font=('Arial', 10),
            bg='#2c3e50',
            fg='#bdc3c7'
        ).pack(side=tk.LEFT, padx=(0, 10))

        # Información del usuario logueado
        frame_usuario = tk.Frame(frame_header, bg='#2c3e50')
        frame_usuario.pack(side=tk.RIGHT, padx=30, pady=20)
        
        icono = "" if self.usuario.es_administrador() else ""
        rol_texto = "ADMINISTRADOR" if self.usuario.es_administrador() else "GUARDIA"
        color_rol = "#f1c40f" if self.usuario.es_administrador() else "#3498db"
        
        # Nombre del usuario
        tk.Label(
            frame_usuario,
            text=f"{icono} {self.usuario.usuario_actual['nombre']}",
            font=('Arial', 12, 'bold'),
            bg='#2c3e50',
            fg='white'
        ).pack()
        
        # Rol del usuario
        tk.Label(
            frame_usuario,
            text=rol_texto,
            font=('Arial', 10, 'bold'),
            bg='#2c3e50',
            fg=color_rol
        ).pack()
        
        # Botón de cerrar sesión
        btn_logout = tk.Button(
            frame_usuario,
            text="Cerrar Sesión",
            command=self.cerrar_sesion,
            bg='#e74c3c',
            fg='white',
            font=('Arial', 9, 'bold'),
            cursor='hand2',
            relief=tk.FLAT,
            padx=15,
            pady=5
        )
        btn_logout.pack(pady=(10, 0))

        # Contenido principal
        frame_contenido = tk.Frame(self.ventana, bg='#f0f2f5')
        frame_contenido.pack(expand=True, fill=tk.BOTH, padx=30, pady=30)

        # Título del panel
        tk.Label(
            frame_contenido,
            text="Panel de Control",
            font=('Arial', 24, 'bold'),
            bg='#f0f2f5',
            fg='#2c3e50'
        ).pack(anchor=tk.W, pady=(0, 20))

        # Grid de tarjetas (botones grandes)
        frame_tarjetas = tk.Frame(frame_contenido, bg='#f0f2f5')
        frame_tarjetas.pack(expand=True, fill=tk.BOTH)

        # Configuro 3 columnas
        for i in range(3):
            frame_tarjetas.grid_columnconfigure(i, weight=1)

        # Tarjetas para guardias (todos ven esto)
        tarjetas = [
            ("Ingresar Bicicleta", "Registrar entrada de bicicleta\nal parqueadero", "#e67e22", self.abrir_ingresar_bicicleta, 0, 0),
            ("Retirar Bicicleta", "Registrar salida de bicicleta\ndel parqueadero", "#e74c3c", self.abrir_retirar_bicicleta, 0, 1),
            ("Ver Listados", "Consultar reportes y\nestadísticas del sistema", "#3498db", self.abrir_listados, 0, 2),
        ]

        # Tarjetas adicionales solo para administradores
        if self.usuario.es_administrador():
            tarjetas.append(("Registrar", "Registrar estudiantes y\nbicicletas nuevas", "#9b59b6", self.abrir_registro_unificado, 1, 0))
            tarjetas.append(("Usuarios", "Gestionar usuarios\ndel sistema", "#1abc9c", self.abrir_gestion_usuarios, 1, 1))
            tarjetas.append(("Bitácora", "Ver historial de accesos\nal sistema", "#8e44ad", self.abrir_bitacora, 1, 2))
        
        # Creo cada tarjeta
        for tarjeta in tarjetas:
            self.crear_tarjeta(frame_tarjetas, *tarjeta)

        # Barra de estado abajo
        self.crear_barra_estado()
    
    # Crea una tarjeta individual con su botón
    def crear_tarjeta(self, parent, titulo, descripcion, color, comando, row, col):
        frame = tk.Frame(
            parent,
            bg='white',
            relief=tk.RAISED,
            bd=0,
            highlightthickness=0
        )
        frame.grid(row=row, column=col, padx=15, pady=15, sticky='nsew')

        # Banda de color en la parte superior
        frame_color = tk.Frame(frame, bg=color, height=5)
        frame_color.pack(fill=tk.X)

        # Contenido interno
        frame_contenido = tk.Frame(frame, bg='white', padx=20, pady=20)
        frame_contenido.pack(expand=True, fill=tk.BOTH)

        # Icono y título
        frame_icono = tk.Frame(frame_contenido, bg='white')
        frame_icono.pack(fill=tk.X, pady=(0, 15))

        # Uso el primer caracter como emoji del título
        emoji = titulo.split()[0]
        texto_titulo = ' '.join(titulo.split()[1:])
        
        tk.Label(
            frame_icono,
            text=emoji,
            font=('Arial', 24),
            bg='white',
            fg=color
        ).pack(side=tk.LEFT)
        
        tk.Label(
            frame_icono,
            text=texto_titulo,
            font=('Arial', 14, 'bold'),
            bg='white',
            fg='#2c3e50'
        ).pack(side=tk.LEFT, padx=(10, 0))

        # Descripción
        tk.Label(
            frame_contenido,
            text=descripcion,
            font=('Arial', 10),
            bg='white',
            fg='#7f8c8d',
            justify=tk.LEFT
        ).pack(anchor=tk.W, pady=(0, 20))

        # Botón de acción
        btn = tk.Button(
            frame_contenido,
            text="Acceder →",
            command=comando,
            bg=color,
            fg='white',
            font=('Arial', 10, 'bold'),
            relief=tk.FLAT,
            cursor='hand2',
            padx=15,
            pady=5
        )
        btn.pack(anchor=tk.W)

        # Efecto hover (oscurecer al pasar el mouse)
        def on_enter(e):
            btn.config(bg=self.oscurecer_color(color))
        
        def on_leave(e):
            btn.config(bg=color)
        
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        
        return frame
    
    # Oscurece un color para el efecto hover
    def oscurecer_color(self, color):
        colores = {
            '#e67e22': '#d35400',
            '#e74c3c': '#c0392b',
            '#3498db': '#2980b9',
            '#9b59b6': '#8e44ad',
            '#1abc9c': '#16a085',
            '#8e44ad': '#6c3483'
        }
        return colores.get(color, color)
    
    # Crea la barra de estado en la parte inferior
    def crear_barra_estado(self):
        self.barra_estado = tk.Label(
            self.ventana,
            text="Sistema listo",
            bd=1,
            relief=tk.SUNKEN,
            anchor=tk.W,
            font=('Arial', 9),
            bg='#ecf0f1',
            fg='#2c3e50'
        )
        self.barra_estado.pack(side=tk.BOTTOM, fill=tk.X)
    
    # Actualiza el mensaje de la barra de estado
    def actualizar_estado(self, mensaje):
        self.barra_estado.config(text=f"{mensaje}")
        self.ventana.update()
    
    # Abre ventana de registro unificado (solo admin)
    def abrir_registro_unificado(self):
        if self.usuario.es_administrador():
            self.actualizar_estado("Abriendo registro unificado...")
            VentanaRegistroUnificado(self.actualizar_estado)
        else:
            messagebox.showerror("Acceso Denegado", "Solo administradores pueden registrar estudiantes y bicicletas")
    
    # Abre ventana para ingresar bicicleta
    def abrir_ingresar_bicicleta(self):
        self.actualizar_estado("Abriendo ingreso de bicicleta...")
        VentanaIngresarBicicleta(self.actualizar_estado)
    
    # Abre ventana para retirar bicicleta
    def abrir_retirar_bicicleta(self):
        self.actualizar_estado("Abriendo retiro de bicicleta...")
        VentanaRetirarBicicleta(self.actualizar_estado)
    
    # Abre ventana de listados
    def abrir_listados(self):
        self.actualizar_estado("Abriendo listados...")
        es_admin = self.usuario.es_administrador()
        VentanaListados(self.actualizar_estado, es_admin)
    
    # Abre ventana de gestión de usuarios (solo admin)
    def abrir_gestion_usuarios(self):
        if self.usuario.es_administrador():
            self.actualizar_estado("Abriendo gestión de usuarios...")
            VentanaGestionUsuarios(self.actualizar_estado, self.usuario)
        else:
            messagebox.showerror("Acceso Denegado", "Solo administradores pueden gestionar usuarios")
    
    # Abre ventana de bitácora de accesos (solo admin)
    def abrir_bitacora(self):
        if self.usuario.es_administrador():
            self.actualizar_estado("Abriendo bitácora de accesos...")
            from gui.bitacora_accesos import VentanaBitacoraAccesos
            VentanaBitacoraAccesos(self.actualizar_estado, self.usuario)
        else:
            messagebox.showerror("Acceso Denegado", "Solo administradores pueden ver la bitácora")
    
    # Cierra sesión y vuelve al login
    def cerrar_sesion(self):
        if messagebox.askyesno("Cerrar Sesión", "¿Está seguro de que desea cerrar sesión?"):
            self.ventana.destroy()
            from gui.ventana_login import VentanaLogin
            login = VentanaLogin()
            login.ejecutar()
    
    # Inicia el loop principal
    def ejecutar(self):
        self.ventana.mainloop()
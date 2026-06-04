import tkinter as tk
from tkinter import ttk, messagebox
from clases.usuario import Usuario

# Ventana para administrar usuarios del sistema
class VentanaGestionUsuarios:
    def __init__(self, actualizar_estado, usuario_actual):
        self.actualizar_estado = actualizar_estado  # Para la barra de estado
        self.usuario_actual = usuario_actual  # Quién está usando el sistema
        self.ventana = tk.Toplevel()
        self.ventana.title("Gestión de Usuarios")
        self.ventana.geometry("950x750")
        self.ventana.configure(bg='#f0f2f5')
        
        self.usuario = Usuario()
        self.centrar_ventana()
        
        self.crear_interfaz()
        self.cargar_usuarios()
    
    # Centra la ventana en la pantalla
    def centrar_ventana(self):
        self.ventana.update_idletasks()
        ancho = 950
        alto = 750
        x = (self.ventana.winfo_screenwidth() // 2) - (ancho // 2)
        y = (self.ventana.winfo_screenheight() // 2) - (alto // 2)
        self.ventana.geometry(f'{ancho}x{alto}+{x}+{y}')
    
    # Construye toda la interfaz gráfica
    def crear_interfaz(self):
        # Cabecera verde agua
        header = tk.Frame(self.ventana, bg='#1abc9c', height=80)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="Gestión de Usuarios",
            font=('Arial', 20, 'bold'),
            bg='#1abc9c',
            fg='white'
        ).pack(pady=20)
        
        # Contenedor principal
        frame_principal = tk.Frame(self.ventana, bg='#f0f2f5')
        frame_principal.pack(expand=True, fill=tk.BOTH, padx=20, pady=20)

        # Panel para registrar nuevo usuario
        frame_nuevo = tk.LabelFrame(
            frame_principal,
            text="Registrar Nuevo Usuario",
            font=('Arial', 12, 'bold'),
            bg='white',
            fg='#2c3e50',
            padx=20,
            pady=15
        )
        frame_nuevo.pack(fill=tk.X, pady=(0, 20))

        campos = [
            ("Usuario:", "entry_username"),
            ("Contraseña:", "entry_password"),
            ("Nombre completo:", "entry_nombre"),
            ("Rol:", "combo_rol")
        ]
        
        self.entries = {}
        
        for i, (label, key) in enumerate(campos):
            tk.Label(
                frame_nuevo,
                text=label,
                font=('Arial', 10, 'bold'),
                bg='white',
                fg='#2c3e50'
            ).grid(row=i, column=0, sticky=tk.W, padx=5, pady=8)
            
            if key == 'combo_rol':
                entry = ttk.Combobox(
                    frame_nuevo,
                    values=['guardia', 'administrador'],
                    font=('Arial', 10),
                    width=30,
                    state='readonly'
                )
                entry.set('guardia')  # Por defecto guardia
            else:
                entry = tk.Entry(
                    frame_nuevo,
                    font=('Arial', 10),
                    width=32,
                    relief=tk.SOLID,
                    bd=1
                )
                if key == 'entry_password':
                    entry.config(show="•")  # Oculta la contraseña
            
            entry.grid(row=i, column=1, padx=10, pady=8)
            self.entries[key] = entry
        
        # Botón para registrar
        btn_registrar = tk.Button(
            frame_nuevo,
            text="Registrar Usuario",
            command=self.registrar_usuario,
            bg='#2ecc71',
            fg='white',
            font=('Arial', 10, 'bold'),
            cursor='hand2',
            relief=tk.FLAT,
            padx=20,
            pady=5
        )
        btn_registrar.grid(row=4, column=0, columnspan=2, pady=15)

        # Panel que muestra la lista de usuarios
        frame_lista = tk.LabelFrame(
            frame_principal,
            text="Usuarios del Sistema",
            font=('Arial', 12, 'bold'),
            bg='white',
            fg='#2c3e50',
            padx=10,
            pady=10
        )
        frame_lista.pack(fill=tk.BOTH, expand=True)

        columnas = ('ID', 'Usuario', 'Nombre', 'Rol', 'Estado')
        self.tree = ttk.Treeview(frame_lista, columns=columnas, show='headings', height=15)
        
        anchos = [50, 120, 300, 120, 100]
        for col, ancho in zip(columnas, anchos):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=ancho)
        
        # Barra de desplazamiento
        scrollbar = ttk.Scrollbar(frame_lista, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, expand=True, fill=tk.BOTH)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Botones de acciones
        frame_acciones = tk.Frame(frame_principal, bg='#f0f2f5')
        frame_acciones.pack(fill=tk.X, pady=(20, 0))
        
        btn_activar = tk.Button(
            frame_acciones,
            text="Activar Usuario",
            command=self.activar_usuario,
            bg='#27ae60',
            fg='white',
            font=('Arial', 10, 'bold'),
            cursor='hand2',
            relief=tk.FLAT,
            padx=15,
            pady=5
        )
        btn_activar.pack(side=tk.LEFT, padx=5)
        
        btn_desactivar = tk.Button(
            frame_acciones,
            text="Desactivar Usuario",
            command=self.desactivar_usuario,
            bg='#e74c3c',
            fg='white',
            font=('Arial', 10, 'bold'),
            cursor='hand2',
            relief=tk.FLAT,
            padx=15,
            pady=5
        )
        btn_desactivar.pack(side=tk.LEFT, padx=5)
        
        btn_cambiar_pass = tk.Button(
            frame_acciones,
            text="Cambiar Contraseña",
            command=self.cambiar_password,
            bg='#f39c12',
            fg='white',
            font=('Arial', 10, 'bold'),
            cursor='hand2',
            relief=tk.FLAT,
            padx=15,
            pady=5
        )
        btn_cambiar_pass.pack(side=tk.LEFT, padx=5)
        
        btn_bitacora = tk.Button(
            frame_acciones,
            text="Ver Bitácora",
            command=self.abrir_bitacora,
            bg='#8e44ad',
            fg='white',
            font=('Arial', 10, 'bold'),
            cursor='hand2',
            relief=tk.FLAT,
            padx=15,
            pady=5
        )
        btn_bitacora.pack(side=tk.LEFT, padx=5)
        
        btn_refresh = tk.Button(
            frame_acciones,
            text="Actualizar",
            command=self.cargar_usuarios,
            bg='#3498db',
            fg='white',
            font=('Arial', 10, 'bold'),
            cursor='hand2',
            relief=tk.FLAT,
            padx=15,
            pady=5
        )
        btn_refresh.pack(side=tk.LEFT, padx=5)
        
        btn_cerrar = tk.Button(
            frame_acciones,
            text="Cerrar",
            command=self.ventana.destroy,
            bg='#95a5a6',
            fg='white',
            font=('Arial', 10, 'bold'),
            cursor='hand2',
            relief=tk.FLAT,
            padx=15,
            pady=5
        )
        btn_cerrar.pack(side=tk.RIGHT, padx=5)
    
    # Guarda un nuevo usuario en la base de datos
    def registrar_usuario(self):
        username = self.entries['entry_username'].get().strip()
        password = self.entries['entry_password'].get()
        nombre = self.entries['entry_nombre'].get().strip()
        rol = self.entries['combo_rol'].get()
        
        # Validaciones básicas
        if not username or not password or not nombre:
            messagebox.showerror("Error", "Todos los campos son obligatorios")
            return
        
        if len(password) < 6:
            messagebox.showerror("Error", "La contraseña debe tener al menos 6 caracteres")
            return
        
        if self.usuario.registrar_usuario(username, password, nombre, rol):
            messagebox.showinfo("Éxito", f"Usuario {username} registrado correctamente")
            self.limpiar_formulario()
            self.cargar_usuarios()
            self.actualizar_estado(f"Usuario {username} registrado")
        else:
            messagebox.showerror("Error", "No se pudo registrar el usuario. El nombre de usuario puede existir")
    
    # Vacía los campos del formulario
    def limpiar_formulario(self):
        self.entries['entry_username'].delete(0, tk.END)
        self.entries['entry_password'].delete(0, tk.END)
        self.entries['entry_nombre'].delete(0, tk.END)
        self.entries['combo_rol'].set('guardia')
    
    # Trae todos los usuarios desde la base de datos
    def cargar_usuarios(self):
        # Limpio la tabla
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        usuarios = self.usuario.listar_usuarios()
        for u in usuarios:
            estado = "Activo" if u[4] else "Inactivo"
            self.tree.insert('', tk.END, values=(u[0], u[1], u[2], u[3], estado))
        
        self.actualizar_estado(f"Cargados {len(usuarios)} usuarios")
    
    # Obtiene el usuario seleccionado en la tabla
    def get_usuario_seleccionado(self):
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione un usuario")
            return None
        
        item = self.tree.item(seleccion[0])
        valores = item['values']
        return {
            'id': valores[0],
            'username': valores[1],
            'nombre': valores[2],
            'rol': valores[3],
            'estado': valores[4]
        }
    
    # Activa un usuario (estado = TRUE)
    def activar_usuario(self):
        usuario = self.get_usuario_seleccionado()
        if not usuario:
            return
        
        if "Activo" in usuario['estado']:
            messagebox.showinfo("Info", "El usuario ya está activo")
            return
        
        if messagebox.askyesno("Confirmar", f"¿Activar usuario {usuario['username']}?"):
            if self.usuario.cambiar_estado_usuario(usuario['id'], True):
                messagebox.showinfo("Éxito", "Usuario activado correctamente")
                self.cargar_usuarios()
                self.actualizar_estado(f"Usuario {usuario['username']} activado")
            else:
                messagebox.showerror("Error", "No se pudo activar el usuario")
    
    # Desactiva un usuario (estado = FALSE)
    def desactivar_usuario(self):
        usuario = self.get_usuario_seleccionado()
        if not usuario:
            return
        
        if "Inactivo" in usuario['estado']:
            messagebox.showinfo("Info", "El usuario ya está inactivo")
            return

        # No permito desactivarse a sí mismo
        if usuario['username'] == self.usuario_actual.usuario_actual['username']:
            messagebox.showerror("Error", "No puede desactivar su propio usuario")
            return
        
        if messagebox.askyesno("Confirmar", f"¿Desactivar usuario {usuario['username']}?"):
            if self.usuario.cambiar_estado_usuario(usuario['id'], False):
                messagebox.showinfo("Éxito", "Usuario desactivado correctamente")
                self.cargar_usuarios()
                self.actualizar_estado(f"Usuario {usuario['username']} desactivado")
            else:
                messagebox.showerror("Error", "No se pudo desactivar el usuario")
    
    # Abre una ventana para cambiar la contraseña
    def cambiar_password(self):
        usuario = self.get_usuario_seleccionado()
        if not usuario:
            return

        # Ventana secundaria para la nueva contraseña
        ventana_pass = tk.Toplevel(self.ventana)
        ventana_pass.title("Cambiar Contraseña")
        ventana_pass.geometry("450x400")
        ventana_pass.configure(bg='#f0f2f5')
        ventana_pass.resizable(False, False)
        
        # Centro la ventana
        ventana_pass.update_idletasks()
        x = (ventana_pass.winfo_screenwidth() // 2) - (450 // 2)
        y = (ventana_pass.winfo_screenheight() // 2) - (400 // 2)
        ventana_pass.geometry(f'450x400+{x}+{y}')

        # Cabecera naranja
        header = tk.Frame(ventana_pass, bg='#f39c12', height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="Cambiar Contraseña",
            font=('Arial', 16, 'bold'),
            bg='#f39c12',
            fg='white'
        ).pack(pady=15)
        
        frame_contenido = tk.Frame(ventana_pass, bg='white', padx=30, pady=30)
        frame_contenido.pack(expand=True, fill=tk.BOTH)
        
        tk.Label(
            frame_contenido,
            text=f"Usuario: {usuario['username']}",
            font=('Arial', 12, 'bold'),
            bg='white',
            fg='#2c3e50'
        ).pack(pady=(0, 20))
        
        tk.Label(
            frame_contenido,
            text="Nueva contraseña:",
            font=('Arial', 10),
            bg='white',
            fg='#2c3e50'
        ).pack(anchor=tk.W)
        
        entry_pass = tk.Entry(
            frame_contenido,
            font=('Arial', 11),
            show="•",
            width=30,
            relief=tk.SOLID,
            bd=1
        )
        entry_pass.pack(pady=(5, 15), fill=tk.X)
        
        tk.Label(
            frame_contenido,
            text="Confirmar contraseña:",
            font=('Arial', 10),
            bg='white',
            fg='#2c3e50'
        ).pack(anchor=tk.W)
        
        entry_confirm = tk.Entry(
            frame_contenido,
            font=('Arial', 11),
            show="•",
            width=30,
            relief=tk.SOLID,
            bd=1
        )
        entry_confirm.pack(pady=(5, 20), fill=tk.X)

        # Mensaje de seguridad
        lbl_seguridad = tk.Label(
            frame_contenido,
            text="La contraseña debe tener al menos 6 caracteres",
            font=('Arial', 9),
            bg='white',
            fg='#e74c3c'
        )
        lbl_seguridad.pack(pady=(0, 10))
        
        def guardar_password():
            password = entry_pass.get()
            confirm = entry_confirm.get()
            
            if not password:
                messagebox.showerror("Error", "Ingrese una contraseña")
                return
            
            if password != confirm:
                messagebox.showerror("Error", "Las contraseñas no coinciden")
                return
            
            if len(password) < 6:
                messagebox.showerror("Error", "La contraseña debe tener al menos 6 caracteres")
                return
            
            if self.usuario.cambiar_password(usuario['id'], password):
                messagebox.showinfo("Éxito", "Contraseña cambiada correctamente")
                self.actualizar_estado(f"Contraseña cambiada para {usuario['username']}")
                ventana_pass.destroy()
            else:
                messagebox.showerror("Error", "No se pudo cambiar la contraseña")
        
        btn_guardar = tk.Button(
            frame_contenido,
            text="Guardar Cambios",
            command=guardar_password,
            bg='#2ecc71',
            fg='white',
            font=('Arial', 10, 'bold'),
            cursor='hand2',
            relief=tk.FLAT,
            padx=20,
            pady=8
        )
        btn_guardar.pack()
    
    # Abre la ventana de bitácora
    def abrir_bitacora(self):
        from gui.bitacora_accesos import VentanaBitacoraAccesos
        self.actualizar_estado("Abriendo bitácora de accesos...")
        VentanaBitacoraAccesos(self.actualizar_estado, self.usuario_actual)
    
    # Actualiza el mensaje en la barra de estado
    def actualizar_estado(self, mensaje):
        self.actualizar_estado(mensaje)
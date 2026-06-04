import tkinter as tk
from tkinter import ttk, messagebox
from clases.bicicleta import Bicicleta
from clases.parqueadero import Parqueadero

# Ventana para ingresar una bicicleta al parqueadero
class VentanaIngresarBicicleta:
    def __init__(self, actualizar_estado):
        self.actualizar_estado = actualizar_estado
        self.ventana = tk.Toplevel()
        self.ventana.title("Ingresar Bicicleta al Parqueadero")
        self.ventana.geometry("750x750")
        self.ventana.configure(bg='#f0f2f5')
        self.ventana.resizable(False, False)  # No redimensionable
        
        self.centrar_ventana()
        
        # Variables para controlar el estado
        self.bicicleta_seleccionada = None
        self.btn_ingresar = None
        self.btn_buscar = None
        self.entry_busqueda = None
        self.spin_puesto = None
        self.frame_resultados_interno = None
        self.canvas = None
        self.frame_scrollable = None
        self.tipo_puesto = tk.StringVar(value="auto")  # Auto o manual
        
        self.crear_interfaz()
        self.actualizar_info_puestos()
    
    # Centra la ventana en la pantalla
    def centrar_ventana(self):
        self.ventana.update_idletasks()
        ancho = 750
        alto = 750
        x = (self.ventana.winfo_screenwidth() // 2) - (ancho // 2)
        y = (self.ventana.winfo_screenheight() // 2) - (alto // 2)
        self.ventana.geometry(f'{ancho}x{alto}+{x}+{y}')
    
    # Actualiza la información de puestos disponibles
    def actualizar_info_puestos(self):
        try:
            parqueadero = Parqueadero()
            estadisticas = parqueadero.obtener_estadisticas_ocupacion()
            puestos_libres = parqueadero.obtener_puestos_libres()
            
            if hasattr(self, 'label_info_puestos'):
                self.label_info_puestos.config(
                    text=f"Puestos: {estadisticas['libres']} libres | {estadisticas['ocupados']} ocupados | Total: {estadisticas['total']}"
                )
        except Exception as error_bd:
            print(f"Error actualizando info puestos: {error_bd}")
    
    # Construye toda la interfaz gráfica
    def crear_interfaz(self):
        # Cabecera naranja
        header = tk.Frame(self.ventana, bg='#e67e22', height=80)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="Ingresar Bicicleta",
            font=('Arial', 20, 'bold'),
            bg='#e67e22',
            fg='white'
        ).pack(pady=20)

        # Área scrolleable para el contenido
        self.canvas = tk.Canvas(self.ventana, bg='#f0f2f5', highlightthickness=0)
        scrollbar = tk.Scrollbar(self.ventana, orient="vertical", command=self.canvas.yview)
        self.frame_scrollable = tk.Frame(self.canvas, bg='#f0f2f5')
        
        self.frame_scrollable.bind(
            "<Configure>",
            lambda evento: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas.create_window((0, 0), window=self.frame_scrollable, anchor="nw", width=730)
        self.canvas.configure(yscrollcommand=scrollbar.set)
        
        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Evento para la rueda del mouse
        self.ventana.bind('<MouseWheel>', self.on_mousewheel)
        
        self.crear_contenido()
    
    # Maneja el scroll con la rueda del mouse
    def on_mousewheel(self, evento):
        if self.canvas:
            self.canvas.yview_scroll(int(-1*(evento.delta/120)), "units")
    
    # Crea el contenido principal de la ventana
    def crear_contenido(self):
        frame_principal = tk.Frame(self.frame_scrollable, bg='#f0f2f5')
        frame_principal.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)

        # Panel con información de puestos
        frame_info_puestos = tk.Frame(frame_principal, bg='#ecf0f1', relief=tk.GROOVE, bd=1)
        frame_info_puestos.pack(fill=tk.X, pady=(0, 15))
        
        self.label_info_puestos = tk.Label(
            frame_info_puestos,
            text="Cargando información de puestos...",
            font=('Arial', 10, 'bold'),
            bg='#ecf0f1',
            fg='#2c3e50',
            pady=8
        )
        self.label_info_puestos.pack()
        
        self.label_puestos_libres = tk.Label(
            frame_info_puestos,
            text="",
            font=('Arial', 9),
            bg='#ecf0f1',
            fg='#27ae60',
            pady=5
        )
        self.label_puestos_libres.pack()

        # Campo de búsqueda
        tk.Label(
            frame_principal,
            text="Busque por DOCUMENTO de estudiante o PLACA de bicicleta:",
            font=('Arial', 12, 'bold'),
            bg='#f0f2f5',
            fg='#2c3e50'
        ).pack(pady=(0, 15))

        frame_busqueda = tk.Frame(frame_principal, bg='#f0f2f5')
        frame_busqueda.pack(fill=tk.X, pady=(0, 20))
        
        self.entry_busqueda = tk.Entry(
            frame_busqueda,
            font=('Arial', 12),
            width=35,
            justify=tk.CENTER,
            relief=tk.SOLID,
            bd=1,
            highlightthickness=2,
            highlightcolor='#e67e22',
            highlightbackground='#dcdde1'
        )
        self.entry_busqueda.pack(side=tk.LEFT, padx=(0, 10), expand=True, fill=tk.X, ipady=8)
        
        self.btn_buscar = tk.Button(
            frame_busqueda,
            text="Buscar",
            command=self.buscar,
            bg='#3498db',
            fg='white',
            font=('Arial', 11, 'bold'),
            width=12,
            cursor='hand2',
            relief=tk.FLAT
        )
        self.btn_buscar.pack(side=tk.RIGHT)
        
        # Enter también busca
        self.entry_busqueda.bind('<Return>', lambda evento: self.buscar())

        # Área donde se muestran los resultados
        frame_resultados = tk.LabelFrame(
            frame_principal,
            text="Resultados de la búsqueda",
            font=('Arial', 12, 'bold'),
            bg='white',
            fg='#2c3e50',
            padx=15,
            pady=15
        )
        frame_resultados.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        self.frame_resultados_interno = tk.Frame(frame_resultados, bg='#f8f9fa', height=250)
        self.frame_resultados_interno.pack(fill=tk.BOTH, expand=True)
        self.frame_resultados_interno.pack_propagate(False)

        # Mensaje inicial
        self.label_resultados = tk.Label(
            self.frame_resultados_interno,
            text="Ingrese documento de estudiante o placa de bicicleta\n\nEjemplos:\n• documento: 2024001\n• Placa: BIC001",
            font=('Arial', 11),
            bg='#f8f9fa',
            fg='#7f8c8d',
            justify=tk.CENTER
        )
        self.label_resultados.pack(expand=True, fill=tk.BOTH)

        # Panel para asignar puesto
        frame_puesto = tk.LabelFrame(
            frame_principal,
            text="Asignar Puesto",
            font=('Arial', 12, 'bold'),
            bg='white',
            fg='#2c3e50',
            padx=15,
            pady=15
        )
        frame_puesto.pack(fill=tk.X, pady=(0, 20))

        # Opciones: automático o manual
        frame_opciones = tk.Frame(frame_puesto, bg='white')
        frame_opciones.pack(fill=tk.X, pady=(0, 10))
        
        tk.Radiobutton(
            frame_opciones,
            text="Automático (asignar primer puesto libre)",
            variable=self.tipo_puesto,
            value="auto",
            command=self.cambiar_tipo_puesto,
            bg='white',
            font=('Arial', 10)
        ).pack(anchor=tk.W, pady=2)
        
        tk.Radiobutton(
            frame_opciones,
            text="Manual (seleccionar puesto específico)",
            variable=self.tipo_puesto,
            value="manual",
            command=self.cambiar_tipo_puesto,
            bg='white',
            font=('Arial', 10)
        ).pack(anchor=tk.W, pady=2)

        # Campo para puesto manual
        self.frame_manual = tk.Frame(frame_puesto, bg='white')
        
        tk.Label(
            self.frame_manual,
            text="Número de puesto (1-50):",
            font=('Arial', 11),
            bg='white',
            fg='#2c3e50'
        ).pack(side=tk.LEFT, padx=5)
        
        self.spin_puesto = tk.Spinbox(
            self.frame_manual,
            from_=1,
            to=50,
            font=('Arial', 11),
            width=10,
            relief=tk.SOLID,
            bd=1
        )
        self.spin_puesto.pack(side=tk.LEFT, padx=10)

        # Label para puesto automático
        self.label_puesto_auto = tk.Label(
            frame_puesto,
            text="",
            font=('Arial', 10, 'bold'),
            bg='white',
            fg='#27ae60'
        )

        # Por defecto está en automático
        self.frame_manual.pack_forget()
        self.label_puesto_auto.pack_forget()

        # Botones finales
        frame_botones = tk.Frame(frame_principal, bg='#f0f2f5')
        frame_botones.pack(fill=tk.X)
        
        self.btn_ingresar = tk.Button(
            frame_botones,
            text="Ingresar Bicicleta",
            command=self.ingresar,
            bg='#2ecc71',
            fg='white',
            font=('Arial', 12, 'bold'),
            width=25,
            height=2,
            cursor='hand2',
            relief=tk.FLAT,
            state=tk.DISABLED
        )
        self.btn_ingresar.pack(pady=5)
        
        btn_cancelar = tk.Button(
            frame_botones,
            text="Cancelar",
            command=self.ventana.destroy,
            bg='#95a5a6',
            fg='white',
            font=('Arial', 11),
            width=20,
            cursor='hand2',
            relief=tk.FLAT
        )
        btn_cancelar.pack(pady=5)
    
    # Cambia entre modo automático y manual
    def cambiar_tipo_puesto(self):
        if self.tipo_puesto.get() == "auto":
            self.frame_manual.pack_forget()
            self.label_puesto_auto.pack(pady=5)
            self.actualizar_puesto_auto()
        else:
            self.label_puesto_auto.pack_forget()
            self.frame_manual.pack(pady=5)
    
    # Muestra el primer puesto libre disponible
    def actualizar_puesto_auto(self):
        try:
            parqueadero = Parqueadero()
            puesto_libre = parqueadero.obtener_primer_puesto_libre()
            
            if puesto_libre:
                self.label_puesto_auto.config(
                    text=f"Puesto sugerido: {puesto_libre} (primer puesto disponible)",
                    fg='#27ae60'
                )
            else:
                self.label_puesto_auto.config(
                    text="No hay puestos disponibles en este momento",
                    fg='#e74c3c'
                )
                if self.btn_ingresar:
                    self.btn_ingresar.config(state=tk.DISABLED)
        except Exception as error_bd:
            self.label_puesto_auto.config(text=f"Error al verificar puestos: {error_bd}", fg='#e74c3c')
    
    # Limpia el área de resultados
    def limpiar_resultados(self):
        for widget in self.frame_resultados_interno.winfo_children():
            widget.destroy()
    
    # Busca la bicicleta por placa o por documento del estudiante
    def buscar(self):
        termino_busqueda = self.entry_busqueda.get().strip()
        if not termino_busqueda:
            messagebox.showwarning("Advertencia", "Ingrese documento de estudiante o placa de bicicleta")
            return
        
        # Deshabilito botones durante la búsqueda
        self.btn_buscar.config(state=tk.DISABLED, text="Buscando...")
        if self.btn_ingresar:
            self.btn_ingresar.config(state=tk.DISABLED)
        self.ventana.update()
        
        self.limpiar_resultados()
        
        try:
            bicicleta_db = Bicicleta()
            # Primero busco por placa
            datos_placa = bicicleta_db.buscar_por_placa(termino_busqueda.upper())
            
            if datos_placa:
                self.mostrar_resultado_unico(datos_placa[0])
                return
            
            # Si no, busco por documento del estudiante
            datos_documento = bicicleta_db.buscar_por_estudiante(termino_busqueda)
            
            if datos_documento:
                if len(datos_documento) > 1:
                    self.mostrar_resultado_multiple(datos_documento)
                else:
                    self.mostrar_resultado_unico(datos_documento[0])
                return
            
            # No se encontró nada
            self.mostrar_no_encontrado()
        
        except Exception as error_busqueda:
            self.mostrar_error(str(error_busqueda))
        
        finally:
            self.btn_buscar.config(state=tk.NORMAL, text="Buscar")
            self.actualizar_info_puestos()
            if self.tipo_puesto.get() == "auto":
                self.actualizar_puesto_auto()
    
    # Muestra una sola bicicleta encontrada
    def mostrar_resultado_unico(self, datos_bicicleta):
        self.bicicleta_seleccionada = {
            'id': datos_bicicleta[0],
            'placa': datos_bicicleta[1],
            'marca': datos_bicicleta[2],
            'color': datos_bicicleta[3],
            'tipo': datos_bicicleta[4],
            'id_estudiante': datos_bicicleta[5],
            'documento_estudiante': datos_bicicleta[6],
            'nombre_estudiante': datos_bicicleta[7]
        }
        
        # Área scrolleable para los detalles
        canvas_interno = tk.Canvas(self.frame_resultados_interno, bg='#f8f9fa', highlightthickness=0)
        scrollbar = tk.Scrollbar(self.frame_resultados_interno, orient="vertical", command=canvas_interno.yview)
        frame_info = tk.Frame(canvas_interno, bg='#f8f9fa')
        
        frame_info.bind(
            "<Configure>",
            lambda evento: canvas_interno.configure(scrollregion=canvas_interno.bbox("all"))
        )
        
        canvas_interno.create_window((0, 0), window=frame_info, anchor="nw", width=650)
        canvas_interno.configure(yscrollcommand=scrollbar.set)
        
        canvas_interno.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Muestro los datos
        tk.Label(
            frame_info,
            text="Bicicleta disponible para ingresar",
            font=('Arial', 14, 'bold'),
            bg='#f8f9fa',
            fg='#27ae60'
        ).pack(pady=(15, 10))
        
        frame_datos = tk.Frame(frame_info, bg='white', relief=tk.GROOVE, bd=1)
        frame_datos.pack(pady=10, padx=20, fill=tk.X)
        
        datos_presentacion = [
            ("Placa:", self.bicicleta_seleccionada['placa']),
            ("Marca:", self.bicicleta_seleccionada['marca']),
            ("Color:", self.bicicleta_seleccionada['color']),
            ("Tipo:", self.bicicleta_seleccionada['tipo']),
            ("Estudiante:", self.bicicleta_seleccionada['nombre_estudiante']),
            ("Documento:", self.bicicleta_seleccionada['documento_estudiante'])
        ]
        
        for indice, (etiqueta, valor) in enumerate(datos_presentacion):
            tk.Label(
                frame_datos,
                text=etiqueta,
                font=('Arial', 10, 'bold'),
                bg='white',
                fg='#2c3e50'
            ).grid(row=indice, column=0, sticky=tk.W, padx=10, pady=5)
            
            tk.Label(
                frame_datos,
                text=valor,
                font=('Arial', 10),
                bg='white',
                fg='#7f8c8d'
            ).grid(row=indice, column=1, sticky=tk.W, padx=10, pady=5)
        
        frame_info.update_idletasks()
        canvas_interno.configure(scrollregion=canvas_interno.bbox("all"))
        
        # Habilito el botón de ingresar
        self.btn_ingresar.config(state=tk.NORMAL)
        self.actualizar_estado(f"Bicicleta {self.bicicleta_seleccionada['placa']} lista para ingresar")
    
    # Muestra múltiples bicicletas para que el usuario elija
    def mostrar_resultado_multiple(self, lista_bicicletas):
        self.bicicleta_seleccionada = None
        
        canvas_interno = tk.Canvas(self.frame_resultados_interno, bg='#f8f9fa', highlightthickness=0)
        scrollbar = tk.Scrollbar(self.frame_resultados_interno, orient="vertical", command=canvas_interno.yview)
        frame_info = tk.Frame(canvas_interno, bg='#f8f9fa')
        
        frame_info.bind(
            "<Configure>",
            lambda evento: canvas_interno.configure(scrollregion=canvas_interno.bbox("all"))
        )
        
        canvas_interno.create_window((0, 0), window=frame_info, anchor="nw", width=650)
        canvas_interno.configure(yscrollcommand=scrollbar.set)
        
        canvas_interno.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        tk.Label(
            frame_info,
            text="El estudiante tiene múltiples bicicletas",
            font=('Arial', 14, 'bold'),
            bg='#f8f9fa',
            fg='#e67e22'
        ).pack(pady=(15, 5))
        
        tk.Label(
            frame_info,
            text=f"{lista_bicicletas[0][7]} ({lista_bicicletas[0][6]})",
            font=('Arial', 11),
            bg='#f8f9fa',
            fg='#2c3e50'
        ).pack()
        
        tk.Label(
            frame_info,
            text="Seleccione la bicicleta a ingresar:",
            font=('Arial', 11, 'bold'),
            bg='#f8f9fa',
            fg='#2c3e50'
        ).pack(pady=(15, 10))
        
        # Botones para cada bicicleta
        frame_botones_bici = tk.Frame(frame_info, bg='#f8f9fa')
        frame_botones_bici.pack(pady=10)
        
        for bici in lista_bicicletas:
            btn_bici = tk.Button(
                frame_botones_bici,
                text=f"🚲 {bici[1]} - {bici[2]} {bici[3]}",
                command=lambda b=bici: self.seleccionar_bicicleta(b),
                bg='#3498db',
                fg='white',
                font=('Arial', 10, 'bold'),
                width=40,
                cursor='hand2',
                relief=tk.FLAT,
                pady=8
            )
            btn_bici.pack(pady=5)
        
        frame_info.update_idletasks()
        canvas_interno.configure(scrollregion=canvas_interno.bbox("all"))
    
    # Selecciona una bicicleta de la lista múltiple
    def seleccionar_bicicleta(self, datos_bicicleta):
        self.limpiar_resultados()
        self.mostrar_resultado_unico(datos_bicicleta)
    
    # Muestra mensaje cuando no se encuentra nada
    def mostrar_no_encontrado(self):
        self.bicicleta_seleccionada = None
        
        frame_info = tk.Frame(self.frame_resultados_interno, bg='#f8f9fa')
        frame_info.pack(expand=True, fill=tk.BOTH)
        
        tk.Label(
            frame_info,
            text="❌",
            font=('Arial', 48),
            bg='#f8f9fa',
            fg='#e74c3c'
        ).pack(pady=(30, 10))
        
        tk.Label(
            frame_info,
            text="No se encontró ninguna bicicleta disponible",
            font=('Arial', 14, 'bold'),
            bg='#f8f9fa',
            fg='#e74c3c'
        ).pack()
        
        tk.Label(
            frame_info,
            text="Verifique que:\n\n• El documento de estudiante sea correcto\n• La placa de la bicicleta sea correcta\n• El estudiante tenga bicicletas registradas\n• La bicicleta no esté ya en el parqueadero",
            font=('Arial', 10),
            bg='#f8f9fa',
            fg='#7f8c8d',
            justify=tk.LEFT
        ).pack(pady=(20, 30))
        
        if self.btn_ingresar:
            self.btn_ingresar.config(state=tk.DISABLED)
        self.actualizar_estado("No se encontraron bicicletas disponibles")
    
    # Muestra mensaje de error
    def mostrar_error(self, error_mensaje):
        self.bicicleta_seleccionada = None
        
        frame_info = tk.Frame(self.frame_resultados_interno, bg='#f8f9fa')
        frame_info.pack(expand=True, fill=tk.BOTH)
        
        tk.Label(
            frame_info,
            text="⚠️",
            font=('Arial', 48),
            bg='#f8f9fa',
            fg='#f39c12'
        ).pack(pady=(30, 10))
        
        tk.Label(
            frame_info,
            text="Error al buscar",
            font=('Arial', 14, 'bold'),
            bg='#f8f9fa',
            fg='#e74c3c'
        ).pack()
        
        tk.Label(
            frame_info,
            text=str(error_mensaje),
            font=('Arial', 10),
            bg='#f8f9fa',
            fg='#7f8c8d',
            wraplength=500
        ).pack(pady=20)
        
        if self.btn_ingresar:
            self.btn_ingresar.config(state=tk.DISABLED)
    
    # Procesa el ingreso de la bicicleta
    def ingresar(self):
        if not self.bicicleta_seleccionada:
            messagebox.showwarning("Advertencia", "No hay una bicicleta seleccionada")
            return

        puesto_asignado = None
        parqueadero = Parqueadero()
        
        # Determino el puesto según el modo elegido
        if self.tipo_puesto.get() == "auto":
            puesto_asignado = parqueadero.obtener_primer_puesto_libre()
            if not puesto_asignado:
                messagebox.showerror("Error", "No hay puestos disponibles en el parqueadero")
                return
        else:
            try:
                puesto_asignado = int(self.spin_puesto.get())
                if puesto_asignado < 1 or puesto_asignado > 50:
                    messagebox.showerror("Error", "El puesto debe estar entre 1 y 50")
                    return

                if not parqueadero.validar_puesto_disponible(puesto_asignado):
                    messagebox.showerror("Error", f"El puesto {puesto_asignado} ya está ocupado.\nSeleccione otro puesto o use la opción automática.")
                    return
            except ValueError:
                messagebox.showerror("Error", "Ingrese un número de puesto válido")
                return

        # Confirmación antes de ingresar
        respuesta = messagebox.askyesno(
            "Confirmar Ingreso",
            f"Confirmar ingreso de bicicleta:\n\n"
            f"Placa: {self.bicicleta_seleccionada['placa']}\n"
            f"Estudiante: {self.bicicleta_seleccionada['nombre_estudiante']}\n"
            f"Puesto: {puesto_asignado}\n\n"
            f"¿Desea continuar?"
        )
        
        if respuesta:
            self.btn_ingresar.config(state=tk.DISABLED, text="Procesando...")
            self.btn_buscar.config(state=tk.DISABLED)
            self.ventana.update()
            
            try:
                exito_registro = parqueadero.registrar_ingreso(self.bicicleta_seleccionada['id'], puesto_asignado)
                if exito_registro:
                    messagebox.showinfo(
                        "Éxito",
                        f"¡Bicicleta ingresada correctamente!\n\n"
                        f"Placa: {self.bicicleta_seleccionada['placa']}\n"
                        f"Puesto: {puesto_asignado}\n"
                        f"Estudiante: {self.bicicleta_seleccionada['nombre_estudiante']}"
                    )
                    self.actualizar_estado(f"Bicicleta {self.bicicleta_seleccionada['placa']} ingresada - Puesto {puesto_asignado}")
                    self.ventana.destroy()  # Cierro la ventana
                else:
                    messagebox.showerror("Error", "No se pudo registrar el ingreso")
                    self.btn_ingresar.config(state=tk.NORMAL, text="Ingresar Bicicleta")
                    self.btn_buscar.config(state=tk.NORMAL)
            
            except Exception as error_bd:
                messagebox.showerror("Error", f"Error al ingresar: {str(error_bd)}")
                self.btn_ingresar.config(state=tk.NORMAL, text="Ingresar Bicicleta")
                self.btn_buscar.config(state=tk.NORMAL)
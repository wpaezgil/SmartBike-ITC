import tkinter as tk
from tkinter import ttk, messagebox
from clases.estudiante import Estudiante
from clases.bicicleta import Bicicleta

# Ventana que permite registrar estudiante y bicicleta al mismo tiempo
class VentanaRegistroUnificado:

    def __init__(self, actualizar_estado):
        self.actualizar_estado = actualizar_estado
        self.ventana = tk.Toplevel()
        self.ventana.title("Registro de Estudiante y Bicicleta")
        self.ventana.geometry("700x750")
        self.ventana.configure(bg='#f0f2f5')
        self.ventana.resizable(False, False)  # Tamaño fijo
        
        self.centrar_ventana()
        
        # Tipo de registro: nuevo estudiante o existente
        self.tipo_registro = tk.StringVar(value="nuevo")
        self.crear_interfaz()
    
    # Centra la ventana en la pantalla
    def centrar_ventana(self):
        self.ventana.update_idletasks()
        ancho = 700
        alto = 750
        x = (self.ventana.winfo_screenwidth() // 2) - (ancho // 2)
        y = (self.ventana.winfo_screenheight() // 2) - (alto // 2)
        self.ventana.geometry(f'{ancho}x{alto}+{x}+{y}')
    
    # Arma toda la interfaz
    def crear_interfaz(self):
        # Cabecera morada
        header = tk.Frame(self.ventana, bg='#9b59b6', height=80)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="Registro Unificado",
            font=('Arial', 20, 'bold'),
            bg='#9b59b6',
            fg='white'
        ).pack(pady=20)

        # Área scrolleable
        canvas = tk.Canvas(self.ventana, bg='#f0f2f5', highlightthickness=0)
        scrollbar = tk.Scrollbar(self.ventana, orient="vertical", command=canvas.yview)
        frame_scrollable = tk.Frame(canvas, bg='#f0f2f5')
        
        frame_scrollable.bind(
            "<Configure>",
            lambda evento: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=frame_scrollable, anchor="nw", width=680)
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Creo las secciones
        self.crear_seccion_estudiante(frame_scrollable)
        self.crear_seccion_bicicleta(frame_scrollable)
        self.crear_botones(frame_scrollable)
    
    # Sección de información del estudiante
    def crear_seccion_estudiante(self, parent):
        frame_estudiante = tk.LabelFrame(
            parent,
            text="Información del Estudiante",
            font=('Arial', 12, 'bold'),
            bg='white',
            fg='#2c3e50',
            padx=20,
            pady=15
        )
        frame_estudiante.pack(fill=tk.X, padx=20, pady=10)

        # Opciones: nuevo o existente
        frame_opciones = tk.Frame(frame_estudiante, bg='white')
        frame_opciones.pack(fill=tk.X, pady=(0, 15))
        
        tk.Radiobutton(
            frame_opciones,
            text="Registrar nuevo estudiante",
            variable=self.tipo_registro,
            value="nuevo",
            command=self.cambiar_tipo_registro,
            bg='white',
            font=('Arial', 10)
        ).pack(anchor=tk.W)
        
        tk.Radiobutton(
            frame_opciones,
            text="Buscar estudiante existente",
            variable=self.tipo_registro,
            value="existente",
            command=self.cambiar_tipo_registro,
            bg='white',
            font=('Arial', 10)
        ).pack(anchor=tk.W)

        # Formulario para estudiante nuevo
        self.frame_nuevo = tk.Frame(frame_estudiante, bg='white')
        
        campos_nuevo = [
            ("Documento del estudiante:", "documento"),
            ("Nombre completo:", "nombre"),
            ("Carrera:", "carrera"),
            ("Teléfono:", "telefono")
        ]
        
        self.entries_nuevo = {}
        for indice, (etiqueta, llave) in enumerate(campos_nuevo):
            tk.Label(
                self.frame_nuevo,
                text=etiqueta,
                font=('Arial', 10),
                bg='white',
                fg='#2c3e50'
            ).grid(row=indice, column=0, sticky=tk.W, pady=5)
            
            entry = tk.Entry(
                self.frame_nuevo,
                font=('Arial', 10),
                width=35,
                relief=tk.SOLID,
                bd=1
            )
            entry.grid(row=indice, column=1, padx=10, pady=5)
            self.entries_nuevo[llave] = entry

        # Formulario para buscar estudiante existente
        self.frame_existente = tk.Frame(frame_estudiante, bg='white')
        
        tk.Label(
            self.frame_existente,
            text="Documento del estudiante:",
            font=('Arial', 10),
            bg='white',
            fg='#2c3e50'
        ).pack(side=tk.LEFT, padx=5)
        
        self.entry_buscar_documento = tk.Entry(
            self.frame_existente,
            font=('Arial', 10),
            width=25,
            relief=tk.SOLID,
            bd=1
        )
        self.entry_buscar_documento.pack(side=tk.LEFT, padx=5)
        
        btn_buscar = tk.Button(
            self.frame_existente,
            text="Buscar",
            command=self.buscar_estudiante,
            bg='#3498db',
            fg='white',
            font=('Arial', 9, 'bold'),
            cursor='hand2',
            relief=tk.FLAT,
            padx=15
        )
        btn_buscar.pack(side=tk.LEFT, padx=5)
        
        # Label para mostrar el estudiante encontrado
        self.label_estudiante_info = tk.Label(
            self.frame_existente,
            text="",
            font=('Arial', 9),
            bg='white',
            fg='#27ae60'
        )
        self.label_estudiante_info.pack(side=tk.LEFT, padx=10)
        
        # Por defecto muestro el formulario de nuevo estudiante
        self.frame_nuevo.pack(fill=tk.X, pady=10)
        self.id_estudiante_seleccionado = None
    
    # Sección de información de la bicicleta
    def crear_seccion_bicicleta(self, parent):
        frame_bicicleta = tk.LabelFrame(
            parent,
            text="Información de la Bicicleta",
            font=('Arial', 12, 'bold'),
            bg='white',
            fg='#2c3e50',
            padx=20,
            pady=15
        )
        frame_bicicleta.pack(fill=tk.X, padx=20, pady=10)
        
        campos_bici = [
            ("Placa:", "placa"),
            ("Marca:", "marca"),
            ("Color:", "color"),
            ("Tipo:", "tipo")
        ]
        
        self.entries_bici = {}
        for indice, (etiqueta, llave) in enumerate(campos_bici):
            tk.Label(
                frame_bicicleta,
                text=etiqueta,
                font=('Arial', 10),
                bg='white',
                fg='#2c3e50'
            ).grid(row=indice, column=0, sticky=tk.W, pady=5)
            
            # El tipo es un combobox con opciones predefinidas
            if llave == 'tipo':
                entry = ttk.Combobox(
                    frame_bicicleta,
                    values=['Montaña', 'Urbana', 'Carreras', 'BMX', 'Eléctrica'],
                    font=('Arial', 10),
                    width=33,
                    state='readonly'
                )
            else:
                entry = tk.Entry(
                    frame_bicicleta,
                    font=('Arial', 10),
                    width=35,
                    relief=tk.SOLID,
                    bd=1
                )
            
            entry.grid(row=indice, column=1, padx=10, pady=5)
            self.entries_bici[llave] = entry
    
    # Botones de acción
    def crear_botones(self, parent):
        frame_botones = tk.Frame(parent, bg='#f0f2f5')
        frame_botones.pack(pady=20)
        
        btn_registrar = tk.Button(
            frame_botones,
            text="Registrar Estudiante y Bicicleta",
            command=self.registrar,
            bg='#2ecc71',
            fg='white',
            font=('Arial', 12, 'bold'),
            width=30,
            height=2,
            cursor='hand2',
            relief=tk.FLAT
        )
        btn_registrar.pack(pady=5)
        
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
    
    # Cambia entre modo nuevo y modo existente
    def cambiar_tipo_registro(self):
        # Oculto ambos frames
        self.frame_nuevo.pack_forget()
        self.frame_existente.pack_forget()
        
        if self.tipo_registro.get() == "nuevo":
            self.frame_nuevo.pack(fill=tk.X, pady=10)
            self.id_estudiante_seleccionado = None
            self.label_estudiante_info.config(text="")
        else:
            self.frame_existente.pack(fill=tk.X, pady=10)
            self.entry_buscar_documento.delete(0, tk.END)
            self.label_estudiante_info.config(text="")
            self.id_estudiante_seleccionado = None
    
    # Busca un estudiante por su documento
    def buscar_estudiante(self):
        documento_ingresado = self.entry_buscar_documento.get().strip()
        
        if not documento_ingresado:
            messagebox.showwarning("Advertencia", "Ingrese el documento del estudiante")
            return
        
        bd_estudiante = Estudiante()
        resultados = bd_estudiante.buscar(documento_ingresado)
        
        if resultados:
            datos_estudiante = resultados[0]
            self.id_estudiante_seleccionado = datos_estudiante[0]
            self.label_estudiante_info.config(
                text=f"{datos_estudiante[2]} - {datos_estudiante[3]}",  # Nombre - Carrera
                fg='#27ae60'
            )
        else:
            self.id_estudiante_seleccionado = None
            self.label_estudiante_info.config(
                text="Estudiante no encontrado",
                fg='#e74c3c'
            )
    
    # Registra el estudiante y la bicicleta
    def registrar(self):
        id_estudiante_final = None
        
        # Caso 1: Registrar estudiante nuevo
        if self.tipo_registro.get() == "nuevo":
            documento = self.entries_nuevo['documento'].get().strip()
            nombre = self.entries_nuevo['nombre'].get().strip()
            carrera = self.entries_nuevo['carrera'].get().strip()
            telefono = self.entries_nuevo['telefono'].get().strip()
            
            # Validaciones
            if not documento or not nombre or not carrera:
                messagebox.showerror("Error", "El documento, el nombre y la carrera son obligatorios")
                return
            
            db_estudiante = Estudiante()
            registro_exitoso = db_estudiante.registrar(documento, nombre, carrera, telefono)
            
            if registro_exitoso:
                # Recupero el ID del estudiante recién creado
                estudiante_recien_creado = db_estudiante.buscar(documento)
                if estudiante_recien_creado:
                    id_estudiante_final = estudiante_recien_creado[0][0]
            else:
                messagebox.showerror("Error", "No se pudo registrar el estudiante")
                return
        else:
            # Caso 2: Usar estudiante existente
            if not self.id_estudiante_seleccionado:
                messagebox.showerror("Error", "Debe buscar y seleccionar un estudiante válido")
                return
            id_estudiante_final = self.id_estudiante_seleccionado

        # Datos de la bicicleta
        placa = self.entries_bici['placa'].get().strip().upper()
        marca = self.entries_bici['marca'].get().strip()
        color = self.entries_bici['color'].get().strip()
        tipo_bici = self.entries_bici['tipo'].get()
        
        # Validaciones de la bicicleta
        if not placa or not marca or not color or not tipo_bici:
            messagebox.showerror("Error", "Todos los datos de la bicicleta son obligatorios")
            return
        
        # Registro la bicicleta
        db_bicicleta = Bicicleta()
        registro_bici_exitoso = db_bicicleta.registrar(placa, marca, color, tipo_bici, id_estudiante_final)
        
        if registro_bici_exitoso:
            nombre_mostrar = self.entries_nuevo['nombre'].get() if self.tipo_registro.get() == 'nuevo' else 'asignado'
            
            messagebox.showinfo(
                "Éxito",
                f"¡Registro completado exitosamente!\n\n"
                f"Bicicleta {placa} registrada\n"
                f"Estudiante: {nombre_mostrar}"
            )
            self.actualizar_estado(f"Registrado: {placa}")
            self.ventana.destroy()  # Cierro la ventana
        else:
            messagebox.showerror("Error", "No se pudo registrar la bicicleta. Verifique que la placa no exista")
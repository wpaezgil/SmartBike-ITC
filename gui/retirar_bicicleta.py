import tkinter as tk
from tkinter import ttk, messagebox
from clases.parqueadero import Parqueadero
from datetime import datetime

# Ventana para retirar bicicletas del parqueadero
class VentanaRetirarBicicleta:
    def __init__(self, actualizar_estado):
        self.actualizar_estado = actualizar_estado
        self.ventana = tk.Toplevel()
        self.ventana.title("Retirar Bicicleta")
        self.ventana.geometry("700x700")
        self.ventana.configure(bg='#f0f2f5')
        self.ventana.resizable(False, False)  # No redimensionable
        
        self.centrar_ventana()
        
        # Variables para controlar el estado
        self.bicicleta_seleccionada = None
        self.btn_retirar = None
        self.btn_buscar = None
        self.entry_busqueda = None
        self.frame_resultados_interno = None
        self.canvas = None
        self.frame_scrollable = None
        
        self.crear_interfaz()
    
    # Centra la ventana en la pantalla
    def centrar_ventana(self):
        self.ventana.update_idletasks()
        ancho = 700
        alto = 730
        x = (self.ventana.winfo_screenwidth() // 2) - (ancho // 2)
        y = (self.ventana.winfo_screenheight() // 2) - (alto // 2)
        self.ventana.geometry(f'{ancho}x{alto}+{x}+{y}')
    
    # Construye toda la interfaz gráfica
    def crear_interfaz(self):
        # Cabecera roja
        header = tk.Frame(self.ventana, bg='#e74c3c', height=80)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="Retirar Bicicleta",
            font=('Arial', 20, 'bold'),
            bg='#e74c3c',
            fg='white'
        ).pack(pady=20)
        
        # Área scrolleable
        self.canvas = tk.Canvas(self.ventana, bg='#f0f2f5', highlightthickness=0)
        scrollbar = tk.Scrollbar(self.ventana, orient="vertical", command=self.canvas.yview)
        self.frame_scrollable = tk.Frame(self.canvas, bg='#f0f2f5')
        
        self.frame_scrollable.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas.create_window((0, 0), window=self.frame_scrollable, anchor="nw", width=680)
        self.canvas.configure(yscrollcommand=scrollbar.set)
        
        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Rueda del mouse para scrollear
        self.ventana.bind('<MouseWheel>', self.on_mousewheel)
        self.crear_contenido()
    
    # Maneja el scroll con la rueda del mouse
    def on_mousewheel(self, event):
        if self.canvas:
            self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
    
    # Crea el contenido principal
    def crear_contenido(self):
        frame_principal = tk.Frame(self.frame_scrollable, bg='#f0f2f5')
        frame_principal.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)
        
        # Instrucciones
        tk.Label(
            frame_principal,
            text="Busque por DOCUMENTO de estudiante o PLACA de bicicleta:",
            font=('Arial', 12, 'bold'),
            bg='#f0f2f5',
            fg='#2c3e50'
        ).pack(pady=(0, 15))
        
        # Barra de búsqueda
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
            highlightcolor='#e74c3c',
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
        self.entry_busqueda.bind('<Return>', lambda event: self.buscar())
        
        # Área de resultados
        frame_resultados = tk.LabelFrame(
            frame_principal,
            text="Bicicletas en el parqueadero",
            font=('Arial', 12, 'bold'),
            bg='white',
            fg='#2c3e50',
            padx=15,
            pady=15
        )
        frame_resultados.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        self.frame_resultados_interno = tk.Frame(frame_resultados, bg='#f8f9fa', height=300)
        self.frame_resultados_interno.pack(fill=tk.BOTH, expand=True)
        self.frame_resultados_interno.pack_propagate(False)  # Mantiene el tamaño fijo
        
        # Mensaje inicial
        self.label_resultados = tk.Label(
            self.frame_resultados_interno,
            text="Ingrese DOCUMENTO de estudiante o placa de bicicleta\npara buscar en el parqueadero\n\nEjemplos:\n• documento: 2024001\n• Placa: BIC001",
            font=('Arial', 11),
            bg='#f8f9fa',
            fg='#7f8c8d',
            justify=tk.CENTER
        )
        self.label_resultados.pack(expand=True, fill=tk.BOTH)
        
        # Botones inferiores
        frame_botones = tk.Frame(frame_principal, bg='#f0f2f5')
        frame_botones.pack(fill=tk.X)
        
        self.btn_retirar = tk.Button(
            frame_botones,
            text="Retirar Bicicleta",
            command=self.retirar,
            bg='#e74c3c',
            fg='white',
            font=('Arial', 12, 'bold'),
            width=25,
            height=2,
            cursor='hand2',
            relief=tk.FLAT,
            state=tk.DISABLED
        )
        self.btn_retirar.pack(pady=5)
        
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
    
    # Limpia el área de resultados
    def limpiar_resultados(self):
        for widget in self.frame_resultados_interno.winfo_children():
            widget.destroy()
    
    # Formatea la fecha para mostrarla bonito
    def formatear_fecha(self, fecha_str):
        try:
            fecha = datetime.strptime(str(fecha_str), '%Y-%m-%d %H:%M:%S')
            return fecha.strftime('%d/%m/%Y %H:%M:%S')
        except:
            return str(fecha_str)
    
    # Calcula cuánto tiempo lleva estacionada la bici
    def calcular_tiempo(self, fecha_ingreso_str):
        try:
            fecha_ingreso = datetime.strptime(str(fecha_ingreso_str), '%Y-%m-%d %H:%M:%S')
            ahora = datetime.now()
            diferencia = ahora - fecha_ingreso
            
            horas = diferencia.total_seconds() / 3600
            minutos = (diferencia.total_seconds() % 3600) / 60
            
            # Muestro el tiempo de forma legible
            if horas < 1:
                return f"{int(minutos)} minutos"
            elif horas < 24:
                return f"{int(horas)} horas y {int(minutos)} minutos"
            else:
                dias = int(horas // 24)
                horas_restantes = int(horas % 24)
                return f"{dias} días y {horas_restantes} horas"
        except:
            return "N/A"
    
    # Busca bicicletas en el parqueadero
    def buscar(self):
        texto = self.entry_busqueda.get().strip()
        if not texto:
            messagebox.showwarning("Advertencia", "Ingrese documento de estudiante o placa de bicicleta")
            return
        
        # Deshabilito botones durante la búsqueda
        self.btn_buscar.config(state=tk.DISABLED, text="Buscando...")
        if self.btn_retirar:
            self.btn_retirar.config(state=tk.DISABLED)
        self.ventana.update()
        
        self.limpiar_resultados()
        
        try:
            parqueadero = Parqueadero()
            # Busco por placa primero
            datos_placa = parqueadero.buscar_activo_por_placa(texto.upper())
            
            if datos_placa:
                self.mostrar_resultado_unico(datos_placa[0])
                return
            
            # Si no, busco por documento del estudiante
            datos_documento = parqueadero.buscar_activo_por_estudiante(texto)
            
            if datos_documento:
                if len(datos_documento) > 1:
                    self.mostrar_resultado_multiple(datos_documento)
                else:
                    self.mostrar_resultado_unico(datos_documento[0])
                return
            
            # No se encontró nada
            self.mostrar_no_encontrado()
        
        except Exception as e:
            self.mostrar_error(str(e))
        
        finally:
            self.btn_buscar.config(state=tk.NORMAL, text="🔍 Buscar")
    
    # Muestra una sola bicicleta encontrada
    def mostrar_resultado_unico(self, datos):
        self.bicicleta_seleccionada = {
            'id_parqueo': datos[0],
            'id_bicicleta': datos[1],
            'placa': datos[2],
            'nombre_estudiante': datos[3],
            'documento_estudiante': datos[4],
            'puesto': datos[5],
            'fecha_ingreso': datos[6] if len(datos) > 6 else None
        }
        
        # Área scrolleable para los detalles
        canvas_interno = tk.Canvas(self.frame_resultados_interno, bg='#f8f9fa', highlightthickness=0)
        scrollbar = tk.Scrollbar(self.frame_resultados_interno, orient="vertical", command=canvas_interno.yview)
        frame_info = tk.Frame(canvas_interno, bg='#f8f9fa')
        
        frame_info.bind(
            "<Configure>",
            lambda e: canvas_interno.configure(scrollregion=canvas_interno.bbox("all"))
        )
        
        canvas_interno.create_window((0, 0), window=frame_info, anchor="nw", width=620)
        canvas_interno.configure(yscrollcommand=scrollbar.set)
        
        canvas_interno.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        tk.Label(
            frame_info,
            text="Bicicleta encontrada en el parqueadero",
            font=('Arial', 14, 'bold'),
            bg='#f8f9fa',
            fg='#27ae60'
        ).pack(pady=(15, 10))
        
        # Panel con los datos
        frame_datos = tk.Frame(frame_info, bg='white', relief=tk.GROOVE, bd=1)
        frame_datos.pack(pady=10, padx=20, fill=tk.X)
        
        fecha_formateada = self.formatear_fecha(self.bicicleta_seleccionada['fecha_ingreso']) if self.bicicleta_seleccionada['fecha_ingreso'] else "No disponible"
        
        datos_texto = [
            ("Placa:", self.bicicleta_seleccionada['placa']),
            ("Estudiante:", self.bicicleta_seleccionada['nombre_estudiante']),
            ("Documento:", self.bicicleta_seleccionada['documento_estudiante']),
            ("Puesto:", self.bicicleta_seleccionada['puesto']),
            ("Fecha de ingreso:", fecha_formateada)
        ]
        
        for i, (label, valor) in enumerate(datos_texto):
            tk.Label(
                frame_datos,
                text=label,
                font=('Arial', 10, 'bold'),
                bg='white',
                fg='#2c3e50'
            ).grid(row=i, column=0, sticky=tk.W, padx=10, pady=5)
            
            tk.Label(
                frame_datos,
                text=valor,
                font=('Arial', 10),
                bg='white',
                fg='#7f8c8d'
            ).grid(row=i, column=1, sticky=tk.W, padx=10, pady=5)
        
        # Muestro el tiempo estacionado con colores según las horas
        if self.bicicleta_seleccionada['fecha_ingreso']:
            tiempo = self.calcular_tiempo(self.bicicleta_seleccionada['fecha_ingreso'])
            tiempo_color = '#27ae60'  # Verde por defecto
            try:
                horas = (datetime.now() - datetime.strptime(str(self.bicicleta_seleccionada['fecha_ingreso']), '%Y-%m-%d %H:%M:%S')).total_seconds() / 3600
                if horas > 8:
                    tiempo_color = '#e74c3c'  # Rojo si más de 8 horas
                elif horas > 4:
                    tiempo_color = '#e67e22'  # Naranja si más de 4 horas
            except:
                pass
            
            tk.Label(
                frame_datos,
                text=f"Tiempo estacionado: {tiempo}",
                font=('Arial', 10, 'bold'),
                bg='white',
                fg=tiempo_color
            ).grid(row=len(datos_texto), column=0, columnspan=2, pady=10)
        
        frame_info.update_idletasks()
        canvas_interno.configure(scrollregion=canvas_interno.bbox("all"))
        
        # Habilito el botón de retirar
        self.btn_retirar.config(state=tk.NORMAL)
        self.actualizar_estado(f"Bicicleta {self.bicicleta_seleccionada['placa']} lista para retirar")
    
    # Muestra múltiples bicicletas para que el usuario elija cuál retirar
    def mostrar_resultado_multiple(self, bicicletas):
        self.bicicleta_seleccionada = None
        
        canvas_interno = tk.Canvas(self.frame_resultados_interno, bg='#f8f9fa', highlightthickness=0)
        scrollbar = tk.Scrollbar(self.frame_resultados_interno, orient="vertical", command=canvas_interno.yview)
        frame_info = tk.Frame(canvas_interno, bg='#f8f9fa')
        
        frame_info.bind(
            "<Configure>",
            lambda e: canvas_interno.configure(scrollregion=canvas_interno.bbox("all"))
        )
        
        canvas_interno.create_window((0, 0), window=frame_info, anchor="nw", width=620)
        canvas_interno.configure(yscrollcommand=scrollbar.set)
        
        canvas_interno.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        tk.Label(
            frame_info,
            text="El estudiante tiene múltiples bicicletas en el parqueadero",
            font=('Arial', 14, 'bold'),
            bg='#f8f9fa',
            fg='#e67e22'
        ).pack(pady=(15, 5))
        
        tk.Label(
            frame_info,
            text=f"{bicicletas[0][3]} ({bicicletas[0][4]})",
            font=('Arial', 11),
            bg='#f8f9fa',
            fg='#2c3e50'
        ).pack()
        
        tk.Label(
            frame_info,
            text="Seleccione la bicicleta a retirar:",
            font=('Arial', 11, 'bold'),
            bg='#f8f9fa',
            fg='#2c3e50'
        ).pack(pady=(15, 10))
        
        # Botones para cada bicicleta
        frame_botones_bici = tk.Frame(frame_info, bg='#f8f9fa')
        frame_botones_bici.pack(pady=10)
        
        for bici in bicicletas:
            fecha_str = self.formatear_fecha(bici[6]) if len(bici) > 6 else "Fecha no disponible"
            btn_bici = tk.Button(
                frame_botones_bici,
                text=f"{bici[2]} - Puesto {bici[5]} (Ingreso: {fecha_str})",
                command=lambda b=bici: self.seleccionar_bicicleta(b),
                bg='#3498db',
                fg='white',
                font=('Arial', 10, 'bold'),
                width=50,
                cursor='hand2',
                relief=tk.FLAT,
                pady=8
            )
            btn_bici.pack(pady=5)
        
        frame_info.update_idletasks()
        canvas_interno.configure(scrollregion=canvas_interno.bbox("all"))
    
    # Selecciona una bicicleta de la lista múltiple
    def seleccionar_bicicleta(self, datos):
        self.limpiar_resultados()
        self.mostrar_resultado_unico(datos)
    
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
            text="No se encontró ninguna bicicleta en el parqueadero",
            font=('Arial', 14, 'bold'),
            bg='#f8f9fa',
            fg='#e74c3c'
        ).pack()
        
        tk.Label(
            frame_info,
            text="Posibles causas:\n\n• El documento de estudiante no tiene bicicletas estacionadas\n• La placa de la bicicleta no está en el parqueadero\n• La bicicleta ya fue retirada anteriormente\n• El documento o placa son incorrectos",
            font=('Arial', 10),
            bg='#f8f9fa',
            fg='#7f8c8d',
            justify=tk.LEFT
        ).pack(pady=(20, 30))
        
        if self.btn_retirar:
            self.btn_retirar.config(state=tk.DISABLED)
        self.actualizar_estado("No se encontraron bicicletas en el parqueadero")
    
    # Muestra mensaje de error
    def mostrar_error(self, error):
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
            text=f"Error al buscar",
            font=('Arial', 14, 'bold'),
            bg='#f8f9fa',
            fg='#e74c3c'
        ).pack()
        
        tk.Label(
            frame_info,
            text=str(error),
            font=('Arial', 10),
            bg='#f8f9fa',
            fg='#7f8c8d',
            wraplength=500
        ).pack(pady=20)
        
        if self.btn_retirar:
            self.btn_retirar.config(state=tk.DISABLED)
    
    # Procesa el retiro de la bicicleta
    def retirar(self):
        if not self.bicicleta_seleccionada:
            messagebox.showwarning("Advertencia", "No hay una bicicleta seleccionada")
            return
        
        # Confirmación antes de retirar
        respuesta = messagebox.askyesno(
            "Confirmar Retiro",
            f"Confirmar retiro de bicicleta:\n\n"
            f"Placa: {self.bicicleta_seleccionada['placa']}\n"
            f"Estudiante: {self.bicicleta_seleccionada['nombre_estudiante']}\n"
            f"Puesto: {self.bicicleta_seleccionada['puesto']}\n"
            f"Ingreso: {self.formatear_fecha(self.bicicleta_seleccionada['fecha_ingreso'])}\n\n"
            f"¿Desea retirar la bicicleta?"
        )
        
        if respuesta:
            self.btn_retirar.config(state=tk.DISABLED, text="Procesando...")
            self.btn_buscar.config(state=tk.DISABLED)
            self.ventana.update()
            
            try:
                parqueadero = Parqueadero()
                if parqueadero.registrar_salida(
                    self.bicicleta_seleccionada['id_parqueo'], 
                    self.bicicleta_seleccionada['id_bicicleta']
                ):
                    messagebox.showinfo(
                        "Éxito",
                        f"¡Bicicleta retirada correctamente!\n\n"
                        f"Placa: {self.bicicleta_seleccionada['placa']}\n"
                        f"Estudiante: {self.bicicleta_seleccionada['nombre_estudiante']}\n"
                        f"Puesto {self.bicicleta_seleccionada['puesto']} ahora está disponible"
                    )
                    self.actualizar_estado(f"Bicicleta {self.bicicleta_seleccionada['placa']} retirada")
                    self.ventana.destroy()  # Cierro la ventana
                else:
                    messagebox.showerror("Error", "No se pudo retirar la bicicleta")
                    self.btn_retirar.config(state=tk.NORMAL, text="🔓 Retirar Bicicleta")
                    self.btn_buscar.config(state=tk.NORMAL)
            
            except Exception as e:
                messagebox.showerror("Error", f"Error al retirar: {str(e)}")
                self.btn_retirar.config(state=tk.NORMAL, text="Retirar Bicicleta")
                self.btn_buscar.config(state=tk.NORMAL)
    
    # Actualiza el mensaje en la barra de estado
    def actualizar_estado(self, mensaje):
        self.actualizar_estado(mensaje)
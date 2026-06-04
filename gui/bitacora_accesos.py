import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from clases.usuario import Usuario
from clases.generador_pdf import GeneradorPDF
from datetime import datetime, timedelta
import os
import subprocess

# Ventana para ver el historial de accesos al sistema
class VentanaBitacoraAccesos:
    def __init__(self, actualizar_estado, usuario_actual):
        self.actualizar_estado = actualizar_estado  # Para mostrar mensajes en la barra de estado
        self.usuario_actual = usuario_actual
        self.ventana = tk.Toplevel()
        self.ventana.title("Bitácora de Accesos al Sistema")
        self.ventana.geometry("1200x750")
        self.ventana.configure(bg='#f0f2f5')
        
        self.usuario = Usuario()
        self.generador_pdf = GeneradorPDF()
        
        self.centrar_ventana()
        self.crear_interfaz()
        self.cargar_bitacora()
    
    # Centra la ventana en la pantalla
    def centrar_ventana(self):
        self.ventana.update_idletasks()
        ancho = 1200
        alto = 750
        x = (self.ventana.winfo_screenwidth() // 2) - (ancho // 2)
        y = (self.ventana.winfo_screenheight() // 2) - (alto // 2)
        self.ventana.geometry(f'{ancho}x{alto}+{x}+{y}')
    
    # Arma toda la interfaz gráfica
    def crear_interfaz(self):
        # Cabecera morada
        header = tk.Frame(self.ventana, bg='#8e44ad', height=80)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="Bitácora de Accesos al Sistema",
            font=('Arial', 20, 'bold'),
            bg='#8e44ad',
            fg='white'
        ).pack(pady=20)

        # Panel de filtros
        frame_filtros = tk.LabelFrame(
            self.ventana,
            text="Filtros de búsqueda",
            font=('Arial', 12, 'bold'),
            bg='white',
            fg='#2c3e50',
            padx=15,
            pady=10
        )
        frame_filtros.pack(fill=tk.X, padx=20, pady=10)
        
        frame_filtros_interno = tk.Frame(frame_filtros, bg='white')
        frame_filtros_interno.pack()

        tk.Label(
            frame_filtros_interno,
            text="Fecha inicio:",
            font=('Arial', 10),
            bg='white'
        ).grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        
        self.entry_fecha_inicio = tk.Entry(
            frame_filtros_interno,
            font=('Arial', 10),
            width=12,
            relief=tk.SOLID,
            bd=1
        )
        self.entry_fecha_inicio.grid(row=0, column=1, padx=5, pady=5)
        self.entry_fecha_inicio.insert(0, (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'))  # Últimos 30 días por defecto

        tk.Label(
            frame_filtros_interno,
            text="Fecha fin:",
            font=('Arial', 10),
            bg='white'
        ).grid(row=0, column=2, padx=5, pady=5, sticky=tk.W)
        
        self.entry_fecha_fin = tk.Entry(
            frame_filtros_interno,
            font=('Arial', 10),
            width=12,
            relief=tk.SOLID,
            bd=1
        )
        self.entry_fecha_fin.grid(row=0, column=3, padx=5, pady=5)
        self.entry_fecha_fin.insert(0, datetime.now().strftime('%Y-%m-%d'))  # Hoy por defecto

        tk.Label(
            frame_filtros_interno,
            text="Estado:",
            font=('Arial', 10),
            bg='white'
        ).grid(row=0, column=4, padx=5, pady=5, sticky=tk.W)
        
        self.combo_estado = ttk.Combobox(
            frame_filtros_interno,
            values=['Todos', 'EXITOSO', 'FALLIDO'],
            font=('Arial', 10),
            width=12,
            state='readonly'
        )
        self.combo_estado.grid(row=0, column=5, padx=5, pady=5)
        self.combo_estado.set('Todos')

        # Botones del panel de filtros
        btn_filtrar = tk.Button(
            frame_filtros_interno,
            text="Filtrar",
            command=self.filtrar_bitacora,
            bg='#3498db',
            fg='white',
            font=('Arial', 9, 'bold'),
            cursor='hand2',
            relief=tk.FLAT,
            padx=15
        )
        btn_filtrar.grid(row=0, column=6, padx=10, pady=5)

        btn_limpiar = tk.Button(
            frame_filtros_interno,
            text="Limpiar",
            command=self.limpiar_filtros,
            bg='#95a5a6',
            fg='white',
            font=('Arial', 9, 'bold'),
            cursor='hand2',
            relief=tk.FLAT,
            padx=15
        )
        btn_limpiar.grid(row=0, column=7, padx=5, pady=5)

        btn_pdf = tk.Button(
            frame_filtros_interno,
            text="Generar PDF",
            command=self.generar_pdf,
            bg='#e74c3c',
            fg='white',
            font=('Arial', 9, 'bold'),
            cursor='hand2',
            relief=tk.FLAT,
            padx=15
        )
        btn_pdf.grid(row=0, column=8, padx=10, pady=5)

        # Panel de estadísticas
        frame_stats = tk.LabelFrame(
            self.ventana,
            text="Estadísticas de Accesos",
            font=('Arial', 12, 'bold'),
            bg='white',
            fg='#2c3e50',
            padx=15,
            pady=10
        )
        frame_stats.pack(fill=tk.X, padx=20, pady=10)
        
        self.frame_stats_contenido = tk.Frame(frame_stats, bg='white')
        self.frame_stats_contenido.pack()

        # Tabla de registros
        frame_tabla = tk.LabelFrame(
            self.ventana,
            text="Registros de Accesos",
            font=('Arial', 12, 'bold'),
            bg='white',
            fg='#2c3e50',
            padx=10,
            pady=10
        )
        frame_tabla.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        columnas = ('ID', 'Usuario', 'Nombre', 'Rol', 'Fecha/Hora', 'IP', 'Estado', 'Detalles')
        self.tree = ttk.Treeview(frame_tabla, columns=columnas, show='headings', height=20)
        
        # Ajusto los anchos de cada columna
        anchos = [50, 120, 180, 100, 140, 120, 100, 280]
        for col, ancho in zip(columnas, anchos):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=ancho)
        
        # Barra de desplazamiento
        scrollbar = ttk.Scrollbar(frame_tabla, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, expand=True, fill=tk.BOTH)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Botones inferiores
        frame_botones = tk.Frame(self.ventana, bg='#f0f2f5')
        frame_botones.pack(pady=10)
        
        btn_refresh = tk.Button(
            frame_botones,
            text="Actualizar",
            command=self.cargar_bitacora,
            bg='#2ecc71',
            fg='white',
            font=('Arial', 10, 'bold'),
            cursor='hand2',
            relief=tk.FLAT,
            padx=20,
            pady=5
        )
        btn_refresh.pack(side=tk.LEFT, padx=5)
        
        btn_exportar_excel = tk.Button(
            frame_botones,
            text="Exportar a CSV",
            command=self.exportar_csv,
            bg='#f39c12',
            fg='white',
            font=('Arial', 10, 'bold'),
            cursor='hand2',
            relief=tk.FLAT,
            padx=20,
            pady=5
        )
        btn_exportar_excel.pack(side=tk.LEFT, padx=5)
        
        btn_cerrar = tk.Button(
            frame_botones,
            text="Cerrar",
            command=self.ventana.destroy,
            bg='#e74c3c',
            fg='white',
            font=('Arial', 10, 'bold'),
            cursor='hand2',
            relief=tk.FLAT,
            padx=20,
            pady=5
        )
        btn_cerrar.pack(side=tk.LEFT, padx=5)

        # Barra de estado
        self.label_estado = tk.Label(
            self.ventana,
            text="Listo",
            bd=1,
            relief=tk.SUNKEN,
            anchor=tk.W,
            font=('Arial', 9),
            bg='#ecf0f1',
            fg='#2c3e50'
        )
        self.label_estado.pack(side=tk.BOTTOM, fill=tk.X)
    
    # Carga los registros en la tabla
    def cargar_bitacora(self, fecha_inicio=None, fecha_fin=None, estado=None):
        # Limpio la tabla
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Traigo los datos
        datos = self.usuario.listar_bitacora_con_filtros(
            limite=500, 
            fecha_inicio=fecha_inicio, 
            fecha_fin=fecha_fin,
            estado=estado
        )

        for d in datos:
            valores = list(d)
            # Formateo la fecha para que se vea más amigable
            if len(valores) > 4 and valores[4]:
                try:
                    fecha = datetime.strptime(str(valores[4]), '%Y-%m-%d %H:%M:%S')
                    valores[4] = fecha.strftime('%d/%m/%Y %H:%M:%S')
                except:
                    pass

            # Pinto las filas según el estado
            if len(valores) > 6:
                if valores[6] == 'EXITOSO':
                    self.tree.insert('', tk.END, values=valores, tags=('exitoso',))
                elif valores[6] == 'FALLIDO':
                    self.tree.insert('', tk.END, values=valores, tags=('fallido',))
                else:
                    self.tree.insert('', tk.END, values=valores)
            else:
                self.tree.insert('', tk.END, values=valores)

        # Colores para los estados
        self.tree.tag_configure('exitoso', background='#d5f5e3')  # Verde claro
        self.tree.tag_configure('fallido', background='#fadbd8')  # Rojo claro

        self.cargar_estadisticas()
        
        self.actualizar_estado(f"Cargados {len(datos)} registros de accesos")
    
    # Muestra las estadísticas en la parte superior
    def cargar_estadisticas(self):
        stats = self.usuario.obtener_estadisticas_accesos()

        # Limpio el frame
        for widget in self.frame_stats_contenido.winfo_children():
            widget.destroy()

        frame_stats_top = tk.Frame(self.frame_stats_contenido, bg='white')
        frame_stats_top.pack(fill=tk.X, pady=(0, 10))

        colores = ['#3498db', '#2ecc71', '#e67e22', '#e74c3c']
        
        stats_items = [
            ("Total Accesos", stats['total'], colores[0]),
            ("Accesos Hoy", stats['hoy'], colores[1]),
            ("Accesos Semana", stats['semana'], colores[2]),
            ("Accesos Mes", stats['mes'], colores[3])
        ]
        
        # Creo las tarjetas de estadísticas
        for i, (label, valor, color) in enumerate(stats_items):
            frame = tk.Frame(frame_stats_top, bg='white', relief=tk.GROOVE, bd=1)
            frame.grid(row=0, column=i, padx=10, pady=5, sticky='nsew')
            
            tk.Label(
                frame,
                text=label,
                font=('Arial', 10, 'bold'),
                bg='white',
                fg=color
            ).pack(pady=(10, 5))
            
            tk.Label(
                frame,
                text=str(valor),
                font=('Arial', 20, 'bold'),
                bg='white',
                fg='#2c3e50'
            ).pack(pady=(0, 10))

        for i in range(4):
            frame_stats_top.grid_columnconfigure(i, weight=1)

        # Muestro resumen por estado
        if stats.get('por_estado'):
            frame_estados = tk.Frame(self.frame_stats_contenido, bg='white')
            frame_estados.pack(fill=tk.X, pady=(10, 0))
            
            tk.Label(
                frame_estados,
                text="Resumen por Estado:",
                font=('Arial', 10, 'bold'),
                bg='white',
                fg='#2c3e50'
            ).pack(anchor=tk.W, pady=(5, 5))
            
            frame_badges = tk.Frame(frame_estados, bg='white')
            frame_badges.pack()

            colores_estado = {
                'EXITOSO': '#2ecc71',
                'FALLIDO': '#e74c3c'
            }
            
            for estado, cantidad in stats['por_estado'].items():
                badge = tk.Frame(frame_badges, bg=colores_estado.get(estado, '#95a5a6'), relief=tk.RAISED, bd=0)
                badge.pack(side=tk.LEFT, padx=5, pady=5)
                
                tk.Label(
                    badge,
                    text=f"{estado}: {cantidad}",
                    font=('Arial', 9, 'bold'),
                    bg=colores_estado.get(estado, '#95a5a6'),
                    fg='white',
                    padx=12,
                    pady=4
                ).pack()
    
    # Aplica los filtros seleccionados
    def filtrar_bitacora(self):
        fecha_inicio = self.entry_fecha_inicio.get().strip()
        fecha_fin = self.entry_fecha_fin.get().strip()
        estado = self.combo_estado.get()
        
        if not fecha_inicio or not fecha_fin:
            messagebox.showwarning("Advertencia", "Ingrese ambas fechas")
            return
        
        try:
            # Valido que las fechas sean correctas
            datetime.strptime(fecha_inicio, '%Y-%m-%d')
            datetime.strptime(fecha_fin, '%Y-%m-%d')

            estado_filtro = None if estado == 'Todos' else estado
            
            self.cargar_bitacora(fecha_inicio, fecha_fin, estado_filtro)
            self.actualizar_estado(f"Filtrado por: {fecha_inicio} a {fecha_fin} | Estado: {estado}")
        
        except ValueError:
            messagebox.showerror("Error", "Formato de fecha incorrecto. Use YYYY-MM-DD")
    
    # Vuelve a los valores por defecto de los filtros
    def limpiar_filtros(self):
        self.entry_fecha_inicio.delete(0, tk.END)
        self.entry_fecha_inicio.insert(0, (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'))
        self.entry_fecha_fin.delete(0, tk.END)
        self.entry_fecha_fin.insert(0, datetime.now().strftime('%Y-%m-%d'))
        self.combo_estado.set('Todos')
        
        self.cargar_bitacora()
        self.actualizar_estado("Filtros limpiados")
    
    # Genera el PDF con los datos actuales
    def generar_pdf(self):
        try:
            datos = []
            for item in self.tree.get_children():
                valores = self.tree.item(item)['values']
                datos.append(valores)
            
            if not datos:
                messagebox.showwarning("Advertencia", "No hay datos para generar el PDF")
                return
            
            stats = self.usuario.obtener_estadisticas_accesos()

            nombre_archivo = self.generador_pdf.generar_pdf_bitacora_accesos(datos, stats)

            # Pregunto si quiere abrirlo
            respuesta = messagebox.askyesno(
                "PDF Generado",
                f"PDF generado exitosamente: {nombre_archivo}\n\n¿Desea abrir el archivo?"
            )
            
            if respuesta:
                if os.name == 'nt':  # Windows
                    os.startfile(nombre_archivo)
                else:  # Mac/Linux
                    subprocess.call(['open', nombre_archivo])
            
            self.actualizar_estado(f"PDF generado: {nombre_archivo}")
        
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo generar el PDF: {str(e)}")
    
    # Exporta los datos a un archivo CSV
    def exportar_csv(self):
        try:
            datos = []
            for item in self.tree.get_children():
                valores = self.tree.item(item)['values']
                datos.append(valores)
            
            if not datos:
                messagebox.showwarning("Advertencia", "No hay datos para exportar")
                return

            nombre_archivo = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                initialfile=f"bitacora_accesos_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            )
            
            if nombre_archivo:
                import csv
                with open(nombre_archivo, 'w', newline='', encoding='utf-8') as file:
                    writer = csv.writer(file)
                    writer.writerow(['ID', 'Usuario', 'Nombre', 'Rol', 'Fecha/Hora', 'IP', 'Estado', 'Detalles'])
                    writer.writerows(datos)
                
                messagebox.showinfo("Éxito", f"Datos exportados a:\n{nombre_archivo}")
                self.actualizar_estado(f"Datos exportados a CSV")
        
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar: {str(e)}")
    
    # Actualiza el mensaje de la barra de estado
    def actualizar_estado(self, mensaje):
        if hasattr(self, 'label_estado'):
            self.label_estado.config(text=f"{mensaje}")
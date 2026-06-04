import tkinter as tk
from tkinter import ttk, messagebox
from clases.estudiante import Estudiante
from clases.bicicleta import Bicicleta
from clases.parqueadero import Parqueadero
from clases.generador_pdf import GeneradorPDF
from datetime import datetime
import os
import subprocess

# Ventana que muestra todos los listados del sistema
class VentanaListados:
    def __init__(self, actualizar_estado, es_administrador=False):
        self.actualizar_estado = actualizar_estado
        self.es_administrador = es_administrador  # Si es admin puede generar PDFs
        self.ventana = tk.Toplevel()
        self.ventana.title("Listados del Sistema")
        self.ventana.geometry("1200x750")
        self.ventana.configure(bg='#f0f2f5')
        
        self.centrar_ventana()

        # Diccionarios para guardar los árboles y cuadros de búsqueda
        self.trees = {}
        self.search_entries = {}
        self.generador_pdf = GeneradorPDF()
        
        # Cabecera azul
        titulo = tk.Label(
            self.ventana,
            text="Listados del Sistema",
            font=('Arial', 16, 'bold'),
            bg='#3498db',
            fg='white',
            pady=10
        )
        titulo.pack(fill=tk.X)
        
        self.crear_pestanas()
    
    # Centra la ventana
    def centrar_ventana(self):
        self.ventana.update_idletasks()
        ancho = 1200
        alto = 750
        x = (self.ventana.winfo_screenwidth() // 2) - (ancho // 2)
        y = (self.ventana.winfo_screenheight() // 2) - (alto // 2)
        self.ventana.geometry(f'{ancho}x{alto}+{x}+{y}')
    
    # Crea las pestañas del sistema
    def crear_pestanas(self):
        control = ttk.Notebook(self.ventana)

        # Pestaña 1: Bicicletas estacionadas
        pestana_activas = ttk.Frame(control)
        control.add(pestana_activas, text="Bicicletas Estacionadas")
        self.mostrar_activas(pestana_activas)

        # Pestaña 2: Estudiantes
        pestana_estudiantes = ttk.Frame(control)
        control.add(pestana_estudiantes, text="Estudiantes")
        self.mostrar_estudiantes(pestana_estudiantes)

        # Pestaña 3: Bicicletas disponibles
        pestana_disponibles = ttk.Frame(control)
        control.add(pestana_disponibles, text="Bicicletas Disponibles")
        self.mostrar_disponibles(pestana_disponibles)

        # Pestaña 4: Todas las bicicletas
        pestana_todas = ttk.Frame(control)
        control.add(pestana_todas, text="Todas las Bicicletas")
        self.mostrar_todas_bicicletas(pestana_todas)
        
        control.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)

        # Botones inferiores
        frame_botones = tk.Frame(self.ventana, bg='#f0f2f5')
        frame_botones.pack(pady=10)
        
        btn_actualizar_todo = tk.Button(
            frame_botones,
            text="Actualizar Todos los Listados",
            command=self.actualizar_todo,
            bg='#2ecc71',
            fg='white',
            font=('Arial', 10, 'bold'),
            width=25,
            cursor='hand2'
        )
        btn_actualizar_todo.pack(side=tk.LEFT, padx=5)
        
        btn_cerrar = tk.Button(
            frame_botones,
            text="Cerrar",
            command=self.ventana.destroy,
            bg='#e74c3c',
            fg='white',
            font=('Arial', 10, 'bold'),
            width=15,
            cursor='hand2'
        )
        btn_cerrar.pack(side=tk.LEFT, padx=5)
    
    # Crea la barra de búsqueda para cada listado
    def crear_barra_busqueda(self, parent, tree, columnas, tipo_listado):
        frame_busqueda = tk.Frame(parent, bg='#f0f2f5')
        frame_busqueda.pack(fill=tk.X, padx=10, pady=(10, 5))
        
        tk.Label(
            frame_busqueda,
            text="Buscar:",
            font=('Arial', 10, 'bold'),
            bg='#f0f2f5'
        ).pack(side=tk.LEFT, padx=5)
        
        entry_busqueda = tk.Entry(frame_busqueda, font=('Arial', 10), width=40)
        entry_busqueda.pack(side=tk.LEFT, padx=5)

        btn_buscar = tk.Button(
            frame_busqueda,
            text="Buscar",
            command=lambda: self.filtrar_treeview(tree, entry_busqueda.get(), columnas),
            bg='#3498db',
            fg='white',
            font=('Arial', 9, 'bold'),
            cursor='hand2',
            relief=tk.FLAT,
            padx=15
        )
        btn_buscar.pack(side=tk.LEFT, padx=5)

        btn_limpiar = tk.Button(
            frame_busqueda,
            text="Limpiar",
            command=lambda: self.limpiar_filtro(tree, entry_busqueda, columnas),
            bg='#95a5a6',
            fg='white',
            font=('Arial', 9, 'bold'),
            cursor='hand2',
            relief=tk.FLAT,
            padx=15
        )
        btn_limpiar.pack(side=tk.LEFT, padx=5)

        # Solo administradores pueden generar PDF
        if self.es_administrador:
            btn_pdf = tk.Button(
                frame_busqueda,
                text="Generar PDF",
                command=lambda: self.generar_pdf(tipo_listado, tree),
                bg='#e74c3c',
                fg='white',
                font=('Arial', 9, 'bold'),
                cursor='hand2',
                relief=tk.FLAT,
                padx=15
            )
            btn_pdf.pack(side=tk.LEFT, padx=20)

        # Label para mostrar resultados de la búsqueda
        lbl_resultados = tk.Label(
            frame_busqueda,
            text="",
            font=('Arial', 9),
            bg='#f0f2f5',
            fg='#27ae60'
        )
        lbl_resultados.pack(side=tk.LEFT, padx=10)

        # Enter también busca
        entry_busqueda.bind('<Return>', lambda evento: self.filtrar_treeview(tree, entry_busqueda.get(), columnas, lbl_resultados))
        
        return entry_busqueda, lbl_resultados
    
    # Genera PDF del listado actual
    def generar_pdf(self, tipo_listado, tree):
        if not self.es_administrador:
            messagebox.showerror("Acceso Denegado", "Solo los administradores pueden generar reportes PDF")
            return
        
        try:
            # Recolecto los datos actuales del treeview
            datos_reporte = []
            for item in tree.get_children():
                valores_fila = tree.item(item)['values']
                datos_reporte.append(valores_fila)
            
            if not datos_reporte:
                messagebox.showwarning("Advertencia", "No hay datos para generar el PDF")
                return
            
            # Genero según el tipo de listado
            if tipo_listado == "activas":
                nombre_archivo = self.generador_pdf.generar_pdf_bicicletas_estacionadas(datos_reporte)
            elif tipo_listado == "estudiantes":
                nombre_archivo = self.generador_pdf.generar_pdf_estudiantes(datos_reporte)
            elif tipo_listado == "disponibles":
                nombre_archivo = self.generador_pdf.generar_pdf_bicicletas_disponibles(datos_reporte)
            elif tipo_listado == "todas":
                nombre_archivo = self.generador_pdf.generar_pdf_todas_bicicletas(datos_reporte)
            else:
                messagebox.showerror("Error", "Tipo de listado no válido")
                return

            # Pregunto si quiere abrir el PDF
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
            
        except Exception as error_pdf:
            messagebox.showerror("Error", f"No se pudo generar el PDF: {str(error_pdf)}")
    
    # Filtra el treeview según el texto ingresado
    def filtrar_treeview(self, tree, texto_busqueda, columnas, lbl_resultados=None):
        if not texto_busqueda:
            self.limpiar_filtro(tree, None, columnas)
            if lbl_resultados:
                lbl_resultados.config(text="")
            return
        
        texto_busqueda = texto_busqueda.lower()

        # Limpio el tree actual
        for item in tree.get_children():
            tree.delete(item)

        # Recupero los datos originales
        if hasattr(tree, 'datos_originales'):
            datos_completos = tree.datos_originales
        else:
            if lbl_resultados:
                lbl_resultados.config(text="Error: No hay datos para filtrar")
            return

        # Busco coincidencias
        coincidencias = 0
        for fila in datos_completos:
            fila_texto = ' '.join(str(valor).lower() for valor in fila if valor is not None)
            if texto_busqueda in fila_texto:
                tree.insert('', tk.END, values=fila)
                coincidencias += 1
        
        # Muestro cuántos resultados encontré
        if lbl_resultados:
            if coincidencias == 0:
                lbl_resultados.config(text=f"No se encontraron resultados para '{texto_busqueda}'", fg='#e74c3c')
            else:
                lbl_resultados.config(text=f"Se encontraron {coincidencias} resultados", fg='#27ae60')
    
    # Limpia el filtro y muestra todos los datos otra vez
    def limpiar_filtro(self, tree, entry_busqueda, columnas):
        if entry_busqueda:
            entry_busqueda.delete(0, tk.END)
        
        # Limpio el tree
        for item in tree.get_children():
            tree.delete(item)
        
        # Vuelvo a cargar los datos originales
        if hasattr(tree, 'datos_originales'):
            for fila_dato in tree.datos_originales:
                tree.insert('', tk.END, values=fila_dato)
    
    # Muestra las bicicletas actualmente estacionadas
    def mostrar_activas(self, parent):
        frame = tk.Frame(parent, bg='#f0f2f5')
        frame.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)
        
        columnas = ('ID', 'Placa', 'Estudiante', 'Documento', 'Puesto', 'Ingreso')
        tree = ttk.Treeview(frame, columns=columnas, show='headings', height=20)
        
        anchos = [50, 100, 250, 100, 80, 150]
        for columna, ancho in zip(columnas, anchos):
            tree.heading(columna, text=columna)
            tree.column(columna, width=ancho)

        entry_busqueda, lbl_resultados = self.crear_barra_busqueda(frame, tree, columnas, "activas")

        # Barra de desplazamiento
        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, expand=True, fill=tk.BOTH)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Cargo los datos
        parqueadero = Parqueadero()
        registros_activos = parqueadero.listar_activos()

        tree.datos_originales = registros_activos
        
        for registro in registros_activos:
            valores_formateados = list(registro)
            # Formateo la fecha para que se vea bonito
            if len(valores_formateados) > 5 and valores_formateados[5]:
                try:
                    fecha_bd = datetime.strptime(str(valores_formateados[5]), '%Y-%m-%d %H:%M:%S')
                    valores_formateados[5] = fecha_bd.strftime('%d/%m/%Y %H:%M:%S')
                except ValueError:
                    pass
            tree.insert('', tk.END, values=valores_formateados)
        
        self.trees['activas'] = tree
    
    # Muestra todos los estudiantes registrados
    def mostrar_estudiantes(self, parent):
        frame = tk.Frame(parent, bg='#f0f2f5')
        frame.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)
        
        columnas = ('ID', 'Documento', 'Nombre', 'Carrera', 'Teléfono')
        tree = ttk.Treeview(frame, columns=columnas, show='headings', height=20)
        
        anchos = [50, 100, 300, 250, 120]
        for columna, ancho in zip(columnas, anchos):
            tree.heading(columna, text=columna)
            tree.column(columna, width=ancho)
        
        entry_busqueda, lbl_resultados = self.crear_barra_busqueda(frame, tree, columnas, "estudiantes")
        
        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, expand=True, fill=tk.BOTH)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        estudiante_db = Estudiante()
        lista_estudiantes = estudiante_db.listar_todos()
        
        tree.datos_originales = lista_estudiantes
        
        for datos_estudiante in lista_estudiantes:
            tree.insert('', tk.END, values=datos_estudiante)
        
        self.trees['estudiantes'] = tree
    
    # Muestra las bicicletas disponibles para ingresar
    def mostrar_disponibles(self, parent):
        frame = tk.Frame(parent, bg='#f0f2f5')
        frame.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)
        
        columnas = ('ID', 'Placa', 'Marca', 'Color', 'Tipo', 'Dueño', 'Documento')
        tree = ttk.Treeview(frame, columns=columnas, show='headings', height=20)
        
        anchos = [50, 100, 100, 100, 100, 250, 100]
        for columna, ancho in zip(columnas, anchos):
            tree.heading(columna, text=columna)
            tree.column(columna, width=ancho)
        
        entry_busqueda, lbl_resultados = self.crear_barra_busqueda(frame, tree, columnas, "disponibles")
        
        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, expand=True, fill=tk.BOTH)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        bicicleta_db = Bicicleta()
        lista_bicicletas = bicicleta_db.listar_disponibles()
        
        tree.datos_originales = lista_bicicletas
        
        for datos_bici in lista_bicicletas:
            tree.insert('', tk.END, values=datos_bici)
        
        self.trees['disponibles'] = tree
    
    # Muestra todas las bicicletas registradas (sin importar estado)
    def mostrar_todas_bicicletas(self, parent):
        frame = tk.Frame(parent, bg='#f0f2f5')
        frame.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)
        
        columnas = ('ID', 'Placa', 'Marca', 'Color', 'Tipo', 'Dueño', 'Documento')
        tree = ttk.Treeview(frame, columns=columnas, show='headings', height=20)
        
        anchos = [50, 100, 100, 100, 100, 250, 100]
        for columna, ancho in zip(columnas, anchos):
            tree.heading(columna, text=columna)
            tree.column(columna, width=ancho)
        
        entry_busqueda, lbl_resultados = self.crear_barra_busqueda(frame, tree, columnas, "todas")
        
        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, expand=True, fill=tk.BOTH)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Consulta directa para traer todas las bicicletas
        from clases.conexion_db import ConexionDB
        db_auxiliar = ConexionDB()
        db_auxiliar.conectar()
        consulta_sql = """SELECT b.id_bicicleta, b.placa, b.marca, b.color, b.tipo, 
                        e.nombre, e.documento
                 FROM bicicletas b
                 JOIN estudiantes e ON b.id_estudiante = e.id_estudiante
                 ORDER BY b.id_bicicleta"""
        lista_completa = db_auxiliar.obtener_resultados(consulta_sql)
        db_auxiliar.cerrar()
        
        tree.datos_originales = lista_completa
        
        for datos_bici in lista_completa:
            tree.insert('', tk.END, values=datos_bici)
        
        self.trees['todas'] = tree
        
        info_frame = tk.Frame(frame, bg='#f0f2f5')
        info_frame.pack(fill=tk.X, pady=(5, 0))
    
    # Actualiza todos los listados con datos frescos de la BD
    def actualizar_todo(self):
        # Actualizo bicicletas estacionadas
        if 'activas' in self.trees:
            tree = self.trees['activas']
            for item in tree.get_children():
                tree.delete(item)
            
            parqueadero = Parqueadero()
            registros_activos = parqueadero.listar_activos()
            tree.datos_originales = registros_activos
            
            for registro in registros_activos:
                valores_formateados = list(registro)
                if len(valores_formateados) > 5 and valores_formateados[5]:
                    try:
                        fecha_bd = datetime.strptime(str(valores_formateados[5]), '%Y-%m-%d %H:%M:%S')
                        valores_formateados[5] = fecha_bd.strftime('%d/%m/%Y %H:%M:%S')
                    except ValueError:
                        pass
                tree.insert('', tk.END, values=valores_formateados)

        # Actualizo estudiantes
        if 'estudiantes' in self.trees:
            tree = self.trees['estudiantes']
            for item in tree.get_children():
                tree.delete(item)
            
            estudiante_db = Estudiante()
            lista_estudiantes = estudiante_db.listar_todos()
            tree.datos_originales = lista_estudiantes
            
            for datos_estudiante in lista_estudiantes:
                tree.insert('', tk.END, values=datos_estudiante)

        # Actualizo bicicletas disponibles
        if 'disponibles' in self.trees:
            tree = self.trees['disponibles']
            for item in tree.get_children():
                tree.delete(item)
            
            bicicleta_db = Bicicleta()
            lista_bicicletas = bicicleta_db.listar_disponibles()
            tree.datos_originales = lista_bicicletas
            
            for datos_bici in lista_bicicletas:
                tree.insert('', tk.END, values=datos_bici)

        # Actualizo todas las bicicletas
        if 'todas' in self.trees:
            tree = self.trees['todas']
            for item in tree.get_children():
                tree.delete(item)
            
            from clases.conexion_db import ConexionDB
            db_auxiliar = ConexionDB()
            db_auxiliar.conectar()
            consulta_sql = """SELECT b.id_bicicleta, b.placa, b.marca, b.color, b.tipo, 
                            e.nombre, e.documento
                     FROM bicicletas b
                     JOIN estudiantes e ON b.id_estudiante = e.id_estudiante
                     ORDER BY b.id_bicicleta"""
            lista_completa = db_auxiliar.obtener_resultados(consulta_sql)
            db_auxiliar.cerrar()
            
            tree.datos_originales = lista_completa
            
            for datos_bici in lista_completa:
                tree.insert('', tk.END, values=datos_bici)
            
            # Actualizo el contador si existe
            for widget in tree.master.winfo_children():
                if isinstance(widget, tk.Frame) and widget != tree.master.winfo_children()[0]:
                    for child in widget.winfo_children():
                        if isinstance(child, tk.Label) and "Total de bicicletas" in child.cget("text"):
                            child.config(text=f"Total de bicicletas registradas: {len(lista_completa)}")
        
        self.actualizar_estado("Todos los listados actualizados correctamente")
        messagebox.showinfo("Actualizado", "Los listados se han actualizado correctamente")
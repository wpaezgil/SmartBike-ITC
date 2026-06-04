from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from datetime import datetime
import os

class GeneradorPDF:
    
    def __init__(self):
        # Los estilos base que vienen con reportlab
        self.estilos = getSampleStyleSheet()
        
        # Estilo personalizado para los títulos principales
        self.titulo_estilo = ParagraphStyle(
            'CustomTitle',
            parent=self.estilos['Heading1'],
            fontSize=16,
            textColor=colors.HexColor('#2c3e50'),
            alignment=TA_CENTER,
            spaceAfter=30
        )
        
        # Estilo para los subtítulos
        self.subtitulo_estilo = ParagraphStyle(
            'CustomSubTitle',
            parent=self.estilos['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#7f8c8d'),
            alignment=TA_CENTER,
            spaceAfter=20
        )
    
    # Genera el reporte de bicicletas que están actualmente estacionadas
    def generar_pdf_bicicletas_estacionadas(self, datos_reporte):
        fecha_actual = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        # Le pongo timestamp al nombre para no sobrescribir archivos
        nombre_archivo = f"bicicletas_estacionadas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        # Uso landscape para que quepa toda la info en horizontal
        documento = SimpleDocTemplate(nombre_archivo, pagesize=landscape(letter))
        elementos_pdf = []

        titulo = Paragraph("BICICLETAS ESTACIONADAS EN EL PARQUEADERO", self.titulo_estilo)
        elementos_pdf.append(titulo)

        subtitulo = Paragraph(f"Reporte generado el: {fecha_actual}", self.subtitulo_estilo)
        elementos_pdf.append(subtitulo)
        elementos_pdf.append(Spacer(1, 20))

        # Si hay datos, armo la tabla
        if datos_reporte:
            # Encabezados de la tabla
            tabla_datos = [['ID', 'Placa', 'Estudiante', 'Código', 'Puesto', 'Ingreso']]

            for registro in datos_reporte:
                fila_formateada = list(registro)
                # Esto es por si la fecha viene en otro formato
                if len(fila_formateada) > 5 and fila_formateada[5]:
                    fila_formateada[5] = str(fila_formateada[5])
                tabla_datos.append(fila_formateada)

            tabla_pdf = Table(tabla_datos)
            # Le doy estilo a la tabla para que se vea bonito
            tabla_pdf.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')), 
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),  
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),  
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),  
                ('GRID', (0, 0), (-1, -1), 1, colors.black), 
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                ('TOPPADDING', (0, 1), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
            ]))
            
            elementos_pdf.append(tabla_pdf)

            # Agrego un contador al final
            elementos_pdf.append(Spacer(1, 20))
            resumen = Paragraph(f"<b>Total de bicicletas estacionadas:</b> {len(datos_reporte)}", self.estilos['Normal'])
            elementos_pdf.append(resumen)
        else:
            # Mensaje amigable si no hay datos
            sin_datos = Paragraph("No hay bicicletas estacionadas en este momento", self.estilos['Normal'])
            elementos_pdf.append(sin_datos)
        
        documento.build(elementos_pdf)
        return nombre_archivo  # Devuelvo el nombre por si toca guardar la ruta
    
    # Reporte de todos los estudiantes registrados
    def generar_pdf_estudiantes(self, datos_reporte):
        fecha_actual = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        nombre_archivo = f"estudiantes_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        documento = SimpleDocTemplate(nombre_archivo, pagesize=landscape(letter))
        elementos_pdf = []
        
        titulo = Paragraph("ESTUDIANTES REGISTRADOS EN EL SISTEMA", self.titulo_estilo)
        elementos_pdf.append(titulo)
        
        subtitulo = Paragraph(f"Reporte generado el: {fecha_actual}", self.subtitulo_estilo)
        elementos_pdf.append(subtitulo)
        elementos_pdf.append(Spacer(1, 20))
        
        if datos_reporte:
            tabla_datos = [['ID', 'Código', 'Nombre', 'Carrera', 'Teléfono']]
            
            for registro in datos_reporte:
                tabla_datos.append(list(registro))
            
            tabla_pdf = Table(tabla_datos)
            tabla_pdf.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                ('TOPPADDING', (0, 1), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
            ]))
            
            elementos_pdf.append(tabla_pdf)
            
            elementos_pdf.append(Spacer(1, 20))
            resumen = Paragraph(f"<b>Total de estudiantes registrados:</b> {len(datos_reporte)}", self.estilos['Normal'])
            elementos_pdf.append(resumen)
        else:
            sin_datos = Paragraph("No hay estudiantes registrados en el sistema", self.estilos['Normal'])
            elementos_pdf.append(sin_datos)
        
        documento.build(elementos_pdf)
        return nombre_archivo
    
    # Reporte de bicicletas que están disponibles para préstamo
    def generar_pdf_bicicletas_disponibles(self, datos_reporte):
        fecha_actual = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        nombre_archivo = f"bicicletas_disponibles_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        documento = SimpleDocTemplate(nombre_archivo, pagesize=landscape(letter))
        elementos_pdf = []
        
        titulo = Paragraph("BICICLETAS DISPONIBLES EN EL SISTEMA", self.titulo_estilo)
        elementos_pdf.append(titulo)
        
        subtitulo = Paragraph(f"Reporte generado el: {fecha_actual}", self.subtitulo_estilo)
        elementos_pdf.append(subtitulo)
        elementos_pdf.append(Spacer(1, 20))
        
        if datos_reporte:
            tabla_datos = [['ID', 'Placa', 'Marca', 'Color', 'Tipo', 'Dueño', 'Código']]
            
            for registro in datos_reporte:
                tabla_datos.append(list(registro))
            
            tabla_pdf = Table(tabla_datos)
            tabla_pdf.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                ('TOPPADDING', (0, 1), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
            ]))
            
            elementos_pdf.append(tabla_pdf)
            
            elementos_pdf.append(Spacer(1, 20))
            resumen = Paragraph(f"<b>Total de bicicletas disponibles:</b> {len(datos_reporte)}", self.estilos['Normal'])
            elementos_pdf.append(resumen)
        else:
            sin_datos = Paragraph("No hay bicicletas disponibles en este momento", self.estilos['Normal'])
            elementos_pdf.append(sin_datos)
        
        documento.build(elementos_pdf)
        return nombre_archivo
    
    # Reporte con todas las bicicletas sin importar su estado
    def generar_pdf_todas_bicicletas(self, datos_reporte):
        fecha_actual = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        nombre_archivo = f"todas_bicicletas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        documento = SimpleDocTemplate(nombre_archivo, pagesize=landscape(letter))
        elementos_pdf = []
        
        titulo = Paragraph("TODAS LAS BICICLETAS REGISTRADAS", self.titulo_estilo)
        elementos_pdf.append(titulo)
        
        subtitulo = Paragraph(f"Reporte generado el: {fecha_actual}", self.subtitulo_estilo)
        elementos_pdf.append(subtitulo)
        elementos_pdf.append(Spacer(1, 20))
        
        if datos_reporte:
            tabla_datos = [['ID', 'Placa', 'Marca', 'Color', 'Tipo', 'Dueño', 'Código']]
            
            for registro in datos_reporte:
                tabla_datos.append(list(registro))
            
            tabla_pdf = Table(tabla_datos)
            tabla_pdf.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                ('TOPPADDING', (0, 1), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
            ]))
            
            elementos_pdf.append(tabla_pdf)
            
            elementos_pdf.append(Spacer(1, 20))
            resumen = Paragraph(f"<b>Total de bicicletas registradas:</b> {len(datos_reporte)}", self.estilos['Normal'])
            elementos_pdf.append(resumen)
        else:
            sin_datos = Paragraph("No hay bicicletas registradas en el sistema", self.estilos['Normal'])
            elementos_pdf.append(sin_datos)
        
        documento.build(elementos_pdf)
        return nombre_archivo
    
    # Este es el más completo, bitácora de todos los accesos al sistema
    def generar_pdf_bitacora_accesos(self, datos_reporte, estadisticas=None):
        fecha_actual = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        nombre_archivo = f"bitacora_accesos_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        documento = SimpleDocTemplate(nombre_archivo, pagesize=landscape(letter))
        elementos_pdf = []

        titulo = Paragraph("BITÁCORA DE ACCESOS AL SISTEMA", self.titulo_estilo)
        elementos_pdf.append(titulo)

        subtitulo = Paragraph(f"Reporte generado el: {fecha_actual}", self.subtitulo_estilo)
        elementos_pdf.append(subtitulo)
        elementos_pdf.append(Spacer(1, 20))

        if estadisticas:
            lineas_estadisticas = [
                "<b>ESTADÍSTICAS DE ACCESOS:</b><br/>",
                f"• Total de accesos registrados: {estadisticas.get('total', 0)}<br/>",
                f"• Accesos hoy: {estadisticas.get('hoy', 0)}<br/>",
                f"• Accesos esta semana: {estadisticas.get('semana', 0)}<br/>",
                f"• Accesos este mes: {estadisticas.get('mes', 0)}<br/>"
            ]
            
            texto_estadisticas = ''.join(lineas_estadisticas)
            parrafo_estadisticas = Paragraph(texto_estadisticas, self.estilos['Normal'])
            elementos_pdf.append(parrafo_estadisticas)
            elementos_pdf.append(Spacer(1, 15))

        # Luego la tabla con los detalles
        if datos_reporte:
            tabla_datos = [['ID', 'Usuario', 'Nombre', 'Rol', 'Fecha/Hora', 'IP', 'Estado', 'Detalles']]

            for registro in datos_reporte:
                fila_lista = list(registro)
                # Formateo la fecha
                if len(fila_lista) > 4 and fila_lista[4]:
                    try:
                        fecha_obj = datetime.strptime(str(fila_lista[4]), '%Y-%m-%d %H:%M:%S')
                        fila_lista[4] = fecha_obj.strftime('%d/%m/%Y %H:%M:%S')
                    except:
                        pass  

                if len(fila_lista) > 7 and fila_lista[7] and len(str(fila_lista[7])) > 50:
                    fila_lista[7] = str(fila_lista[7])[:47] + "..."
                
                tabla_datos.append(fila_lista)

            # repeatRows=1 para que el encabezado se repita en cada página
            tabla_pdf = Table(tabla_datos, repeatRows=1)
            tabla_pdf.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 9),  
                ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),  
                ('FONTSIZE', (0, 1), (-1, -1), 8), 
                ('TOPPADDING', (0, 1), (-1, -1), 5),
                ('BOTTOMPADDING', (0, 1), (-1, -1), 5),
            ]))
            
            elementos_pdf.append(tabla_pdf)

            elementos_pdf.append(Spacer(1, 20))
            resumen = Paragraph(f"<b>Total de registros:</b> {len(datos_reporte)}", self.estilos['Normal'])
            elementos_pdf.append(resumen)
        else:
            sin_datos = Paragraph("No hay registros de accesos en el período seleccionado", self.estilos['Normal'])
            elementos_pdf.append(sin_datos)

        elementos_pdf.append(Spacer(1, 30))
        pie_pagina = Paragraph("<i>Reporte generado por Sistema de Parqueadero de Bicicletas</i>", self.estilos['Normal'])
        elementos_pdf.append(pie_pagina)

        documento.build(elementos_pdf)
        return nombre_archivo
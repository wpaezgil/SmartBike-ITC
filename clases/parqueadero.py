from datetime import datetime
from .conexion_db import ConexionDB

class Parqueadero:

    def __init__(self):
        self.db = ConexionDB()
    
    # Registra cuando una bici entra al parqueadero
    def registrar_ingreso(self, id_bicicleta, puesto):
        self.db.conectar()
        # Guardo la fecha y hora exacta del ingreso
        fecha_actual = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        consulta_sql = """INSERT INTO parqueo (id_bicicleta, fecha_ingreso, puesto) 
                 VALUES (%s, %s, %s)"""
        parametros = (id_bicicleta, fecha_actual, puesto)
        exito_ingreso = self.db.ejecutar_consulta(consulta_sql, parametros)
        
        # Si se pudo registrar el ingreso, cambio el estado de la bici a ocupada
        if exito_ingreso:
            from .bicicleta import Bicicleta 
            bicicleta = Bicicleta()
            bicicleta.actualizar_estado(id_bicicleta, 'OCUPADA')
        
        self.db.cerrar()
        return exito_ingreso
    
    # Registra cuando una bici sale del parqueadero
    def registrar_salida(self, id_parqueo, id_bicicleta):
        self.db.conectar()
        fecha_salida = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        consulta_sql = "UPDATE parqueo SET fecha_salida = %s, estado = 'FINALIZADO' WHERE id_parqueo = %s"
        exito_salida = self.db.ejecutar_consulta(consulta_sql, (fecha_salida, id_parqueo))
        
        # Si la salida se registró bien, la bici vuelve a estar disponible
        if exito_salida:
            from .bicicleta import Bicicleta
            bicicleta = Bicicleta()
            bicicleta.actualizar_estado(id_bicicleta, 'DISPONIBLE')
        
        self.db.cerrar()
        return exito_salida
    
    # Lista todas las bicicletas que están actualmente en el parqueadero
    def listar_activos(self):
        self.db.conectar()
        # Ordeno por fecha de ingreso descendente para ver primero las más recientes
        consulta_sql = """SELECT p.id_parqueo, b.placa, e.nombre, e.documento, p.puesto, p.fecha_ingreso 
                 FROM parqueo p 
                 JOIN bicicletas b ON p.id_bicicleta = b.id_bicicleta
                 JOIN estudiantes e ON b.id_estudiante = e.id_estudiante
                 WHERE p.estado = 'ACTIVO'
                 ORDER BY p.fecha_ingreso DESC"""
        registros_activos = self.db.obtener_resultados(consulta_sql)
        self.db.cerrar()
        return registros_activos
    
    # Busca si una bici específica está estacionada
    def buscar_activo_por_placa(self, placa):
        self.db.conectar()
        consulta_sql = """SELECT p.id_parqueo, p.id_bicicleta, b.placa, e.nombre, e.documento, p.puesto, p.fecha_ingreso 
                 FROM parqueo p 
                 JOIN bicicletas b ON p.id_bicicleta = b.id_bicicleta
                 JOIN estudiantes e ON b.id_estudiante = e.id_estudiante
                 WHERE p.estado = 'ACTIVO' AND b.placa = %s"""
        registro_parqueo = self.db.obtener_resultados(consulta_sql, (placa,))
        self.db.cerrar()
        return registro_parqueo
    
    # Busca todas las bicicletas que un estudiante tiene estacionadas
    def buscar_activo_por_estudiante(self, documento_estudiante):
        self.db.conectar()
        consulta_sql = """SELECT p.id_parqueo, p.id_bicicleta, b.placa, e.nombre, e.documento, p.puesto, p.fecha_ingreso 
                 FROM parqueo p 
                 JOIN bicicletas b ON p.id_bicicleta = b.id_bicicleta
                 JOIN estudiantes e ON b.id_estudiante = e.id_estudiante
                 WHERE p.estado = 'ACTIVO' AND e.documento = %s
                 ORDER BY p.fecha_ingreso DESC"""
        registro_parqueo = self.db.obtener_resultados(consulta_sql, (documento_estudiante,))
        self.db.cerrar()
        return registro_parqueo
    
    # Obtiene solo los números de los puestos que están ocupados
    def obtener_puestos_ocupados(self):
        self.db.conectar()
        consulta_sql = "SELECT puesto FROM parqueo WHERE estado = 'ACTIVO'"
        resultados_puestos = self.db.obtener_resultados(consulta_sql)
        self.db.cerrar()
        # Devuelvo una lista plana con los números de puesto
        return [puesto[0] for puesto in resultados_puestos]
    
    # Busca el primer puesto libre del 1 al 50
    def obtener_primer_puesto_libre(self):
        puestos_ocupados = self.obtener_puestos_ocupados()
        for puesto in range(1, 51):  # Puestos del 1 al 50
            if puesto not in puestos_ocupados:
                return puesto
        return None 
    
    # Verifica si un puesto específico está disponible
    def validar_puesto_disponible(self, puesto):
        puestos_ocupados = self.obtener_puestos_ocupados()
        return puesto not in puestos_ocupados
    
    # Devuelve la lista de todos los puestos libres
    def obtener_puestos_libres(self):
        puestos_ocupados = self.obtener_puestos_ocupados()
        return [puesto for puesto in range(1, 51) if puesto not in puestos_ocupados]
    
    # Calcula estadísticas de ocupación del parqueadero
    def obtener_estadisticas_ocupacion(self):
        puestos_ocupados = self.obtener_puestos_ocupados()
        total_puestos = 50  # El parqueadero tiene 50 puestos fijos por el momento
        ocupados = len(puestos_ocupados)
        libres = total_puestos - ocupados
        porcentaje = (ocupados / total_puestos) * 100 if total_puestos > 0 else 0
        
        # Devuelvo todo en un diccionario para facilitar el acceso
        return {
            'total': total_puestos,
            'ocupados': ocupados,
            'libres': libres,
            'porcentaje': porcentaje
        }
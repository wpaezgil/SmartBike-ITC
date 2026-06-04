from .conexion_db import ConexionDB

class Bicicleta:
    
    def __init__(self):
        self.db = ConexionDB()
    
    # Guarda una bici nueva en el sistema
    def registrar(self, placa, marca, color, tipo, id_estudiante):
        self.db.conectar()
        # Ojo con las comillas, a veces me equivoco pero acá van bien
        consulta_sql = "INSERT INTO bicicletas (placa, marca, color, tipo, id_estudiante) VALUES (%s, %s, %s, %s, %s)"
        parametros = (placa, marca, color, tipo, id_estudiante)
        exito_registro = self.db.ejecutar_consulta(consulta_sql, parametros)
        self.db.cerrar()
        return exito_registro
    
    # Buscar una bici por su placa, devuelve los datos del dueño también
    def buscar_por_placa(self, placa):
        self.db.conectar()
        consulta_sql = """SELECT b.id_bicicleta, b.placa, b.marca, b.color, b.tipo, 
                        e.id_estudiante, e.documento, e.nombre
                 FROM bicicletas b
                 JOIN estudiantes e ON b.id_estudiante = e.id_estudiante
                 WHERE b.placa = %s AND b.estado = 'DISPONIBLE'"""
        lista_bicicletas = self.db.obtener_resultados(consulta_sql, (placa,))
        self.db.cerrar()
        return lista_bicicletas
    
    # Busca todas las bicis de un estudiante por su número de documento
    def buscar_por_estudiante(self, documento_estudiante):
        self.db.conectar()
        consulta_sql = """SELECT b.id_bicicleta, b.placa, b.marca, b.color, b.tipo,
                        e.id_estudiante, e.documento, e.nombre
                 FROM bicicletas b
                 JOIN estudiantes e ON b.id_estudiante = e.id_estudiante
                 WHERE e.documento = %s AND b.estado = 'DISPONIBLE'"""
        lista_bicicletas = self.db.obtener_resultados(consulta_sql, (documento_estudiante,))
        self.db.cerrar()
        return lista_bicicletas
    
    # Lista todas las bicicletas disponibles en el parqueadero
    def listar_disponibles(self):
        self.db.conectar()
        consulta_sql = """SELECT b.id_bicicleta, b.placa, b.marca, b.color, b.tipo,
                        e.nombre, e.documento
                 FROM bicicletas b
                 JOIN estudiantes e ON b.id_estudiante = e.id_estudiante
                 WHERE b.estado = 'DISPONIBLE'"""
        lista_bicicletas = self.db.obtener_resultados(consulta_sql)
        self.db.cerrar()
        return lista_bicicletas
    
    # Listado de bicis que pertenecen a un estudiante específico
    def listar_por_estudiante(self, id_estudiante):
        self.db.conectar()
        consulta_sql = """SELECT id_bicicleta, placa, marca, color, tipo, estado
                 FROM bicicletas 
                 WHERE id_estudiante = %s"""
        lista_bicicletas = self.db.obtener_resultados(consulta_sql, (id_estudiante,))
        self.db.cerrar()
        return lista_bicicletas
    
    # Cambia el estado de una bici (ej: de DISPONIBLE a PRESTADA o MANTENIMIENTO)
    def actualizar_estado(self, id_bicicleta, nuevo_estado):
        self.db.conectar()
        consulta_sql = "UPDATE bicicletas SET estado = %s WHERE id_bicicleta = %s"
        exito_actualizacion = self.db.ejecutar_consulta(consulta_sql, (nuevo_estado, id_bicicleta))
        self.db.cerrar()
        return exito_actualizacion
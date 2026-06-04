from .conexion_db import ConexionDB

# Clase para manejar estudiantes
class Estudiante:
    def __init__(self):
        self.db = ConexionDB()
    
    # Registra un nuevo estudiante en la base de datos
    def registrar(self, documento, nombre, carrera, telefono):
        self.db.conectar()
        consulta_sql = "INSERT INTO estudiantes (documento, nombre, carrera, telefono) VALUES (%s, %s, %s, %s)"
        parametros = (documento, nombre, carrera, telefono)
        exito_registro = self.db.ejecutar_consulta(consulta_sql, parametros)
        self.db.cerrar()
        return exito_registro
    
    # Busca un estudiante por su número de documento
    def buscar(self, documento):
        self.db.conectar()
        consulta_sql = "SELECT * FROM estudiantes WHERE documento = %s AND estado = TRUE"
        datos_estudiante = self.db.obtener_resultados(consulta_sql, (documento,))
        self.db.cerrar()
        return datos_estudiante
    
    # Busca un estudiante por su ID interno 
    def buscar_por_id(self, id_estudiante):
        self.db.conectar()
        consulta_sql = "SELECT * FROM estudiantes WHERE id_estudiante = %s AND estado = TRUE"
        datos_estudiante = self.db.obtener_resultados(consulta_sql, (id_estudiante,))
        self.db.cerrar()
        return datos_estudiante
    
    # Lista todos los estudiantes activos
    def listar_todos(self):
        self.db.conectar()
        consulta_sql = "SELECT id_estudiante, documento, nombre, carrera, telefono FROM estudiantes WHERE estado = TRUE"
        lista_estudiantes = self.db.obtener_resultados(consulta_sql)
        self.db.cerrar()
        return lista_estudiantes
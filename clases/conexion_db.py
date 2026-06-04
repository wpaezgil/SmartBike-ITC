import mysql.connector
from mysql.connector import Error
import os
import sys

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class ConexionDB:
    
    def __init__(self):
        self.host = "parqueadero-bicicletas.mysql.database.azure.com"
        self.usuario = "azureuser"
        self.contraseña = "97032304889Wil"
        self.base_datos = "parqueadero_bicicletas"
        self.puerto = 3306
        self.ssl_ca = resource_path("DigiCertGlobalRootG2.crt.pem")
        self.conexion = None
        self.cursor = None
    
    def conectar(self):
        try:
            if not os.path.exists(self.ssl_ca):
                print(f"Certificado SSL no encontrado en: {self.ssl_ca}")
                return False
            
            self.conexion = mysql.connector.connect(
                host=self.host,
                user=self.usuario,
                password=self.contraseña,
                database=self.base_datos,
                port=self.puerto,
                ssl_ca=self.ssl_ca,
                ssl_verify_cert=True,
                use_pure=True
            )
            self.cursor = self.conexion.cursor()
            print("Conexión exitosa a Azure Database for MySQL")
            return True
        except Error as error_conexion:
            print(f"Error de conexión: {error_conexion}")
            return False
    
    def cerrar(self):
        if self.cursor:
            self.cursor.close()
        if self.conexion:
            self.conexion.close()
    
    def ejecutar_consulta(self, consulta_sql, parametros=None):
        try:
            if parametros:
                self.cursor.execute(consulta_sql, parametros)
            else:
                self.cursor.execute(consulta_sql)
            self.conexion.commit()
            return True
        except Error as error_consulta:
            print(f"Error en consulta: {error_consulta}")
            return False
    
    def obtener_resultados(self, consulta_sql, parametros=None):
        try:
            if parametros:
                self.cursor.execute(consulta_sql, parametros)
            else:
                self.cursor.execute(consulta_sql)
            return self.cursor.fetchall()
        except Error as error_lectura:
            print(f"Error al obtener datos: {error_lectura}")
            return []
from .conexion_db import ConexionDB
import hashlib  # Para encriptar contraseñas
import socket   # Para obtener la IP del usuario

class Usuario:
    
    def __init__(self):
        self.db = ConexionDB()
        self.usuario_actual = None  
        self.rol_actual = None     
    
    # Obtiene la dirección IP de la máquina donde se ejecuta el programa
    def obtener_ip(self):
        try:
            hostname = socket.gethostname()
            ip_address = socket.gethostbyname(hostname)
            return ip_address
        except:
            return "DESCONOCIDA" 
    
    # Registra cada intento de acceso en la bitácora
    def registrar_acceso(self, id_usuario, username, nombre, rol, estado, detalles=None):
        self.db.conectar()
        from datetime import datetime
        fecha_hora = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        ip_address = self.obtener_ip()
        
        consulta_sql = """INSERT INTO bitacora_accesos 
                 (id_usuario, username, nombre_usuario, rol, fecha_hora, ip_address, estado, detalles) 
                 VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"""
        parametros = (id_usuario, username, nombre, rol, fecha_hora, ip_address, estado, detalles)
        exito_auditoria = self.db.ejecutar_consulta(consulta_sql, parametros)
        self.db.cerrar()
        return exito_auditoria
    
    # Encripta la contraseña usando SHA256
    def encriptar_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()
    
    # Valida las credenciales del usuario y lo autentica
    def login(self, username, password):
        self.db.conectar()
        password_encriptada = self.encriptar_password(password)
        
        # Busco el usuario en la base de datos
        consulta_sql = "SELECT id_usuario, username, nombre, rol FROM usuarios WHERE username = %s AND password = %s AND estado = TRUE"
        datos_usuario = self.db.obtener_resultados(consulta_sql, (username, password_encriptada))
        
        if datos_usuario:
            # Guardo los datos del usuario logueado
            self.usuario_actual = {
                'id': datos_usuario[0][0],
                'username': datos_usuario[0][1],
                'nombre': datos_usuario[0][2],
                'rol': datos_usuario[0][3]
            }
            self.rol_actual = datos_usuario[0][3]

            # Registro el acceso exitoso en la bitácora
            self.registrar_acceso(
                self.usuario_actual['id'],
                self.usuario_actual['username'],
                self.usuario_actual['nombre'],
                self.usuario_actual['rol'],
                'EXITOSO',
                f"Inicio de sesión exitoso desde IP: {self.obtener_ip()}"
            )
            
            self.db.cerrar()
            return True
        else:
            self.db.cerrar()
            self.registrar_acceso(
                None, 
                username, 
                'DESCONOCIDO', 
                'DESCONOCIDO', 
                'FALLIDO', 
                f"Intento de login fallido para usuario: {username}"
            )
            return False
    
    # Crea un nuevo usuario en el sistema
    def registrar_usuario(self, username, password, nombre, rol):
        self.db.conectar()
        password_encriptada = self.encriptar_password(password)
        consulta_sql = "INSERT INTO usuarios (username, password, nombre, rol) VALUES (%s, %s, %s, %s)"
        parametros = (username, password_encriptada, nombre, rol)
        exito_registro = self.db.ejecutar_consulta(consulta_sql, parametros)
        
        if exito_registro:
            usuario_responsable = self.usuario_actual['username'] if self.usuario_actual else 'SISTEMA'
            # Registro quién creó el usuario
            self.registrar_acceso(
                None, 
                username, 
                nombre, 
                rol, 
                'SISTEMA', 
                f"Usuario {username} creado por {usuario_responsable}"
            )
        
        self.db.cerrar()
        return exito_registro
    
    # Lista todos los usuarios registrados
    def listar_usuarios(self):
        self.db.conectar()
        consulta_sql = "SELECT id_usuario, username, nombre, rol, estado FROM usuarios"
        lista_usuarios = self.db.obtener_resultados(consulta_sql)
        self.db.cerrar()
        return lista_usuarios
    
    # Muestra el historial de accesos
    def listar_bitacora(self, limite=100, fecha_inicio=None, fecha_fin=None):
        self.db.conectar()
        
        # Si me pasaron fechas, filtro por rango
        if fecha_inicio and fecha_fin:
            consulta_sql = """SELECT b.id_acceso, b.username, b.nombre_usuario, b.rol, 
                            b.fecha_hora, b.ip_address, b.estado, b.detalles
                     FROM bitacora_accesos b
                     WHERE DATE(b.fecha_hora) BETWEEN %s AND %s
                     ORDER BY b.fecha_hora DESC
                     LIMIT %s"""
            parametros = (fecha_inicio, fecha_fin, limite)
        else:
            # Si no, traigo los últimos registros no más
            consulta_sql = """SELECT b.id_acceso, b.username, b.nombre_usuario, b.rol, 
                            b.fecha_hora, b.ip_address, b.estado, b.detalles
                     FROM bitacora_accesos b
                     ORDER BY b.fecha_hora DESC
                     LIMIT %s"""
            parametros = (limite,)
        
        registros_bitacora = self.db.obtener_resultados(consulta_sql, parametros)
        self.db.cerrar()
        return registros_bitacora
    
    # Calcula estadísticas de accesos
    def obtener_estadisticas_accesos(self):
        self.db.conectar()

        sql_total = "SELECT COUNT(*) FROM bitacora_accesos"
        total = self.db.obtener_resultados(sql_total)[0][0]

        sql_por_rol = "SELECT rol, COUNT(*) FROM bitacora_accesos GROUP BY rol"
        por_rol = self.db.obtener_resultados(sql_por_rol)

        sql_estado = "SELECT estado, COUNT(*) FROM bitacora_accesos GROUP BY estado"
        por_estado = self.db.obtener_resultados(sql_estado)

        sql_hoy = "SELECT COUNT(*) FROM bitacora_accesos WHERE DATE(fecha_hora) = CURDATE()"
        hoy = self.db.obtener_resultados(sql_hoy)[0][0]

        sql_semana = "SELECT COUNT(*) FROM bitacora_accesos WHERE YEARWEEK(fecha_hora) = YEARWEEK(CURDATE())"
        semana = self.db.obtener_resultados(sql_semana)[0][0]

        sql_mes = "SELECT COUNT(*) FROM bitacora_accesos WHERE MONTH(fecha_hora) = MONTH(CURDATE()) AND YEAR(fecha_hora) = YEAR(CURDATE())"
        mes = self.db.obtener_resultados(sql_mes)[0][0]
        
        self.db.cerrar()
        
        # Devuelvo todo en un diccionario ordenado
        return {
            'total': total,
            'hoy': hoy,
            'semana': semana,
            'mes': mes,
            'por_rol': dict(por_rol),
            'por_estado': dict(por_estado)
        }
    
    # Activa o desactiva un usuario (sin borrarlo de la BD)
    def cambiar_estado_usuario(self, id_usuario, estado):
        self.db.conectar()
        consulta_sql = "UPDATE usuarios SET estado = %s WHERE id_usuario = %s"
        exito_actualizacion = self.db.ejecutar_consulta(consulta_sql, (estado, id_usuario))
        
        if exito_actualizacion:
            estado_texto = "activado" if estado else "desactivado"
            usuario_responsable = self.usuario_actual['username'] if self.usuario_actual else 'SISTEMA'
            self.registrar_acceso(
                None, 'SISTEMA', 'SISTEMA', 'SISTEMA', 'GESTION', 
                f"Usuario ID {id_usuario} {estado_texto} por {usuario_responsable}"
            )
        
        self.db.cerrar()
        return exito_actualizacion
    
    # Cambia la contraseña de un usuario
    def cambiar_password(self, id_usuario, nueva_password):
        self.db.conectar()
        password_encriptada = self.encriptar_password(nueva_password)
        consulta_sql = "UPDATE usuarios SET password = %s WHERE id_usuario = %s"
        exito_cambio = self.db.ejecutar_consulta(consulta_sql, (password_encriptada, id_usuario))
        
        if exito_cambio:
            usuario_responsable = self.usuario_actual['username'] if self.usuario_actual else 'SISTEMA'
            self.registrar_acceso(
                None, 'SISTEMA', 'SISTEMA', 'SISTEMA', 'GESTION', 
                f"Contraseña cambiada para usuario ID {id_usuario} por {usuario_responsable}"
            )
        
        self.db.cerrar()
        return exito_cambio
    
    # Getters básicos
    def get_usuario_actual(self):
        return self.usuario_actual
    
    def get_rol_actual(self):
        return self.rol_actual
    
    # Verificaciones rápidas de roles
    def es_administrador(self):
        return self.rol_actual == 'administrador'
    
    def es_guardia(self):
        return self.rol_actual == 'guardia'
    
    # Versión más flexible de la bitácora con filtros combinados
    def listar_bitacora_con_filtros(self, limite=100, fecha_inicio=None, fecha_fin=None, estado=None):
        self.db.conectar()
        
        # Voy armando la consulta según los filtros que me pasen
        condiciones = []
        parametros = []
        
        if fecha_inicio and fecha_fin:
            condiciones.append("DATE(fecha_hora) BETWEEN %s AND %s")
            parametros.append(fecha_inicio)
            parametros.append(fecha_fin)
        
        if estado:
            condiciones.append("estado = %s")
            parametros.append(estado)
        
        consulta_sql = """SELECT id_acceso, username, nombre_usuario, rol, 
                        fecha_hora, ip_address, estado, detalles
                FROM bitacora_accesos"""
        
        if condiciones:
            consulta_sql += " WHERE " + " AND ".join(condiciones)
        
        consulta_sql += " ORDER BY fecha_hora DESC LIMIT %s"
        parametros.append(limite)
        
        registros_bitacora = self.db.obtener_resultados(consulta_sql, tuple(parametros))
        self.db.cerrar()
        return registros_bitacora
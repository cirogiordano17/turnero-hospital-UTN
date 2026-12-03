import mysql.connector
from mysql.connector import Error
from datetime import datetime

from boundary.persistence.database import config_db


class Database:
    """Conexión a MySQL que usan algunas pantallas del frontend.

    A diferencia de boundary/persistence/database.py, cada instancia abre su
    propia conexión. Toma los datos de conexión de config_db() (el .env).
    Se reemplaza cuando esas pantallas pasen por control/.
    """
    
    def __init__(self):
        """Inicializa la conexión a la BD"""
        if not hasattr(self, '_initialized'):
            self.connection = None
            config = config_db()
            self.host = config["host"]
            self.port = config["port"]
            self.user = config["user"]
            self.password = config["password"]
            self.database = config["database"]
            self._initialized = True
    
    def conectar(self):
        """Abre la conexión con los datos de config_db(). Devuelve True si conectó."""
        try:
            self.connection = mysql.connector.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                database=self.database,
                charset='utf8mb4',
                collation='utf8mb4_unicode_ci'
            )
            
            if self.connection.is_connected():
                db_info = self.connection.get_server_info()
                print(f"✓ Conectado a MySQL Server versión {db_info}")
                return True
            
        except Error as e:
            print(f"✗ Error al conectar a la base de datos: {e}")
            return False
    
    def desconectar(self):
        """Desconecta de la base de datos"""
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("✓ Desconexión exitosa")
    
    def ejecutar_consulta(self, query, params=None):
        """
        Ejecuta una consulta SQL (INSERT, UPDATE, DELETE)
        
        Args:
            query: Consulta SQL
            params: Parámetros para la consulta (tupla)
        
        Returns:
            Número de filas afectadas o None si hay error
        """
        try:
            cursor = self.connection.cursor()
            
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            self.connection.commit()
            
            # Guardar el ID del último registro insertado
            self.last_insert_id = cursor.lastrowid
            
            affected_rows = cursor.rowcount
            cursor.close()
            
            return affected_rows
        
        except Error as e:
            print(f"✗ Error en consulta: {e}")
            return None
    
    def get_last_insert_id(self):
        """Retorna el ID del último registro insertado"""
        return getattr(self, 'last_insert_id', 0)
    
    def obtener_registro(self, query, params=None):
        """
        Obtiene un registro de la base de datos
        
        Args:
            query: Consulta SELECT
            params: Parámetros para la consulta
        
        Returns:
            Un diccionario con el registro o None
        """
        try:
            cursor = self.connection.cursor(dictionary=True)
            
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            resultado = cursor.fetchone()
            cursor.close()
            
            return resultado
        
        except Error as e:
            print(f"✗ Error en consulta: {e}")
            return None
    
    def obtener_registros(self, query, params=None):
        """
        Obtiene múltiples registros de la base de datos
        
        Args:
            query: Consulta SELECT
            params: Parámetros para la consulta
        
        Returns:
            Lista de diccionarios con los registros
        """
        try:
            cursor = self.connection.cursor(dictionary=True)
            
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            resultados = cursor.fetchall()
            cursor.close()
            
            return resultados
        
        except Error as e:
            print(f"✗ Error en consulta: {e}")
            return None
    
    def __str__(self):
        if self.connection and self.connection.is_connected():
            return f"Conectado a {self.database} en {self.host}:{self.port}"
        return "No conectado"
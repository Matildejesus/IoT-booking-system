import pyodbc
from pyodbc import Connection
import os
import threading
from dotenv import load_dotenv
from common.exceptions import DatabaseError

class DBConnection:
    __conn = None
    __lock = threading.Lock()

    @staticmethod
    def get_connection() -> Connection:
        if DBConnection.__conn is None: 
            with DBConnection.__lock:
                if DBConnection.__conn is None: 
                    DBConnection() 
        return DBConnection.__conn
    
    def __init__(self):
        if(DBConnection.__conn != None):
            raise Exception("This connection should be a singleton.")
        else:
            # Requires a .env file in the root folder which stores secrets:
            load_dotenv()
            SERVER = os.getenv("SERVER")
            DATABASE = os.getenv("DATABASE")
            USERNAME = os.getenv("DB_USERNAME")
            PASSWORD = os.getenv("DB_PASSWORD")
            CONN_STR = (
                f"DRIVER={{ODBC Driver 18 for SQL Server}};"
                f"SERVER={SERVER};"
                f"DATABASE={DATABASE};"
                f"UID={USERNAME};"
                f"PWD={PASSWORD};"
                f"Encrypt=yes;"
                f"TrustServerCertificate=no;"
                f"Connection Timeout=30;"
                
                # Enables multiple queries on the same connection at once. 
                # With concurrent iteration and nested operations:
                f"MARS_Connection=yes;"
            )

            try:
                DBConnection.__conn = pyodbc.connect(CONN_STR)
            except pyodbc.Error as e:
                print("Database error:", e)
                raise DatabaseError("Database connection error") from e
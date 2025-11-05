import pyodbc
from typing import Optional
from datetime import date
from azure.storage.blob import BlobServiceClient, BlobClient
from azure.core.exceptions import HttpResponseError

# Import paths are all relative to the root folder:
from common.database.db_connection import DBConnection
from common.database.blob_connection import BlobConnection
from common.database.log import Log
from common.exceptions import DatabaseError

class LogDAO:

    @staticmethod
    def insert_log(new_log : Log) -> None:
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            # Values are parametrised to prevent SQL injection attacks:
            sql = """
                INSERT INTO dbo.logs (
                    user_id,
                    day,
                    usage_or_bookings,
                    file_path
                ) 
                VALUES (?, ?, ?, ?)
            """
            cursor.execute(sql,
                (new_log.get_user_id(), new_log.get_day(),
                 new_log.get_usage_or_bookings(), new_log.get_file_path()))
            conn.commit()
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Insert log error") from e

    @staticmethod
    def get_all_logs() -> list[Log]:
        all_logs = []
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            sql = "SELECT * FROM dbo.logs"
            cursor.execute(sql)
            rows = cursor.fetchall()

            for row in rows:
                log = Log(row[1], row[2], row[3], row[0])
                all_logs.append(log)
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Get all logs error") from e

        return all_logs
    
    @staticmethod
    def append_log_line(log : Log, log_line : str) -> None:
        logs_f_d = LogDAO.get_logs_for_day(log.get_day())
        exists = False

        for l in logs_f_d:
            if l.get_user_id() == log.get_user_id() and\
                l.get_usage_or_bookings() == log.get_usage_or_bookings():
                log = l
                exists = True
                break
        
        if not exists:
            LogDAO.insert_log(log)
            
        conn_str = BlobConnection.get_conn_str()
        blob_service = BlobServiceClient.from_connection_string(conn_str)
        container = blob_service.get_container_client("logs")

        # Create container if it doesn't exist:
        try:
            container.create_container()
        except HttpResponseError as e:
            # Raise error only if not a conflict error:
            if e.status_code != 409:
                raise

        # Create AppendBlob client:
        blob = BlobClient.from_connection_string(
            conn_str, container_name = "logs", 
            blob_name = log.get_file_path(), blob_type = "AppendBlob"
        )

        # Create blob if it doesn't exist:
        if not blob.exists():
            blob.create_append_blob()

        # Append the log line (ensures newline at end):
        if not log_line.endswith("\n"):
            log_line += "\n"
        blob.append_block(log_line)
    
    @staticmethod
    def log_id_exists(log_id : int) -> bool:
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            sql = """
                SELECT CASE 
                    WHEN EXISTS (SELECT 1 FROM dbo.logs WHERE log_id = ?) 
                    THEN 1 
                    ELSE 0 
                END
            """
            cursor.execute(sql, (log_id))
            row = cursor.fetchone()
            exists = bool(row[0]) if row else False
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Error checking if log id exists") from e

        return exists
    
    @staticmethod
    def get_log_by_id(log_id : int) -> Optional[Log]:
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            sql = "SELECT * FROM dbo.logs WHERE log_id = ?"
            cursor.execute(sql, (log_id))
            row = cursor.fetchone()
            
            if row:
                log = Log(row[1], row[2], row[3], row[0])
            else:
                log = None
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Get log by id error") from e

        return log
    
    @staticmethod
    def get_logs_for_user(user_id : int) -> list[Log]:
        logs = []
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            sql = "SELECT * FROM dbo.logs WHERE user_id = ?"
            cursor.execute(sql, (user_id))
            rows = cursor.fetchall()

            for row in rows:
                log = Log(row[1], row[2], row[3], row[0])
                logs.append(log)
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Get logs for user error") from e

        return logs
    
    @staticmethod
    def get_logs_for_day(day : date) -> list[Log]:
        logs = []
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            sql = "SELECT * FROM dbo.logs WHERE day = ?"
            cursor.execute(sql, (day))
            rows = cursor.fetchall()

            for row in rows:
                log = Log(row[1], row[2], row[3], row[0])
                logs.append(log)
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Get logs for day error") from e

        return logs

    @staticmethod
    def get_log_file_contents(log : Log) -> Optional[str]:
        conn_str = BlobConnection.get_conn_str()

        # Create AppendBlob client:
        blob = BlobClient.from_connection_string(
            conn_str, container_name = "logs", 
            blob_name = log.get_file_path(), blob_type = "AppendBlob"
        )

        if not blob.exists():
            return None

        # Get and return full contents of the file as a string:
        full_content = blob.download_blob().readall().decode("utf-8")
        return full_content
    
    @staticmethod
    def update_log(log : Log) -> None:
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            sql = """
                UPDATE dbo.logs
                SET 
                    user_id = ?,
                    day = ?,
                    usage_or_bookings = ?,
                    file_path = ?
                WHERE log_id = ?
            """
            cursor.execute(sql,
                (log.get_user_id(), log.get_day(),
                 log.get_usage_or_bookings(), log.get_file_path(),
                 log.get_log_id()))
            conn.commit()
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Update log error") from e

    @staticmethod
    def delete_log(log_id : int) -> None:
        log = LogDAO.get_log_by_id(log_id)

        if log:
            try:
                conn = DBConnection.get_connection()
                cursor = conn.cursor()
                sql = "DELETE FROM dbo.logs WHERE log_id = ?"
                cursor.execute(sql, (log_id))
                conn.commit()
                conn_str = BlobConnection.get_conn_str()

                # Create AppendBlob client:
                blob = BlobClient.from_connection_string(
                    conn_str, container_name = "logs", 
                    blob_name = log.get_file_path(), blob_type = "AppendBlob"
                )

                if blob.exists():
                    blob.delete_blob()

            except pyodbc.Error as e:
                print("Database error:", e)
                raise DatabaseError("Delete log error") from e

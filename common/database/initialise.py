import pyodbc

# Import paths are all relative to the root folder:
from common.database.db_connection import DBConnection
from common.exceptions import DatabaseError

class Initialise:

    @staticmethod
    def create_tables() -> None:
        """
        This method only needs to be called once if successfully executed.
        It is mainly here for documentation purposes and as a back-up.
        It will only create each table if currently null.
        """
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            create_rooms_sql = """
                IF OBJECT_ID('dbo.rooms', 'U') IS NULL
                BEGIN
                    CREATE TABLE dbo.rooms (
                        room_number NVARCHAR(50) PRIMARY KEY,
                        status NVARCHAR(50),
                        in_use_time_finish DATETIME NULL
                    )
                END
            """
            create_users_sql = """
                IF OBJECT_ID('dbo.users', 'U') IS NULL
                BEGIN
                    CREATE TABLE dbo.users (
                        user_id INT PRIMARY KEY,
                        user_type NVARCHAR(50),
                        full_name NVARCHAR(50),
                        email_address NVARCHAR(100) UNIQUE,
                        hashed_password NVARCHAR(255)
                    )
                END
            """
            create_bookings_sql = """
                IF OBJECT_ID('dbo.bookings', 'U') IS NULL
                BEGIN
                    CREATE TABLE dbo.bookings (
                        booking_id INT IDENTITY(1,1),
                        user_id INT,
                        room_number NVARCHAR(50),
                        time_booked DATETIME,
                        time_start DATETIME,
                        time_finish DATETIME,
                        token INT,
                        token_used NVARCHAR(50),
                        for_maintenance NVARCHAR(50),
                        returned NVARCHAR(50),
                        PRIMARY KEY (booking_id, user_id, room_number),
                        FOREIGN KEY (user_id) REFERENCES dbo.users(user_id),
                        FOREIGN KEY (room_number) REFERENCES dbo.rooms(room_number)
                    )
                END
            """
            create_logs_sql = """
                IF OBJECT_ID('dbo.logs', 'U') IS NULL
                BEGIN
                    CREATE TABLE dbo.logs (
                        log_id INT IDENTITY(1,1) PRIMARY KEY,
                        user_id INT,
                        day DATE,
                        usage_or_bookings NVARCHAR(50), 
                        file_path NVARCHAR(50)
                    )
                END
            """
            create_waitlist_sql = """
                IF OBJECT_ID('dbo.waitlist', 'U') IS NULL
                BEGIN
                    CREATE TABLE dbo.waitlist (
                        waitlist_id INT IDENTITY(1,1) PRIMARY KEY,
                        user_id INT,
                        time_start DATETIME,
                        time_finish DATETIME,
                        FOREIGN KEY (user_id) REFERENCES dbo.users(user_id)
                    )
                END
            """
            cursor.execute(create_rooms_sql)
            cursor.execute(create_users_sql)
            cursor.execute(create_bookings_sql)
            cursor.execute(create_logs_sql)
            cursor.execute(create_waitlist_sql)
            conn.commit()
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Database initialisation error") from e


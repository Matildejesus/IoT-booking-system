import pyodbc
from datetime import datetime, date, time
from typing import Optional

# Import paths are all relative to the root folder:
from common.database.db_connection import DBConnection
from common.database.booking import Booking
from common.exceptions import DatabaseError

class BookingDAO:

    @staticmethod
    def insert_booking(new_booking : Booking) -> None:
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            # Values are parametrised to prevent SQL injection attacks:
            sql = """
                INSERT INTO dbo.bookings (
                    user_id,
                    room_number, 
                    time_booked, 
                    time_start, 
                    time_finish,
                    token,
                    token_used,
                    returned,
                    for_maintenance
                ) 
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """
            cursor.execute(sql,
                (new_booking.get_user_id(), new_booking.get_room_number(),
                 new_booking.get_time_booked(), new_booking.get_time_start(),
                 new_booking.get_time_finish(), new_booking.get_token(),
                 new_booking.get_token_used(), new_booking.get_returned(),
                 new_booking.get_for_maintenance()))
            conn.commit()
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Insert booking error") from e

    @staticmethod
    def get_all_bookings() -> list[Booking]:
        all_bookings = []
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            sql = "SELECT * FROM dbo.bookings ORDER BY time_start"
            cursor.execute(sql)
            rows = cursor.fetchall()

            for row in rows:
                booking = Booking(row[1], row[2], row[3], row[4],
                                  row[5], row[6], row[7], row[0], row[8], row[9])
                all_bookings.append(booking)
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Get all bookings error") from e

        return all_bookings
    
    @staticmethod
    def booking_id_exists(booking_id : int) -> bool:
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            sql = """
                SELECT CASE 
                    WHEN EXISTS (SELECT 1 FROM dbo.bookings WHERE booking_id = ?) 
                    THEN 1 
                    ELSE 0 
                END
            """
            cursor.execute(sql, (booking_id))
            row = cursor.fetchone()
            exists = bool(row[0]) if row else False
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Error checking if booking id exists") from e

        return exists
    
    @staticmethod
    def booking_exists_for_user_on_day(user_id : int, day : date) -> bool:
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            sql = """
                SELECT CASE 
                    WHEN EXISTS (SELECT 1 FROM dbo.bookings 
                        WHERE user_id = ?
                        AND ((time_start >= ?
                        AND time_start < ?)
                        OR (time_finish > ?
                        AND time_finish <= ?))
                        ) 
                    THEN 1 
                    ELSE 0 
                END
            """
            day_start = datetime.combine(day, time.min)
            day_finish = datetime.combine(day, time.max)
            cursor.execute(sql, (user_id, day_start, day_finish, 
                                 day_start, day_finish))
            row = cursor.fetchone()
            exists = bool(row[0]) if row else False
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Error checking if booking exists for user on day") from e

        return exists
    
    @staticmethod
    def get_booking_by_id(booking_id : int) -> Optional[Booking]:
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            sql = "SELECT * FROM dbo.bookings WHERE booking_id = ? ORDER BY time_start"
            cursor.execute(sql, (booking_id))
            row = cursor.fetchone()

            if row:
                booking = Booking(row[1], row[2], row[3], row[4],
                                  row[5], row[6], row[7], row[0], row[8], row[9])
            else:
                booking = None
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Get booking by id error") from e

        return booking
    
    @staticmethod
    def get_bookings_for_user(user_id : int) -> list[Booking]:
        bookings = []
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            sql = "SELECT * FROM dbo.bookings WHERE user_id = ? ORDER BY time_start"
            cursor.execute(sql, (user_id))
            rows = cursor.fetchall()

            for row in rows:
                booking = Booking(row[1], row[2], row[3], row[4],
                                  row[5], row[6], row[7], row[0], row[8], row[9])
                bookings.append(booking)
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Get bookings for user error") from e

        return bookings
    
    @staticmethod
    def get_bookings_for_user_after_time(user_id : int, start_time : str) -> list[Booking]:
        bookings = []
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            sql = "SELECT * FROM dbo.bookings WHERE user_id = ? AND time_finish >= ? AND returned = 'N'"
            cursor.execute(sql, (user_id, start_time))
            rows = cursor.fetchall()

            for row in rows:
                booking = Booking(row[1], row[2], row[3], row[4],
                                  row[5], row[6], row[7], row[0], row[8], row[9])
                bookings.append(booking)
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Get bookings for user after time error") from e

        return bookings
    
    @staticmethod
    def get_bookings_for_room(room_number : str) -> list[Booking]:
        bookings = []
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            sql = "SELECT * FROM dbo.bookings WHERE room_number = ? ORDER BY time_start"
            cursor.execute(sql, (room_number))
            rows = cursor.fetchall()

            for row in rows:
                booking = Booking(row[1], row[2], row[3], row[4],
                                  row[5], row[6], row[7], row[0], row[8], row[9])
                bookings.append(booking)
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Get bookings for room error") from e

        return bookings
    
    @staticmethod
    def get_bookings_for_room_between_times(room_number : str, start_time : str, end_time : str) -> list[Booking]:
        bookings = []
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            sql = """
                SELECT * FROM dbo.bookings 
                WHERE room_number = ? 
                    AND time_finish BETWEEN ? AND ? 
                    AND returned = 'N'
                ORDER BY time_start ASC
            """
            cursor.execute(sql, (room_number, start_time, end_time))
            rows = cursor.fetchall()

            for row in rows:
                booking = Booking(row[1], row[2], row[3], row[4],
                                  row[5], row[6], row[7], row[0], row[8])
                bookings.append(booking)
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Get bookings for room between times error") from e

        return bookings
    
    @staticmethod
    def get_bookings_for_maintenance(inverse : bool = False) -> list[Booking]:
        bookings = []
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            # Decides which SQL comparison operator to use depending on the value of inverse:
            not_or_equal = "<>" if inverse else "="
            sql = f"SELECT * FROM dbo.bookings WHERE for_maintenance {not_or_equal} 'Y'"
            cursor.execute(sql)
            rows = cursor.fetchall()

            for row in rows:
                booking = Booking(row[1], row[2], row[3], row[4],
                                  row[5], row[6], row[7], row[0], row[8], row[9])
                bookings.append(booking)
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Get bookings for maintenance error") from e

        return bookings
    
    @staticmethod
    def update_booking(booking : Booking) -> None:
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            sql = """
                UPDATE dbo.bookings
                SET 
                    user_id = ?,
                    room_number = ?, 
                    time_booked = ?, 
                    time_start = ?, 
                    time_finish = ?,
                    token = ?,
                    token_used = ?,
                    returned = ?,
                    for_maintenance = ?
                WHERE booking_id = ?
            """
            cursor.execute(sql,
                (booking.get_user_id(), booking.get_room_number(),
                 booking.get_time_booked(), booking.get_time_start(),
                 booking.get_time_finish(), booking.get_token(),
                 booking.get_token_used(), booking.get_returned(),
                 booking.get_for_maintenance(), booking.get_booking_id()))
            conn.commit()
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Update booking error") from e
        return None

    @staticmethod
    def update_booking_token(booking_id : int, token: int, room_number: str, time_finish: datetime ) -> bool:
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()

            sql = """
                SELECT token, token_used
                FROM dbo.bookings 
                WHERE booking_id = ?
            """
            cursor.execute(sql, (booking_id,))
            row = cursor.fetchone()
            if not row:
                return False

            if row[1] == 'Y' or row[0] != token:
                return False
            
            sql = """
                SELECT status
                FROM dbo.rooms
                WHERE room_number = ?
            """
            cursor.execute(sql, (room_number,))
            
            status = cursor.fetchone()
            if status[0] != "Available":
                return False

            sql = """
                UPDATE dbo.bookings
                SET token_used = 'Y'
                WHERE booking_id = ?
            """
            cursor.execute(sql, (booking_id,))

            sql = """
                UPDATE dbo.rooms
                SET status = 'In Use', in_use_time_finish = ?
                WHERE room_number = ?
            """
            cursor.execute(sql, (time_finish, room_number))
            
            conn.commit()
            print("Token validated and room status updated.")
            return True
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Update booking token error") from e
        
    @staticmethod
    def return_booking(booking_id : int) -> bool:
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()

            sql = """
                SELECT room_number
                FROM dbo.bookings 
                WHERE booking_id = ?
            """
            cursor.execute(sql, (booking_id,))
            row = cursor.fetchone()
            if not row:
                return False
            
            room_number = row[0]

            sql = """
                UPDATE dbo.bookings
                SET returned = 'Y'
                WHERE booking_id = ?
            """
            cursor.execute(sql, (booking_id,))

            sql = """
                UPDATE dbo.rooms
                SET status = 'Available', in_use_time_finish = Null
                WHERE room_number = ?
            """
            cursor.execute(sql, (room_number,))
            
            conn.commit()
            return True
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Return booking error") from e
   

    @staticmethod
    def delete_booking(booking_id: int, cancelled_by: int = None) -> None:
        """
        Delete booking from the bookings table but also create a new deleteBookingNotification table with
        the details of the new booking for notification display purposes.
        """
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT user_id, room_number, time_booked, time_start
                FROM dbo.bookings
                WHERE booking_id = ?
            """, (booking_id,))
            row = cursor.fetchone()
            if not row:
                raise DatabaseError(f"Booking ID {booking_id} not found.")

            user_id, room_num, time_booked, time_start = row

            if not cancelled_by:
                cancelled_by = user_id 

            #Creating that table for notification purposes
            cursor.execute("""
                IF NOT EXISTS (
                    SELECT * FROM sys.objects
                    WHERE name = 'deleteBookingNotification' AND type = 'U'
                )
                CREATE TABLE dbo.deleteBookingNotification (
                    id INT IDENTITY(1,1) PRIMARY KEY,
                    booking_id INT NOT NULL,
                    user_id INT NOT NULL,
                    room_num NVARCHAR(50) NOT NULL,
                    time_booked DATETIME NOT NULL,
                    time_start DATETIME NOT NULL,
                    cancelled_date DATETIME NOT NULL,
                    cancelled_by INT NOT NULL
                )
            """)

 
            cursor.execute("""
                INSERT INTO dbo.deleteBookingNotification
                    (booking_id, user_id, room_num, time_booked, time_start, cancelled_date, cancelled_by)
                VALUES (?, ?, ?, ?, ?, SYSDATETIMEOFFSET() AT TIME ZONE 'AUS Eastern Standard Time', ?)
            """, (booking_id, user_id, room_num, time_booked, time_start, cancelled_by))


            cursor.execute("DELETE FROM dbo.bookings WHERE booking_id = ?", (booking_id,))
            conn.commit()
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Delete booking error") from e



    
    @staticmethod
    def get_delete_notifications_for_user(user_id: int) -> list[dict]:
        """
        Get any notifications of booking cancellations that have not been acknowledged
        """
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            # Make sure the table (used for notification purposes) exists
            cursor.execute("""
                IF OBJECT_ID('dbo.deleteBookingNotification', 'U') IS NULL
                    SELECT 0
                ELSE
                    SELECT 1
            """)
            exists = cursor.fetchone()[0]
            if not exists:
                return []

            cursor.execute("""
                SELECT id, booking_id, user_id, room_num, time_booked, time_start, cancelled_date, cancelled_by
                FROM dbo.deleteBookingNotification
                WHERE user_id = ?
                ORDER BY cancelled_date DESC
            """, (user_id,))
            rows = cursor.fetchall()
            return [
                {
                    "id": r[0], "booking_id": r[1], "user_id": r[2], "room_num": r[3],
                    "time_booked": r[4], "time_start": r[5],
                    "cancelled_date": r[6], "cancelled_by": r[7]
                } for r in rows
            ]
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Get delete notifications error") from e



    @staticmethod
    def ack_delete_notification(notice_id: int) -> None:
        """
        Used to acknowledge that the cancellation notification has been read and then remove it from the
        deleteBookingNotificationtable once that's done and if the table is empty remove it.
        """
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()

            cursor.execute("DELETE FROM dbo.deleteBookingNotification WHERE id = ?", (notice_id,))
            conn.commit()

            cursor.execute("SELECT COUNT(*) FROM dbo.deleteBookingNotification")
            count = cursor.fetchone()[0]
            if count == 0:
                cursor.execute("DROP TABLE dbo.deleteBookingNotification")
                conn.commit()
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Acknowledge delete notification error") from e
    



    @staticmethod
    def get_booking_by_room_and_finish(room_number: str, time_finish) -> Optional[Booking]:
        """
        Find the booking for a room that ends at `time_finish`.
        """
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            sql = """
                SELECT TOP 1 *
                FROM dbo.bookings
                WHERE room_number = ?
                AND time_finish = ?
                AND returned = 'N'
                ORDER BY time_start DESC
            """
            cursor.execute(sql, (room_number, time_finish))
            row = cursor.fetchone()
            if row:
                return Booking(row[1], row[2], row[3], row[4],
                            row[5], row[6], row[7], row[0], row[8], row[9])
            return None
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Get booking by room/finish error") from e
        
    @staticmethod
    def get_bookings_that_start(time: datetime) -> list[Booking]:
        """
        Retrieve bookings that start at a certain time.
        """
        bookings = []
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            sql = "SELECT * FROM dbo.bookings WHERE time_start = ? "
            cursor.execute(sql, (time))
            rows = cursor.fetchall()

            for row in rows:
                booking = Booking(row[1], row[2], row[3], row[4],
                                  row[5], row[6], row[7], row[0], row[8], row[9])
                bookings.append(booking)
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Get bookings for user after time error") from e

        return bookings
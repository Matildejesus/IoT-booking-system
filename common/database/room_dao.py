import pyodbc
from typing import Optional
from datetime import datetime

# Import paths are all relative to the root folder:
from common.database.db_connection import DBConnection
from common.database.room import Room
from common.database.booking_dao import BookingDAO
from common.exceptions import DatabaseError

class RoomDAO:

    @staticmethod
    def insert_room(new_room : Room) -> None:
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            # Values are parametrised to prevent SQL injection attacks:
            sql = """
                INSERT INTO dbo.rooms 
                    (room_number, status, in_use_time_finish) 
                VALUES (?, ?, ?)
            """
            cursor.execute(sql, (new_room.get_room_number(), 
                                 new_room.get_status(),
                                 new_room.get_in_use_time_finish()))
            conn.commit()
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Insert room error") from e

    @staticmethod
    def get_all_rooms() -> list[Room]:
        all_rooms = []
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM dbo.rooms")
            rows = cursor.fetchall()

            for row in rows:
                room = Room(row[0], row[1], row[2])
                all_rooms.append(room)
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Get all rooms error") from e

        return all_rooms
    
    @staticmethod
    def room_number_exists(room_number : str) -> bool:
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            sql = """
                SELECT CASE 
                    WHEN EXISTS (SELECT 1 FROM dbo.rooms WHERE room_number = ?) 
                    THEN 1 
                    ELSE 0 
                END
            """
            cursor.execute(sql, (room_number))
            row = cursor.fetchone()
            exists = bool(row[0]) if row else False
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Error checking if room number exists") from e

        return exists
    
    @staticmethod
    def get_room_by_number(room_number : str) -> Optional[Room]:
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            sql = "SELECT * FROM dbo.rooms WHERE room_number = ?"
            cursor.execute(sql, (room_number))
            row = cursor.fetchone()

            if row:
                room = Room(row[0], row[1], row[2])
            else:
                room = None
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Get room by number error") from e

        return room
    
    @staticmethod
    def delete_room(room_number : str) -> None:
      
        bookings_for_room = BookingDAO.get_bookings_for_room(room_number)

        # Room number is a foreign key in the bookings table.
        # Therefore you can only delete a room that has no bookings: 
        if len(bookings_for_room) == 0:
            try:
                conn = DBConnection.get_connection()
                cursor = conn.cursor()
                sql = "DELETE FROM dbo.rooms WHERE room_number = ?"
                cursor.execute(sql, (room_number))
                conn.commit()
            except pyodbc.Error as e:
                print("Database error:", e)
                raise DatabaseError("Delete room error") from e
            
            
    @staticmethod
    def get_rooms_by_status(status : str, inverse : bool = False) -> list[Room]:
        """"
        This is used to get all rooms that have a certain status.
        """
        rooms = []
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            
            # Decides which SQL comparison operator to use depending on the value of inverse:
            not_or_equal = "<>" if inverse else "="
            sql = f"""
                SELECT * 
                FROM dbo.rooms WHERE
                    status {not_or_equal} ?
            """
            cursor.execute(sql, (status))
            rows = cursor.fetchall()
            
            # Create Room objects for the results
            for row in rows:
                room = Room(row[0], row[1], row[2])
                rooms.append(room)
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Get rooms by status error") from e

        return rooms
    
    @staticmethod
    def get_room_status(room_number: str) -> str | None:
        """
        Obtain the current status of a specific room.
        """
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            sql = f"""
                SELECT status
                FROM dbo.rooms WHERE
                    room_number = ?
            """
            cursor.execute(sql, (room_number,))
            row = cursor.fetchone()

            # Return the status if the room exists
            return row[0] if row else None

        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Get rooms by status error") from e
    
    @staticmethod
    def get_rooms_booked_between(time_start : datetime, 
                                 time_finish : datetime, 
                                 inverse : bool = False) -> list[Room]:
        """
        Get rooms that are booked (or if inverse = True, rooms that are not 
        booked) within a given time frame
        """
        rooms = []
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()

            # Inverse flag indicates what to give (booked or not booked rooms)
            not_or_empty = "NOT" if inverse else ""
            sql = f"""
                SELECT *
                FROM dbo.rooms AS r
                WHERE {not_or_empty} EXISTS (
                    SELECT 1
                    FROM dbo.bookings AS b
                    WHERE b.room_number = r.room_number
                    AND b.time_start < ?
                    AND b.time_finish > ?
                )
            """
            cursor.execute(sql, (time_finish, time_start))
            rows = cursor.fetchall()
            
            # Create Room objects for the results
            for row in rows:
                room = Room(row[0], row[1], row[2])
                rooms.append(room)
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Get rooms booked between error") from e

        return rooms
    
    @staticmethod
    def update_room(room : Room) -> None:
        """
        Update a room's status and end-use time
        """
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            sql = """
                UPDATE dbo.rooms
                SET status = ?,
                    in_use_time_finish = ?
                WHERE room_number = ?
            """

            # Update values
            cursor.execute(sql,
                           (room.get_status(),
                            room.get_in_use_time_finish(), 
                            room.get_room_number()))
            conn.commit()
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Update room error") from e
        
    @staticmethod
    def update_room_status(room_number : str) -> bool:
        """
        Update the room status by changing from Available to In Use 
        for a specified room.
        """
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            sql = """
                UPDATE dbo.rooms
                SET status = 'In Use'
                WHERE room_number = ? AND status = 'Available'
            """
            cursor.execute(sql, (room_number))
            conn.commit()
            return True
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Update room error") from e




    @staticmethod
    def update_room_status_to(room_number: str, new_status: str, only_if_current: Optional[str] = None) -> int:
        """
        Update room status to te new status. 
        """
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()

            # only_if_current updates status to new one only if it matches only_if_current
            if only_if_current:
                sql = """
                    UPDATE dbo.rooms
                    SET status = ?
                    WHERE room_number = ? AND status = ?
                """
                cursor.execute(sql, (new_status, room_number, only_if_current))
            else:
                sql = """
                    UPDATE dbo.rooms
                    SET status = ?
                    WHERE room_number = ?
                """
                cursor.execute(sql, (new_status, room_number))
            conn.commit()
            return cursor.rowcount
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Update room status to error") from e
        
    @staticmethod
    def get_room_time_availability(room_number: str, time_start: datetime) -> datetime:
        time_finish = time_start.replace(hour=20)
        bookings_for_room = BookingDAO.get_bookings_for_room_between_times(room_number, time_start, time_finish)
        time_finish = bookings_for_room[0].get_time_start()
        return time_finish

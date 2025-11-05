import pyodbc

#Import paths are all relative to the root folder:
from common.database.db_connection import DBConnection
from common.exceptions import DatabaseError
from common.database.waitlist import Waitlist
from datetime import date, datetime, time
from common.database.booking_dao import BookingDAO

class WaitlistDAO:

    @staticmethod
    def insert_waitlist(new_waitlist: Waitlist) -> bool:
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            # Values are parametrised to prevent SQL injection attacks:
            sql = """
                INSERT INTO dbo.waitlist (
                    user_id, 
                    time_start, 
                    time_finish,
                    created_at
                )
                VALUES (?, ?, ?, ?)
            """
            cursor.execute(sql,
                (new_waitlist.get_user_id(),
                 new_waitlist.get_time_start(),
                 new_waitlist.get_time_finish(), 
                 new_waitlist.get_created_at()
                 ))

            conn.commit()
        except Exception as e:
            print("Database error: ", e)
            raise DatabaseError("Insert waitlist error") from e
        

    @staticmethod
    def get_all_waitlists() -> list[Waitlist]:
        all_waitlists = []
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()

            sql = "SELECT * FROM dbo.waitlist"
            cursor.execute(sql)
            rows = cursor.fetchall()
            
            for row in rows:
                waitlist = Waitlist(row[1], row[2], row[3], row[4], row[0])
                all_waitlists.append(waitlist)

        except Exception as e:
            print("Database error: ", e)
            raise DatabaseError("Get all waitlists error") from e
        
        return all_waitlists
    
    @staticmethod
    def get_waitlists_for_user(user_id: int) -> list[Waitlist]:
        waitlist = WaitlistDAO.get_all_waitlists()

        user_waitlists = []
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            now = datetime.now()

            sql = "SELECT * FROM dbo.waitlist WHERE user_id = ? AND time_start >= ?"
            cursor.execute(sql, (user_id, now,))
            rows = cursor.fetchall()
            
            for row in rows:
                waitlist = Waitlist(row[1], row[2], row[3], row[4], row[0])
                user_waitlists.append(waitlist)

        except Exception as e:
            print("Database error: ", e)
            raise DatabaseError("Get waitlists for user error") from e
        
        return user_waitlists
    
    @staticmethod
    def get_waitlists_for_day(day: date) -> list[Waitlist]:
        waitlists = []
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            start_day = datetime.combine(day, time(8, 0))
            finish_day = datetime.combine(day, time(20, 0))

            sql = """
                SELECT * 
                FROM dbo.waitlist 
                WHERE time_start >= ? and time_finish <= ?
                ORDER BY time_start
            """
            cursor.execute(sql, (start_day, finish_day))
            rows = cursor.fetchall()
            print(f"ROWS: {rows}")
            for row in rows:
                waitlist = Waitlist(row[1], row[2], row[3], row[4], row[0])
                waitlists.append(waitlist)

        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Get waitlists for day error") from e
        
        return waitlists


    @staticmethod
    def get_waitlists_for_time(time_start: datetime, time_finish: datetime, room_number: str) -> list[Waitlist] | None:
        waitlists = []
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()

            # find all waitlist between the time start and time finish
            sql = """
                SELECT * 
                FROM dbo.waitlist 
                WHERE time_start >= ? AND time_finish <= ?
                ORDER BY time_start
            """
            cursor.execute(sql, (time_start, time_finish))
            rows = cursor.fetchall()

            print(f"ROWS: {rows}")
            # if rows is not empty then we populate and return it
            if rows:
                for row in rows:
                    waitlist = Waitlist(row[1], row[2], row[3], row[4], row[0])
                    waitlists.append(waitlist)

            # if rows is empty, we find
            # - all bookings that start after start time, but not over finish time

            else:
                new_time_finish = time_start.replace(hour=20)
                bookings_for_room = BookingDAO.get_bookings_for_room_between_times(room_number, time_start, new_time_finish)
                time_finish = bookings_for_room[0].get_time_start()
                sql = """
                    SELECT *
                    FROM dbo.waitlist
                    WHERE time_start >= ? AND time_start < time_finish AND time_finish <= ?
                    ORDER BY time_start
                """

                cursor.execute(sql, (time_start, time_finish, new_time_finish))
                rows = cursor.fetchall()

                if rows:
                    for row in rows:
                        waitlist = Waitlist(row[1], row[2], row[3], row[4], row[0])
                        waitlists.append(waitlist)
                else:
                    return None

        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Get waitlists for day error") from e

        return waitlists
    
    @staticmethod
    def delete_waitlist(user_id: int = None, 
                        time_start: datetime = None, 
                        time_finish: datetime = None,
                        waitlist_id: int = None) -> None:
        
        if waitlist_id and not user_id and not time_start and not time_finish:
            try:
                conn = DBConnection.get_connection()
                cursor = conn.cursor()
                sql = "DELETE FROM dbo.waitlist WHERE waitlist_id = ?"
                cursor.execute(sql, (waitlist_id))
                conn.commit()
            except pyodbc.Error as e:
                print("Database error:", e)
                raise DatabaseError("Delete user error") from e
        else:
            try:
                conn = DBConnection.get_connection()
                cursor = conn.cursor()
                sql = "SELECT * FROM dbo.waitlist WHERE user_id = ? AND time_start = ? AND time_finish = ?"
                cursor.execute(sql, (user_id, time_start, time_finish))
                row = cursor.fetchone()
                if row:
                    sql = "DELETE from dbo.waitlist WHERE waitlist_id = ?"
                    cursor.execute(sql, (row[0]))
                conn.commit()
            except pyodbc.Error as e:
                print("Database error:", e)
                raise DatabaseError("Delete user error") from e


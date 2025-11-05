import pyodbc
from typing import Optional

# Import paths are all relative to the root folder:
from common.database.db_connection import DBConnection
from common.database.user import User
from common.database.booking_dao import BookingDAO
from common.database.waitlist_dao import WaitlistDAO
from common.exceptions import DatabaseError


class UserDAO:

    @staticmethod
    def insert_user(new_user: User) -> None:
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            # Values are parametrised to prevent SQL injection attacks:
            sql = """
                INSERT INTO dbo.users (
                    user_id,
                    user_type, 
                    full_name, 
                    email_address, 
                    hashed_password
                ) 
                VALUES (?, ?, ?, ?, ?)
            """
            cursor.execute(
                sql,
                (
                    new_user.get_user_id(),
                    new_user.get_user_type(),
                    new_user.get_full_name(),
                    new_user.get_email_address(),
                    new_user.get_hashed_password(),
                ),
            )
            conn.commit()
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Insert user error") from e

    @staticmethod
    def get_all_users() -> list[User]:
        all_users = []
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            sql = "SELECT * FROM dbo.users"
            cursor.execute(sql)
            rows = cursor.fetchall()

            for row in rows:
                user = User(row[0], row[1], row[2], row[3], row[4])
                all_users.append(user)
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Get all users error") from e

        return all_users

    @staticmethod
    def user_id_exists(user_id: int) -> bool:
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            sql = """
                SELECT CASE 
                    WHEN EXISTS (SELECT 1 FROM dbo.users WHERE user_id = ?) 
                    THEN 1 
                    ELSE 0 
                END
            """
            cursor.execute(sql, (user_id))
            row = cursor.fetchone()
            exists = bool(row[0]) if row else False
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Checking if user id exists error") from e

        return exists

    @staticmethod
    def email_address_exists(email_address: str) -> bool:
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            sql = """
                SELECT CASE 
                    WHEN EXISTS (SELECT 1 FROM dbo.users WHERE email_address = ?) 
                    THEN 1 
                    ELSE 0 
                END
            """
            cursor.execute(sql, (email_address))
            row = cursor.fetchone()
            exists = bool(row[0]) if row else False
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Error checking if email address exists") from e

        return exists

    @staticmethod
    def get_user_by_id(user_id: int) -> Optional[User]:
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            sql = "SELECT * FROM dbo.users WHERE user_id = ?"
            cursor.execute(sql, (user_id))
            row = cursor.fetchone()

            if row:
                user = User(row[0], row[1], row[2], row[3], row[4])
            else:
                user = None
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Get user by id error") from e

        return user

    @staticmethod
    def get_user_by_email(email_address: str) -> Optional[User]:
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            sql = "SELECT * FROM dbo.users WHERE email_address = ?"
            cursor.execute(sql, (email_address))
            row = cursor.fetchone()

            if row:
                user = User(row[0], row[1], row[2], row[3], row[4])
            else:
                user = None
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Get user by email error") from e

        return user

    @staticmethod
    def get_users_by_type(user_type: str, inverse: bool = False) -> list[User]:
        users = []
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            
            # Decides which SQL comparison operator to use depending on the value of inverse:
            not_or_equal = "<>" if inverse else "="
            sql = f"""
                SELECT * 
                FROM dbo.users WHERE
                    user_type {not_or_equal} ?
            """
            cursor.execute(sql, (user_type))
            rows = cursor.fetchall()

            for row in rows:
                user = User(row[0], row[1], row[2], row[3], row[4])
                users.append(user)
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Get user by type error") from e

        return users

    @staticmethod
    def update_user(user: User) -> None:
        try:
            conn = DBConnection.get_connection()
            cursor = conn.cursor()
            sql = """
                UPDATE dbo.users
                SET 
                    user_type = ?,
                    full_name = ?,
                    email_address = ?,
                    hashed_password = ?
                WHERE user_id = ?
            """
            cursor.execute(
                sql,
                (
                    user.get_user_type(),
                    user.get_full_name(),
                    user.get_email_address(),
                    user.get_hashed_password(),
                    user.get_user_id(),
                ),
            )
            conn.commit()
        except pyodbc.Error as e:
            print("Database error:", e)
            raise DatabaseError("Update user error") from e

    @staticmethod
    def delete_user(user_id: int) -> None:
        bookings_for_user = BookingDAO.get_bookings_for_user(user_id)
        waitlists_for_user = WaitlistDAO.get_waitlists_for_user(user_id)

        # User ID is a foreign key in the bookings table.
        # User ID is a foreign key in the waitlist table.
        # Therefore you can only delete a user who has no bookings or waitlists:
        if len(bookings_for_user) == 0 and len(waitlists_for_user) == 0:
            try:
                conn = DBConnection.get_connection()
                cursor = conn.cursor()
                sql = "DELETE FROM dbo.users WHERE user_id = ?"
                cursor.execute(sql, (user_id))
                conn.commit()
            except pyodbc.Error as e:
                print("Database error:", e)
                raise DatabaseError("Delete user error") from e

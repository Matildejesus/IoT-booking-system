"""
Admins can:
§ View/edit user and staff accounts
§ Create or delete security staff accounts
§ View booking logs and usage logs
§ View or update room status
"""
from datetime import date
from typing import Optional
from flask import session

from agent_pi.facades.user import UserServices
from common.logging.local_logger import log_call_local
from common.utils.password_utils import hash_password
from common.network.serverPickle import ServerPickle
from common.utils.datetime_utils import DatetimeUtils
from common.database.log import Log
from common.database.log_dao import LogDAO
from common.database.user import User
from common.database.user_dao import UserDAO
from common.database.booking import Booking
from common.database.booking_dao import BookingDAO
from common.validation.user_validator import UserValidator
from common.exceptions import DatabaseError
from common.database.waitlist_dao import WaitlistDAO
from common.database.room_dao import RoomDAO
from common.database.room import Room

class DBCRUD:

    @staticmethod
    @log_call_local("Usage")
    def get_logs(day : date = None, all : bool = False) -> ServerPickle:
        if all:
            try:
                logs = LogDAO.get_all_logs()
                response = ServerPickle("Success", logs)
            except DatabaseError:
                response = ServerPickle("Error", "Database error")
        else:
            if day:
                try:
                    logs = LogDAO.get_logs_for_day(day)
                    response = ServerPickle("Success", logs)
                except DatabaseError:
                    response = ServerPickle("Error", "Database error")
            else:
                try:
                    logs = LogDAO.get_logs_for_day(DatetimeUtils.today())
                    response = ServerPickle("Success", logs)
                except DatabaseError:
                    response = ServerPickle("Error", "Database error")
        return response
    
    @staticmethod
    @log_call_local("Usage")
    def get_log(log_id : int) -> ServerPickle:
        try:
            log = LogDAO.get_log_by_id(log_id)
            if log:
                response = ServerPickle("Success", log)
            else:
                response = ServerPickle("Error", "No log exists for this ID")
        except DatabaseError:
            response = ServerPickle("Error", "Database error")
        return response

    @staticmethod
    @log_call_local("Usage")
    def get_log_string(log : Log) -> ServerPickle:
        try:
            log_string = LogDAO.get_log_file_contents(log)
            if log_string:
                response = ServerPickle("Success", log_string)
            else:
                response = ServerPickle("Error", "This log file is empty")
        except DatabaseError:
            response = ServerPickle("Error", "Database error")
        return response
    
    @staticmethod
    @log_call_local("Usage")
    def get_users() -> ServerPickle:
        try:
            users = UserDAO.get_all_users()
            response = ServerPickle("Success", users)
        except DatabaseError:
            response = ServerPickle("Error", "Database error")
        return response
    
    @staticmethod
    @log_call_local("Usage")
    def add_user(user_id: str, type: str, name: str, 
                 email: str, password: str) -> ServerPickle:
        try:
            user_id = int(user_id)
        except (TypeError, ValueError):
            response = ServerPickle("Error", "user_id must be an integer")
            return response
        
        try:
            UserValidator.validate_user_id(user_id)
        except (TypeError, ValueError) as e:
            response = ServerPickle("Error", e)
            return response
        
        try:
            UserValidator.validate_user_type(type)
        except ValueError as e:
            response = ServerPickle("Error", e)
            return response
        
        try:
            UserValidator.validate_full_name(name)
        except ValueError as e:
            response = ServerPickle("Error", e)
            return response
        
        try:
            UserValidator.validate_email_address(email)
        except ValueError as e:
            response = ServerPickle("Error", e)
            return response
        
        if not UserServices._is_valid_password(password):
            response = ServerPickle("Error", "Password must have min 1 cap, 1 lower char, 6 numbers min, max 12 in length.")
            return response
        
        hashed_pwd = hash_password(password)

        try:
            UserValidator.validate_hashed_password(hashed_pwd)
        except ValueError as e:
            response = ServerPickle("Error", e)
            return response

        try:
            new_user = User(user_id, type, name, email, hashed_pwd)
            UserDAO.insert_user(new_user)
            response = ServerPickle("Success", "User successfully added")
        except DatabaseError:
            response = ServerPickle("Error", "Database error")
        
        return response
    
    @staticmethod
    @log_call_local("Usage")
    def get_user(user_id: int) -> ServerPickle:
        try:
            user = UserDAO.get_user_by_id(user_id)
            response = ServerPickle("Success", user)
        except DatabaseError:
            response = ServerPickle("Error", "Database error")
        return response
    
    @staticmethod
    @log_call_local("Usage")
    def edit_user(user_id: str, type: str, name: str, 
                 email: str, password: Optional[str] = None) -> ServerPickle:
        try:
            user_id = int(user_id)
        except (TypeError, ValueError):
            response = ServerPickle("Error", "user_id must be an integer")
            return response
        
        try:
            UserValidator.validate_user_id(user_id)
        except (TypeError, ValueError) as e:
            response = ServerPickle("Error", e)
            return response
        
        try:
            UserValidator.validate_user_type(type)
        except ValueError as e:
            response = ServerPickle("Error", e)
            return response
        
        try:
            UserValidator.validate_full_name(name)
        except ValueError as e:
            response = ServerPickle("Error", e)
            return response
        
        try:
            UserValidator.validate_email_address(email)
        except ValueError as e:
            response = ServerPickle("Error", e)
            return response
        
        if password:
            if not UserServices._is_valid_password(password):
                response = ServerPickle("Error", "Password must have min 1 cap, 1 lower char, 6 numbers min, max 12 in length.")
                return response
            
            hashed_pwd = hash_password(password)

            try:
                UserValidator.validate_hashed_password(hashed_pwd)
            except ValueError as e:
                response = ServerPickle("Error", e)
                return response

        try:
            edit_user = UserDAO.get_user_by_id(user_id)
            edit_user.set_user_type(type)
            edit_user.set_full_name(name)
            edit_user.set_email_address(email)
            if password:
                edit_user.set_hashed_password(hashed_pwd)
            UserDAO.update_user(edit_user)
            if user_id == session["user_id"]:
                session["username"] = edit_user.get_email_address()
                session["full_name"] = edit_user.get_full_name()
            response = ServerPickle("Success", "User successfully edited")
        except DatabaseError:
            response = ServerPickle("Error", "Database error")
        
        return response
    
    @staticmethod
    @log_call_local("Bookings")
    def delete_bookings_for_user(user_id: int, admin_id: int) -> ServerPickle:
        try:
            bookings = BookingDAO.get_bookings_for_user(user_id)
            for booking in bookings:
                BookingDAO.delete_booking(booking.get_booking_id(), admin_id)
            response = ServerPickle("Success", "Bookings successfully deleted for user")
        except DatabaseError:
            response = ServerPickle("Error", "Database error")
        return response
    
    @staticmethod
    @log_call_local("Usage")
    def delete_waitlists_for_user(user_id: int) -> ServerPickle:
        try:
            waitlists = WaitlistDAO.get_waitlists_for_user(user_id)
            for waitlist in waitlists:
                WaitlistDAO.delete_waitlist(waitlist_id=waitlist.get_waitlist_id())
            response = ServerPickle("Success", "Waitlists successfully deleted for user")
        except DatabaseError:
            response = ServerPickle("Error", "Database error")
        return response

    @staticmethod
    @log_call_local("Usage")
    def delete_user(user_id: int) -> ServerPickle:
        try:
            UserDAO.delete_user(user_id)
            response = ServerPickle("Success", "User successfully deleted")
        except DatabaseError:
            response = ServerPickle("Error", "Database error")
        return response

    @staticmethod
    @log_call_local("Usage")
    def get_waitlists(day : date = None, all : bool = False) -> ServerPickle:
        if all:
            try:
                waitlists = WaitlistDAO.get_all_waitlists()
                print(waitlists)
                response = ServerPickle("Success", waitlists)
            except DatabaseError:
                response = ServerPickle("Error", "Database error")
        else:
            if day:
                try:
                    waitlists = WaitlistDAO.get_waitlists_for_day(day)
                    response = ServerPickle("Success", waitlists)
                except DatabaseError:
                    response = ServerPickle("Error", "Database error")
            else:
                try:
                    waitlists = WaitlistDAO.get_waitlists_for_day(DatetimeUtils.today())
                    response = ServerPickle("Success", waitlists)
                except DatabaseError:
                    response = ServerPickle("Error", "Database error")
        return response
    


    @staticmethod
    @log_call_local("Usage")
    def get_rooms(status: Optional[str] = None) -> ServerPickle:
        """Get all teh rooms and optionally filter by status"""
        try:
            if status:
                rooms = RoomDAO.get_rooms_by_status(status)
            else:
                rooms = RoomDAO.get_all_rooms()
            return ServerPickle("Success", rooms)
        except DatabaseError:
            return ServerPickle("Error", "Database error")
    


    @staticmethod
    @log_call_local("Usage")
    def get_room(room_number) -> ServerPickle:
        """
        Retrive the details of a specific room
        """

        room_number = (str(room_number) if room_number is not None else "").strip()
        if not room_number:
            return ServerPickle("Error", "room_number must be a non-empty string")

        try:
            room = RoomDAO.get_room_by_number(room_number)
            if room:
                return ServerPickle("Success", room)
            return ServerPickle("Error", "No room exists for this number")
        except DatabaseError:
            return ServerPickle("Error", "Database error")


    @staticmethod
    @log_call_local("Usage")
    def update_room_status(room_number, new_status: str) -> ServerPickle:
        """
        Update the status of a room
        """
        # Validate room number
        room_number = (str(room_number) if room_number is not None else "").strip()
        if not room_number:
            return ServerPickle("Error", "room_number must be a non-empty string")
        # Validate status
        if not isinstance(new_status, str) or not new_status.strip():
            return ServerPickle("Error", "new_status must be a non-empty string")

        normalized = new_status.strip()
        allowed_statuses = {"Available", "Fault", "In Use", "Maintenance"}
        if normalized not in allowed_statuses:
            return ServerPickle("Error", f"new_status must be one of {sorted(allowed_statuses)}")

        # Using DAO level update
        try:
            if hasattr(RoomDAO, "update_room_status_to"):
                affected = RoomDAO.update_room_status_to(room_number, normalized)
                if affected == 0:
                    current = RoomDAO.get_room_status(room_number)
                    if current is None:
                        return ServerPickle("Error", "No room exists for this number")
                    if current == normalized:
                        return ServerPickle("Success", "Room status unchanged")
                    return ServerPickle("Error", "Room status not updated")
                return ServerPickle("Success", "Room status updated")
        except DatabaseError:
            return ServerPickle("Error", "Database error")

        # Fallback if DAO method is not supported
        try:
            room = RoomDAO.get_room_by_number(room_number)
            if not room:
                return ServerPickle("Error", "No room exists for this number")

            if hasattr(room, "get_status") and room.get_status() == normalized:
                return ServerPickle("Success", "Room status unchanged")

            if hasattr(room, "set_status"):
                room.set_status(normalized)
                RoomDAO.update_room(room)
                return ServerPickle("Success", "Room status updated")

            return ServerPickle("Error", "Room object does not support set_status")
        except DatabaseError:
            return ServerPickle("Error", "Database error")




    @staticmethod
    @log_call_local("Usage")
    def get_active_booking_id_for_room(room_number: str) -> ServerPickle:
        """
        Returns the active booking_id for a room.
        """
        try:
            # Room number validation
            rn = (str(room_number) if room_number is not None else "").strip()
            if not rn:
                return ServerPickle("Error", "room_number must be a non-empty string")

            from datetime import datetime
            bookings = BookingDAO.get_bookings_for_room(rn) 
            now = datetime.now()
            active = None

            # Search for the booking where the time is within the start/finish times
            for b in bookings:
               
                ts = b.get_time_start() if hasattr(b, "get_time_start") else getattr(b, "time_start", None)
                tf = b.get_time_finish() if hasattr(b, "get_time_finish") else getattr(b, "time_finish", None)
                if ts and tf and ts <= now < tf:
                    active = b
                    break

            if not active:
                return ServerPickle("Error", "No active booking")
            bid = active.get_booking_id() if hasattr(active, "get_booking_id") else getattr(active, "booking_id", None)
            if not bid:
                return ServerPickle("Error", "Active booking has no id")
            return ServerPickle("Success", bid)
        except DatabaseError:
            return ServerPickle("Error", "Database error")
        except Exception as e:
            return ServerPickle("Error", f"Unexpected error: {e}")
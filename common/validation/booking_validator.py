import re
from datetime import datetime

class BookingValidator:

    @staticmethod
    def validate_booking_id(booking_id: int) -> None:
        if not isinstance(booking_id, int):
            raise TypeError("booking_id must be an integer")
        
    @staticmethod
    def validate_user_id(user_id: int) -> None:
        if not isinstance(user_id, int):
            raise TypeError("user_id must be an integer")
        if user_id < 1000000 or user_id > 9999999:
            raise ValueError("user_id must be a 7-digit integer")
        
    @staticmethod
    def validate_room_number(room_number: str) -> None:
        if not isinstance(room_number, str):
            raise TypeError("room_number must be a string")
        pattern = r"^\d{2}\.\d{2}\.\d{2}$"
        if not re.match(pattern, room_number):
            raise ValueError("room_number must be 2 digits for the building, " + 
                             "2 digits for the floor and 2 digits for the room, " + 
                             "with leading zeros where necessary and separated by dots")
        
    @staticmethod
    def validate_time_booked(time_booked: str) -> None:
        if not time_booked or not isinstance(time_booked, datetime):
            raise TypeError("time_booked must be a datetime object")
        
    @staticmethod
    def validate_time_start(time_start: str) -> None:
        if not time_start or not isinstance(time_start, datetime):
            raise TypeError("time_start must be a datetime object")
        
    @staticmethod
    def validate_time_finish(time_finish: str) -> None:
        if not time_finish or not isinstance(time_finish, datetime):
            raise TypeError("time_finish must be a datetime object")
        
    @staticmethod
    def validate_token(token: int) -> None:
        if not isinstance(token, int):
            raise TypeError("token must be an integer")
        if token > 99999999 or token < 0:
            raise ValueError("token must be no more than 8 digits and greater than or equal to zero")
        
    @staticmethod
    def validate_token_used(token_used: str) -> None:
        allowed = {"Y", "N"}
        if token_used not in allowed:
            raise ValueError("token_used must be 'Y' or 'N'")
        
    @staticmethod
    def validate_for_maintenance(for_maintenance: str) -> None:
        allowed = {"Y", "N"}
        if for_maintenance not in allowed:
            raise ValueError("for_maintenance must be 'Y' or 'N'")
        
    @staticmethod
    def validate_returned(returned: str) -> None:
        allowed = {"Y", "N"}
        if returned not in allowed:
            raise ValueError("returned must be 'Y' or 'N'")
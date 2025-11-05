import re
from datetime import datetime
from typing import Optional

class RoomValidator:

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
    def validate_status(status: str) -> None:
        allowed = {"Available", "In Use", "Maintenance", "Fault"}
        if status not in allowed:
            raise ValueError("status must be one of {'Fault', 'In Use', 'Maintenance', 'Available'}")
        
    @staticmethod
    def validate_in_use_time_finish(in_use_time_finish: Optional[str]) -> None:
        if in_use_time_finish and not isinstance(in_use_time_finish, datetime):
            raise TypeError("in_use_time_finish must be None or a datetime object")
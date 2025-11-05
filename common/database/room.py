from typing import Optional
from datetime import datetime

from common.utils.repr_utils import ReprMixin
from common.validation.room_validator import RoomValidator

class Room(ReprMixin):
    """
    The fields all correspond to columns within the database table dbo.rooms in RoomBookingDB.
    Used for database insertion and updates as well as retrieval. 
    """

    def __init__(self, room_number : str, status : str,
                 in_use_time_finish : Optional[datetime] = None) -> None:
        
        RoomValidator.validate_room_number(room_number)
        RoomValidator.validate_status(status)
        RoomValidator.validate_in_use_time_finish(in_use_time_finish)

        self.__room_number = room_number
        self.__status = status
        self.__in_use_time_finish = in_use_time_finish

    def get_room_number(self) -> str:
        return self.__room_number
    
    def set_room_number(self, room_number : str) -> None:
        RoomValidator.validate_room_number(room_number)
        self.__room_number = room_number

    def get_status(self) -> str:
        return self.__status
    
    def set_status(self, status : str) -> None:
        RoomValidator.validate_status(status)
        self.__status = status

    def get_in_use_time_finish(self) -> Optional[datetime]:
        return self.__in_use_time_finish
    
    def set_in_use_time_finish(self, in_use_time_finish : Optional[datetime]) -> None:
        RoomValidator.validate_in_use_time_finish(in_use_time_finish)
        self.__in_use_time_finish = in_use_time_finish
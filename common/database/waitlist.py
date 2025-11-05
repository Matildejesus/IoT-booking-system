from datetime import datetime

from common.utils.repr_utils import ReprMixin
from common.validation.waitlist_validator import WaitlistValidator

class Waitlist(ReprMixin):
    """
    The fields all correspond to columns within the database table dbo.waitlists in RoomBookingDB.
    Used for database insertion and updates as well as retrieval.

    The waitlist ID is an auto-incrementing value created by the database.
    So when creating a new Waitlist object intended for insertion, 
    it will be fine to omit this parameter and use the default value of 0 temporarily.
    """

    def __init__(self, user_id: int, time_start: datetime, 
                 time_finish: datetime, created_at: datetime,
                 waitlist_id: int = 0 ) -> None:
        
        WaitlistValidator.validate_waitlist_id(waitlist_id)
        WaitlistValidator.validate_user_id(user_id)
        WaitlistValidator.validate_time_start(time_start)
        WaitlistValidator.validate_time_finish(time_finish)
        WaitlistValidator.validate_created_at(created_at)
        
        self.__waitlist_id = waitlist_id
        self.__user_id = user_id
        self.__time_start = time_start
        self.__time_finish = time_finish
        self.__created_at = created_at
        
    def get_waitlist_id(self) -> int:
        return self.__waitlist_id

    def set_waitlist_id(self, waitlist_id: int) -> None:
        WaitlistValidator.validate_waitlist_id(waitlist_id)
        self.__waitlist_id = waitlist_id

    def get_user_id(self) -> int:
        return self.__user_id

    def set_user_id(self, user_id: int) -> None:
        WaitlistValidator.validate_user_id(user_id)
        self.__user_id = user_id

    def get_time_start(self) -> datetime:
        return self.__time_start

    def set_time_start(self, time_start: datetime) -> None:
        WaitlistValidator.validate_time_start(time_start)
        self.__time_start = time_start

    def get_time_finish(self) -> datetime:
        return self.__time_finish

    def set_time_finish(self, time_finish: datetime) -> None:
        WaitlistValidator.validate_time_finish(time_finish)
        self.__time_finish = time_finish

    def get_created_at(self) -> datetime:
        return self.__created_at
    
    def set_created_at(self, created_at: datetime) -> None:
        WaitlistValidator.validate_created_at(created_at)
        self.__created_at = created_at
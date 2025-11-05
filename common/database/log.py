from datetime import date

from common.utils.repr_utils import ReprMixin
from common.validation.log_validator import LogValidator

class Log(ReprMixin):
    """
    The fields all correspond to columns within the database table dbo.logs in RoomBookingDB.
    Used for database insertion and updates as well as retrieval.

    The log ID is an auto-incrementing value created by the database.
    So when creating a new Log object intended for insertion, 
    it will be fine to omit this parameter and use the default value of 0 temporarily.
    """

    def __init__(self, user_id : int, day: date, usage_or_bookings : str, 
                 log_id : int = 0) -> None:
        
        LogValidator.validate_log_id(log_id)
        LogValidator.validate_user_id(user_id)
        LogValidator.validate_day(day)
        LogValidator.validate_usage_or_bookings(usage_or_bookings)

        self.__log_id = log_id
        self.__user_id = user_id
        self.__day = day
        self.__usage_or_bookings = usage_or_bookings
        self.__file_path = self._construct_file_path()

    def get_log_id(self) -> int:
        return self.__log_id
    
    def set_log_id(self, log_id : int) -> None:
        LogValidator.validate_log_id(log_id)
        self.__log_id = log_id

    def get_user_id(self) -> int:
        return self.__user_id
    
    def set_user_id(self, user_id : int) -> None:
        LogValidator.validate_user_id(user_id)
        self.__user_id = user_id
        # File path must be constructed again if user id is changed:
        self.__file_path = self._construct_file_path()

    def get_day(self) -> date:
        return self.__day
    
    def get_day_string(self) -> str:
        day_string = self.__day.strftime("%d/%m/%Y")
        return day_string
    
    def set_day(self, day : date) -> None:
        LogValidator.validate_day(day)
        self.__day = day
        # File path must be constructed again if day is changed:
        self.__file_path = self._construct_file_path()

    def get_usage_or_bookings(self) -> str:
        return self.__usage_or_bookings
    
    def set_usage_or_bookings(self, usage_or_bookings : str) -> None:
        LogValidator.validate_usage_or_bookings(usage_or_bookings)
        self.__usage_or_bookings = usage_or_bookings
        # File path must be constructed again if usage or bookings is changed:
        self.__file_path = self._construct_file_path()

    def get_file_path(self) -> str:
        return self.__file_path

    # The file path should be created before the file actually exists:
    def _construct_file_path(self) -> None:
        d = self.__day
        u = self.__user_id
        t = self.__usage_or_bookings
        file_path = f"{d.year}/{d.month}/{d.day}/{t}_for_{u}_on_{d.year}_{d.month}_{d.day}.txt"
        return file_path
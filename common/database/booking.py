from datetime import datetime

from common.utils.repr_utils import ReprMixin
from common.validation.booking_validator import BookingValidator

class Booking(ReprMixin):
    """
    The fields all correspond to columns within the database table dbo.bookings in RoomBookingDB.
    Used for database insertion and updates as well as retrieval.

    The booking ID is an auto-incrementing value created by the database.
    So when creating a new Booking object intended for insertion, 
    it will be fine to omit this parameter and use the default value of 0 temporarily.
    """

    def __init__(self, user_id : int, room_number : str, 
                 time_booked : datetime, time_start : datetime, 
                 time_finish : datetime, token : int, token_used : str, 
                 booking_id : int = 0, for_maintenance : str = "N", returned : str = "N") -> None:
        
        BookingValidator.validate_booking_id(booking_id)
        BookingValidator.validate_user_id(user_id)
        BookingValidator.validate_room_number(room_number)
        BookingValidator.validate_time_booked(time_booked)
        BookingValidator.validate_time_start(time_start)
        BookingValidator.validate_time_finish(time_finish)
        BookingValidator.validate_token(token)
        BookingValidator.validate_token_used(token_used)
        BookingValidator.validate_for_maintenance(for_maintenance)
        BookingValidator.validate_returned(returned)

        self.__booking_id = booking_id
        self.__user_id = user_id
        self.__room_number = room_number
        self.__time_booked = time_booked
        self.__time_start = time_start
        self.__time_finish = time_finish
        self.__token = token
        self.__token_used = token_used
        self.__returned = returned

        # This field was relevant to an earlier version of app functionality.
        # Rather than remove the field and corresponding database column,
        # requiring some refactoring and possibly introducing bugs,
        # it was kept but is always set to "N" in our implementations.
        self.__for_maintenance = for_maintenance

    def get_booking_id(self) -> int:
        return self.__booking_id
    
    def set_booking_id(self, booking_id : int) -> None:
        BookingValidator.validate_booking_id(booking_id)
        self.__booking_id = booking_id

    def get_user_id(self) -> int:
        return self.__user_id

    def set_user_id(self, user_id : int) -> None:
        BookingValidator.validate_user_id(user_id)
        self.__user_id = user_id

    def get_room_number(self) -> str:
        return self.__room_number
    
    def set_room_number(self, room_number : str) -> None:
        BookingValidator.validate_room_number(room_number)
        self.__room_number = room_number

    def get_time_booked(self) -> datetime:
        return self.__time_booked
    
    def set_time_booked(self, time_booked : datetime) -> None:
        BookingValidator.validate_time_booked(time_booked)
        self.__time_booked = time_booked

    def get_time_start(self) -> datetime:
        return self.__time_start
    
    def set_time_start(self, time_start : datetime) -> None:
        BookingValidator.validate_time_start(time_start)
        self.__time_start = time_start

    def get_time_finish(self) -> datetime:
        return self.__time_finish
    
    def set_time_finish(self, time_finish : datetime) -> None:
        BookingValidator.validate_time_finish(time_finish)
        self.__time_finish = time_finish

    def get_token(self) -> int:
        return self.__token
    
    def set_token(self, token : int) -> None:
        BookingValidator.validate_token(token)
        self.__token = token

    def get_token_used(self) -> str:
        return self.__token_used
    
    def set_token_used(self, token_used : str) -> None:
        BookingValidator.validate_token_used(token_used)
        self.__token_used = token_used

    def get_returned(self) -> str:
        return self.__returned
    
    def set_returned(self, returned : str) -> None:
        BookingValidator.validate_returned(returned)
        self.__returned = returned

    def get_for_maintenance(self) -> str:
        return self.__for_maintenance
    
    def set_for_maintenance(self, for_maintenance : str) -> None:
        BookingValidator.validate_for_maintenance(for_maintenance)
        self.__for_maintenance = for_maintenance


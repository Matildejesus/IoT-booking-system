from datetime import datetime

class WaitlistValidator:

    @staticmethod
    def validate_waitlist_id(waitlist_id: int) -> None:
        if not isinstance(waitlist_id, int):
            raise TypeError("waitlist_id must be an integer")
        
    @staticmethod
    def validate_user_id(user_id: int) -> None:
        if not isinstance(user_id, int):
            raise TypeError("user_id must be an integer")
        if user_id < 1000000 or user_id > 9999999:
            raise ValueError("user_id must be a 7-digit integer")
        
    @staticmethod
    def validate_time_start(time_start: str) -> None:
        if not time_start or not isinstance(time_start, datetime):
            raise TypeError("time_start must be a datetime object")
        
    @staticmethod
    def validate_time_finish(time_finish: str) -> None:
        if not time_finish or not isinstance(time_finish, datetime):
            raise TypeError("time_finish must be a datetime object")
        
    @staticmethod
    def validate_created_at(created_at: str) -> None:
        if not created_at or not isinstance(created_at, datetime):
            raise TypeError("created_at must be a datetime object")
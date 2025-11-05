from datetime import date

class LogValidator:

    @staticmethod
    def validate_log_id(log_id: int) -> None:
        if not isinstance(log_id, int):
            raise TypeError("log_id must be an integer")
        
    @staticmethod
    def validate_user_id(user_id: int) -> None:
        if not isinstance(user_id, int):
            raise TypeError("user_id must be an integer")
        if user_id < 1000000 or user_id > 9999999:
            raise ValueError("user_id must be a 7-digit integer")
        
    @staticmethod
    def validate_day(day: str) -> None:
        if not day or not isinstance(day, date):
            raise TypeError("day must be a datetime date object")
        
    @staticmethod
    def validate_usage_or_bookings(usage_or_bookings: str) -> None:
        allowed = {"Usage", "Bookings"}
        if usage_or_bookings not in allowed:
            raise ValueError("usage_or_bookings must be one of {'Usage', 'Bookings'}")
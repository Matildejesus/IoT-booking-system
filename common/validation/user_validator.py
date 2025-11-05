import re

class UserValidator:

    @staticmethod
    def validate_user_id(user_id: int) -> None:
        if not isinstance(user_id, int):
            raise TypeError("user_id must be an integer")
        if user_id < 1000000 or user_id > 9999999:
            raise ValueError("user_id must be a 7-digit integer")
        
    @staticmethod
    def validate_user_type(user_type: str) -> None:
        allowed = {"User", "Admin", "Security"}
        if user_type not in allowed:
            raise ValueError(f"user_type must be one of {allowed}")
        
    @staticmethod
    def validate_full_name(full_name: str) -> None:
        if not full_name or not isinstance(full_name, str):
            raise ValueError("full_name must be a non-empty string")
        if len(full_name) > 50:
            raise ValueError("full_name must be no more than 50 characters")
        
    @staticmethod
    def validate_email_address(email_address: str) -> None:
        pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        if not re.match(pattern, email_address):
            raise ValueError("email_address must be a valid email")
        if len(email_address) > 100:
            raise ValueError("email_address must be no more than 100 characters")
        
    @staticmethod
    def validate_hashed_password(hashed_password: str) -> None:
        if not hashed_password or not isinstance(hashed_password, str):
            raise ValueError("hashed_password must be a non-empty string")
        if len(hashed_password) > 255:
            raise ValueError("hashed_password must be no more than 255 characters")
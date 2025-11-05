from common.utils.repr_utils import ReprMixin
from common.validation.user_validator import UserValidator

class User(ReprMixin):
    """
    The fields all correspond to columns within the database table dbo.users in RoomBookingDB.
    Used for database insertion and updates as well as retrieval. 
    """

    def __init__(self, user_id : int, user_type : str, 
                 full_name : str, email_address : str, 
                 hashed_password : str) -> None:
        
        UserValidator.validate_user_id(user_id)
        UserValidator.validate_user_type(user_type)
        UserValidator.validate_full_name(full_name)
        UserValidator.validate_email_address(email_address)
        UserValidator.validate_hashed_password(hashed_password)

        self.__user_id = user_id
        self.__user_type = user_type
        self.__full_name = full_name
        self.__email_address = email_address
        self.__hashed_password = hashed_password

    def get_user_id(self) -> int:
        return self.__user_id
    
    def set_user_id(self, user_id : str) -> None:
        UserValidator.validate_user_id(user_id)
        self.__user_id = user_id

    def get_user_type(self) -> str:
        return self.__user_type

    def set_user_type(self, user_type : str) -> None:
        UserValidator.validate_user_type(user_type)
        self.__user_type = user_type

    def get_full_name(self) -> str:
        return self.__full_name
    
    def set_full_name(self, full_name : str) -> None:
        UserValidator.validate_full_name(full_name)
        self.__full_name = full_name

    def get_email_address(self) -> str:
        return self.__email_address
    
    def set_email_address(self, email_address : str) -> None:
        UserValidator.validate_email_address(email_address)
        self.__email_address = email_address

    def get_hashed_password(self) -> str:
        return self.__hashed_password
    
    def set_hashed_password(self, hashed_password : str) -> None:
        UserValidator.validate_hashed_password(hashed_password)
        self.__hashed_password = hashed_password
import re
from common.network.serverPickle import ServerPickle
from common.database.user_dao import UserDAO
from common.exceptions import DatabaseError
from common.utils.password_utils import is_correct


class RegisterServices:
    """
    Facade to handle
        - user registration validation and adding the user to the database
        - login and logout
    """

    @staticmethod
    def register_user(user) -> ServerPickle:
        """Validates user info and adds new user to the database"""
        try:
            error_message = ""

            if not RegisterServices._is_valid_email(user.get_email_address()):
                error_message += "Invalid email. "
            if UserDAO.user_id_exists(user.get_user_id()):
                error_message += "User ID already exists. "
            if UserDAO.email_address_exists(user.get_email_address()):
                error_message += "Email address already exists. "

            if error_message == "":
                UserDAO.insert_user(user)
                return ServerPickle("Success", "User successfully created")

            return ServerPickle("Error", error_message)
        except DatabaseError:
            return ServerPickle("Error", "Currently unable to register new users")


    @staticmethod
    def login_user(payload) -> ServerPickle:
        try:
            email = payload.get("email")
            password = payload.get("password")
            error_message = ""

            if not RegisterServices._is_valid_email(email):
                error_message += "Invalid email."

            user = UserDAO.get_user_by_email(email)
            if not user: 
                error_message += "User not found."
            else:   
                if not is_correct(user.get_hashed_password(), password):
                    error_message += "Password is incorrect."

            if error_message == "":
                return ServerPickle("Success", user)
            
            return ServerPickle("Error", error_message)
        except DatabaseError:
            return ServerPickle("Error", "Currently unable to login")
        
    @staticmethod
    def logout_user(username) -> ServerPickle:
        if username is None:
            return ServerPickle("Error", "missing username")
        return ServerPickle("Success", "user logged out")

            
    @staticmethod
    def _is_valid_email(email):
        # Email regex pattern from: https://www.geeksforgeeks.org/python/check-if-email-address-valid-or-not-in-python/
        pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        return re.match(pattern, email)

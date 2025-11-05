from common.logging.local_logger import log_call_local
from common.network.serverPickle import ServerPickle
from common.database.user_dao import UserDAO
from common.exceptions import DatabaseError
from common.utils.password_utils import is_correct

class AdminUser:

    # No log call because user id must be obtained before logging:
    @staticmethod
    def get_id(username : str) -> ServerPickle:
        try: 
            user = UserDAO.get_user_by_email(username)
            if user:
                response = ServerPickle("Success", user.get_user_id())
            else:
                response = ServerPickle("Error", "Wrong password or username")
        except DatabaseError:
            response = ServerPickle("Error", "Database error")
        return response

    @staticmethod
    @log_call_local("Usage")
    def login_admin(username : str, password : str) -> ServerPickle:
        print("Running login_admin master_pi")
        try: 
            user = UserDAO.get_user_by_email(username)
            if user and user.get_user_type() == "Admin":
                if is_correct(user.get_hashed_password(), password):
                    response = ServerPickle("Success", user)
                else:
                    response = ServerPickle("Error", "Wrong password or username")
            else:
                response = ServerPickle("Error", "Wrong password or username")
        except DatabaseError:
            response = ServerPickle("Error", "Database error")
        return response

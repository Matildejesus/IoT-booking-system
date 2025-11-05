from common.utils.pickle_utils import Bundle
from common.network.serverPickle import ServerPickle
from common.database.log_dao import LogDAO
from common.exceptions import DatabaseError

class LogServices:

    # No log call decorator, no need for logging of logging: 
    @staticmethod
    def append(bundle : Bundle) -> ServerPickle:
        try:
            LogDAO.append_log_line(bundle.obj_or_val_1, 
                                   bundle.obj_or_val_2)
        except DatabaseError:
            return ServerPickle("Error", "Database error")
        return ServerPickle("Success", "Logged result")
from flask import session

from common.logging.logging_core import _log_decorator_core
from common.utils.datetime_utils import DatetimeUtils
from common.database.log import Log
from common.utils.pickle_utils import Bundle
from common.network.clientPickle import ClientPickle
from agent_pi.model.socket_client import send_request

def _remote_log_func(user_id, usage_or_bookings, log_line):
    log = Log(user_id, DatetimeUtils.today(), usage_or_bookings)
    payload = Bundle(log, log_line)
    response = send_request(ClientPickle("LOG", payload))
    if response.result == "Error":
        print("Error trying to log result.")

def _remote_user_id():
    try: 
        if session: 
            return session.get("user").get("user_id")
    except RuntimeError:
        pass
    return None

def log_call_remote(usage_or_bookings: str):
    """
    Should only be used in the agent_pi facades. 
    Logs to the user_id from session of the current user.
    """
    return _log_decorator_core(usage_or_bookings, _remote_log_func, _remote_user_id)

from flask import session

from common.logging.logging_core import _log_decorator_core
from common.utils.datetime_utils import DatetimeUtils
from common.database.log import Log
from common.database.log_dao import LogDAO
from common.exceptions import DatabaseError

def _local_log_func(user_id, usage_or_bookings, log_line):
    try:
        log = Log(user_id, DatetimeUtils.today(), usage_or_bookings)
        LogDAO.append_log_line(log, log_line)
    except DatabaseError:
        print("Database error trying to log result")

def _local_user_id():
    return session.get("user_id")

def log_call_local(usage_or_bookings: str):
    """
    Should only be used in the admin_facades. 
    Logs to the user_id from session of the current Admin user.
    """
    return _log_decorator_core(usage_or_bookings, _local_log_func, _local_user_id)

import re
from agent_pi.model.socket_client import send_request
from common.logging.remote_logger import log_call_remote
from common.utils.password_utils import hash_password
from common.network.clientPickle import ClientPickle
from common.database.user import User
from common.utils.datetime_utils import DatetimeUtils
from datetime import datetime

class UserServices:
    """
    Facade for user registration and login logic.
    Handles data validation and socket communication with Master Pi
    """

    @staticmethod
    def login_user(
        email: str, password: str
    ) -> tuple[bool, str]:

        if not UserServices._is_valid_email(email):
            return ("Error", "Invalid email")
        
        payload = ClientPickle(
            "LOGIN", {"email": email, "password": password}
        )

        response = send_request(payload)
        return (response.result, response.payload)

    @staticmethod
    @log_call_remote("Usage")
    def logout_user(username: str):
        newPayload = ClientPickle("LOGOUT", username)
        response = send_request(newPayload)
        return response

    @staticmethod
    def register_user(
        email: str, password: str, name: str, user_id: str
    ) -> tuple[bool, str]:
        """Validates user input before sending the user data to Master Pi to be added to the database"""
        
        # check email is valid
        if not UserServices._is_valid_email(email):
            return ("Error", "Invalid email")

        # check user_id is an int
        valid_id = UserServices._is_valid_id(user_id)
        if isinstance(valid_id, tuple):
            return valid_id
        user_id = valid_id

        # send data via socket to Master Pi
        if not UserServices._is_valid_password(password):
            return ("Error", "Password must have min 1 cap, 1 lower char, 6 numbers min, max 12 in length.")
        
        hashed_pwd = hash_password(password)
        payload = ClientPickle(
            "REGISTER", User(user_id, "User", name, email, hashed_pwd)
        )
        response = send_request(payload)

        return (response.result, response.payload)

    @staticmethod
    def _is_valid_email(email):
        # Email regex pattern from: https://www.geeksforgeeks.org/python/check-if-email-address-valid-or-not-in-python/
        email = email.strip()
        pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        return re.match(pattern, email)
    
    @staticmethod
    def _is_valid_password(password):
        pattern = r"^(?=.*[a-z])(?=.*[A-Z])(?=(?:.*\d){6,})[A-Za-z\d]{6,12}$"
        return re.match(pattern, password)
    
    @staticmethod
    def _is_valid_id(user_id) -> tuple[bool, str] | int:
        try:
            if len(str(user_id).strip()) != 7:
                return ("Error", "The ID must be a 7 digit integer")
            user_id = str(user_id).strip()
            user_id = int(user_id)
            return user_id
        except ValueError:
            return ("Error", "The ID must be an integer")

    @staticmethod
    @log_call_remote("Usage")
    def get_user_bookings(user_id) -> dict:

        try:
            uid = int(str(user_id).strip())
        except (TypeError, ValueError):
            return {
                "result": "Error",
                "bookings": [],
                "message": "Invalid user ID. It must be a 7-digit number.",
            }
        current_datetime = DatetimeUtils.now_melb().replace(tzinfo=None)

        fn = "USER_FUTURE_BOOKINGS"
        payload = {"user_id": uid, "start_time": current_datetime}

        print(f"[get_user_future_bookings] CALL {fn} {payload}")
        resp = send_request(ClientPickle(fn, payload))
        print(f"[get_user_future_bookings] RESULT={resp.result} payload_type={type(resp.payload).__name__}")
        # Guarding loop to avoid crashing if payload is None

        if resp.result != "Success":
            msg = resp.payload if isinstance(resp.payload, str) else "Could not fetch bookings"
            return {"result": "Error", "bookings": [], "message": msg}

        # Ensure we are working with a list
        data = resp.payload
        items = data if isinstance(data, list) else ([] if data is None else [data])
        
        #Formatting datetime
        def _fmt_dt(v):
            return v.strftime("%Y-%m-%d %H:%M:%S") if isinstance(v, datetime) else v

        def _call(obj, name):
            m = getattr(obj, name, None)
            return m() if callable(m) else None

        def _booking_to_dict(b):
            """Normalize a Booking object to a plain dict."""
            try:
                return {
                    "booking_id": b.get_booking_id(),
                    "user_id": b.get_user_id(),
                    "room_number": b.get_room_number(),
                    "time_booked": _fmt_dt(b.get_time_booked()),
                    "time_start": _fmt_dt(b.get_time_start()),
                    "time_finish": _fmt_dt(b.get_time_finish()),
                    "token": b.get_token(),
                    "token_used": b.get_token_used(),
                    "returned": b.get_returned(),
                    "for_maintenance": b.get_for_maintenance(),
                }
            except AttributeError:
                # Fallback if anything unexpected slips through
                return {}

        bookings = [_booking_to_dict(x) for x in items]

        bookings = [b for b in bookings if any(v not in (None, "") for v in b.values())]

        print(f"[get_user_bookings] returning {len(bookings)} rows; sample={bookings[:3] if bookings else None}")

        return {"result": resp.result, "bookings": bookings}
    
    @staticmethod
    @log_call_remote("Usage")
    def get_user_waitlists(user_id) -> dict:
        
        payload = ClientPickle(
            "WAITLISTS", {"user_id": user_id}
        )

        response = send_request(payload)
        payload = response.payload
        waitlists = []
        
        if isinstance(payload, str):
            return (response.result, response.payload)
        else:
            for i in payload:
                waitlist_info = {
                    "user_id": i.get_user_id(),
                    "time_start": i.get_time_start(),
                    "time_finish": i.get_time_finish(),
                    "created_at": i.get_created_at()
                }
                waitlists.append(waitlist_info)
            
            return (response.result, waitlists)

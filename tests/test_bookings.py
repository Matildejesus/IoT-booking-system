import importlib
import pytest
from unittest.mock import patch
from datetime import date, time, datetime, timedelta
from common.database.booking import Booking
from common.database.booking_dao import BookingDAO
from common.database.room import Room
from common.database.room_dao import RoomDAO
from common.database.user_dao import UserDAO
from common.exceptions import DatabaseError
from common.network.serverPickle import ServerPickle
from common.utils.datetime_utils import DatetimeUtils
from master_pi.facades.master_facades.bookings import BookingServices as MasterBookingServices

# Accepts any arguments and returns a decorator that does nothing:
def noop_decorator(*args, **kwargs):
    def decorator(func):
        return func
    return decorator

# AGENT PI - SEARCH ROOMS TESTS
def test_agent_search_rooms_success(mocker):
    '''Test with correct inputs and send_request returns a list of rooms'''
    with patch("common.logging.remote_logger.log_call_remote", noop_decorator):
        import agent_pi.facades.booking as booking
        importlib.reload(booking)  # force decorator to be re-evaluated with patched log_call
        AgentBookingServices = booking.BookingServices

        booking_date = date.today() + timedelta(days=1)
        time_start = time(10, 0)
        time_finish = time(11, 0)

        mock_response = mocker.Mock()
        mock_response.result = "Success"
        mock_response.payload = [
            Room("50.01.02", "Available", None),
            Room("50.01.03", "Available", None)
        ]

        mocker.patch("agent_pi.facades.booking.send_request", return_value=mock_response)

        result, data = AgentBookingServices.search_rooms(booking_date, time_start, time_finish)

        assert result == "Success"
        assert isinstance(data, list)
        assert len(data) == 2
        assert all(r["status"] == "Available" for r in data)
        assert all(r["in_use_time_finish"] == None for r in data)
        assert {r["room_number"] for r in data} == {"50.01.02", "50.01.03"}

def test_agent_search_rooms_string_response(mocker):
    '''Test with correct inputs and send_request returns a string payload e.g. error message'''
    with patch("common.logging.remote_logger.log_call_remote", noop_decorator):
        from agent_pi.facades.booking import BookingServices as AgentBookingServices

        booking_date = date.today() + timedelta(days=1)
        time_start = time(10, 0)
        time_finish = time(11, 0)

        mock_response = mocker.Mock()
        mock_response.result = "Error"
        mock_response.payload = "Database error while searching rooms"

        mocker.patch("agent_pi.facades.booking.send_request", return_value=mock_response)

        result, payload = AgentBookingServices.search_rooms(booking_date, time_start, time_finish)

        assert result == "Error"
        assert payload == "Database error while searching rooms"

def test_agent_search_rooms_error_too_soon():
    '''Should return error if start time is less than or equal to 15 minutes from now'''
    with patch("common.logging.remote_logger.log_call_remote", noop_decorator):
        from agent_pi.facades.booking import BookingServices as AgentBookingServices

        booking_date = date.today()
        now = datetime.now()
        time_start = (now + timedelta(minutes=15)).time()
        time_finish = (now + timedelta(minutes=30)).time()

        result, payload = AgentBookingServices.search_rooms(booking_date, time_start, time_finish)

        assert result == "Error"
        assert payload == "Start time needs to be 15 minutes after current time."

def test_agent_search_rooms_error_too_short():
    '''Should return error if booking duration is less than 15 minutes'''
    with patch("common.logging.remote_logger.log_call_remote", noop_decorator):
        from agent_pi.facades.booking import BookingServices as AgentBookingServices

        booking_date = date.today()
        now = datetime.now()
        time_start = (now + timedelta(minutes=15.1)).time()
        time_finish = (now + timedelta(minutes=30)).time()

        result, payload = AgentBookingServices.search_rooms(booking_date, time_start, time_finish)

        assert result == "Error"
        assert payload == "Booking must be longer than 15 minutes."

# AGENT PI - MAKE BOOKING TEST
def test_agent_make_booking(mocker):
    with patch("common.logging.remote_logger.log_call_remote", noop_decorator):
        from agent_pi.facades.booking import BookingServices as AgentBookingServices
        booking_date = date.today() + timedelta(days=1)
        time_start = time(10, 0)
        time_finish = time(11, 0)
        user_id = 1234567
        room_number = "50.01.02"

        mock_response = mocker.Mock()
        mock_response.result = "Success"
        mock_response.payload = "Booking successful"

        mocker.patch("agent_pi.facades.booking.send_request", return_value=mock_response)

        result, payload = AgentBookingServices.make_booking(user_id, time_start, time_finish, room_number, booking_date)

        assert result == "Success"
        assert payload == "Booking successful"

# MASTER PI - SEARCH ROOMS TESTS
@pytest.fixture
def searchRoomsPayload():
    """Provide a default payload for Master Pi search room tests."""
    booking_date = date.today() + timedelta(days=1)
    time_start = time(10, 0)
    time_finish = time(11, 0)
    payload = {
        "time_start": datetime.combine(booking_date, time_start), 
        "time_finish": datetime.combine(booking_date, time_finish)
    }
    return payload

def test_master_search_rooms_success(mocker, searchRoomsPayload):
    "Should only return rooms with status Available"
    mock_room_list = [
        Room("50.01.02", "Available", None),
        Room("50.01.03", "Available", None),
        Room("50.01.04", "Fault", None)
    ]

    mocker.patch.object(RoomDAO, "get_rooms_booked_between", return_value=mock_room_list)

    response = MasterBookingServices.search_rooms(searchRoomsPayload)

    assert isinstance(response, ServerPickle)
    assert response.result == "Success"
    assert len(response.payload) == 2
    assert all(isinstance(r, Room) for r in response.payload)
    assert all(r.get_status() == "Available" for r in response.payload)
    assert {r.get_room_number() for r in response.payload} == {"50.01.02", "50.01.03"}

def test_master_search_rooms_no_rooms(mocker, searchRoomsPayload):
    mocker.patch.object(RoomDAO, "get_rooms_booked_between", return_value=[])

    response = MasterBookingServices.search_rooms(searchRoomsPayload)

    assert isinstance(response, ServerPickle)
    assert response.result == "Waitlist"
    assert response.payload == "No available time slots."

def test_master_search_rooms_db_error(mocker, searchRoomsPayload):
    mocker.patch.object(RoomDAO, "get_rooms_booked_between", side_effect=DatabaseError("Db error searching rooms"))

    response = MasterBookingServices.search_rooms(searchRoomsPayload)

    assert isinstance(response, ServerPickle)
    assert response.result == "Error"
    assert response.payload == "Currently unable to fetch free slots."

# MASTER PI - MAKE BOOKING TESTS
@pytest.fixture
def makeBookingsPayload():
    """Provide a default payload for Master Pi make booking tests."""
    booking_date = date.today() + timedelta(days=1)
    time_start = time(10, 0)
    time_finish = time(11, 0)
    payload = {
        "user_id": 1234567,
        "time_start": datetime.combine(booking_date, time_start), 
        "time_finish": datetime.combine(booking_date, time_finish),
        "room_number": "50.01.02",
        "booking_date": booking_date
    }
    return payload

def test_master_make_booking_success(mocker, makeBookingsPayload):
    mocker.patch.object(BookingDAO, "insert_booking")

    response = MasterBookingServices.make_booking(makeBookingsPayload)

    assert isinstance(response, ServerPickle)
    assert response.result == "Success"
    assert response.payload == "Booking added to database"

def test_master_make_booking_db_error(mocker, makeBookingsPayload):
    mocker.patch.object(BookingDAO, "insert_booking", side_effect=DatabaseError("Db error: make booking"))

    response = MasterBookingServices.make_booking(makeBookingsPayload)

    assert isinstance(response, ServerPickle)
    assert response.result == "Error"
    assert response.payload == "Currently unable to make a booking."

# MASTER PI - GET BOOKINGS FOR USER AFTER TIME TESTS
def test_get_bookings_for_user_after_time_success(mocker):
    current_datetime = DatetimeUtils.now_melb().replace(tzinfo=None)
    payload = {"user_id": 1234567, "start_time": current_datetime}

    mock_bookings = [
        Booking(1234567, "50.01.02", datetime.now(),
                datetime.now() + timedelta(minutes=30),
                datetime.now() + timedelta(minutes=60),
                99999999, "N"),
        Booking(1234567, "50.01.03", datetime.now(),
                datetime.now() + timedelta(minutes=30),
                datetime.now() + timedelta(minutes=60),
                99999999, "N")
        ]

    mocker.patch.object(BookingDAO, "get_bookings_for_user_after_time", return_value=mock_bookings)

    response = MasterBookingServices.get_bookings_for_user_after_time(payload)

    assert isinstance(response, ServerPickle)
    assert response.result == "Success"
    assert response.payload == mock_bookings
    
def test_get_bookings_for_user_after_time_error_missing_uid():
    current_datetime = DatetimeUtils.now_melb().replace(tzinfo=None)
    payload = {"start_time": current_datetime}

    response = MasterBookingServices.get_bookings_for_user_after_time(payload)

    assert isinstance(response, ServerPickle)
    assert response.result == "Error"
    assert response.payload == "Missing user_id"

def test_get_bookings_for_user_after_time_error_uid_not_int():
    current_datetime = DatetimeUtils.now_melb().replace(tzinfo=None)
    payload = {"user_id": "abcdef", "start_time": current_datetime}

    response = MasterBookingServices.get_bookings_for_user_after_time(payload)

    assert isinstance(response, ServerPickle)
    assert response.result == "Error"
    assert response.payload == "user_id must be an integer"

def test_get_bookings_for_user_after_time_error_start_time():
    payload = {"user_id": 1234567, "start_time": time(10,0)}

    response = MasterBookingServices.get_bookings_for_user_after_time(payload)

    assert isinstance(response, ServerPickle)
    assert response.result == "Error"
    assert response.payload == "start_time must be datetime"

def test_get_bookings_for_user_after_time_db_error(mocker):
    current_datetime = DatetimeUtils.now_melb().replace(tzinfo=None)
    payload = {"user_id": 1234567, "start_time": current_datetime}

    mocker.patch.object(BookingDAO, "get_bookings_for_user_after_time", 
                        side_effect=DatabaseError("Db error: 'get_bookings_for_user_after_time'"))

    response = MasterBookingServices.get_bookings_for_user_after_time(payload)

    assert isinstance(response, ServerPickle)
    assert response.result == "Error"
    assert response.payload == "Get bookings for user error"

def test_get_bookings_for_user_after_time_other_error(mocker):
    current_datetime = DatetimeUtils.now_melb().replace(tzinfo=None)
    payload = {"user_id": 1234567, "start_time": current_datetime}

    mocker.patch.object(BookingDAO, "get_bookings_for_user_after_time", 
                        side_effect=AttributeError("No db connection"))

    response = MasterBookingServices.get_bookings_for_user_after_time(payload)

    assert isinstance(response, ServerPickle)
    assert response.result == "Error"
    assert response.payload == "Unexpected error while fetching bookings"

# MASTER PI - GET BOOKINGS FOR ROOM BETWEEN TIMES TESTS
@pytest.fixture
def roomBookingsPayload():
    """Provide a default payload for Master Pi get_bookings_for_room_between_times tests."""
    start_time = datetime.now()
    end_time = start_time + timedelta(minutes=120)
    payload = {"room_number": "50.01.02", "start_time": start_time, "end_time": end_time}
    return payload

def get_bookings_for_room_between_times_success(mocker, roomBookingsPayload):
    start_time = datetime.now() + timedelta(minutes=30)
    end_time = datetime.now() + timedelta(minutes=60)
    mock_bookings = [
        Booking(1234567, "50.01.02", datetime.now(), start_time, end_time, 99999999, "N", 0),
        Booking(1234567, "50.01.03", datetime.now(), start_time, end_time, 99999999, "N", 1)
        ]
    
    mocker.patch.object(BookingDAO, "get_bookings_for_room_between_times", return_value=mock_bookings)

    mock_user = mocker.Mock()
    mock_user.get_full_name.return_value = "Bob"
    mocker.patch.object(UserDAO, "get_user_by_id", return_value=mock_user)

    response = MasterBookingServices.get_bookings_for_room_between_times(roomBookingsPayload)

    assert isinstance(response, ServerPickle)
    assert response.result == "Success"
    assert response.payload == [
        {"booking_id": 0,
         "user_id": 1234567,
         "start_time": start_time,
         "end_time": end_time,
         "name": "Bob"},
         {"booking_id": 1,
         "user_id": 1234567,
         "start_time": start_time,
         "end_time": end_time,
         "name": "Bob"}
    ]

def get_bookings_for_room_between_times_db_error(mocker, roomBookingsPayload):
    mocker.patch.object(BookingDAO, "get_bookings_for_room_between_times", 
                        side_effect=DatabaseError("Db error: 'get_bookings_for_room_between_times'"))

    response = MasterBookingServices.get_bookings_for_room_between_times(roomBookingsPayload)

    assert isinstance(response, ServerPickle)
    assert response.result == "Error"
    assert response.payload == "Database error while fetching bookings"

def get_bookings_for_room_between_times_other_error(mocker, roomBookingsPayload):
    mocker.patch.object(BookingDAO, "get_bookings_for_room_between_times", 
                        side_effect=AttributeError("No db connection"))

    response = MasterBookingServices.get_bookings_for_room_between_times(roomBookingsPayload)

    assert isinstance(response, ServerPickle)
    assert response.result == "Error"
    assert response.payload == "Error while fetching bookings"
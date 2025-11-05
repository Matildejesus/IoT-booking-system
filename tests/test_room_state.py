'''Test room state transitions'''
import pytest
from datetime import date, time, datetime, timedelta
from common.exceptions import DatabaseError
from common.database.booking import Booking
from common.database.booking_dao import BookingDAO
from common.database.room_dao import RoomDAO
from common.network.serverPickle import ServerPickle
from master_pi.facades.master_facades.room import RoomServices

# TEST RETURN ROOM
def test_return_room_success(mocker):
    mocker.patch.object(BookingDAO, "return_booking", return_value=True)

    response = RoomServices.return_room({"booking_id": 123})

    assert isinstance(response, ServerPickle)
    assert response.result == "Success"
    assert response.payload == "Room returned"

def test_return_room_error_no_booking(mocker):
    mocker.patch.object(BookingDAO, "return_booking", return_value=False)

    response = RoomServices.return_room({"booking_id": 123})

    assert isinstance(response, ServerPickle)
    assert response.result == "Error"
    assert response.payload == "Unable to return room."

def test_return_room_db_error(mocker):
    mocker.patch.object(BookingDAO, "return_booking", side_effect=DatabaseError("Db error while returning room"))

    response = RoomServices.return_room({"booking_id": 123})

    assert isinstance(response, ServerPickle)
    assert response.result == "Error"
    assert response.payload == "Currently unable to return room."

# TEST USE ROOM
def test_use_room_success(mocker):
    pass

def test_use_room_error_no_booking(mocker):
    mocker.patch.object(BookingDAO, "get_booking_by_id", return_value=None)

    response = RoomServices.use_room({"booking_id": 123})

    assert isinstance(response, ServerPickle)
    assert response.result == "Error"
    assert response.payload == "Unable to set room to 'in use'."

def test_use_room_error_room_unavailable(mocker):
    mock_booking = Booking(1234567, "50.01.02", datetime.now(),
                datetime.now() + timedelta(minutes=4),
                datetime.now() + timedelta(minutes=60),
                99999999, "N")
    mocker.patch.object(BookingDAO, "get_booking_by_id", return_value=mock_booking)
    mocker.patch.object(RoomDAO, "get_room_status", return_value="Fault")

    response = RoomServices.use_room({"booking_id": 123})

    assert isinstance(response, ServerPickle)
    assert response.result == "Error"
    assert response.payload == "Room 50.01.02 is not available."

def test_use_room_error_too_soon(mocker):
    mock_booking = Booking(1234567, "50.01.02", datetime.now(),
                datetime.now() + timedelta(minutes=30),
                datetime.now() + timedelta(minutes=60),
                99999999, "N")
    mocker.patch.object(BookingDAO, "get_booking_by_id", return_value=mock_booking)
    mocker.patch.object(RoomDAO, "get_room_status", return_value="Available")

    response = RoomServices.use_room({"booking_id": 123})

    assert isinstance(response, ServerPickle)
    assert response.result == "Error"
    assert response.payload == "Can only use room within 5 minutes of booking start time."

def test_use_room_error_already_used(mocker):
    mock_booking = Booking(1234567, "50.01.02", datetime.now(),
                datetime.now() + timedelta(minutes=4),
                datetime.now() + timedelta(minutes=60),
                99999999, "Y")
    mocker.patch.object(BookingDAO, "get_booking_by_id", return_value=mock_booking)
    mocker.patch.object(RoomDAO, "get_room_status", return_value="Available")

    response = RoomServices.use_room({"booking_id": 123})

    assert isinstance(response, ServerPickle)
    assert response.result == "Error"
    assert response.payload == "Booking token already used."

def test_use_room_multiple_errors(mocker):
    mock_booking = Booking(1234567, "50.01.02", datetime.now(),
                datetime.now() + timedelta(minutes=30),
                datetime.now() + timedelta(minutes=60),
                99999999, "Y")
    mocker.patch.object(BookingDAO, "get_booking_by_id", return_value=mock_booking)
    mocker.patch.object(RoomDAO, "get_room_status", return_value="Fault")

    response = RoomServices.use_room({"booking_id": 123})

    assert isinstance(response, ServerPickle)
    assert response.result == "Error"
    assert "Booking token already used." in response.payload
    assert "Can only use room within 5 minutes of booking start time." in response.payload
    assert "Room 50.01.02 is not available." in response.payload

def test_use_room_db_error(mocker):
    mocker.patch.object(BookingDAO, "get_booking_by_id", side_effect=DatabaseError("Db error while fetching booking"))

    response = RoomServices.use_room({"booking_id": 123})

    assert isinstance(response, ServerPickle)
    assert response.result == "Error"
    assert response.payload == "Currently unable to set room to 'in use'."

# TEST VALIDATE TOKEN
@pytest.fixture
def validateTokenPayload():
    """Provide a default payload for validate token tests."""
    payload = {
        "booking_id": 1234567, 
        "token": 99999999, "room_number": "50.01.02", 
        "time_finish": datetime.now() + timedelta(minutes=60)}
    return payload

def test_validate_token_success(mocker, validateTokenPayload):
    mocker.patch.object(BookingDAO, "update_booking_token", return_value=True)

    response = RoomServices.validate_token(validateTokenPayload)

    assert isinstance(response, ServerPickle)
    assert response.result == "Success"
    assert response.payload == "Token validated"

def test_validate_token_update_error(mocker, validateTokenPayload):
    mocker.patch.object(BookingDAO, "update_booking_token", return_value=False)

    response = RoomServices.validate_token(validateTokenPayload)

    assert isinstance(response, ServerPickle)
    assert response.result == "Error"
    assert response.payload == "Unable to validate token."

def test_validate_token_db_error(mocker, validateTokenPayload):
    mocker.patch.object(BookingDAO, "update_booking_token", side_effect=DatabaseError("Db error while fetching booking"))

    response = RoomServices.validate_token(validateTokenPayload)

    assert isinstance(response, ServerPickle)
    assert response.result == "Error"
    assert response.payload == "Currently unable to validate token."
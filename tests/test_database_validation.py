import pytest
from zoneinfo import ZoneInfo

from common.validation.room_validator import RoomValidator
from common.validation.booking_validator import BookingValidator
from common.validation.log_validator import LogValidator
from common.validation.waitlist_validator import WaitlistValidator
from common.utils.datetime_utils import DatetimeUtils

@pytest.mark.parametrize("room_number", [
    "00.00.00",
    "01.01.01",
    "55.55.55",
    "99.99.99"
])
def test_valid_room_number(room_number):
    RoomValidator.validate_room_number(room_number)

@pytest.mark.parametrize("room_number", [
    "00.00.00.00",
    "01.01",
    "5.5.5",
    "99..99..99"
])
def test_invalid_room_number_pattern(room_number):
    with pytest.raises(ValueError) as e:
        RoomValidator.validate_room_number(room_number)

    assert str(e.value) == "room_number must be 2 digits for the building, 2 digits for the floor and 2 digits for the room, with leading zeros where necessary and separated by dots"

@pytest.mark.parametrize("room_number", [
    123456,
    123.456,
    None
])
def test_invalid_room_number_type(room_number):
    with pytest.raises(TypeError) as e:
        RoomValidator.validate_room_number(room_number)

    assert str(e.value) == "room_number must be a string"

@pytest.mark.parametrize("status", [
    "Available", 
    "In Use", 
    "Maintenance", 
    "Fault"
])
def test_valid_status(status):
    RoomValidator.validate_status(status)

@pytest.mark.parametrize("status", [
    "available", 
    "In UUse", 
    "  Maintenance  ", 
    "Faulty",
    "Booked"
])
def test_invalid_status(status):
    with pytest.raises(ValueError) as e:
        RoomValidator.validate_status(status)

    assert str(e.value) == "status must be one of {'Fault', 'In Use', 'Maintenance', 'Available'}"

now_melb = DatetimeUtils.now_melb().replace(tzinfo = None) 
end_of_today = DatetimeUtils.end_of_today()

@pytest.mark.parametrize("in_use_time_finish", [
    None, 
    now_melb, 
    end_of_today
])
def test_valid_in_use_time_finish(in_use_time_finish):
    RoomValidator.validate_in_use_time_finish(in_use_time_finish)

today = DatetimeUtils.today()
melb_tz = ZoneInfo("Australia/Melbourne")

@pytest.mark.parametrize("in_use_time_finish", [
    1800,
    18.00,
    "18:00",
    today,
    melb_tz
])
def test_invalid_in_use_time_finish(in_use_time_finish):
    with pytest.raises(TypeError) as e:
        RoomValidator.validate_in_use_time_finish(in_use_time_finish)

    assert str(e.value) == "in_use_time_finish must be None or a datetime object"

@pytest.mark.parametrize("booking_id", [
    0,
    -1,
    1000,
    99999999999999999999
])
def test_valid_booking_id(booking_id):
    BookingValidator.validate_booking_id(booking_id)

@pytest.mark.parametrize("booking_id", [
    0.5,
    "1",
    None
])
def test_invalid_booking_id(booking_id):
    with pytest.raises(TypeError) as e:
        BookingValidator.validate_booking_id(booking_id)

    assert str(e.value) == "booking_id must be an integer"

@pytest.mark.parametrize("time_booked", [
    now_melb, 
    end_of_today
])
def test_valid_time_booked(time_booked):
    BookingValidator.validate_time_booked(time_booked)

@pytest.mark.parametrize("time_booked", [
    1800,
    18.00,
    "18:00",
    today,
    melb_tz,
    None
])
def test_invalid_time_booked(time_booked):
    with pytest.raises(TypeError) as e:
        BookingValidator.validate_time_booked(time_booked)

    assert str(e.value) == "time_booked must be a datetime object"

@pytest.mark.parametrize("time_start", [
    now_melb, 
    end_of_today
])
def test_valid_time_start(time_start):
    BookingValidator.validate_time_start(time_start)

@pytest.mark.parametrize("time_start", [
    1800,
    18.00,
    "18:00",
    today,
    melb_tz,
    None
])
def test_invalid_time_start(time_start):
    with pytest.raises(TypeError) as e:
        BookingValidator.validate_time_start(time_start)

    assert str(e.value) == "time_start must be a datetime object"

@pytest.mark.parametrize("time_finish", [
    now_melb, 
    end_of_today
])
def test_valid_time_finish(time_finish):
    BookingValidator.validate_time_finish(time_finish)

@pytest.mark.parametrize("time_finish", [
    1800,
    18.00,
    "18:00",
    today,
    melb_tz,
    None
])
def test_invalid_time_finish(time_finish):
    with pytest.raises(TypeError) as e:
        BookingValidator.validate_time_finish(time_finish)

    assert str(e.value) == "time_finish must be a datetime object"

# Token could be zero due to generation method (although unlikely). 
# It converts 8 random digit characters from string to int (where leading zeros will get ignored). 
# It will usually be the maximum 8 digits though.
@pytest.mark.parametrize("token", [
    0,
    1,
    8888888,
    99999999
])
def test_valid_token(token):
    BookingValidator.validate_token(token)

@pytest.mark.parametrize("token", [
    999999.99,
    "99999999",
    None
])
def test_invalid_token_type(token):
    with pytest.raises(TypeError) as e:
        BookingValidator.validate_token(token)

    assert str(e.value) == "token must be an integer"

@pytest.mark.parametrize("token", [
    100000000,
    -1,
    999999999999999999
])
def test_invalid_token_length(token):
    with pytest.raises(ValueError) as e:
        BookingValidator.validate_token(token)

    assert str(e.value) == "token must be no more than 8 digits and greater than or equal to zero"

@pytest.mark.parametrize("token_used", [
    "Y", 
    "N"
])
def test_valid_token_used(token_used):
    BookingValidator.validate_token_used(token_used)

@pytest.mark.parametrize("token_used", [
    "y", 
    "n",
    " Y ",
    " N ",
    "YES",
    "NO",
    "Used",
    True,
    False,
    0,
    1,
    None
])
def test_invalid_token_used(token_used):
    with pytest.raises(ValueError) as e:
        BookingValidator.validate_token_used(token_used)

    assert str(e.value) == "token_used must be 'Y' or 'N'"

@pytest.mark.parametrize("for_maintenance", [
    "Y", 
    "N"
])
def test_valid_for_maintenance(for_maintenance):
    BookingValidator.validate_for_maintenance(for_maintenance)

@pytest.mark.parametrize("for_maintenance", [
    "y", 
    "n",
    " Y ",
    " N ",
    "YES",
    "NO",
    "Maintenance",
    True,
    False,
    0,
    1,
    None
])
def test_invalid_for_maintenance(for_maintenance):
    with pytest.raises(ValueError) as e:
        BookingValidator.validate_for_maintenance(for_maintenance)

    assert str(e.value) == "for_maintenance must be 'Y' or 'N'"

@pytest.mark.parametrize("returned", [
    "Y", 
    "N"
])
def test_valid_returned(returned):
    BookingValidator.validate_returned(returned)

@pytest.mark.parametrize("returned", [
    "y", 
    "n",
    " Y ",
    " N ",
    "YES",
    "NO",
    "Returned",
    True,
    False,
    0,
    1,
    None
])
def test_invalid_returned(returned):
    with pytest.raises(ValueError) as e:
        BookingValidator.validate_returned(returned)

    assert str(e.value) == "returned must be 'Y' or 'N'"

@pytest.mark.parametrize("log_id", [
    0,
    -1,
    1000,
    99999999999999999999
])
def test_valid_log_id(log_id):
    LogValidator.validate_log_id(log_id)

@pytest.mark.parametrize("log_id", [
    0.5,
    "1",
    None
])
def test_invalid_log_id(log_id):
    with pytest.raises(TypeError) as e:
        LogValidator.validate_log_id(log_id)

    assert str(e.value) == "log_id must be an integer"

@pytest.mark.parametrize("day", [
    today
])
def test_valid_day(day):
    LogValidator.validate_day(day)

@pytest.mark.parametrize("day", [
    None,
    7,
    7.7,
    "Monday",
    "2025-10-18",
    "18/10/2025",
    "datetime.date(2025, 10, 18)",
    melb_tz
])
def test_invalid_day(day):
    with pytest.raises(TypeError) as e:
        LogValidator.validate_day(day)

    assert str(e.value) == "day must be a datetime date object"

@pytest.mark.parametrize("usage_or_bookings", [
    "Usage", 
    "Bookings"
])
def test_valid_usage_or_bookings(usage_or_bookings):
    LogValidator.validate_usage_or_bookings(usage_or_bookings)

@pytest.mark.parametrize("usage_or_bookings", [
    "usage", 
    "Boookings", 
    "  Usage  ", 
    "usage_or_bookings"
])
def test_invalid_usage_or_bookings(usage_or_bookings):
    with pytest.raises(ValueError) as e:
        LogValidator.validate_usage_or_bookings(usage_or_bookings)

    assert str(e.value) == "usage_or_bookings must be one of {'Usage', 'Bookings'}"

@pytest.mark.parametrize("waitlist_id", [
    0,
    -1,
    1000,
    99999999999999999999
])
def test_valid_waitlist_id(waitlist_id):
    WaitlistValidator.validate_waitlist_id(waitlist_id)

@pytest.mark.parametrize("waitlist_id", [
    0.5,
    "1",
    None
])
def test_invalid_waitlist_id(waitlist_id):
    with pytest.raises(TypeError) as e:
        WaitlistValidator.validate_waitlist_id(waitlist_id)

    assert str(e.value) == "waitlist_id must be an integer"

@pytest.mark.parametrize("created_at", [
    now_melb, 
    end_of_today
])
def test_valid_created_at(created_at):
    WaitlistValidator.validate_created_at(created_at)

@pytest.mark.parametrize("created_at", [
    1800,
    18.00,
    "18:00",
    today,
    melb_tz,
    None
])
def test_invalid_created_at(created_at):
    with pytest.raises(TypeError) as e:
        WaitlistValidator.validate_created_at(created_at)

    assert str(e.value) == "created_at must be a datetime object"














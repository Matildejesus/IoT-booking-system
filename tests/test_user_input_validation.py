# Ref: https://www.datacamp.com/tutorial/pytest-mock

import pytest
from agent_pi.facades.user import UserServices
from master_pi.facades.master_facades.registration import RegisterServices
from common.network.serverPickle import ServerPickle
from common.database.user import User
from common.database.user_dao import UserDAO

# validate email test
@pytest.mark.parametrize("email, result", [
    (" test@gmail.com ", True),
    (" steve$ggg.clo ", False),
    (" user@@mail.com ", False)
])

def test_email(email, result):
    response = UserServices._is_valid_email(email) 
    assert bool(response) == result

# validate password test
@pytest.mark.parametrize("password, result", [
    ("gj/.53$dg", False),
    ("Abc123456", True),
    ("gjgjgjgjgj33333333", False),
    ("4459", False),
    ("AAAAAAA44095", False),
    ("aaaaaa44095", False),
])

def test_password(password, result):
    response = UserServices._is_valid_password(password) 
    assert bool(response) == result

# validate userId test
@pytest.mark.parametrize("user_id, result", [
    ("1234567", 1234567),
    ("1234abc", ('Error', 'The ID must be an integer')),
    ("abcdefg", ('Error', 'The ID must be an integer')),
    ("123456789", ("Error", "The ID must be a 7 digit integer")),
    ("12345", ("Error", "The ID must be a 7 digit integer")),
    (" 1234567 ", 1234567),
])

def test_user_id(user_id, result):
    response = UserServices._is_valid_id(user_id)
    assert response == result

def test_register(mocker):
    mocker_send_request = mocker.Mock()
    mocker_send_request.return_value.result = "Success"
    mocker_send_request.return_value.payload = "User successfully created"
    mocker.patch("agent_pi.facades.user.send_request", mocker_send_request)

    result, message = UserServices.register_user("test@gmail.com", "Abcd123456", "Jane Doe", "1111111")

    assert result == "Success"
    assert message == "User successfully created"

def test_register_invalid(mocker):
    mocker_send_request = mocker.Mock()
    mocker_send_request.return_value.result = "Error"
    mocker.patch("agent_pi.facades.user.send_request", mocker_send_request)

    result, message = UserServices.register_user("test@il.cm", "Abcd3456", "Jane Doe", "1111111")
    assert result == "Error"

def test_login(mocker):
    mocker_send_request = mocker.Mock()
    mocker_send_request.return_value.result = "Success"
    mocker_send_request.return_value.payload = User(1234567, "User", "Jane Doe", "test@gmail.com", "hashed_password")
    mocker.patch("agent_pi.facades.user.send_request", mocker_send_request)

    result, message = UserServices.login_user("test@gmail.com", "Abcd123456")

    assert result == "Success"
    assert isinstance(message, User)
    assert message.get_email_address() == "test@gmail.com"
    assert message.get_full_name() == "Jane Doe"
    assert message.get_user_id() == 1234567

# Testing the validation of User object fields during instantiation is covered elsewhere.
@pytest.fixture
def temporary_user_1():
    user = User(4242424, "User", "Temp User 1", "temp@mail.com", "hashed_password")
    yield user
    UserDAO.delete_user(user.get_user_id())

@pytest.fixture
def temporary_user_2():
    user = User(4242424, "User", "Temp User 2", "temp2@mail.com", "hashed_password")
    yield user
    UserDAO.delete_user(user.get_user_id())

@pytest.fixture
def temporary_user_3():
    user = User(3232323, "User", "Temp User 3", "temp@mail.com", "hashed_password")
    yield user
    UserDAO.delete_user(user.get_user_id())

def test_master_register(temporary_user_1):
    response = RegisterServices.register_user(temporary_user_1)
    assert isinstance(response, ServerPickle)
    assert response.result == "Success"
    assert response.payload == "User successfully created"

def test_master_register_invalid_user_id_exists(temporary_user_1, temporary_user_2):
    RegisterServices.register_user(temporary_user_1)
    response = RegisterServices.register_user(temporary_user_2)
    assert isinstance(response, ServerPickle)
    assert response.result == "Error"
    assert response.payload == "User ID already exists. "

def test_master_register_invalid_email_exists(temporary_user_1, temporary_user_3):
    RegisterServices.register_user(temporary_user_1)
    response = RegisterServices.register_user(temporary_user_3)
    assert isinstance(response, ServerPickle)
    assert response.result == "Error"
    assert response.payload == "Email address already exists. "
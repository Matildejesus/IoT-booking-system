import importlib
import pytest
from unittest.mock import patch
from agent_pi.controller.routes import login_required as agent_login_required
from master_pi.controller.routes import login_required as master_login_required
from common.database.user import User
from common.database.user_dao import UserDAO
from common.network.serverPickle import ServerPickle
from common.exceptions import DatabaseError
from master_pi.facades.master_facades.registration import RegisterServices


def test_agent_login_required_no_user_in_session(mocker):
    """Decorator should redirect if user not in session."""
    # Mock Flask objects
    mock_session = {}
    mock_redirect = mocker.MagicMock(name="redirect")
    mock_url_for = mocker.MagicMock(name="url_for", return_value="/")

    mocker.patch("agent_pi.controller.routes.session", mock_session)
    mocker.patch("agent_pi.controller.routes.redirect", mock_redirect)
    mocker.patch("agent_pi.controller.routes.url_for", mock_url_for)

    # Dummy function to decorate
    dummy_route_func = mocker.MagicMock(name="dummy_route_func")
    # Decorate it
    wrapped = agent_login_required(dummy_route_func)

    # Call
    result = wrapped()

    # Checks
    mock_url_for.assert_called_once_with("agent.login")
    mock_redirect.assert_called_once_with("/")
    dummy_route_func.assert_not_called() # The decorated dummy function should NOT be called
    assert result == mock_redirect.return_value

def test_agent_login_required_user_in_session(mocker):
    """Decorator should call the wrapped function if user is in session."""
    mock_session = {"user": {"user_id": 1}}
    mock_redirect = mocker.MagicMock(name="redirect")
    mock_url_for = mocker.MagicMock(name="url_for")

    mocker.patch("agent_pi.controller.routes.session", mock_session)
    mocker.patch("agent_pi.controller.routes.redirect", mock_redirect)
    mocker.patch("agent_pi.controller.routes.url_for", mock_url_for)

    # Dummy function to decorate
    dummy_route_func = mocker.MagicMock(name="dummy_route_func", return_value="return render_template")
    # Decorate it
    wrapped = agent_login_required(dummy_route_func)

    # Call
    result = wrapped()

    # Checks
    dummy_route_func.assert_called_once()  # The decorated dummy function should run
    mock_redirect.assert_not_called()  # check no redirect
    mock_url_for.assert_not_called()
    assert result == "return render_template"

def test_master_login_required_no_user_in_session(mocker):
    """Decorator should redirect if username not in session."""
    # Mock Flask objects
    mock_session = {}
    mock_redirect = mocker.MagicMock(name="redirect")
    mock_url_for = mocker.MagicMock(name="url_for", return_value="/")

    mocker.patch("master_pi.controller.routes.session", mock_session)
    mocker.patch("master_pi.controller.routes.redirect", mock_redirect)
    mocker.patch("master_pi.controller.routes.url_for", mock_url_for)

    # Dummy function to decorate
    dummy_route_func = mocker.MagicMock(name="dummy_route_func")
    # Decorate it
    wrapped = master_login_required(dummy_route_func)

    # Call
    result = wrapped()

    # Checks
    mock_url_for.assert_called_once_with("master.login")
    mock_redirect.assert_called_once_with("/")
    dummy_route_func.assert_not_called() # The decorated dummy function should NOT be called
    assert result == mock_redirect.return_value

def test_master_login_required_user_in_session(mocker):
    """Decorator should call the wrapped function if username is in session."""
    mock_session = {"username": "BobMorris"}
    mock_redirect = mocker.MagicMock(name="redirect")
    mock_url_for = mocker.MagicMock(name="url_for")

    mocker.patch("master_pi.controller.routes.session", mock_session)
    mocker.patch("master_pi.controller.routes.redirect", mock_redirect)
    mocker.patch("master_pi.controller.routes.url_for", mock_url_for)

    # Dummy function to decorate
    dummy_route_func = mocker.MagicMock(name="dummy_route_func", return_value="return render_template")
    # Decorate it
    wrapped = master_login_required(dummy_route_func)

    # Call
    result = wrapped()

    # Checks
    dummy_route_func.assert_called_once()  # The decorated dummy function should run
    mock_redirect.assert_not_called()  # check no redirect
    mock_url_for.assert_not_called()
    assert result == "return render_template"

# Accepts any arguments and returns a decorator that does nothing:
def noop_decorator(*args, **kwargs):
    def decorator(func):
        return func
    return decorator

def test_login_admin_success(mocker):
    with patch("common.logging.local_logger.log_call_local", noop_decorator):
        import master_pi.facades.admin_facades.admin_user as admin_user
        importlib.reload(admin_user)  # force decorator to be re-evaluated with patched log_call_local
        AdminUser = admin_user.AdminUser
        
        dummy_user = User(1234567, "Admin", "Bob Morris", "bob@mail.com", "hashed_pwd")
        mocker.patch.object(UserDAO, "get_user_by_email", return_value=dummy_user)
        mocker.patch("master_pi.facades.admin_facades.admin_user.is_correct", return_value=True)

        response = AdminUser.login_admin("bob@mail.com", "hashed_pwd")

        assert isinstance(response, ServerPickle)
        assert response.result == "Success"
        assert response.payload == dummy_user

def test_login_admin_error_wrong_username(mocker):
    with patch("common.logging.local_logger.log_call_local", noop_decorator):
        import master_pi.facades.admin_facades.admin_user as admin_user
        importlib.reload(admin_user)  # force decorator to be re-evaluated with patched log_call_local
        AdminUser = admin_user.AdminUser
        
        mocker.patch.object(UserDAO, "get_user_by_email", return_value=None)

        response = AdminUser.login_admin("bob@mail.com", "hashed_pwd")

        assert isinstance(response, ServerPickle)
        assert response.result == "Error"
        assert response.payload == "Wrong password or username"

def test_login_admin_error_not_admin(mocker):
    with patch("common.logging.local_logger.log_call_local", noop_decorator):
        import master_pi.facades.admin_facades.admin_user as admin_user
        importlib.reload(admin_user)  # force decorator to be re-evaluated with patched log_call_local
        AdminUser = admin_user.AdminUser
        
        dummy_user = User(1234567, "User", "Bob Morris", "bob@mail.com", "hashed_pwd")
        mocker.patch.object(UserDAO, "get_user_by_email", return_value=dummy_user)

        response = AdminUser.login_admin("bob@mail.com", "hashed_pwd")

        assert isinstance(response, ServerPickle)
        assert response.result == "Error"
        assert response.payload == "Wrong password or username"

def test_login_admin_error_wrong_password(mocker):
    with patch("common.logging.local_logger.log_call_local", noop_decorator):
        import master_pi.facades.admin_facades.admin_user as admin_user
        importlib.reload(admin_user)  # force decorator to be re-evaluated with patched log_call_local
        AdminUser = admin_user.AdminUser
        
        dummy_user = User(1234567, "Admin", "Bob Morris", "bob@mail.com", "hashed_pwd")
        mocker.patch.object(UserDAO, "get_user_by_email", return_value=dummy_user)
        mocker.patch("master_pi.facades.admin_facades.admin_user.is_correct", return_value=False)

        response = AdminUser.login_admin("bob@mail.com", "hashed_pwd")

        assert isinstance(response, ServerPickle)
        assert response.result == "Error"
        assert response.payload == "Wrong password or username"

def test_login_admin_db_error(mocker):
    with patch("common.logging.local_logger.log_call_local", noop_decorator):
        import master_pi.facades.admin_facades.admin_user as admin_user
        importlib.reload(admin_user)  # force decorator to be re-evaluated with patched log_call_local
        AdminUser = admin_user.AdminUser
        
        mocker.patch.object(UserDAO, "get_user_by_email", side_effect=DatabaseError("Db error fetching user"))

        response = AdminUser.login_admin("bob@mail.com", "hashed_pwd")

        assert isinstance(response, ServerPickle)
        assert response.result == "Error"
        assert response.payload == "Database error"


@pytest.fixture
def payload():
    return {"email": "bob@mail.com", "password": "bob_password"}

def test_login_user_success(mocker, payload):
    dummy_user = User(1234567, "Admin", "Bob Morris", "bob@mail.com", "bob_password")
    mocker.patch.object(UserDAO, "get_user_by_email", return_value=dummy_user)
    mocker.patch("master_pi.facades.master_facades.registration.is_correct", return_value=True)

    response = RegisterServices.login_user(payload)

    assert isinstance(response, ServerPickle)
    assert response.result == "Success"
    assert response.payload == dummy_user

def test_login_user_error_invalid_email(mocker):
    dummy_user = User(1234567, "Admin", "Bob Morris", "bob@mail.com", "bob_password")
    mocker.patch.object(UserDAO, "get_user_by_email", return_value=dummy_user)
    mocker.patch("master_pi.facades.master_facades.registration.is_correct", return_value=True)
    invalidPayload = {"email": "bob@mail@.com", "password": "bob_password"}

    response = RegisterServices.login_user(invalidPayload)

    assert isinstance(response, ServerPickle)
    assert response.result == "Error"
    assert response.payload == "Invalid email."

def test_login_user_error_user_not_found(mocker, payload):
    mocker.patch.object(UserDAO, "get_user_by_email", return_value=None)
    mocker.patch("master_pi.facades.master_facades.registration.is_correct", return_value=True)

    response = RegisterServices.login_user(payload)

    assert isinstance(response, ServerPickle)
    assert response.result == "Error"
    assert response.payload == "User not found."

def test_login_user_wrong_password(mocker, payload):
    dummy_user = User(1234567, "Admin", "Bob Morris", "bob@mail.com", "bob_password")
    mocker.patch.object(UserDAO, "get_user_by_email", return_value=dummy_user)
    mocker.patch("master_pi.facades.master_facades.registration.is_correct", return_value=False)

    response = RegisterServices.login_user(payload)

    assert isinstance(response, ServerPickle)
    assert response.result == "Error"
    assert response.payload == "Password is incorrect."

def test_login_user_db_error(mocker, payload):
    mocker.patch.object(UserDAO, "get_user_by_email", side_effect=DatabaseError("Db error fetching user"))

    response = RegisterServices.login_user(payload)

    assert isinstance(response, ServerPickle)
    assert response.result == "Error"
    assert response.payload == "Currently unable to login"
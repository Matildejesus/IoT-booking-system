import importlib
import pickle
import pytest
from unittest.mock import patch
import agent_pi.model.socket_client as AgentSocketClient
import agent_pi.model.room_socket_client as AgentSocketClientForRoomServer
from room_pi.model.socket_client import SocketClient as RoomSocketClient
from master_pi.model.socket_server import SocketServer as MasterSocketServer
from room_pi.model.socket_server import SocketServer as RoomSocketServer
from common.network.clientPickle import ClientPickle
from common.network.serverPickle import ServerPickle
from common.exceptions import SocketConnectionError
from common.database.user import User
from common.network.mqtt import MQTTClient

def test_agent_send_request_success(mocker):
    mock_socket_instance = mocker.MagicMock()

    mock_server_obj = ServerPickle("Success", {"keyA": "valueA", "keyB": "valueB"})
    mock_socket_instance.recv.return_value = pickle.dumps(mock_server_obj)

    mocker.patch("socket.socket", return_value=mock_socket_instance)

    AgentSocketClient.s = None # Make sure global socket is None

    request_obj = ClientPickle("TEST_FUNCTION", {"key1": "value1", "key2": "value2"})

    response = AgentSocketClient.send_request(request_obj)

    # Check that the data from the server is correctly unpacked in the correct format
    assert isinstance(response, ServerPickle)
    assert response.result == "Success"
    assert response.payload == {"keyA": "valueA", "keyB": "valueB"}

def test_agent_send_request_offline(mocker):
    mock_socket_instance = mocker.MagicMock()
    mock_socket_instance.connect.side_effect = OSError("Server offline")

    mocker.patch("socket.socket", return_value=mock_socket_instance)

    AgentSocketClient.s = None # Make sure global socket is None

    request_obj = ClientPickle("TEST_FUNCTION", {"key1": "value1", "key2": "value2"})

    response = AgentSocketClient.send_request(request_obj)

    # Check that client catches the error and returns OFFLINE message
    assert isinstance(response, ServerPickle)
    assert response.result == "OFFLINE"
    assert response.payload == "Master Pi is offline."

def test_agent_send_room_request_success(mocker):
    mock_socket_instance = mocker.MagicMock()

    mock_server_obj = ServerPickle("Success", {"keyA": "valueA", "keyB": "valueB"})
    mock_socket_instance.recv.return_value = pickle.dumps(mock_server_obj)

    mocker.patch("socket.socket", return_value=mock_socket_instance)

    AgentSocketClientForRoomServer.s = None # Make sure global socket is None

    request_obj = ClientPickle("TEST_FUNCTION", {"key1": "value1", "key2": "value2"})

    response = AgentSocketClientForRoomServer.send_room_request(request_obj)

    # Check that the data from the server is correctly unpacked in the correct format
    assert isinstance(response, ServerPickle)
    assert response.result == "Success"
    assert response.payload == {"keyA": "valueA", "keyB": "valueB"}

def test_agent_send_room_request_offline(mocker):
    mock_socket_instance = mocker.MagicMock()
    mock_socket_instance.connect.side_effect = OSError("Server offline")

    mocker.patch("socket.socket", return_value=mock_socket_instance)

    AgentSocketClientForRoomServer.s = None # Make sure global socket is None

    request_obj = ClientPickle("TEST_FUNCTION", {"key1": "value1", "key2": "value2"})

    response = AgentSocketClientForRoomServer.send_room_request(request_obj)

    # Check that client catches the error and returns OFFLINE message
    assert isinstance(response, ServerPickle)
    assert response.result == "OFFLINE"
    assert response.payload == "Room Pi is offline."

def test_room_send_request_success(mocker):
    mock_socket_instance = mocker.MagicMock()

    mock_server_obj = ServerPickle("Success", {"keyA": "valueA", "keyB": "valueB"})
    mock_socket_instance.recv.return_value = pickle.dumps(mock_server_obj)

    mocker.patch("socket.socket", return_value=mock_socket_instance)

    client = RoomSocketClient()
    client.sock = mock_socket_instance # simulate that the socket is already connected

    request_obj = ClientPickle("TEST_FUNCTION", {"key1": "value1", "key2": "value2"})

    response = client.send_request(request_obj)

    # Check that the data from the server is correctly unpacked in the correct format
    assert isinstance(response, ServerPickle)
    assert response.result == "Success"
    assert response.payload == {"keyA": "valueA", "keyB": "valueB"}

def test_room_send_request_offline(mocker):
    mock_socket_instance = mocker.MagicMock()
    mock_socket_instance.sendall.side_effect = OSError("Server offline")

    mocker.patch("socket.socket", return_value=mock_socket_instance)

    client = RoomSocketClient()
    client.sock = mock_socket_instance

    request_obj = ClientPickle("TEST_FUNCTION", {"key1": "value1", "key2": "value2"})

    # Check that client catches the error and raises a SocketConnectionError exception
    with pytest.raises(SocketConnectionError, match="Socket communication error"):
        client.send_request(request_obj)

@pytest.fixture
def mock_conn(mocker):
    """Creates a mock socket connection."""
    conn = mocker.Mock()
    conn.recv = mocker.Mock()
    conn.sendall = mocker.Mock()
    conn.close = mocker.Mock()
    return conn

def test_master_handle_client_success(mocker, mock_conn):
    mocker.patch("socket.socket")
    server = MasterSocketServer()

    # Mock route_request to return a response
    mock_response = ServerPickle("Success", {"keyA": "valueA", "keyB": "valueB"})
    mocker.patch.object(server, "route_request", return_value=mock_response)

    mock_request = ClientPickle("LOGIN", User(1234567, "User", "Jane Doe", "test@gmail.com", "hashed_password"))
    pickled_request = pickle.dumps(mock_request)

    # Make conn.recv return our fake request once, then empty to break loop
    mock_conn.recv.side_effect = [pickled_request, b""]  # end loop when empty bytes

    # Test handle_client
    server.handle_client(mock_conn, ("127.0.0.1", 12345))

    # Check the request deserialized correctly and called route_request with correct object
    server.route_request.assert_called_once()
    called_arg = server.route_request.call_args[0][0]
    assert called_arg.function == "LOGIN"
    assert isinstance(called_arg.payload, User)
    assert called_arg.payload.get_user_id() == 1234567

    # Check the correct response was serialized and sent
    pickled_response = pickle.dumps(mock_response)
    mock_conn.sendall.assert_called_once_with(pickled_response)

    # Check connection closed
    mock_conn.close.assert_called_once()

def test_master_handle_client_unknown_function(mocker, mock_conn):
    mocker.patch("socket.socket")
    server = MasterSocketServer()

    mock_request = ClientPickle("UNKNOWN_FUNCTION", "Random string")
    pickled_request = pickle.dumps(mock_request)

    # Make conn.recv return our fake request once, then empty to break loop
    mock_conn.recv.side_effect = [pickled_request, b""]  # end loop when empty bytes

    # Test handle_client
    server.handle_client(mock_conn, ("127.0.0.1", 12345))

    # Check the correct response was serialized and sent
    sent_data = mock_conn.sendall.call_args[0][0]
    unpickled_sent_data = pickle.loads(sent_data)
    assert isinstance(unpickled_sent_data, ServerPickle)
    assert unpickled_sent_data.result == "Error"
    assert unpickled_sent_data.payload == "Unknown command: UNKNOWN_FUNCTION"

    # Check connection closed
    mock_conn.close.assert_called_once()

def test_room_handle_client_success(mocker, mock_conn):
    mocker.patch("socket.socket")
    server = RoomSocketServer()

    # Mock route_request to return a response
    mock_response = ServerPickle("Success", "Room returned")
    mocker.patch.object(server, "route_request", return_value=mock_response)

    mock_request = ClientPickle("RETURN_ROOM", "10.11.30")
    pickled_request = pickle.dumps(mock_request)

    # Make conn.recv return our fake request once, then empty to break loop
    mock_conn.recv.side_effect = [pickled_request, b""]  # end loop when empty bytes

    # Test handle_client
    server.handle_client(mock_conn, ("127.0.0.1", 12345))

    # Check the request deserialized correctly and called route_request with correct object
    server.route_request.assert_called_once()
    called_arg = server.route_request.call_args[0][0]
    assert called_arg.function == "RETURN_ROOM"
    assert called_arg.payload == "10.11.30"

    # Check the correct response was serialized and sent
    pickled_response = pickle.dumps(mock_response)
    mock_conn.sendall.assert_called_once_with(pickled_response)

    # Check connection closed
    mock_conn.close.assert_called_once()

def test_room_handle_client_unknown_function(mocker, mock_conn):
    mocker.patch("socket.socket")
    server = RoomSocketServer()

    mock_request = ClientPickle("UNKNOWN_FUNCTION", "Random string")
    pickled_request = pickle.dumps(mock_request)

    # Make conn.recv return our fake request once, then empty to break loop
    mock_conn.recv.side_effect = [pickled_request, b""]  # end loop when empty bytes

    # Test handle_client
    server.handle_client(mock_conn, ("127.0.0.1", 12345))

    # Check the correct response was serialized and sent
    sent_data = mock_conn.sendall.call_args[0][0]
    unpickled_sent_data = pickle.loads(sent_data)
    assert isinstance(unpickled_sent_data, ServerPickle)
    assert unpickled_sent_data.result == "Error"
    assert unpickled_sent_data.payload == "Unknown function: UNKNOWN_FUNCTION"

    # Check connection closed
    mock_conn.close.assert_called_once()


@pytest.fixture
def mock_paho_client(mocker):
    mock_client_class = mocker.patch("common.network.mqtt.paho.Client")
    mock_client_instance = mocker.MagicMock()
    mock_client_class.return_value = mock_client_instance
    return mock_client_instance

def test_mqtt_publish(mock_paho_client):
    MQTTClient._instance = None
    mqtt_client = MQTTClient()

    topic = "Security"
    payload = "Room fault alert"

    mqtt_client.publish(topic, payload, qos=0, retain=False)

    mock_paho_client.publish.assert_called_once_with(topic, payload, 0, False)

def test_mqtt_subscribe(mock_paho_client):
    MQTTClient._instance = None
    mqtt_client = MQTTClient()

    topic = "Security"
    mqtt_client.subscribe(topic, qos=0)

    mock_paho_client.subscribe.assert_called_once_with(topic, 0)
    assert topic in mqtt_client.subscribed_topics

@pytest.fixture
def mock_msg():
    """Simulate an MQTT message object."""
    class Msg:
        def __init__(self, topic, payload):
            self.topic = topic
            self.payload = payload.encode()
    return Msg

# Accepts any arguments and returns a decorator that does nothing:
def noop_decorator(*args, **kwargs):
    def decorator(func):
        return func
    return decorator

def test_mqtt_handle_message_room_fault(mocker, mock_msg):
    with patch("common.logging.remote_logger.log_call_remote", noop_decorator):
        import agent_pi.facades.mqtt as mqtt
        importlib.reload(mqtt)  # force decorator to be re-evaluated with patched log_call
        MqttServices = mqtt.MqttServices

        mock_security_services_call = mocker.patch("agent_pi.facades.mqtt.SecurityServices.handleRoomFaultAlert")
        mock_alert_handler = mocker.Mock()
        MqttServices.set_alert_handler(mock_alert_handler)

        msg = mock_msg("room_status/50.01.02", "Fault")

        MqttServices.handle_message(None, None, msg)

        mock_alert_handler.assert_called_once()
        call_arg = mock_alert_handler.call_args[0][0]
        assert "Alert: 50.01.02 reported FAULT!" in call_arg
        mock_security_services_call.assert_called_once()

def test_mqtt_handle_message_unknown_topic(mocker, mock_msg):
    with patch("common.logging.remote_logger.log_call_remote", noop_decorator):
        from agent_pi.facades.mqtt import MqttServices

        mock_security_services_call = mocker.patch("agent_pi.facades.mqtt.SecurityServices.handleRoomFaultAlert")
        msg = mock_msg("Random topic", "Fault")

        MqttServices.handle_message(None, None, msg)

        mock_security_services_call.assert_not_called()

def test_mqtt_handle_message_unknown_payload(mocker, mock_msg):
    with patch("common.logging.remote_logger.log_call_remote", noop_decorator):
        from agent_pi.facades.mqtt import MqttServices

        mock_security_services_call = mocker.patch("agent_pi.facades.mqtt.SecurityServices.handleRoomFaultAlert")
        msg = mock_msg("room_status/50.01.02", "Dangerous person on the loose")

        MqttServices.handle_message(None, None, msg)

        mock_security_services_call.assert_not_called()
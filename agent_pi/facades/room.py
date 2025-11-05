from common.network.clientPickle import ClientPickle
from agent_pi.model.room_socket_client import send_room_request
from datetime import datetime
from agent_pi.model.socket_client import send_request
from common.logging.remote_logger import log_call_remote

class RoomServices:

    @staticmethod
    @log_call_remote("Bookings")
    def send_use_room(
        booking_id: int,
        token: int,
        room_number: str,
        time_finish: datetime
    ) -> tuple[bool, str]:
        
        payload = ClientPickle(
            "USE_ROOM", {"booking_id": booking_id, "room_number": room_number, "token": token, "time_finish": time_finish}
        )

        response = send_room_request(payload)
        return (response.result, response.payload)
    
    @staticmethod
    @log_call_remote("Bookings")
    def send_return_room(
        booking_id: int
    ) -> tuple[bool, str]:
        
        payload = ClientPickle(
            "RETURN_ROOM", {"booking_id": booking_id}
        )

        response = send_request(payload)
        return (response.result, response.payload)
    


    @staticmethod
    @log_call_remote("Usage")
    def update_room_status(room_number: str, new_status: str) -> tuple[str, str]:
        """
        This is used to request the backend to update the status of the room
        """
        payload = ClientPickle(
            "ROOM_STATUS",  
            {"room_number": room_number, "new_status": new_status}
        )
        response = send_request(payload)
        return (response.result, response.payload)

    @staticmethod
    @log_call_remote("Usage")
    def get_all_rooms() -> tuple[str, list[dict] | str]:
        """
        This is used to retrieve all rooms and their statuses to displayed for the security dashboard
        """
        payload = ClientPickle("GET_ALL_ROOMS", {})
        response = send_request(payload)
        data = response.payload

        # Handle situations when payload is a string
        if isinstance(data, str):
            return (response.result, data)

        rooms: list[dict] = []

        # Extracting and normalizing room attributes from the responses
        for r in (data or []):
          
            rn = r.get_room_number() if hasattr(r, "get_room_number") else getattr(r, "room_number", None)
            st = r.get_status() if hasattr(r, "get_status") else getattr(r, "status", None)
            end = r.get_in_use_time_finish() if hasattr(r, "get_in_use_time_finish") else getattr(r, "in_use_time_finish", None)

            #Adding room info and forming a standardized list
            rooms.append({
                "room_number": rn,
                "status": st,
                "in_use_time_finish": end,
            })

        return (response.result, rooms)
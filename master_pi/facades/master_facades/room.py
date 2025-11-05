from common.network.serverPickle import ServerPickle
from common.database.room_dao import RoomDAO
from common.exceptions import DatabaseError
from common.database.booking_dao import BookingDAO
from datetime import datetime, timedelta

class RoomServices:
    """
    Facade to handle 
        - Change room status
        - Use room
        - Return room
        - Get list of all rooms
    """

    @staticmethod
    def return_room(payload) -> ServerPickle:
        try:
            error_message = ""
            booking_id = payload.get("booking_id")

            result = BookingDAO.return_booking(booking_id)
            if not result:
                error_message += "Unable to return room."

            if error_message == "":
                return ServerPickle("Success", "Room returned")
            return ServerPickle("Error", error_message)
        except DatabaseError:
            return ServerPickle("Error", "Currently unable to return room.")

    @staticmethod
    def use_room(payload) -> ServerPickle:
        print("IN USE ROOM NOW")
        try: 
            print("TRYING USE ROOM NOW")
            booking_id = payload.get("booking_id")
            error_message = ""
            status = ""
            room_number = ""

            result = BookingDAO.get_booking_by_id(booking_id)
            if not result:
                return ServerPickle("Error", "Unable to set room to 'in use'.")
            else:
                room_number = result.get_room_number()
                status = RoomDAO.get_room_status(room_number)

            if status != "Available":
                error_message += f"Room {room_number} is not available."

            if result.get_time_start() - datetime.now() > timedelta(minutes=5):
                error_message += "Can only use room within 5 minutes of booking start time."

            if result.get_token_used() == "Y":
                error_message += "Booking token already used."
            if error_message == "":
                return ServerPickle("Success", result.get_token())
    
            return ServerPickle("Error", error_message)
        except DatabaseError:
            return ServerPickle("Error", "Currently unable to set room to 'in use'.")
        
    @staticmethod
    def validate_token(payload) -> ServerPickle:
        try:
            error_message = ""
            booking_id = payload.get("booking_id")
            token = payload.get("token")
            room_number = payload.get("room_number")
            time_finish = payload.get("time_finish")
            
            print(f"Payload in validate_token: {payload}")
            result = BookingDAO.update_booking_token(booking_id, token, room_number, time_finish)
            if not result:
                error_message += "Unable to validate token."

            if error_message == "":
                return ServerPickle("Success", "Token validated")
            return ServerPickle("Error", error_message)
        except DatabaseError:
            return ServerPickle("Error", "Currently unable to validate token.")


    @staticmethod
    def get_all_rooms() -> ServerPickle:
        """Fetch a list of all rooms from the database"""
        try:
            room_list = RoomDAO.get_all_rooms()
            return ServerPickle("Success", room_list)
        except DatabaseError:
            return ServerPickle("Error", "Unable to retrieve room information")
    


    
    @staticmethod
    def room_status(payload) -> ServerPickle:
        """
        This updates room status as requested. It validates the input, checks the 
        current states and makes the update to the current status
        and handles bookings accordingly
        """
        try:
            room_number = (payload or {}).get("room_number")
            raw_status = (payload or {}).get("new_status") or (payload or {}).get("status")

            if not room_number or not raw_status:
                return ServerPickle("Error", "Missing room_number or status")

            canon = {
                "available": "Available",
                "in use": "In Use",
                "maintenance": "Maintenance",
                "fault": "Fault",
            }
            target_status = canon.get(str(raw_status).strip().lower())
            if not target_status:
                return ServerPickle("Error", f"Unsupported status: {raw_status!r}")
            
            # Getting the room record
            room = RoomDAO.get_room_by_number(room_number)
            if not room:
                return ServerPickle("Error", f"Room not found: {room_number}")
           
            #Checking redundant updates
            current = (room.get_status() or "").strip()
            current_clean = current.lower()
            target_clean = target_status.lower()
            if target_clean == current_clean:
                return ServerPickle("Error", "Target status equals current status; no update")
            
            #Identifying allowed status changes
            finish = room.get_in_use_time_finish()  

      
            allow_set = {"available", "fault", "maintenance"}
            cond_allowed_states = current_clean in allow_set
            cond_in_use_staff = (current_clean == "in use" and finish is None)
            cond_in_use_user = (current_clean == "in use" and finish is not None)

       
            if cond_allowed_states or cond_in_use_staff:
                if hasattr(room, "set_status"):
                    room.set_status(target_status)
                else:
                    
                    pass
                RoomDAO.update_room(room)
                return ServerPickle("Success", "Room status updated.")

            # Handle active booking cases
            if cond_in_use_user:
                from datetime import timedelta

                window_start = finish - timedelta(minutes=2)
                window_end   = finish + timedelta(minutes=2)

                try:
                    booking_objs = BookingDAO.get_bookings_for_room_between_times(
                        room_number, window_start, window_end
                    )
                except Exception as e:
                    return ServerPickle("Error", f"Failed to search bookings for room: {e}")

                active = None
                for b in (booking_objs or []):
                    b_finish = b.get_time_finish() if hasattr(b, "get_time_finish") else getattr(b, "time_finish", None)
                    if b_finish == finish:
                        active = b
                        break

                if not active:
                    return ServerPickle("Error", "Active booking not found; cannot update status.")
                # Cancel booking
                bid = active.get_booking_id() if hasattr(active, "get_booking_id") else getattr(active, "booking_id", None)
                if not bid:
                    return ServerPickle("Error", "Invalid booking to cancel.")

                BookingDAO.delete_booking(int(bid))

                if hasattr(room, "set_in_use_time_finish"):
                    room.set_in_use_time_finish(None)
                if hasattr(room, "set_status"):
                    room.set_status(target_status)
                RoomDAO.update_room(room)
                return ServerPickle("Success", "Booking canceled and room status updated.")

    
            reason = "blocked"
            if current_clean == "in use" and finish is not None:
                reason = "in use by booking (finish not NULL)"
            return ServerPickle("Error", f"Not updating: {reason}")

        except DatabaseError as e:
            return ServerPickle("Error", f"Database error: {e}")
        except Exception as e:
            return ServerPickle("Error", f"Unexpected error: {e}")
        



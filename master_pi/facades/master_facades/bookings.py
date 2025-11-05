# Generate random token etc
from common.network.serverPickle import ServerPickle
from common.database.room_dao import RoomDAO
from common.exceptions import DatabaseError
from datetime import datetime
from common.database.booking import Booking
from common.database.booking_dao import BookingDAO
from common.database.waitlist_dao import WaitlistDAO
from common.database.user_dao import UserDAO
from master_pi.model.token_generator import TokenGenerator
from common.network.mqtt import MQTTClient
from datetime import datetime, timedelta
import json

class BookingServices:
    """
    Facade to handle 
        - Search available rooms
        - Make new bookings
        - List all bookings
    """

    @staticmethod
    def search_rooms(payload) -> ServerPickle:
        # search for available rooms in database
        try: 
            time_start = payload.get("time_start")
            time_finish = payload.get("time_finish")
            error_message = ""

            # if time_start.hour in [16] and time_start.minute in [00] and time_finish.hour in [18] and time_finish.minute in [00]:
            #     return ServerPickle("Waitlist", "No rooms available.")
            
            room_list = RoomDAO.get_rooms_booked_between(time_start, time_finish, True)

            # Don't display rooms that are in maintenance/in fault
            room_list = [r for r in (room_list or []) if getattr(r, "get_status", lambda: None)() not in ("Maintenance", "Fault")]


            if not room_list:
                error_message += "No available time slots."

            if error_message == "":
                return ServerPickle("Success", room_list)
    
            return ServerPickle("Waitlist", error_message)
        except DatabaseError:
            return ServerPickle("Error", "Currently unable to fetch free slots.")

    @staticmethod
    def make_booking(payload) -> ServerPickle:
        try:
            user_id = payload.get("user_id")
            room_number = payload.get("room_number")
            time_start = payload.get("time_start")
            time_finish = payload.get("time_finish")
            
            new_booking = Booking(
                user_id=user_id,
                room_number=room_number,
                time_booked=datetime.now(),
                time_start=time_start,
                time_finish=time_finish,
                token= TokenGenerator.generate_token(),
                token_used="N",
                for_maintenance="N",
            )
            
            BookingDAO.insert_booking(new_booking)

            WaitlistDAO.delete_waitlist(user_id, time_start, time_finish)

            return ServerPickle("Success", "Booking added to database")
        except DatabaseError:
            return ServerPickle("Error", "Currently unable to make a booking.")


    @staticmethod
    def get_bookings_for_user_after_time(payload) -> ServerPickle:
        """
        Return future bookings for a certain user.

        """
        try:

            if not isinstance(payload, dict) or "user_id" not in payload:
                return ServerPickle("Error", "Missing user_id")

            try:
                user_id = int(payload["user_id"])
            except (TypeError, ValueError):
                return ServerPickle("Error", "user_id must be an integer")
            
            if not isinstance(payload["start_time"], datetime):
                return ServerPickle("Error", "start_time must be datetime")

            # Calling BookingDAO
            bookings = BookingDAO.get_bookings_for_user_after_time(user_id, payload["start_time"])

            # Return the Booking objects 
            return ServerPickle("Success", bookings)

        except DatabaseError as e:
            print("[return_bookings] Database error:", e)
            return ServerPickle("Error", "Get bookings for user error")
        except Exception as e:
            print("[return_bookings] Unexpected error:", e)
            return ServerPickle("Error", "Unexpected error while fetching bookings")

    @staticmethod
    def get_bookings_for_room_between_times(payload) -> ServerPickle:
        """Get bookings for a specified room between two datetimes"""
        try:
            booking_objs = BookingDAO.get_bookings_for_room_between_times(
                payload.get("room_number"),
                payload.get("start_time"),
                payload.get("end_time")
            )

            bookings = []

            for b in booking_objs:
                # Create a dictionary for every booking record
                booking = {}
                booking["booking_id"] = b.get_booking_id()
                booking["user_id"] = b.get_user_id()
                booking["start_time"] = b.get_time_start()
                booking["end_time"] = b.get_time_finish()
                booking["name"] = (UserDAO.get_user_by_id(b.get_user_id())).get_full_name()
                bookings.append(booking)

            return ServerPickle("Success", bookings)
        except DatabaseError as e:
            return ServerPickle("Error", "Database error while fetching bookings")
        except Exception as e:
            return ServerPickle("Error", "Error while fetching bookings")
        
    

    @staticmethod
    def cancel_booking(payload) -> ServerPickle:
        """
        Cancel a booking given the booking ID. Extract the booking id in the payload,
        validate it and call BookingDao to delete the booking and return a ServicePickle Object
        """
        try:
            booking_id = payload.get("booking_id")
            booking = BookingDAO.get_booking_by_id(int(booking_id))
            if not booking: 
                return ServerPickle("Error", "No booking of this id")
            if not booking_id:
                return ServerPickle("Error", "Missing booking_id")
            
            #Calling BookingDao to delete
            BookingDAO.delete_booking(int(booking_id))
            
            waitlists = WaitlistDAO.get_waitlists_for_time(booking.get_time_start(), booking.get_time_finish(),  booking.get_room_number())
            if waitlists:
                for waitlist in waitlists:
                    new_time_start = None
                    if booking.get_time_start() == waitlist.get_time_start() and (booking.get_time_start() - datetime.now()) <= timedelta(minutes=10):
                        new_time_start = booking.get_time_start() + timedelta(minutes=15)

                    start = booking.get_time_start()
                    finish = booking.get_time_finish()
                    payload = {
                        "room_number": booking.get_room_number(),
                        "time_start":  booking.get_time_start().isoformat(),
                        "time_finish": booking.get_time_finish().isoformat(),
                        "user_id": waitlist.get_user_id(),
                        "new_time_start": new_time_start.isoformat() if new_time_start else None
                    }
                    print(f"PAYLOAD: {payload}")
                    MQTTClient().publish(f"Waitlist|{start.strftime('%Y-%m-%d %H:%M:%S')}|{finish.strftime('%Y-%m-%d %H:%M:%S')}", json.dumps(payload), qos=1, retain=True)


            return ServerPickle("Success", f"Booking {booking_id} canceled successfully.")
        except Exception as e:
            print("[cancel_booking] Error:", e)
            return ServerPickle("Error", f"Failed to cancel booking: {e}")

    @staticmethod
    def get_cancel_notifications(payload) -> ServerPickle:
        """
        Obtaining any booking cancellation messages that are there for a specific user id
        Extract user_id from the payload, and retrieve any existing notifications and return 
        a ServicePickle object.
        """
        try:
            user_id = int(payload.get("user_id"))
            # Using BookingDao to get the delete notifications
            rows = BookingDAO.get_delete_notifications_for_user(user_id)
            return ServerPickle("Success", rows)
        except Exception as e:
            print("[get_cancel_notifications] Error:", e)
            return ServerPickle("Error", "Failed to fetch notifications")

    @staticmethod
    def ack_cancel_notification(payload) -> ServerPickle:
        """
        Acknowledgement by the user that they saw the booking cancellation notice

        Obtain notification id from the payload, call the appropriate DAO and remove the record of the
        notification from its table and return a ServicePickle object.
        """
        try:
            notice_id = int(payload.get("id"))
            # Using BookingDao to clear/acknowledge the delete notifications
            BookingDAO.ack_delete_notification(notice_id)
            return ServerPickle("Success", "Acknowledged")
        except Exception as e:
            print("[ack_cancel_notification] Error:", e)
            return ServerPickle("Error", "Failed to acknowledge")

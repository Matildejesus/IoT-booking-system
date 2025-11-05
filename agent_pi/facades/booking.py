from agent_pi.model.socket_client import send_request
from common.network.clientPickle import ClientPickle
from common.logging.remote_logger import log_call_remote
from datetime import date, time, datetime
import time
from common.network.mqtt import MQTTClient
import json

WAITLIST_ALERTS = []

try:
    from sense_hat import SenseHat
except Exception as e:
    print("sensehat import exception: ", e)

class BookingServices:
    """
    Facade to search for bookings and make new bookings
    """

    @staticmethod
    @log_call_remote("Usage")
    def search_rooms(
        booking_date: date, time_start: time, time_finish: time
    ) -> tuple[bool, str]:

        # merge date and time
        start = datetime.combine(booking_date, time_start)
        finish = datetime.combine(booking_date, time_finish)
        
        if booking_date == date.today():
            if (start - datetime.now()).total_seconds() < 900: 
                return ("Error", "Start time needs to be 15 minutes after current time.")
            
        if (finish - start).total_seconds() < 900:
            return ("Error", "Booking must be longer than 15 minutes.")

        payload = ClientPickle(
            "SEARCH_ROOMS", {"time_start": start, "time_finish": finish}
        )
        response = send_request(payload)
        payload = response.payload
        room_list = []

        if isinstance(payload, str):
            return (response.result, payload)
        else:
            for i in payload:
                room_info = {
                    "room_number": i.get_room_number(),
                    "status": i.get_status(),
                    "in_use_time_finish": i.get_in_use_time_finish()
                }
                room_list.append(room_info)

            return (response.result, room_list)
        
    
    @staticmethod
    @log_call_remote("Bookings")
    def make_booking(
        user_id: int, time_start: time, time_finish: time, room_number: str, booking_date: date
    ) -> tuple[bool, str]:
        start = datetime.combine(booking_date, time_start)
        finish = datetime.combine(booking_date, time_finish)

        payload = ClientPickle(
            "MAKE_BOOKING", {"user_id": user_id, "room_number": room_number, "time_start": start, "time_finish": finish}
        )
        response = send_request(payload)
        return (response.result, response.payload)


    @staticmethod
    @log_call_remote("Bookings")
    def make_booking_raw(
        user_id: int, time_start: datetime, time_finish: datetime, room_number: str
    ) -> tuple[bool, str]:
        payload = ClientPickle(
            "MAKE_BOOKING", {"user_id": user_id, "room_number": room_number, "time_start": time_start, "time_finish": time_finish}
        )
        response = send_request(payload)
        return (response.result, response.payload)

    @staticmethod
    @log_call_remote("Bookings")
    def use_room(
        booking_id: int
    ) -> tuple[bool, str]:
        
        payload = ClientPickle(
            "USE_ROOM", {"booking_id": booking_id}
        )
        response = send_request(payload)
        return (response.result, response.payload)
    

    @staticmethod
    @log_call_remote("Usage")
    def make_waitlist(
        user_id: int, time_start: time, time_finish: time, booking_date: date
    ) -> tuple[bool, str]:
        
        start = datetime.combine(booking_date, time_start)
        finish = datetime.combine(booking_date, time_finish)

    
        payload = ClientPickle(
            "MAKE_WAITLIST", {"user_id": user_id, "time_start": start, "time_finish": finish}
        )
        response = send_request(payload)
        return (response.result, response.payload)
    

    @staticmethod
    @log_call_remote("Bookings")
    def cancel_booking(booking_id: int) -> tuple[str, str]:
        """
        Cancel Booking, Booking Services for agent pi
        """
        # Preparing cancellation payload
        payload = ClientPickle("CANCEL_BOOKING", {"booking_id": booking_id})
        response = send_request(payload)
        return (response.result, response.payload)
    
    
    @staticmethod
    @log_call_remote("Usage")
    def get_cancel_notifications(user_id: int) -> tuple[str, list[dict] | str]:
        """
        Get Booking cancelled notifications to display 
        """
        # Preparing payload for fetching notifications
        payload = ClientPickle("GET_CANCEL_NOTIFICATIONS", {"user_id": user_id})
        response = send_request(payload)
        return (response.result, response.payload)
    
    
    @staticmethod
    @log_call_remote("Usage")
    def ack_cancel_notification(notification_id: int) -> tuple[str, str]:
        """
        Acknoweldge the booking cancelled notification
        """
        #Preparing acknowlegdement payload
        payload = ClientPickle("ACK_CANCEL_NOTIFICATION", {"id": notification_id})
        response = send_request(payload)
        return (response.result, response.payload)
    
    @staticmethod
    def handleWaitlistAlert(user_id: int, room_number: str, time_start: datetime, time_finish: datetime, new_time_start: datetime):
        if new_time_start != None:
            time_start = new_time_start
        msg = f'Room {room_number}: availability between {time_start.strftime("%Y-%m-%d %H:%M:%S")} and {time_finish.strftime("%Y-%m-%d %H:%M:%S")}'
        payload = {
            "message": msg,
            "room_number": room_number,
            "time_start": time_start.isoformat(),
            "time_finish": time_finish.isoformat(),
            "user_id": user_id,
        }

        WAITLIST_ALERTS.append(payload)
        MQTTClient().publish(f"Waitlist|{time_start.strftime('%Y-%m-%d %H:%M:%S')}|{time_finish.strftime('%Y-%m-%d %H:%M:%S')}", json.dumps(payload), qos=1, retain=False)

        try:
            sense = SenseHat()
            sense.low_light = True
            green = (0, 255, 128)
            for i in range(3):
                sense.show_message("WAITLIST", text_colour=green, scroll_speed=0.5)
                time.sleep(0.5)

        except Exception as e:
            print("sensehat flash exception: ", e)
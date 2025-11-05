import threading
from threading import Thread
from datetime import datetime, timedelta

from common.utils.datetime_utils import DatetimeUtils
from common.network.clientPickle import ClientPickle
from common.database.room_dao import RoomDAO
from master_pi.facades.master_facades.room import RoomServices
from common.database.booking_dao import BookingDAO
from common.database.waitlist_dao import WaitlistDAO
from common.network.mqtt import MQTTClient
import json

class ScheduledTask:
    _stop_event = threading.Event()

    @staticmethod
    def perform_updates() -> None:

        # Remove Timezone info from now_melb to enable comparisons:
        now = DatetimeUtils.now_melb().replace(tzinfo = None)

        rooms_in_u = RoomDAO.get_rooms_by_status("In Use")

        # For rooms with status in use, if the in use time finish has past,
        # update to available because the user has forgotten to return room:
        for room in rooms_in_u:
            if room.get_in_use_time_finish() and\
            (now >= room.get_in_use_time_finish()):
                payload = ClientPickle("ROOM_STATUS",
                                       {"room_number": room.get_room_number(), 
                                        "new_status": "Available"}
                                    )
                RoomServices.room_status(payload)

        # For bookings which are currently supposed to be ongoing, if its been 5 minutes and
        # no one has checked in, set the status to in use, booking gets deleted

        # check if time is 5 20 35 50
        # time = the above values - 5, because all booking start times is in 15 min interval
        bookings_not_in_use = []
        now = datetime.now()
        if now.minute in (5, 20, 35, 50):
            print("YES")
            time =( now - timedelta(minutes=5)).replace(second=0, microsecond=0)
            print(f"{time}")
            bookings_not_in_use = BookingDAO.get_bookings_that_start(time)
            print(f"{bookings_not_in_use}")
            # for all bookings in the list we have to delete them
            for booking in bookings_not_in_use:
                BookingDAO.delete_booking(booking.get_booking_id())
                # alert waitlist. 
                waitlists = WaitlistDAO.get_waitlists_for_time(booking.get_time_start(), booking.get_time_finish(),  booking.get_room_number())
                if waitlists:
                    for waitlist in waitlists:
                        new_time_start = None
                        if booking.get_time_start() == waitlist.get_time_start():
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
                        print(f"{payload}")
                        MQTTClient().publish(f"Waitlist|{start.strftime('%Y-%m-%d %H:%M:%S')}|{finish.strftime('%Y-%m-%d %H:%M:%S')}", json.dumps(payload), qos=1, retain=True)



    @staticmethod
    def run_periodically() -> Thread:
        def wrapper():
            while not ScheduledTask._stop_event.is_set():
                ScheduledTask.perform_updates()
                # Sleep up to 30 seconds, but wake up early if stop is called:
                if ScheduledTask._stop_event.wait(timeout = 30):
                    break

        t = threading.Thread(target = wrapper, daemon = False)
        t.start()
        return t

    @staticmethod
    def stop() -> None:
        ScheduledTask._stop_event.set()

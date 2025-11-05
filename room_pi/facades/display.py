import xml.etree.ElementTree as ET
from common.database.room import Room
from common.network.clientPickle import ClientPickle
from common.utils.datetime_utils import DatetimeUtils
from room_pi.model.socket_client import SocketClient
from room_pi.model.sensor import Sensor

try:
    from sense_hat import SenseHat as _Sense
except Exception:
    try:
        from sense_emu import SenseHat as _Sense  # pip install sense-emu (optional)
    except Exception:
        # Last-resort stub so the app can boot
        class _Sense:
            def get_temperature(self): return None
            def get_humidity(self):    return None
            def get_pressure(self):    return None


class DisplayServices:
    """
    Facade to manage content displayed on the room pi
    - room status
    - today's upcoming bookings
    - sensehat data
    """
    _socket = SocketClient()
    _sensor = Sensor(_Sense()) 
    
    @staticmethod
    def get_all_rooms():
        """Fetch a list of all rooms from Master Pi"""
        newPayload = ClientPickle("GET_ALL_ROOMS")
        response = DisplayServices._socket.send_request(newPayload)

        return response
    
    @staticmethod
    def get_enviro_data():
        """Fetch environmental data from the Pi's Sensehat and format for display"""
        data = DisplayServices._sensor.get_all_params()
        
        formatted_data = {
            "temperature": f"{data['temperature']:.0f}" if data['temperature'] is not None else "",
            "humidity": f"{data['humidity']:.0f}" if data['humidity'] is not None else "",
            "pressure": f"{data['pressure']:.0f}" if data['pressure'] is not None else "",
        }

        return formatted_data
    
    @staticmethod
    def get_upcoming_bookings(room_number):
        """
        Get upcoming bookings for the selected room (from now until the end of the day).
        Returns:
        - a list of the upcoming bookings (empty list of no upcoming bookings)
        - current booking (None if no current booking)
        - next booking (None if no more bookings for the rest of the day)
        """

        current_datetime = DatetimeUtils.now_melb().replace(tzinfo=None)
        eod_datetime = DatetimeUtils.end_of_today().replace(tzinfo=None)
        newPayload = {"room_number": room_number, "start_time": current_datetime, "end_time": eod_datetime}
        request = ClientPickle("UPCOMING_ROOM_BOOKINGS", newPayload)

        response = DisplayServices._socket.send_request(request)

        if response.result == "Success":
            if len(response.payload) > 0:
                bookings = response.payload
                if bookings[0]["start_time"] <= current_datetime and bookings[0]["end_time"] >= current_datetime:
                    current_booking = bookings[0]
                    next_booking = bookings[1] if len(bookings) >= 2 else None
                else:
                    current_booking = None
                    next_booking = bookings[0]
                return {"upcoming_bookings": bookings, "current_booking": current_booking, "next_booking": next_booking}
            
            return {"upcoming_bookings": [], "current_booking": None, "next_booking": None}
                
        return {"upcoming_bookings": "Error", "current_booking": "Error", "next_booking": "Error"}
    
    @staticmethod
    def get_room_map(selected_room_number: str) -> str:
        """
        For room-map enhancement. 
        A dynamically updated color-coded room-map as SVG image file. 
        Reflects the current room status from the database in real time.
        """
        rooms_response = DisplayServices.get_all_rooms()

        if rooms_response.result == "Error":
            error_svg = "<svg xmlns='http://www.w3.org/2000/svg' width='400' height='100'>" \
                        "<text x='10' y='50' fill='red'>Error: Room map could not be generated.</text>" \
                        "</svg>"
            return error_svg
        else:
            colours = {
                "Available": "#4caf50",
                "In Use": "#4ba8ff",
                "Maintenance": "#f4a836",
                "Fault": "#f44336"
            }

            tree = ET.parse("room_pi/static/floorplan_50_level_1.svg")
            root = tree.getroot()

            # Namespace (required because SVG uses xmlns):
            ns = {"svg": "http://www.w3.org/2000/svg"}

            for room in rooms_response.payload:
                room_num = room.get_room_number()
                status = room.get_status()
                colour = colours.get(status, "#EEEEEE")

                elem = root.find(f".//svg:rect[@id='{room_num}']", ns)
                if elem is not None:
                    elem.set("fill", colour)
                    elem.set("style", f"fill:{colour};fill-opacity:1")

            room_rect = root.find(f".//svg:rect[@id='{selected_room_number}']", ns)
            you_here = root.find(".//svg:g[@id='you_are_here']", ns)

            # Get position and size of the room rectangle:
            x = float(room_rect.get("x"))
            y = float(room_rect.get("y"))
            width = float(room_rect.get("width"))
            height = float(room_rect.get("height"))

            # Place arrow so it doesn't overlap the center text:
            offset_x = width * 0.41
            offset_y = height * 0.31
            new_x = x + offset_x
            new_y = y + offset_y
            you_here.set("transform", f"translate({new_x},{new_y})")

            return ET.tostring(root, encoding="unicode")

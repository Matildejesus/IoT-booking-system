from datetime import datetime
from flask import Blueprint, Response, render_template, request, current_app
from room_pi.facades.display import DisplayServices
from common.exceptions import SocketConnectionError

"""
Blueprint implementation taken from
https://blog.miguelgrinberg.com/post/the-flask-mega-tutorial-part-xv-a-better-application-structure

Method to get selected value from dropdown taken from: 
https://www.reddit.com/r/flask/comments/2fug7o/af_getting_selected_value_from_dropdown_list/
"""

room_bp = Blueprint("room", __name__)


@room_bp.route("/")
def room_page():
    """
    Web interface for Room Pi's. The room can be selected from a dropdown menu.
    Displays a clock, upcoming bookings for the room and room status.
    """
    # Display error if not connected to Master Pi upon loading
    if not current_app.config.get("SOCKET_CONNECTED", False):
        return render_template(
                "room.html",
                error_message="Not connected to Master Pi"
            )
    try:
        rooms_response = DisplayServices.get_all_rooms()
        if rooms_response.result == "Error":
            return render_template(
                "room.html",
                error_message=rooms_response.payload
            )
        
        rooms = rooms_response.payload

        if rooms == []:
            return render_template(
                "room.html",
                error_message="No rooms to display"
            )
        
        selected_room_number = request.args.get("room_number", rooms[0].get_room_number())
        selected_room_obj = next((room for room in rooms if room.get_room_number() == selected_room_number), rooms[0])
        status_class_map = {
            "Available": "available",
            "In Use": "in-use",
            "Fault": "fault",
            "Maintenance": "maintenance"
        }
        status = selected_room_obj.get_status()
        status_class = status_class_map.get(status, "unknown")

        enviro_data = DisplayServices.get_enviro_data()

        bookings = DisplayServices.get_upcoming_bookings(selected_room_number) 

        last_updated = datetime.now().isoformat()

        return render_template(
            "room.html",
            error_message=None,
            status=status,
            status_class=status_class,
            rooms=rooms,
            selected_room_number=selected_room_number,
            enviro_data=enviro_data,
            bookings=bookings["upcoming_bookings"],
            current_booking=bookings["current_booking"],
            next_booking=bookings["next_booking"],
            last_updated=last_updated
        )
    
    # Display error if connection to Master Pi is lost after loading
    except SocketConnectionError:
        return render_template(
                "room.html",
                error_message="Error communicating with Master Pi"
            )
    
@room_bp.route("/roommap/<selected_room_number>.svg")
def room_map(selected_room_number: str):
    svg = DisplayServices.get_room_map(selected_room_number)
    return Response(svg, mimetype="image/svg+xml")

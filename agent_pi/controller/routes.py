from flask import Blueprint, render_template, request, redirect, url_for, session, flash, get_flashed_messages
from functools import wraps
from ..facades.user import UserServices
from ..facades.booking import BookingServices, WAITLIST_ALERTS
from ..facades.booking import BookingServices
from ..facades.room import RoomServices
from agent_pi.model.socket_client import send_request
from common.network.clientPickle import ClientPickle
from datetime import datetime, date
from common.network.mqtt import MQTTClient
from agent_pi.facades.mqtt import MqttServices

agent_bp = Blueprint("agent", __name__)
mqtt_client = MQTTClient()

_ALERTS = []

def _push_alert(msg: str) -> None:
    print("[ALERT RECEIVED]", msg)
    _ALERTS.append(msg)

MqttServices.set_alert_handler(_push_alert)
mqtt_client.set_on_message(MqttServices.handle_message)

# Taken from: https://flask.palletsprojects.com/en/stable/patterns/viewdecorators/

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user" not in session:
            return redirect(url_for("agent.login"))
        
        return f(*args, **kwargs)
    return decorated_function

# -------------------------------------------------------------------------------
@agent_bp.route("/", methods=["GET", "POST"])
def login():
    payload = send_request(ClientPickle("ONLINE", "Agent pi is online."))
    if payload.result == "OFFLINE":
        return render_template("login.html", error=payload.result)
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        result, message = UserServices.login_user(email, password)
        if result == "Success":
            user_info = {
                "user_id": message.get_user_id(),
                "user_type": message.get_user_type(),
                "full_name": message.get_full_name(),
                "email": message.get_email_address(),
            }
            
            session["user"] = user_info

            # subscribe to room fault alerts if a security user
            if user_info["user_type"] == "Security":
         
                mqtt_client.subscribe("room_status/#")

            return redirect(url_for("agent.home"))
        return render_template("login.html", error=message)
    return render_template("login.html", error=None)

# -------------------------------------------------------------------------------

@agent_bp.route("/home")
@login_required
def home():
    user = session["user"]
    pending_waitlist = next((w for w in WAITLIST_ALERTS if w["user_id"] == user["user_id"]), None)

    r_result, r_payload = RoomServices.get_all_rooms()
    rooms = r_payload if r_result == "Success" else []
    rooms_error = None if r_result == "Success" else (r_payload or "Could not load rooms")

    # Used to identify if the logged in user is a security staff member or regular user
    if user.get("user_type") == "Security":
        r_result, r_payload = RoomServices.get_all_rooms() 
        rooms = r_payload if r_result == "Success" else []
        rooms_error = None if r_result == "Success" else (r_payload or "Could not load rooms")

        print(f"[HOME] Pending alerts: {_ALERTS}") 
        pending = list(_ALERTS)
        _ALERTS.clear()


        for msg in pending:                      
            flash(msg, "error") 

        return render_template(
            "home.html",
            user=user,
            is_security=True,
            rooms=rooms,
            error=rooms_error,
            messages=get_flashed_messages(with_categories=True),
        )


    # --- fetch bookings from remote ---
    res = UserServices.get_user_bookings(user["user_id"])
    ok = res.get("result") == "Success"
    bookings = res.get("bookings", []) if ok else []
    bookings_error = None if ok else (res.get("message") or "Could not load bookings")

    results, message = UserServices.get_user_waitlists(user["user_id"])
    if results == "Success" and message:
        for waitlist in message:
            mqtt_client.subscribe(f'Waitlist|{waitlist["time_start"]}|{waitlist["time_finish"]}')

    n_result, n_payload = BookingServices.get_cancel_notifications(user["user_id"])
    cancel_notices = n_payload if n_result == "Success" and isinstance(n_payload, list) else []

    # if can hear the subscribe, rerender and display payload 
    # we will render_teimplate but add waitlist = ...
    

    return render_template(
        "home.html",
        user=user,
        bookings=bookings,
        pending_waitlist=pending_waitlist,
        waitlists=message,
        has_book_room=False,
        has_booking_actions=False,
        bookings_error=bookings_error,
        messages=get_flashed_messages(with_categories=True),
        cancel_notices=cancel_notices,
    )
# -------------------------------------------------------------------------------
@agent_bp.route("/logout")
def logout():
    UserServices.logout_user(session.get("user").get("email"))
    session.clear()

    # unsubscribe from all mqtt topics
    mqtt_client.unsubscribe_all()

    return redirect(url_for("agent.login"))

# -------------------------------------------------------------------------------
@agent_bp.route("/register", methods=["GET", "POST"])
def register():
    """Registration form for user to create a User account"""
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        name = request.form.get("name")
        user_id = request.form.get("id")

        result, message = UserServices.register_user(email, password, name, user_id)

        # Go to home page if successful, show error message if not
        if result == "Success":
            session["username"] = email
            session["user"] = {
                "user_id": int(user_id),
                "user_type": "User",
                "full_name": name,
                "email": email,
            }
            return redirect(url_for("agent.home"))
        return render_template("register.html",  error=message)
    return render_template(
        "register.html",
        error=None,
    )

# -------------------------------------------------------------------------------
@agent_bp.route("/booking", methods=["GET", "POST"])
@login_required
def search_room():
    if request.method == "POST":
        booking_date = request.form.get("date")
        time_start = request.form.get("time_start")
        time_finish = request.form.get("time_finish")

        booking_date, time_start, time_finish = convert_dates(booking_date, time_start, time_finish)

        result, message = BookingServices.search_rooms(booking_date, time_start, time_finish)

        if result == "Success":
            return render_template("booking.html", room_list=message, today=date.today(), user=session.get("user"), booking_date=booking_date, time_start=time_start, time_finish=time_finish)
        elif result == "Waitlist":
            return render_template("booking.html", room_list=None, error=message, today=date.today(), user=session.get("user"), booking_date=booking_date, time_start=time_start, time_finish=time_finish, display_waitlist=True)

        return render_template("booking.html", room_list=None, error=message, today=date.today(), user=session.get("user"))
    return render_template("booking.html", today=date.today(), user=session.get("user"))


# -------------------------------------------------------------------------------
@agent_bp.route("/booking/waitlist", methods=["POST"])
@login_required
def join_waitlist():
    
    
    user_id = session.get("user").get("user_id")
    time_start = request.form.get("time_start")
    time_finish = request.form.get("time_finish")
    booking_date = request.form.get("booking_date") or request.form.get("date")

    booking_date, time_start, time_finish = convert_dates(booking_date, time_start, time_finish)
    
    decision = request.form.get("decision")
    if decision == "join":
        result, message = BookingServices.make_waitlist(user_id, time_start, time_finish, booking_date)

        if result == "Success":
            # return render_template("booking.html", today=date.today(), user=session.get("user"))
            return redirect(url_for("agent.home"))
        return render_template("booking.html", room_list=None, error=message, today=date.today(), user=session.get("user"))
    
    # If user clicks cancel
    return render_template("booking.html", today=date.today(), user=session.get("user"))

# -------------------------------------------------------------------------------
@agent_bp.route("/booking/make", methods=["POST"])
@login_required
def make_booking():
    user_id = session.get("user").get("user_id")
    time_start = request.form.get("time_start")
    time_finish = request.form.get("time_finish")
    room_number = request.form.get("room_number")
    booking_date = request.form.get("booking_date") or request.form.get("date")

    booking_date, time_start, time_finish = convert_dates(booking_date, time_start, time_finish)

    result, message = BookingServices.make_booking(user_id, time_start, time_finish, room_number, booking_date)

    if result == "Success":
        return redirect(url_for("agent.home"))

    search_rslt, search_msg = BookingServices.search_rooms(booking_date, time_start, time_finish)

    if search_rslt == "Success":
        return render_template("booking.html", error=message, user=session.get("user"), room_list=search_msg)
    else:
        return render_template("booking.html", error=message, user=session.get("user"), room_list=None, room_list_error=search_msg)

# -------------------------------------------------------------------------------
@agent_bp.route("/booking/use", methods=["POST"])
@login_required
def use_room():
    booking_id = request.form["booking_id"]
    room_number = request.form["room_number"]
    time_finish = request.form["time_finish"]

    result, message = BookingServices.use_room(int(booking_id))

    if result == "Success":
        result, message = RoomServices.send_use_room(booking_id, message, room_number, time_finish)
        if result == "Success":

            return redirect(url_for("agent.home"))
        flash(message, "error")
        return redirect(url_for("agent.home"))
    
    flash(message, "error")
    return redirect(url_for("agent.home"))

# ------------------------------------------------------------------------------
@agent_bp.route("/booking/return", methods=["POST"])
@login_required
def return_room():
    booking_id = request.form["booking_id"]

    result, message = RoomServices.send_return_room(int(booking_id))

    if result == "Success":
        return redirect(url_for("agent.home"))
    
    return render_template("home.html", error=message, user=session.get("user"))

# ------------------------------------------------------------------------------
def convert_dates(booking_date: str, time_start: str, time_finish: str):
    booking_date = datetime.strptime(booking_date, "%Y-%m-%d").date()
    if len(time_start) == 5:  
        time_start += ":00"
    if len(time_finish) == 5:
        time_finish += ":00"
    time_start = datetime.strptime(time_start, "%H:%M:%S").time()
    time_finish = datetime.strptime(time_finish, "%H:%M:%S").time()
    return booking_date, time_start, time_finish

# ------------------------------------------------------------------------------
@agent_bp.route("/booking/cancel", methods=["POST"])
@login_required
def cancel_booking():
    """
    Cancelling Bookings
    """
    booking_id = request.form.get("booking_id")
    if not booking_id:
        flash("Missing booking ID.", "error")
        return redirect(url_for("agent.home"))
    try:
        booking_id = int(booking_id)
    except ValueError:
        flash("Invalid booking ID.", "error")
        return redirect(url_for("agent.home"))
    
    # Calling method from BookingServices to cancel booking
    result, message = BookingServices.cancel_booking(booking_id)
    if result == "Success":
        flash(f"Booking canceled.", "success")
    else:
        flash(message or "Could not cancel booking.", "error")
    return redirect(url_for("agent.home"))
# ------------------------------------------------------------------------------
@agent_bp.route("/booking/cancel/ack", methods=["POST"])
@login_required
def ack_cancel_notice():
    """
    Used when users clear booking cancelled notifications by acknowledging
    Booking Cancellations
    """
    notice_id = request.form.get("notice_id")
    if not notice_id:
        flash("Missing notification id.", "error")
        return redirect(url_for("agent.home"))
    try:
        notice_id = int(notice_id)
    except ValueError:
        flash("Invalid notification id.", "error")
        return redirect(url_for("agent.home"))
    # Calling method from BookingServices to handle booking cancel notification 
    # acknowlegdement
    result, msg = BookingServices.ack_cancel_notification(notice_id)
    if result == "Success":
        flash("Acknowledged.", "success")
    else:
        flash(msg or "Could not acknowledge.", "error")
    return redirect(url_for("agent.home"))



# ------------------------------------------------------------------------------
@agent_bp.route("/rooms/status", methods=["POST"])
@login_required
def update_room_status():
    """
    Used by security staff to update room status
    """
    user = session["user"]
    if user.get("user_type") != "Security":
        flash("Unauthorized.", "error")
        return redirect(url_for("agent.home"))

    room_number = (request.form.get("room_number") or "").strip()
    new_status = (request.form.get("new_status") or "").strip()
    if not room_number or not new_status:
        flash("Missing room number or status.", "error")
        return redirect(url_for("agent.home"))

    # Update room status in backend
    result, msg = RoomServices.update_room_status(room_number, new_status)
    if result == "Success":
        if new_status.lower() == "fault":
            flash(f"Room {room_number} marked as FAULT.", "error")
        else:
            flash("Room status updated.", "success")
    else:
        flash(msg or "Could not update room status.", "error")
    return redirect(url_for("agent.home"))


# -------------------------------------------------------------------------------
@agent_bp.route("/waitlist/action", methods=["POST"])
@login_required
def waitlist_action():
    user_id = session.get("user").get("user_id")
    time_start = request.form.get("time_start") 
    time_finish = request.form.get("time_finish")
    room_number = request.form.get("room_number")
    # booking_date = datetime.now()
    decision = request.form.get("decision")

    for i, w in enumerate(WAITLIST_ALERTS):
        if (w["user_id"] == user_id and w["time_start"] == time_start and w["time_finish"] == time_finish and w["room_number"] == room_number):
            WAITLIST_ALERTS.pop(i) 

    if decision == "book":
        time_start = datetime.strptime(time_start, "%Y-%m-%dT%H:%M:%S")
        time_finish = datetime.strptime(time_finish, "%Y-%m-%dT%H:%M:%S")

        result = BookingServices.make_booking_raw(user_id, time_start, time_finish, room_number)
        
        if result == "Success":
            return redirect(url_for("agent.home"))

    elif decision == "decline":
        return redirect(url_for("agent.home"))
        
    return redirect(url_for("agent.home"))
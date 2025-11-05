from flask import Blueprint, Response, render_template, request, redirect, url_for, send_file, session
from functools import wraps
import io
from datetime import datetime

from master_pi.facades.admin_facades.admin_user import AdminUser
from master_pi.facades.admin_facades.db_crud import DBCRUD
from master_pi.facades.admin_facades.data_viz import DataViz
from common.utils.datetime_utils import DatetimeUtils
from common.network.mqtt import MQTTClient 

"""
Blueprint implementation taken from
https://blog.miguelgrinberg.com/post/the-flask-mega-tutorial-part-xv-a-better-application-structure
"""

master_bp = Blueprint("master", __name__)

# Taken from: https://flask.palletsprojects.com/en/stable/patterns/viewdecorators/
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "username" not in session:
            return redirect(url_for("master.login"))
        return f(*args, **kwargs)
    return decorated_function

# -------------------------------------------------------------------------------
@master_bp.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        id_response = AdminUser.get_id(username)
        if id_response.result == "Success":
            session["user_id"] = id_response.payload
            response = AdminUser.login_admin(username, password)
            if response.result == "Success":
                session["username"] = username
                session["full_name"] = response.payload.get_full_name()
                return redirect(url_for("master.home"))
            elif response.result == "Error" and response.payload == "Database error":
                return render_template("login.html", error="Database error")
            return render_template("login.html", error="Invalid credentials")
        elif id_response.result == "Error" and id_response.payload == "Database error":
            return render_template("login.html", error="Database error")
        return render_template("login.html", error="Invalid credentials")
    return render_template("login.html", error=None)


# -------------------------------------------------------------------------------
@master_bp.route("/home", methods=["GET", "POST"])
@login_required
def home():
    if request.method == "POST":
        sidebar_button = request.form.get("sidebar_button")
        r = sidebar_redirect(sidebar_button)
        if r:
            return r
        return render_template("home.html", username=session["username"], 
                               user_id=session["user_id"], full_name=session["full_name"])
    return render_template("home.html", username=session["username"], 
                           user_id=session["user_id"], full_name=session["full_name"])

# -------------------------------------------------------------------------------
@master_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("master.login"))

# -------------------------------------------------------------------------------
@master_bp.route("/logs", methods=["GET", "POST"])
@login_required
def logs():
    today = DatetimeUtils.today()
    day_string = today.strftime("%d/%m/%Y")
    all = None
    if request.method == "POST":
        sidebar_button = request.form.get("sidebar_button")
        r = sidebar_redirect(sidebar_button)
        if r:
            return r
        all = request.form.get("all_checkbox")
        if all and all == "selected":
            day_string = "All Days"
            response = DBCRUD.get_logs(all=True)
        else:
            day_string_req = request.form.get("date_selector")
            if day_string_req:
                day = datetime.strptime(day_string_req, "%Y-%m-%d").date()
                day_string = day.strftime("%d/%m/%Y")
                response = DBCRUD.get_logs(day)
            else:
                response = DBCRUD.get_logs()
    else:
        response = DBCRUD.get_logs()

    if response.result == "Error":
        return render_template("logs.html", error="Database error")
    logs = response.payload
    return render_template("logs.html", logs=logs, today=today, day_string=day_string, all=all)

# -------------------------------------------------------------------------------
@master_bp.route("/viewlog/<int:log_id>", methods=["GET", "POST"])
@login_required
def view_log(log_id : int):
    if request.method == "POST":
        sidebar_button = request.form.get("sidebar_button")
        r = sidebar_redirect(sidebar_button)
        if r:
            return r
    log_response = DBCRUD.get_log(log_id)
    if log_response.result == "Success":
        log = log_response.payload
        str_response = DBCRUD.get_log_string(log)
        if str_response.result == "Success":
            log_str = str_response.payload
        else:
            return render_template("viewlog.html", error=str_response.payload)
    else:
        return render_template("viewlog.html", error=log_response.payload)
    return render_template("viewlog.html", log=log, log_str=log_str)

# -------------------------------------------------------------------------------
@master_bp.route("/bookingsforplot.png")
@login_required
def bookings_for_plot_png():
    response = DataViz.bookings_for()
    if response.result == "Error":
        error_response = DataViz.error_fig()
        response.payload = error_response.payload
    output = io.BytesIO()
    response.payload.savefig(output, format="png")
    output.seek(0)
    return Response(output.getvalue(), mimetype="image/png")

# -------------------------------------------------------------------------------
@master_bp.route("/downloadbookingsforplot")
@login_required
def download_bookings_for_plot():
    response = DataViz.bookings_for()
    if response.result == "Error":
        error_response = DataViz.error_fig()
        response.payload = error_response.payload
    output = io.BytesIO()
    response.payload.savefig(output, format="png")
    output.seek(0)
    today = DatetimeUtils.today()
    return send_file(
        output,
        mimetype="image/png",
        as_attachment=True,
        download_name=f"bookings_for_{today}.png"
    )

# -------------------------------------------------------------------------------
@master_bp.route("/bookingstimesplot.png")
@login_required
def bookings_times_plot_png():
    response = DataViz.bookings_times()
    if response.result == "Error":
        error_response = DataViz.error_fig()
        response.payload = error_response.payload
    output = io.BytesIO()
    response.payload.savefig(output, format="png")
    output.seek(0)
    return Response(output.getvalue(), mimetype="image/png")

# -------------------------------------------------------------------------------
@master_bp.route("/downloadbookingstimesplot")
@login_required
def download_bookings_times_plot():
    response = DataViz.bookings_times()
    if response.result == "Error":
        error_response = DataViz.error_fig()
        response.payload = error_response.payload
    output = io.BytesIO()
    response.payload.savefig(output, format="png")
    output.seek(0)
    today = DatetimeUtils.today()
    return send_file(
        output,
        mimetype="image/png",
        as_attachment=True,
        download_name=f"bookings_times_{today}.png"
    )

# -------------------------------------------------------------------------------
@master_bp.route("/users", methods=["GET", "POST"])
@login_required
def users():
    if request.method == "POST":
        sidebar_button = request.form.get("sidebar_button")
        r = sidebar_redirect(sidebar_button)
        if r:
            return r
    response = DBCRUD.get_users()

    if response.result == "Error":
        return render_template("users.html", error="Database error")
    users = response.payload
    return render_template("users.html", users=users)

# -------------------------------------------------------------------------------
@master_bp.route("/adduser", methods=["GET", "POST"])
@login_required
def add_user():
    if request.method == "POST":
        sidebar_button = request.form.get("sidebar_button")
        r = sidebar_redirect(sidebar_button)
        if r:
            return r
        id = request.form.get("id")
        type = request.form.get("type")
        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")
        response = DBCRUD.add_user(id, type, name, email, password)

        if response.result == "Success":
            return redirect(url_for("master.users"))
        else:
            return render_template("adduser.html", error=response.payload, 
                                   id=id, type=type, name=name, email=email)
    return render_template("adduser.html")

# -------------------------------------------------------------------------------
@master_bp.route("/edituser/<int:user_id>", methods=["GET", "POST"])
@login_required
def edit_user(user_id : int, error = None):
    if request.method == "POST":
        sidebar_button = request.form.get("sidebar_button")
        r = sidebar_redirect(sidebar_button)
        if r:
            return r
        
        type = request.form.get("type")
        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")
        if password == "":
            response = DBCRUD.edit_user(user_id, type, name, email)
        else:
            response = DBCRUD.edit_user(user_id, type, name, email, password)

        if response.result == "Success":
            return redirect(url_for("master.users"))
        else:
            return render_template("edituser.html", error=response.payload, 
                                   user_id=user_id, type=type, name=name, email=email)
        
    user_response = DBCRUD.get_user(user_id)
    if user_response.result == "Error":
        return render_template("edituser.html", error=user_response.payload, user_id=user_id)
    return render_template("edituser.html", user_id=user_id, error=error, 
                           type=user_response.payload.get_user_type(), 
                           name=user_response.payload.get_full_name(), 
                           email=user_response.payload.get_email_address())

# -------------------------------------------------------------------------------
@master_bp.route("/deleteuser/<int:user_id>", methods=["POST"])
@login_required
def delete_user(user_id : int):
    bookings_response = DBCRUD.delete_bookings_for_user(user_id, session["user_id"])
    if bookings_response.result == "Error":
        return redirect(url_for("master.edit_user", user_id=user_id, 
                                error=bookings_response.payload))
    waitlists_response = DBCRUD.delete_waitlists_for_user(user_id)
    if waitlists_response.result == "Error":
        return redirect(url_for("master.edit_user", user_id=user_id, 
                                error=waitlists_response.payload))
    user_response = DBCRUD.delete_user(user_id)
    if user_response.result == "Error":
        return redirect(url_for("master.edit_user", user_id=user_id, 
                                error=user_response.payload))
    return redirect(url_for("master.users"))

# ------------------------------------------------------------------------------
@master_bp.route("/waitlists", methods=["GET", "POST"])
@login_required
def waitlists():
    day_string = DatetimeUtils.today().strftime("%d/%m/%Y")
    all = None
    if request.method == "POST":
        sidebar_button = request.form.get("sidebar_button")
        r = sidebar_redirect(sidebar_button)
        if r:
            return r
        all = request.form.get("all_checkbox")
        if all and all == "selected":
            day_string = "All Days"
            response = DBCRUD.get_waitlists(all=True)
        else:
            day_string_req = request.form.get("date_selector")
            if day_string_req:
                day = datetime.strptime(day_string_req, "%Y-%m-%d").date()
                day_string = day.strftime("%d/%m/%Y")
                response = DBCRUD.get_waitlists(day)
            else:
                response = DBCRUD.get_waitlists()
    else:
        response = DBCRUD.get_waitlists()

    if response.result == "Error":
        return render_template("waitlists.html", error="Database error")
    
    waitlists = response.payload
    return render_template("waitlists.html", waitlists=waitlists, day_string=day_string, all=all)

#-------------------------------------------------------------------------------


@master_bp.route("/rooms", methods=["GET", "POST"])
@login_required
def rooms():
    """List rooms and update status based on user interaction."""
    if request.method == "POST":

        sidebar_button = request.form.get("sidebar_button")
        r = sidebar_redirect(sidebar_button)
        if r:
            return r

        room_number = (request.form.get("room_number") or "").strip()
        raw_new_status = (request.form.get("new_status") or "").strip()

      
        canon = {
            "available": "Available",
            "in use": "In Use",
            "maintenance": "Maintenance",
            "fault": "Fault",
        }
        new_status = canon.get(raw_new_status.lower(), "")

        print(f"[POST /rooms] room_number={room_number!r}, raw_new_status={raw_new_status!r}, normalized={new_status!r}")
        

        # Only continue if both inputs are valid
        if room_number and new_status:
            try:
                # Fetch current room
                get_resp = DBCRUD.get_room(room_number)
                print("[POST /rooms] get_room result:", getattr(get_resp, "result", None))
                if getattr(get_resp, "result", None) == "Success" and getattr(get_resp, "payload", None):
                    room = get_resp.payload
                    current = (room.get_status() or "").strip()
                    current_clean = current.lower()

                    # If Finish time is not there that means it was set by security/admin
                    # If Finish time exists, a regular user is repsonsible.
                    finish = room.get_in_use_time_finish()  
                    print(f"[POST /rooms] current_status={current!r} (clean={current_clean!r}), in_use_time_finish={finish!r}")

                    # Defining the differnt ways we can transition from one status to another
                    allow_set = {"available", "fault", "maintenance"}
                    cond_allowed_states = current_clean in allow_set
                    cond_in_use_staff = (current_clean == "in use" and finish is None)
                    cond_in_use_user = (current_clean == "in use" and finish is not None)
                    cond_target_differs = (new_status.lower() != current_clean)

                    print(f"[POST /rooms] cond_allowed_states={cond_allowed_states}, cond_in_use_staff={cond_in_use_staff}, cond_target_differs={cond_target_differs}")

                    if (cond_allowed_states or cond_in_use_staff) and cond_target_differs:
                        upd = DBCRUD.update_room_status(room_number, new_status)
                        print("[POST /rooms] update_room_status ->", getattr(upd, "result", None), getattr(upd, "payload", None))
                        # Publish (mqtt)
                        if getattr(upd, "result", None) == "Success":
                            _publish_room_status(room_number, new_status)



                    # If in use with user booking, cancel booking and update
                    elif cond_in_use_user and cond_target_differs:
                        try:
                            from common.database.booking_dao import BookingDAO
                            from common.database.room_dao import RoomDAO

                          
                            active = BookingDAO.get_booking_by_room_and_finish(room_number, finish)

                            if not active:
                                print("[POST /rooms] No booking found via (room, finish); aborting cancel path.")
                            else:
                                bid = active.get_booking_id() if hasattr(active, "get_booking_id") else getattr(active, "booking_id", None)
                                print(f"[POST /rooms] Active booking to cancel (by finish match): {bid}")

                                BookingDAO.delete_booking(int(bid))
                                print("[POST /rooms] Booking canceled via DAO")
 
                                # Clear the in-use and finishing time and update to the new status
                                room_obj = RoomDAO.get_room_by_number(room_number)
                                if room_obj:
                                    if hasattr(room_obj, "set_in_use_time_finish"):
                                        room_obj.set_in_use_time_finish(None)
                                    if hasattr(room_obj, "set_status"):
                                        room_obj.set_status(new_status)
                                    else:
                                        from common.database.room import Room as RoomModel
                                        room_obj = RoomModel(room_obj.get_room_number(), new_status, None)
                                    RoomDAO.update_room(room_obj)
                                    print("[POST /rooms] Cleared finish & updated status via update_room")

                                    try:
                                        # Publish (mqtt)
                                        _publish_room_status(room_number, new_status)
                                    except Exception as e:
                                        print("[POST /rooms] publish failed:", e)
                                    

                                else:
                                    print("[POST /rooms] Room not found while clearing finish/update status")
                        except Exception as e:
                            print("[POST /rooms] Cancel+clear+update failed:", e)

                    # Update was not done
                    else:
                        reason = "blocked"
                        if not cond_target_differs:
                            reason = "target equals current"
                        elif current_clean == "in use" and finish is not None:
                            reason = "in use by booking (finish not NULL)"
                        print(f"[POST /rooms] Not updating: {reason} (current={current!r}, finish={finish!r}, new={new_status!r})")    
                    
                else:
                    print("[POST /rooms] No room found or DB error")
            except Exception as e:
                print("[POST /rooms] Exception during update:", e)

        else:
            print(f"[POST /rooms] Ignored submit: room_number={room_number!r}, new_status={new_status!r}")

        return redirect(url_for("master.rooms"))
    # Rendering room list
    try:
        response = DBCRUD.get_rooms()
    except Exception:
        return render_template("rooms.html", error="Unexpected error")

    if not response or getattr(response, "result", None) == "Error":
        return render_template("rooms.html", error="Database error")

    rooms = getattr(response, "payload", []) or []
    return render_template("rooms.html", rooms=rooms)

# -------------------------------------------------------------------------------
def _publish_room_status(room_number: str, status: str) -> None:
    """Publish the room status to topic room_status/<room_number>."""
    try:
        topic = f"room_status/{room_number}"
        MQTTClient().publish(topic, status, qos=1, retain=True)
        print(f"[MQTT] Published '{status}' to '{topic}'")
    except Exception as e:
        print(f"[MQTT] Publish failed for {room_number=} {status=}: {e}")
#-------------------------------------------------------------------------------

def sidebar_redirect(sidebar_button):
    if not sidebar_button:
        return None
    if sidebar_button == "logs":
        return redirect(url_for("master.logs"))
    elif sidebar_button == "waitlists":
        return redirect(url_for("master.waitlists"))
    elif sidebar_button == "users":
        return redirect(url_for("master.users"))
    elif sidebar_button == "rooms":
        return redirect(url_for("master.rooms"))
    elif sidebar_button == "dashboard":
        return redirect(url_for("master.home"))
 
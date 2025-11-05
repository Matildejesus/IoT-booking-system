# Room Booking App - Test Plan

### Purpose:

To verfiy that the Python Flask app's core modules function as inteded before assignment submission and demo.

### Objectives:

To validate that all features meet the functional and non-functional requirements of the specification document. To ensure reliability, usability, data integrity and to identitfy bug-fixes before assignment submission.

### Scope:

* **In Scope:**

    * User Input Validation
    * Authentication and Booking Logic
    * Socket and MQTT Message Format Correctness
    * Room State Transitions
    * Database Validation (Additional Coverage)*
    * Error and Exception Handling

* **Out of Scope:**

    * User Interface Aesthetics
    * Cross-Browser Performance
    * Microsoft Azure Cloud Platform
    * MQTT Broker Service
    * SenseHat Hardware

*Database Validation (excluding User Input Validation already covered) was chosen for additional coverage. These methods are used through-out the database classes to ensure correct data insertion and retrieval.

### Test Items:

* **User Input Validation:**
    * agent_pi/facades/user.py
        * _is_valid_email
        * _is_valid_password
        * _is_valid_id
        * login_user
        * register_user
    * master_pi/facades/master_facades/registration.py
        * register_user

* **Authentication and Booking Logic:**
    * agent_pi/controller/routes.py
        * login_required
    * master_pi/controller/routes.py
        * login_required
    * master_pi/facades/admin_facades/admin_user.py
        * login_admin
    * master_pi/facades/master_facades/registration.py
        * login_user
    * agent_pi/facades/booking.py
        * search_rooms
        * make_booking
    * master_pi/facades/master_facades/bookings.py
        * search_rooms
        * make_booking
        * get_bookings_for_user_after_time
        * get_bookings_for_room_between_times

* **Socket and MQTT Message Format Correctness:**
    * agent_pi/facades/mqtt.py
        * handle_message
    * agent_pi/model/room_socket_client.py
        * send_room_request
    * agent_pi/model/socket_client.py
        * send_request
    * common/network/mqtt.py
        * publish
        * subscribe
    * master_pi/model/socket_server.py
        * handle_client
    * room_pi/model/socket_client.py
        * send_request
    * room_pi/model/socket_server.py
        * handle_client

* **Room State Transitions:**
    * master_pi/facades/master_facades/room.py
        * return_room
        * use_room
        * validate_token

* **Database Validation:**
    * common/validation/room_validator.py
        * validate_room_number
        * validate_status
        * validate_in_use_time_finish
    * common/validation/booking_validator.py
        * validate_booking_id
        * validate_time_booked
        * validate_time_start
        * validate_time_finish
        * validate_token
        * validate_token_used
        * validate_for_maintenance
        * validate_returned
    * common/validation/log_validator.py
        * validate_log_id
        * validate_day
        * validate_usage_or_bookings
    * common/validation/waitlist_validator.py
        * validate_waitlist_id
        * validate_created_at
    * Note: We avoid testing validators which are the same as those already tested (but with a different name). Although we took steps to apply DRY principles throughout the project, some duplication was allowed in these for the purpose of organizing them into relevant classes. 

* **Error and Exception Handling:**
    * Each of the functions above check for errors/exceptions that can occur during execution. We add tests to check that the appropriate response is returned for each potential success, error and exception scenario.

### Test Environment:

Testing will take place on Raspberry Pi aarch64 (64-bit) single-board computers using the Debian GNU/Linux 12 (bookworm) operating system.

Unit tests will be performed using the Python pytest library while using pytest mocking where required. 

### Pass/Fail Criteria

* **Pass:** All test cases for all functions in the Test Items list pass and no critical bugs remain.
* **Fail:** Any functionality-critical module fails or there are unresolved defects. 




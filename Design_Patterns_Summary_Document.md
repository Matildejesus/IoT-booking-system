# Design Patterns Summary Document

## Overview

Taught in the lectures:

- Singleton: Database connection and MQTT client
- Facade: for each of the different services in Master, Agent and Room

New/not taught in the lectures:

- DAO (Database Access Object): for each Model Class in the database
- MVC (Model-View-Controller): for the web interfaces

## Implementation and Reasoning

### Database connection Singleton

#### Implementation

File: common/database/db_connection.py

The singleton pattern was implemented by creating a class DBConnection with a private static class variable `__conn` that is set to None. In the constructor, it checks if **conn is None. If it is None, it means this is the first time an instance is being created, and it will create the connection and assign it to the variable **conn. If \_\_conn is not None, it means an instance has already been created and an exception will be raised.

To enable the same connection stored in **conn to be accessed in various places, we use the get_connection() function, which returns **conn if already instantiated. Or if \_\_conn is None, it instantiates DBConnection.

There is also another private static class variable `__lock` that is used to prevent race conditions in multithreaded environments. It ensures that only one thread can create the connection at a time.

#### Reasoning

We used the singleton pattern so that there is only one instance of the database connection and a way to access the same instance across the application. This is important because we need to connect to the database in multiple functions across the codebase and potentially at the same time.

### MQTT Singleton

#### Implementation

File: common/network/mqtt.py

The singleton pattern was implemented by creating a class MQTTClient with a protected static class variable `_instance` where we store the single shared instance of MQTTClient, but is initially set to None.

We override `__new__()` to first check if \_instance is None. If no instance exists yet, it acquires a thread lock and creates a new instance. It also sets \_initialized to False to track whether initialization has been done. If \_instance is not None, then it will return the existing instance stored in \_instance. This means that every time we call MQTTClient(), it will return the same instance.

Then to prevent initialization code from being called every time we run MQTTClient(), we check if \_initialized is False in `__init__` before running the initialization code.

There is also another private static class variable `__lock` that is used to prevent race conditions in multithreaded environments. It ensures that only one thread can create the connection at a time.

#### Reasoning

We used the Singleton pattern to ensure we have one MQTT client object that is shared across the application. This is important because we only want one active MQTT connection to a broker per process so that there aren't issues with duplicated subscriptions etc.

### Facades

#### Implementation

Files: refer to the facades folder in each Pi.

We implemented the facade pattern by having a separate class to deal with each type of services that a Pi needs to handle. For example, the Agent Pi has a facade BookingServices to handle retrieving available rooms for a timeslot and making, using, returning or cancelling a booking. The routes.py file calls the relevant function in BookingServices when needed and the BookingServices class handles the calls to subsystems such as calling validators and sending requests to Master Pi.

#### Reasoning

The facades help to coordinate complex operations and any communication needed between the Pi's. It acts an interface between the controller and the lower-level layers (models, database, sockets, MQTT). The facades allow us to keep the routes layer thin so that it can focus on the passing of data to/from the web interface instead of mixing it up with the back-end operations.

### DAO

#### Implementation

Files: refer to "\*\_dao.py" files in common/database

For each data class we created a corresponding DAO to handle the different queries related to the data class’s table(s). These queries allow us to perform crud operations on the database tables and range from simple get all bookings in the bookings table, to get bookings for a user between specified times.

#### Reasoning

Creating DAO’s helped with separation of concerns between business logic and data storage operations. The facade layer is able to leverage the Dao functions as needed instead of needing to manage the data aspect as well. It also helped enforce consistent data access patterns across the application, as sometimes the same query is needed in different facade functions.

### MVC

#### Implementation

In each Pi folder you will find a:

- Templates folder (the “view” part of MVC): which contains the html, css and optional JavaScript files
- Controller folder: holds the routes.py file that holds the flask routes to render templates and handle input from the user
- Model folder: holds modular classes that are leveraged by the facades such as Scheduled Tasks logic. Please note the data models and DAO's whilst part of "Model", have been placed in a common database folder for ease of access across the codebases

#### Reasoning

MVC is a commonly used design pattern for developing web interfaces as it with separation of concerns between the UI, processing input and managing data and business logic. This also made it easier for us to unit test as we could separately test the business logic from the UI. It was also a natural fit with our choice to use Flask, which already uses Jinja2 templates (View) and Flask routes (Controller).

## Challenges and Alternatives Considered

One challenge of using MVC and facades was having to deal with multiple layers/files when requesting and fetching data using socket programming. For example, for Agent Pi to fetch data from the database, the data flow starts from the Agent Pi web interface "templates", to controller routes.py, which calls the facade, which uses the socket client to send a request. On the Master Pi side the socket server then receives the incoming request, directs the request to the correct facade, which uses the appropriate DAO function. Then the data is sent back through all those same layers back to display on the web interface. This was initially confusing to build the code for a function and troubleshoot errors, however as we became familiar with the structure it became easier and we learnt to systematically build out the function from one layer to the next.

Another challenge was trying to implement the Singleton pattern in Python with multiple threads (running the Flask web app, socket server thread and scheduled tasks thread). In order to make sure that multiple threads aren't trying to initialise the DB connection or MQTT Client instances at the same time, we used threading locks.

Another pattern that was considered was the Command pattern. For example we could have a ValidateTokenCommand that handles sending the token from Room Pi to Master Pi for verification. The reasoning was this could help support undo, logging or queueing the commands. However in the end we decided that this might be overcomplicated and overengineering for our relatively simple system.

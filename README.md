# Group Assignment - Group 1

### Group Members:

- Owen Harris s9809016 (username: 'Owen-Harris')

- Menuki Vihara Wijetunge s4062268 (username: 's4062268') [Will be submitting group contribution form]

- Amanda Severin s3989597 (username: 'amanda-zou-rmit')

- Matilde Isabel Alves De Jesus s4085733 (username: 'Matildejesus')

### Requirements:

- azure-core

- azure-storage-blob

- Flask

- matplotlib

- pandas

- paho-mqtt

- pyodbc

- pytest

- pytest-mock

- pytest-socket

- python-dotenv

- sense-hat

- unixodbc

- unixodbc-dev

It is recommended to use a virtual environment. To install all packages from the requirements.txt file, run the following command in your terminal:

```
pip install -r requirements.txt
```

In addition, to make sure the ODBC Driver 18 for SQL Server is installed properly on a Raspberry Pi aarch64 (64-bit) using the Debian 12 Bookworm OS, run the following commands:

```
sudo apt-get install unixodbc unixodbc-dev
```

```
curl -sSL https://packages.microsoft.com/keys/microsoft.asc \
| gpg --dearmor \
| sudo tee /etc/apt/trusted.gpg.d/microsoft.gpg > /dev/null
```

```
echo "deb [arch=arm64,amd64 signed-by=/etc/apt/trusted.gpg.d/microsoft.gpg] \
https://packages.microsoft.com/debian/12/prod bookworm main" \
| sudo tee /etc/apt/sources.list.d/mssql-release.list
```

```
sudo apt-get update
```

```
sudo ACCEPT_EULA=Y apt-get install -y msodbcsql18
```

To verify:

```
python3 -c "import pyodbc; print(pyodbc.drivers())"
```

Expected output:

```
['ODBC Driver 18 for SQL Server']
```

If you wish to run the project in a global environment, you may need to downgrade the version of numpy:

```
sudo apt remove -y python3-numpy && \
sudo python3 -m pip uninstall -y numpy && \
sudo python3 -m pip install --upgrade -r requirements.txt
```

### Secrets Management:

The following environment variables are required:

- SERVER

- DATABASE

- DB_USERNAME

- DB_PASSWORD

- BLOB_ACCOUNT_NAME

- BLOB_ACCOUNT_KEY

- APP_SECRET_KEY

- MQTT_USERNAME

- MQTT_PASSWORD

- MQTT_HOST

To manage these secrets, place a .env file in the root directory of you local repo with entries in the following format:

```
DB_PASSWORD=your_secret_password
```

### Running the Applications:

In your terminal, change directory to the root folder of the local repo and run the following commands.

To launch the **Master Pi** web application:

```
python -m master_pi.main
```

To launch the **Agent Pi** web application:

```
python -m agent_pi.main
```

To launch the **Room Pi** web application:

```
python -m room_pi.main
```

Note: a Master Pi must be running before launching an Agent Pi or Room Pi application.

To run the **unit tests**:

```
pytest tests/
```

### Division of Work:

**Matilde Isabel Alves de Jesus (username: Matildejesus)**
- Designed the UI of all the screens
- Created sockets between
    - agent pi client and master pi server
    - agent pi client and room pi server
- Implemented the login functionality for agent pi
- Implemented room search, displaying room available and making a new booking, agent and master facade
- Implemented an error screen, and checks if master pi is online, if not agent pi and room pi will display error
- Implemented use room, check if token is valid and room is free, and return room
- Created unit test for user input validation
- Waitlist enhancement where master pi has to schedule a check for if a room is 5 minutes after booking time and is not in use. It will then send mqtt alert to agent pi, display shown on raspberry pi, and a popup on agent pi home to accept or decline and make new booking
- Ordered bookings by date and also added token column to table
- Completed division of work, lesson learned and Challenges encountered on readme

**Amanda Severin (username: amanda-zou-rmit)**
- Authentication, booking logic, room state transition, socket and mqtt message format correctness Unit tests
- fix bugs and uneccessary display on agent pi home screen
- set up sockets hosts with .env and converted sockets to classes and integrated socket start and close into the app
- Completed object oriented pattern summary doc
- Implemented fault alerts
- Implemented sockets between room pi client and master pi server
- Implemented room pi bookings display, show update frequency, environment display, status display and error display
- Implemented custom DatabaseError for dao's
- Implemented agent pi registration
- Created github branches and folder
- drafted demo flow

**Owen Harris (username: Owen-Harris)**
- Set up and built database schema in Microsoft Azure Cloud Platform.
- Created the database classes and the preliminary DAOs 
- Implemented master pi scheduled tasks, view logs, log decorator
- Implemented daily reports showing number of bookings for each day and popularity of booking times, downloadable as .png files.
- Implemented view and edit users
- Implemented validation classes
- Replaced hardcoded credentials for logging in with secrets management via .env file.
- Room-map enhancement where a dynamically updated color-coded room-map as SVG image file reflects the current room status from the database in real time.
- fix bugs
- Created test plan
- Added to unit test user input validation
- Implemented unit test database validation
- Completed team info, system architecture on readme

**Menuki Wijetunge (username: s4062268)**
- Set up MQTT with SSL
- Implemented agent pi dahsboard
- Implemented agent Pi Home display with user bookings.
- Implemented the admin 'rooms' page and display
- Implemented Security Dashboard and display
- Implemented admin change room status with appropriate Database updates
- Implemented security change room status with appropriate Database updates
       - Updates handled considering edge cases and who is currently using the room (Admin/Security vs Regular
         users- status updates are handled appropriately for these different scenarios. 
         Note: Admin/Security can set to Fault/Maintenance/In Use till 
         further notice, whereas regular users have a fixed booking end time with a booking
         that needs to be cancelled if the status is to be changed)
- Implemented MQTT for sending fault alerts to security staff
- Implemented agent pi booking cancellation
- Implemented agent pi booking cancelled acknowledgement mechanism with UI (If a booking was cancelled by an admin/security/
  the user themselves, after cancellation they will be notified and the notification must be acknowledged in order to be cleared)
- Implemened master pi log in functionality
- Added logging using decorators
- Submitted group contribution doc

### Challenges Encountered:
- Connecting all our devices to same wifi and same host was a struggle because RMIT has many different values, so at the start we couldnt start up the agent pi and room pi
- There were so much merge conflicts as sometimes multiple members would work on the same files (for example the facade files or dao)
- Keeping the .env consistent on all our repos as sometimes the .env is updated and we dont realize and try to run then get confused with all the error messages

### Lessons Learned:
- We must work on different sections of the project or else our code wil overlap and fixing merge conflicts is tough and annoying.
- A .env file was added to the teams folder so that updates can be done easily and everyone can use the same .env.
- Large commits and major commits causes conflict, so must merge small edits to have less conflicts.
- Communication and helping others with problems helps us familiarize with the assignment and make it better

### System Architecture:

![IoT_Architecture](IoT_Architecture.png "IoT_Architecture")

![RoomBookingDB](RoomBookingDB_Diagram.png "RoomBookingDB")



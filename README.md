# Geocoder Microservice

Provides location lookup and drive-time data for the PNW Trail Planner.

## Run

```bash
pip install pyzmq
python3 geocoder_service.py
```

Listens on `tcp://*:5556`.

## How to request data

Connect a ZeroMQ REQ socket to `tcp://localhost:5556` and send a JSON string. Supported actions:

### Action: `get_coords`

Returns the latitude and longitude of a known place name.

```json
{ "action": "get_coords", "place": "Portland, OR" }
```

### Action: `get_drive_time`

Returns the driving distance and time between a home city and a trail.

```json
{
  "action": "get_drive_time",
  "home_city": "Portland, OR",
  "trail_name": "Mirror Lake"
}
```

## How to receive data

Read the reply from the same socket. The reply is a JSON string.

**Success — `get_coords`:**

```json
{ "place": "Portland, OR", "latitude": 45.5152, "longitude": -122.6784 }
```

**Success — `get_drive_time`:**

```json
{
  "from": "Portland, OR",
  "to": "Mirror Lake",
  "distance_mi": 62,
  "hours": 1,
  "minutes": 12
}
```

**Error — any invalid request:**

```json
{ "error": "unknown place: 'Atlantis'" }
```

## UML sequence diagram

```mermaid
sequenceDiagram
    participant Client as Client Program
    participant ZMQ as ZeroMQ (port 5556)
    participant Service as Geocoder Microservice

    Client->>ZMQ: socket.connect("tcp://localhost:5556")
    Client->>ZMQ: socket.send_string(json_request)
    ZMQ->>Service: deliver request
    Service->>Service: parse + dispatch action
    Service->>Service: lookup in PLACE_COORDS or DRIVE_TABLE
    Service->>ZMQ: socket.send_string(json_response)
    ZMQ->>Client: deliver response
    Client->>Client: reply = socket.recv_string()
    Client->>Client: json.loads(reply)
```

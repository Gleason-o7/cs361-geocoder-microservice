# Geocoder Microservice
#
# Listens on tcp://*:5556 for ZeroMQ REQ/REP requests.
#
# Supported actions:
#   "get_coords"      : given a place name, return its lat/lon.
#   "get_drive_time"  : given a (home_city, trail_name) pair, return drive
#                       time in (hours, minutes) and distance in miles.
#
# Run with: python3 geocoder_service.py

import json
import zmq


PORT = 5556


# Hardcoded lookup of known places to (latitude, longitude).
# Includes the 8 home cities and the 4 trails used by the PNW Trail Planner.
PLACE_COORDS = {
    # Home cities
    "Portland, OR":          (45.5152, -122.6784),
    "Salem, OR":             (44.9429, -123.0351),
    "Eugene, OR":            (44.0521, -123.0868),
    "Bend, OR":              (44.0582, -121.3153),
    "Seattle, WA":           (47.6062, -122.3321),
    "Tacoma, WA":            (47.2529, -122.4443),
    "Spokane, WA":           (47.6588, -117.4260),
    "Bellingham, WA":        (48.7519, -122.4787),
    # Trailheads
    "Dog Mountain":          (45.6996, -121.7080),
    "Mirror Lake":           (45.3070, -121.8108),
    "Enchantments Core":     (47.5217, -120.7745),
    "Hoh River Trail":       (47.8606, -123.9347),
}


# Hardcoded drive time and distance for each (home city, trail) pair.
# Distance is in miles; time is (hours, minutes).
DRIVE_TABLE = {
    ("Portland, OR",   "Dog Mountain"):       (61,  (1,  5)),
    ("Portland, OR",   "Mirror Lake"):        (62,  (1, 12)),
    ("Portland, OR",   "Enchantments Core"):  (216, (3, 48)),
    ("Portland, OR",   "Hoh River Trail"):    (240, (4, 40)),
    ("Salem, OR",      "Dog Mountain"):       (108, (1, 50)),
    ("Salem, OR",      "Mirror Lake"):        (112, (2,  0)),
    ("Salem, OR",      "Enchantments Core"):  (262, (4, 30)),
    ("Salem, OR",      "Hoh River Trail"):    (295, (5, 25)),
    ("Eugene, OR",     "Dog Mountain"):       (170, (3,  0)),
    ("Eugene, OR",     "Mirror Lake"):        (175, (3,  5)),
    ("Eugene, OR",     "Enchantments Core"):  (330, (5, 40)),
    ("Eugene, OR",     "Hoh River Trail"):    (365, (6, 30)),
    ("Bend, OR",       "Dog Mountain"):       (185, (3, 30)),
    ("Bend, OR",       "Mirror Lake"):        (135, (2, 30)),
    ("Bend, OR",       "Enchantments Core"):  (320, (5, 30)),
    ("Bend, OR",       "Hoh River Trail"):    (415, (7,  0)),
    ("Seattle, WA",    "Dog Mountain"):       (200, (3, 30)),
    ("Seattle, WA",    "Mirror Lake"):        (220, (4,  0)),
    ("Seattle, WA",    "Enchantments Core"):  (140, (2, 30)),
    ("Seattle, WA",    "Hoh River Trail"):    (210, (3, 30)),
    ("Tacoma, WA",     "Dog Mountain"):       (225, (3, 50)),
    ("Tacoma, WA",     "Mirror Lake"):        (245, (4, 20)),
    ("Tacoma, WA",     "Enchantments Core"):  (160, (2, 50)),
    ("Tacoma, WA",     "Hoh River Trail"):    (180, (3,  0)),
    ("Spokane, WA",    "Dog Mountain"):       (320, (5, 20)),
    ("Spokane, WA",    "Mirror Lake"):        (390, (6, 30)),
    ("Spokane, WA",    "Enchantments Core"):  (175, (3,  0)),
    ("Spokane, WA",    "Hoh River Trail"):    (385, (6, 30)),
    ("Bellingham, WA", "Dog Mountain"):       (280, (4, 50)),
    ("Bellingham, WA", "Mirror Lake"):        (320, (5, 30)),
    ("Bellingham, WA", "Enchantments Core"):  (225, (4,  0)),
    ("Bellingham, WA", "Hoh River Trail"):    (260, (4, 30)),
}


# Look up coordinates for a known place name.
def handle_get_coords(place):
    if place not in PLACE_COORDS:
        return {"error": f"unknown place: '{place}'"}
    lat, lon = PLACE_COORDS[place]
    return {"place": place, "latitude": lat, "longitude": lon}


# Look up drive time and distance between a home city and a trail.
def handle_get_drive_time(home_city, trail_name):
    key = (home_city, trail_name)
    if key not in DRIVE_TABLE:
        return {
            "error": f"no drive-time data for "
                     f"home '{home_city}' to trail '{trail_name}'"
        }
    distance_mi, (hours, minutes) = DRIVE_TABLE[key]
    return {
        "from": home_city,
        "to": trail_name,
        "distance_mi": distance_mi,
        "hours": hours,
        "minutes": minutes,
    }


# Parse one JSON request and produce one JSON response.
def handle_request(raw_request):
    try:
        req = json.loads(raw_request)
    except json.JSONDecodeError:
        return json.dumps({"error": "request was not valid JSON"})

    if not isinstance(req, dict):
        return json.dumps({"error": "request must be a JSON object"})

    action = req.get("action")

    if action == "get_coords":
        place = req.get("place")
        if not isinstance(place, str):
            return json.dumps({"error": "missing or invalid field: place"})
        return json.dumps(handle_get_coords(place))

    if action == "get_drive_time":
        home = req.get("home_city")
        trail = req.get("trail_name")
        if not isinstance(home, str):
            return json.dumps({"error": "missing or invalid field: home_city"})
        if not isinstance(trail, str):
            return json.dumps({"error": "missing or invalid field: trail_name"})
        return json.dumps(handle_get_drive_time(home, trail))

    return json.dumps({
        "error": f"unsupported action '{action}'; supported actions are "
                 f"'get_coords' and 'get_drive_time'"
    })


# Main server loop.
def main():
    context = zmq.Context()
    socket = context.socket(zmq.REP)
    socket.bind(f"tcp://*:{PORT}")
    print(f"[geocoder] Listening on tcp://*:{PORT}")

    try:
        while True:
            raw = socket.recv_string()
            print(f"[geocoder] Received: {raw}")
            response = handle_request(raw)
            print(f"[geocoder] Replying: {response}")
            socket.send_string(response)
    except KeyboardInterrupt:
        print()
        print("[geocoder] Shutting down.")
    finally:
        socket.close()
        context.term()


if __name__ == "__main__":
    main()
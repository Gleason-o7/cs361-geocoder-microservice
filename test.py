# Test client for the Geocoder microservice.
# Start the service in another terminal first:
#     python3 geocoder_service.py
# Then run:
#     python3 test.py

import json
import zmq


PORT = 5556


def call(label, payload):
    context = zmq.Context()
    socket = context.socket(zmq.REQ)
    socket.connect(f"tcp://localhost:{PORT}")
    print("-" * 62)
    print(label)
    print(f"  SENT     : {json.dumps(payload)}")
    socket.send_string(json.dumps(payload))
    reply = socket.recv_string()
    print(f"  RECEIVED : {reply}")
    print()
    socket.close()
    context.term()


def main():
    print("\n=== GEOCODER TESTS ===\n")

    call("TEST 1: get_coords for Portland, OR",
         {"action": "get_coords", "place": "Portland, OR"})

    call("TEST 2: get_coords for Mirror Lake",
         {"action": "get_coords", "place": "Mirror Lake"})

    call("TEST 3: get_coords for an unknown place",
         {"action": "get_coords", "place": "Atlantis"})

    call("TEST 4: get_drive_time Portland -> Mirror Lake",
         {"action": "get_drive_time",
          "home_city": "Portland, OR", "trail_name": "Mirror Lake"})

    call("TEST 5: get_drive_time Spokane -> Enchantments Core",
         {"action": "get_drive_time",
          "home_city": "Spokane, WA", "trail_name": "Enchantments Core"})

    call("TEST 6: get_drive_time with bad combo",
         {"action": "get_drive_time",
          "home_city": "Atlantis", "trail_name": "Mirror Lake"})

    call("TEST 7: unsupported action",
         {"action": "make_coffee"})


if __name__ == "__main__":
    main()
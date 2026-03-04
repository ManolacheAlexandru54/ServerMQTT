import json
import os
import threading

file_lock = threading.Lock()


class BytesEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, bytes):
            return obj.hex()
        return super().default(obj)

def save_packet(packet_dict):
    filename = "mqtt_decoded.json"
    
    with file_lock:

        if os.path.exists(filename) and os.path.getsize(filename) > 0:
            try:
                with open(filename, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except json.JSONDecodeError:
                 data = {}
        else:
            data = {}


        if data:

            try:
                max_key = max(int(k) for k in data.keys())
                next_index = max_key + 1
            except ValueError:

                 next_index = len(data) + 1
        else:
            next_index = 1
            
        data[str(next_index)] = packet_dict
        
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False, cls=BytesEncoder)

USERS_FILE = "users.json"

def load_users():
    if not os.path.exists(USERS_FILE):
        default_users = {
    "admin": "admin",
    "client": "pass",
    "client1": "pass1",
    "client2": "pass2",
    "client3": "pass3",
    "client4": "pass4",
    "client5": "pass5",
    "client6": "pass6",
    "mano": "mano",
    "iedi": "iedi",
    "debug1": "debug1",
    "debug2": "debug2",
    "debug3": "debug3",
    "debug4": "debug4"
}
        with open(USERS_FILE, "w") as f:
            json.dump(default_users, f)
        return default_users
    
    try:
        with open(USERS_FILE, "r") as f:
            return json.load(f)
    except Exception:
        return {}

def check_credentials(username, password):
    if not username:
        return False
    users = load_users()
    stored_pass = users.get(username)
    if stored_pass and stored_pass == password:
        return True
    return False

SESSIONS_FILE = "sessions.json"
RETAINED_FILE = "retained.json"

def save_sessions(sessions_dict):
    with file_lock:
        with open(SESSIONS_FILE, "w", encoding="utf-8") as f:
            json.dump(sessions_dict, f, indent=4, ensure_ascii=False, cls=BytesEncoder)

def load_sessions():
    if not os.path.exists(SESSIONS_FILE):
        return {}
    try:
        with open(SESSIONS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def save_retained(retained_dict):
    with file_lock:
        with open(RETAINED_FILE, "w", encoding="utf-8") as f:
            json.dump(retained_dict, f, indent=4, ensure_ascii=False, cls=BytesEncoder)

def load_retained():
    if not os.path.exists(RETAINED_FILE):
        return {}
    try:
        with open(RETAINED_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

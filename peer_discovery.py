import json
import socket
import time

PORT = 6000
peers_file = 'peers.json'

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(('', PORT))

def get_own_ip():
    """Find this computer's LAN address, so we can ignore our own announcements."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(('10.255.255.255', 1))  # sends nothing, only picks a route
            return s.getsockname()[0]
        except OSError:
            return socket.gethostbyname(socket.gethostname())

def load_peers():
    try:
        with open(peers_file, 'r') as f:
            return json.load(f)
    except:
        return {}

def save_peers(peers):
    with open(peers_file, 'w') as f:
        json.dump(peers, f, indent=4)

print("Listening for peers...")
self_ip = get_own_ip()
while True:
    data, addr = sock.recvfrom(1024)
    peer_ip=addr[0]
    if peer_ip==self_ip:
        continue
    try:
        msg = json.loads(data.decode())
        username = msg["username"]

        peers = load_peers()
        peers[peer_ip] = {
            "username": username,
            "last_seen": time.time()
        }
        save_peers(peers)

        print(f"{username} is online from {peer_ip}")
    except Exception as e:
        print(f"Error: {e}")

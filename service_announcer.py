import socket
import json
import sys
import time

PORT = 6000
# Works on most home networks. If peers are not found, pass your network's own
# broadcast address, for example: python service_announcer.py 192.168.1.255
BROADCAST_IP = sys.argv[1] if len(sys.argv) > 1 else '255.255.255.255'

username = input("Enter your username: ")
message = json.dumps({"username": username})

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

while True:
    sock.sendto(message.encode(), (BROADCAST_IP, PORT))
    print(f"Broadcasted: {message}")
    time.sleep(8)

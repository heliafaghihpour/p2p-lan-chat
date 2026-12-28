#!/usr/bin/env python3
import socket
import json
import threading
import time
import base64
import pyDes
import os

# Diffie–Hellman parameters 
p = 19
g = 2
MAX_MESSAGE_BYTES = 1_000_000

def load_peers():

    if not os.path.exists("peers.json"):
        print("No peers discovered.")
        return {}
    with open("peers.json", "r") as f:
        peers = json.load(f)
    return peers




def derive_des_key(shared_key: int) -> bytes:
    """Zero-pad the integer to 8 bytes for DES."""
    return str(shared_key).zfill(8).encode('utf-8')



def decrypt_message(b64_cipher: str, shared_key: int) -> str:
    """Base64-decode, then DES-CBC + PKCS5-unpad."""
    raw = base64.b64decode(b64_cipher)
    des_key = derive_des_key(shared_key)
    cipher = pyDes.des(
        des_key,
        pyDes.CBC,
        IV=b"\0"*8,
        padmode=pyDes.PAD_PKCS5
    )
    return cipher.decrypt(raw).decode('utf-8')


def log_message(username, message, direction):
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
    log_entry = f"[{timestamp}] {direction} from {username} : {message}\n"
    with open("chat_history.log", "a", encoding="utf-8") as log_file:
        log_file.write(log_entry)

def receive_json(conn):
    """Read until a complete JSON message has arrived.

    TCP is a stream, so a long message can arrive in several pieces.
    Returns None if the other side closes the connection first.
    """
    data = b""
    while True:
        chunk = conn.recv(4096)
        if not chunk:
            return None
        data += chunk
        if len(data) > MAX_MESSAGE_BYTES:
            raise ValueError("Message is too long")
        try:
            return json.loads(data.decode("utf-8"))
        except ValueError:
            continue  # incomplete so far


def handle_client(conn, addr):
    peers = load_peers()  
    sender = peers.get(addr[0], {}).get('username', addr[0])

    shared_key = None
    
    try:
        #  Receive initiator's public DH key
        msg = receive_json(conn)
        if msg is None:
            return

        if "key" in msg:
            #  complete DH 
            A = int(msg["key"])
            b = int(input("Enter your secret number (for Diffie–Hellman): "))
            B = pow(g, b, p)
            conn.sendall(json.dumps({"key": str(B)}).encode())
            shared_key = pow(A, b, p)
            print(f"Secure chat with {sender}, shared_key={shared_key}")

            #  receive encrypted message
            incoming = receive_json(conn)
            if incoming and "encrypted" in incoming:
                plaintext = decrypt_message(incoming["encrypted"], shared_key)
                print(f"[secured message] {sender} ▶▶ {plaintext}")
                log_message(sender, plaintext, "RECEIVED")


            else:
                print("❌ Expected 'encrypted' field, got:", incoming)

        elif "unencrypted message" in msg:
            # for unsecured
            text = msg["unencrypted message"]
            print(f"[message]  {sender} ▶▶ {text}")
            log_message(sender, text, "RECEIVED")

    except Exception as e:
        print(f"Error handling {addr}: {e}")
    finally:
        conn.close()


def start_server():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind(("", 6001))
    server_socket.listen(5)
    print("Chat Responder listening on port 6001...")
    while True:
        conn, addr = server_socket.accept()
        client_thread = threading.Thread(target=handle_client, args=(conn, addr))
        client_thread.start()

if __name__ == "__main__":
    start_server()

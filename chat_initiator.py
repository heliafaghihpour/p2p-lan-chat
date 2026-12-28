#!/usr/bin/env python3
import socket
import json
import time
import os
import base64
import pyDes

# Diffie–Hellman parameters 
p = 19
g = 2
MAX_MESSAGE_BYTES = 1_000_000

def derive_des_key(shared_key: int) -> bytes:
    """
    Make an 8-byte key for DES from the integer shared_key.
    """
    # zero-pad to 8 chars, then UTF-8
    return str(shared_key).zfill(8).encode('utf-8')

def encrypt_message(message: str, shared_key: int) -> str:
    des_key = derive_des_key(shared_key)
    cipher = pyDes.des(des_key,
                       pyDes.CBC,
                       IV=b"\0" * 8,
                       padmode=pyDes.PAD_PKCS5)
    encrypted = cipher.encrypt(message.encode('utf-8'))
    return base64.b64encode(encrypted).decode('utf-8')


def log_message(username, message, direction):

    timestamp = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
    log_entry = f"[{timestamp}] {direction} to {username} : {message}\n"
    with open("chat_history.log", "a", encoding="utf-8") as log_file:
        log_file.write(log_entry)


def load_peers():

    if not os.path.exists("peers.json"):
        print("No peers discovered.")
        return {}
    with open("peers.json", "r") as f:
        peers = json.load(f)
    return peers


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


def display_users(peers):

    current_time = time.time()
    print("\nDiscovered Users:")
    for ip, info in peers.items():
        username = info.get("username", "Unknown")
        last_seen = info.get("last_seen", 0)
        status = "Online" if current_time - last_seen <= 10 else "Away"
        print(f"  {username} ({status}) - {ip}")


def initiate_chat():
    peers = load_peers()
    if not peers:
        return
    target_username = input("Enter the username to chat with: ").strip()
    target_ip = None
    for ip, info in peers.items():
        if info.get("username") == target_username:
            target_ip = ip
            break
    if not target_ip:
        print("User not found.")
        return

    secure_choice = input("Do you want secure chat? (yes/no): ").strip().lower()

    try:
        
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect((target_ip, 6001))
            if secure_choice == "yes":

                a = int(input("Enter your secret number (for Diffie–Hellman): "))

                A = pow(g, a, p)

                s.sendall(json.dumps({"key": str(A)}).encode())


                # Wait to receive the remote peer's key.
                response = receive_json(s)
                if response and "key" in response:
                    B = int(response["key"])
                    # Compute the shared key: shared_key = (B^a mod p)
                    shared_key = pow(B, a, p)
                    print(f"Secure channel established with shared key: {shared_key}")

                    # Allow the user to type their message.
                    message = input("Enter your message: ")

                    encrypted = encrypt_message(message, shared_key)

                    s.sendall(json.dumps({"encrypted": encrypted}).encode())

                    log_message(target_username, message, "SENT")
                else:
                    print("Invalid key exchange response.")
            else:
                # Unsecure Chat
                message = input("Enter your message: ")
                unencrypted_json = json.dumps({"unencrypted message": message})
                s.sendall(unencrypted_json.encode())

                log_message(target_username, message, "SENT")
    except Exception as e:
        print(f"Error initiating chat with {target_username}: {e}")


def view_history():

    if os.path.exists("chat_history.log"):
        with open("chat_history.log", "r", encoding="utf-8") as f:
            history = f.read()
            print("\nChat History:")
            print(history)
    else:
        print("No chat history found.")


def main():

    while True:
        print("\nOptions: Users, Chat, History, Exit")
        choice = input("Enter your choice: ").strip().lower()
        if choice == "users":
            peers = load_peers()
            display_users(peers)
        elif choice == "chat":
            initiate_chat()
        elif choice == "history":
            view_history()
        elif choice == "exit":
            break
        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()

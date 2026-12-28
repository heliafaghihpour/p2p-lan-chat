# P2P LAN Chat

A peer-to-peer chat app for computers on the same local network. There is no central server: computers find each other automatically and then exchange messages directly, either in plain text or encrypted.

Written in Python with sockets and threads.

> **For learning, not for private messages.** The encryption shows how a key exchange works, but it is easy to break. See [Security](#security).

## How it works

Each computer runs four small programs:

| Program | Protocol | Role |
|---|---|---|
| `service_announcer.py` | UDP broadcast, port 6000 | Announces your username every 8 seconds |
| `peer_discovery.py` | UDP, port 6000 | Listens for other users and saves them to `peers.json` |
| `chat_responder.py` | TCP, port 6001 | Receives messages |
| `chat_initiator.py` | TCP, port 6001 | Menu to list users, send a message and view history |

A secure message works like this:

1. Both users enter a secret number, and the programs exchange public keys using Diffie–Hellman.
2. Each side calculates the same shared key without ever sending it.
3. The message is encrypted with DES, sent, and decrypted by the other side.

Messages are sent as JSON and saved with a timestamp in `chat_history.log`.

## Run it

Requires Python 3.6 or newer. On every computer:

```bash
pip install -r requirements.txt
```

Then start each program in its own terminal, from the project folder:

```bash
python service_announcer.py
python peer_discovery.py
python chat_responder.py
python chat_initiator.py
```

If the computers don't find each other, pass your network's broadcast address, for example `python service_announcer.py 192.168.1.255`, and check that the firewall allows ports 6000 and 6001.

## Example

```text
Options: Users, Chat, History, Exit
Enter your choice: chat
Enter the username to chat with: yasmin
Do you want secure chat? (yes/no): yes
Enter your secret number (for Diffie–Hellman): 7
Secure channel established with shared key: 10
Enter your message: hello
```

In this example Yasmin entered 5 as her secret number. A user shows as **Online** if they were heard from in the last 10 seconds, and as **Away** otherwise.

## Tests

```bash
python -m unittest -v
```

The tests cover the key exchange, encryption, and messages too long to arrive in one piece.

## Security

These choices keep the example simple, and make it unsafe for real use:

- The Diffie–Hellman numbers are tiny (p = 19, g = 2), so there are at most 18 possible keys.
- DES is an outdated cipher, used here with a fixed IV.
- Users are not verified, so anyone on the network could use someone else's name.

A real app would use TLS or a modern library such as `cryptography`.

## Limitations

- Works only within one local network.
- Each connection sends one message; there is no continuous chat session.

## Authors

Built by a team of two as a term project for Introduction to Computer Networks at Bahçeşehir University, Spring 2025.

- **Helia Faghihpour:** `peer_discovery.py`, `chat_responder.py`
- **Yasmin Suleyman:** `service_announcer.py`, `chat_initiator.py`

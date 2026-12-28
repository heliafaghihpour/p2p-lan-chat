"""Run with: python -m unittest -v"""
import json
import socket
import threading
import unittest

import chat_initiator
import chat_responder


class ChatTests(unittest.TestCase):
    def test_both_sides_derive_the_same_key(self):
        p, g = chat_initiator.p, chat_initiator.g
        self.assertEqual((p, g), (chat_responder.p, chat_responder.g))
        for a in range(1, p):
            for b in range(1, p):
                self.assertEqual(pow(pow(g, b, p), a, p), pow(pow(g, a, p), b, p))

    def test_encrypted_message_can_be_decrypted(self):
        for text in ("hello", "", "nasılsın? çok güzel", "سلام", "x" * 5000):
            encrypted = chat_initiator.encrypt_message(text, 14)
            self.assertNotEqual(encrypted, text)
            self.assertEqual(chat_responder.decrypt_message(encrypted, 14), text)

    def test_long_message_is_received_whole(self):
        for module in (chat_initiator, chat_responder):
            left, right = socket.socketpair()
            with left, right:
                message = {"unencrypted message": "ğ" * 50_000}
                sender = threading.Thread(target=left.sendall, args=(json.dumps(message).encode(),))
                sender.start()
                self.assertEqual(module.receive_json(right), message)
                sender.join()

    def test_closed_connection_returns_none(self):
        left, right = socket.socketpair()
        left.close()
        with right:
            self.assertIsNone(chat_responder.receive_json(right))


if __name__ == "__main__":
    unittest.main()

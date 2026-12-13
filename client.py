"""
QUIZ CLIENT - har player apne terminal mein ye chalata hai.
Ek thread server ke messages print karta hai, main thread tumhara type kiya hua bhejta hai.
"""
import os
import socket
import threading

PORT = 5000
host = input("Server IP (just press Enter if server is on this laptop): ").strip() or "127.0.0.1"

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.connect((host, PORT))


def receive():
    for line in sock.makefile("r"):
        print(line, end="")
    print("Disconnected from server.")
    os._exit(0)


threading.Thread(target=receive, daemon=True).start()

try:
    while True:
        sock.sendall((input() + "\n").encode())
except (EOFError, KeyboardInterrupt, OSError):
    pass

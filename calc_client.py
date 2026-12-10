"""Lab 1 - IPC. PROCESS 2: Calculator CLIENT (TCP).
Sends 'num1 operator num2' to the server and prints the answer. Does NOT calculate."""
import socket
import sys

HOST = sys.argv[1] if len(sys.argv) > 1 else "localhost"
PORT = 5000


def main():
    # 1. Create a TCP socket and connect to the server (IP + port)
    with socket.create_connection((HOST, PORT)) as sock, \
            sock.makefile("r") as reader, sock.makefile("w") as writer:
        print(f"[CLIENT] Connected to {HOST}:{PORT}")
        while True:
            try:
                line = input("[CLIENT] Enter expression (e.g. 12 * 5) or QUIT: ").strip()
            except EOFError:
                line = "QUIT"
            if not line:
                continue
            print(f"[CLIENT] Sending  : {line}")       # 2. send request
            writer.write(line + "\n"); writer.flush()
            reply = reader.readline().strip()          # 3. wait for reply
            print(f"[CLIENT] Received : {reply}")
            if line.upper() == "QUIT":
                break
        print("[CLIENT] Done. Connection closed.")


if __name__ == "__main__":
    main()

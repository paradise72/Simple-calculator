"""Lab 1 - IPC. PROCESS 1: Calculator SERVER (TCP).
Listens on a port, receives 'num1 operator num2', computes, sends result back."""
import re
import socket

HOST = "0.0.0.0"   # listen on all interfaces
PORT = 5000


# A number: optional sign, digits with optional decimal part (e.g. 12, -3.5, .5)
NUMBER = r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)"
# num1 operator num2 -- spaces around the operator are optional ("15+4" or "15 + 4")
EXPR = re.compile(rf"^\s*({NUMBER})\s*([-+*/])\s*({NUMBER})\s*$")


def fmt(x):
    """Show 19.0 as 19, but keep 1.2 as 1.2."""
    return str(int(x)) if x.is_integer() else str(x)


def compute(request):
    """The ONLY place calculation happens - the client never computes."""
    match = EXPR.match(request)
    if not match:
        return "ERROR: format is  num1 operator num2  (operators: + - * /)"
    a, op, b = float(match.group(1)), match.group(2), float(match.group(3))
    if op == "+":
        return f"RESULT: {fmt(a + b)}"
    if op == "-":
        return f"RESULT: {fmt(a - b)}"
    if op == "*":
        return f"RESULT: {fmt(a * b)}"
    if b == 0:                      # op is "/"
        return "ERROR: Can't divide a number by zero"
    return f"RESULT: {fmt(a / b)}"


def main():
    # 1. Create a TCP socket (AF_INET = internet domain, SOCK_STREAM = TCP)
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))   # 2. bind to IP + port
        server.listen(1)            # 3. start listening
        print(f"[SERVER] Listening on port {PORT} ... waiting for client")

        conn, addr = server.accept()  # 4. blocks until a client connects
        with conn, conn.makefile("r") as reader, conn.makefile("w") as writer:
            print(f"[SERVER] Client connected from {addr}")
            for line in reader:       # 5. receive -> compute -> send
                request = line.strip()
                print(f"[SERVER] Received : {request}")
                if request.upper() == "QUIT":
                    writer.write("BYE\n"); writer.flush()
                    break
                reply = compute(request)
                print(f"[SERVER] Sending  : {reply}")
                writer.write(reply + "\n"); writer.flush()
        print("[SERVER] Client disconnected. Shutting down.")


if __name__ == "__main__":
    main()

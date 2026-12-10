# Simple Calculator (Lab 1 - IPC)

A client/server calculator that shows inter-process communication over TCP sockets.
The client only sends expressions; all calculation happens on the server.

## Files

- `calc_server.py` - TCP server on port 5000. Receives `num1 operator num2`, computes it, and sends back `RESULT: ...` or `ERROR: ...`.
- `calc_client.py` - console client. Reads expressions from the keyboard and sends them to the server.
- `web_client.py` - browser client. Connects to the server over TCP and serves a calculator page on port 8080.
- `console_log_python.txt` - sample output from a server/client session.

## Running

```
python calc_server.py
python calc_client.py [server_host]     # console client
python web_client.py [server_host]      # then open http://localhost:8080
```

Supported operators: `+ - * /`. Type `QUIT` to close the console client.

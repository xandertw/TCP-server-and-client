import socket
import sys
from pathlib import Path

HOST = "0.0.0.0"
BUFFER_SIZE = 4096
ENCODING = "utf-8"
SERVER_DIR = Path("./server_files")

def send_line(conn, text):
    if not text.endswith("\n"):
        text += "\n"
    conn.sendall(text.encode(ENCODING))

def recv_line(conn):
    data = bytearray()
    while True:
        ch = conn.recv(1)
        if not ch:
            return ""
        if ch == b"\n":
            break
        data.extend(ch)
    return data.decode(ENCODING)

def handle_client(conn, addr):
    while True:
        line = recv_line(conn)
        if line == "":
            break

        parts = line.strip().split()
        if not parts:
            send_line(conn, "ERROR")
            continue

        cmd = parts[0].upper()

        if cmd == "LIST":
            files = []
            for f in SERVER_DIR.iterdir():
                if f.is_file():
                    files.append(f.name)
            send_line(conn, "OK " + str(len(files)))
            for name in files:
                send_line(conn, name)

        elif cmd == "UPLOAD":
            if len(parts) < 3:
                send_line(conn, "ERROR")
                continue

            filename = parts[1]
            if "/" in filename or "\\" in filename:
                send_line(conn, "ERROR")
                continue

            try:
                size = int(parts[2])
            except:
                send_line(conn, "ERROR")
                continue

            SERVER_DIR.mkdir(exist_ok=True)
            path = SERVER_DIR / filename
            remaining = size

            with open(path, "wb") as f:
                while remaining > 0:
                    chunk = conn.recv(min(BUFFER_SIZE, remaining))
                    if not chunk:
                        break
                    f.write(chunk)
                    remaining -= len(chunk)

            if remaining == 0:
                send_line(conn, "OK Uploaded")
            else:
                send_line(conn, "ERROR")

        elif cmd == "DOWNLOAD":
            if len(parts) < 2:
                send_line(conn, "ERROR")
                continue

            filename = parts[1]
            if "/" in filename or "\\" in filename:
                send_line(conn, "ERROR")
                continue

            path = SERVER_DIR / filename
            if not path.exists():
                send_line(conn, "ERROR File not found")
                continue

            size = path.stat().st_size
            send_line(conn, f"OK {size}")

            with open(path, "rb") as f:
                while True:
                    chunk = f.read(BUFFER_SIZE)
                    if not chunk:
                        break
                    conn.sendall(chunk)

        elif cmd == "QUIT":
            send_line(conn, "OK Bye")
            break

        else:
            send_line(conn, "ERROR Unknown command")

    conn.close()

def main():
    port = int(sys.argv[1])
    SERVER_DIR.mkdir(exist_ok=True)
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind((HOST, port))
    s.listen(1)

    while True:
        conn, addr = s.accept()
        handle_client(conn, addr)

if __name__ == "__main__":
    main()

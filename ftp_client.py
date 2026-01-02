import socket
import sys
from pathlib import Path

BUFFER_SIZE = 4096
ENCODING = "utf-8"

def send_line(sock, text):
    if not text.endswith("\n"):
        text += "\n"
    sock.sendall(text.encode(ENCODING))

def recv_line(sock):
    data = bytearray()
    while True:
        ch = sock.recv(1)
        if not ch:
            return ""
        if ch == b"\n":
            break
        data.extend(ch)
    return data.decode(ENCODING)

def do_list(sock):
    send_line(sock, "LIST")
    status = recv_line(sock)
    print(status)
    if not status.startswith("OK"):
        return
    parts = status.split()
    if len(parts) < 2:
        return
    count = int(parts[1])
    for _ in range(count):
        print(recv_line(sock))

def do_upload(sock, filename):
    path = Path(filename)
    if not path.exists():
        print("no file")
        return
    size = path.stat().st_size
    send_line(sock, f"UPLOAD {path.name} {size}")
    with open(path, "rb") as f:
        while True:
            ch = f.read(BUFFER_SIZE)
            if not ch:
                break
            sock.sendall(ch)
    print(recv_line(sock))

def do_download(sock, filename):
    send_line(sock, f"DOWNLOAD {filename}")
    status = recv_line(sock)
    print(status)
    if not status.startswith("OK"):
        return
    parts = status.split()
    if len(parts) < 2:
        return
    size = int(parts[1])
    remaining = size
    with open(filename, "wb") as f:
        while remaining > 0:
            ch = sock.recv(min(BUFFER_SIZE, remaining))
            if not ch:
                break
            f.write(ch)
            remaining -= len(ch)

def main():
    host = sys.argv[1]
    port = int(sys.argv[2])

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((host, port))
    print("connected")

    while True:
        cmd = input("ftp> ").strip().split()
        if not cmd:
            continue
        c = cmd[0].lower()
        if c == "list":
            do_list(sock)
        elif c == "upload" and len(cmd) > 1:
            do_upload(sock, cmd[1])
        elif c == "download" and len(cmd) > 1:
            do_download(sock, cmd[1])
        elif c == "quit":
            send_line(sock, "QUIT")
            print(recv_line(sock))
            break
        else:
            print("unknown")
    sock.close()

if __name__ == "__main__":
    main()

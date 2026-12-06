"""Show the light states that the bridge sends back, like a Loxone virtual UDP input would receive them.

Usage: python3 tools/listen_feedback.py 7011
For a test from a PC, set the PC address as Miniserver for a short time.
"""

from __future__ import annotations

import argparse
import socket
import time

from logic import codec


def describe(data: bytes) -> str:
    text = data.decode("utf-8", errors="replace").strip()
    parts = text.split(";")
    if len(parts) != 3:
        return f"{text}  (unknown format)"
    try:
        value = codec.decode(codec.to_number(parts[2]))
    except codec.BadValueError:
        return f"{text}  (no light value)"
    return f"{text}  → {value}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("port", type=int)
    parser.add_argument("--host", default="127.0.0.1", help="own address to listen on (default: this PC only)")
    args = parser.parse_args()
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.bind((args.host, args.port))
        print(f"listening on {args.host}:{args.port} – stop with Ctrl+C")
        while True:
            data, addr = sock.recvfrom(4096)
            print(time.strftime("%H:%M:%S"), addr[0], describe(data))


if __name__ == "__main__":
    main()

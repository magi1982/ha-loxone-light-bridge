"""Send a light command to Home Assistant like a Loxone virtual UDP output does. Test tool, example data only.

Usage:
  python3 tools/send_command.py <ha-ip> 7010 kitchen_island 100100100      # RGB white 100 %
  python3 tools/send_command.py <ha-ip> 7010 kitchen_island 201002700      # 100 %, 2700 K
  python3 tools/send_command.py <ha-ip> 7010 kitchen_island 0 --prefix LB  # off

The bridge accepts only datagrams from the Miniserver address. For a test from a PC, set the PC address as
Miniserver for a short time (Settings → Devices & services → Loxone Light Bridge → ⋮ → Reconfigure).
"""

from __future__ import annotations

import argparse
import socket


def line(prefix: str, name: str, value: str) -> bytes:
    return f"{prefix};{name};{value}".encode()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("host")
    parser.add_argument("port", type=int)
    parser.add_argument("name")
    parser.add_argument("value")
    parser.add_argument("--prefix", default="LB")
    args = parser.parse_args()
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.sendto(line(args.prefix, args.name, args.value), (args.host, args.port))
    print(f"sent {line(args.prefix, args.name, args.value).decode()} to {args.host}:{args.port}")


if __name__ == "__main__":
    main()

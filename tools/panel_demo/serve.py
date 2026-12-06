"""Serve the demo page and the real panel.js on 127.0.0.1 (example data only). Usage: python3 tools/panel_demo/serve.py 8766"""

from __future__ import annotations

import functools
import http.server
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PANEL = HERE.parents[1] / "custom_components" / "loxone_light_bridge" / "frontend" / "panel.js"


class Handler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802 – name from the standard library
        path = self.path.split("?", 1)[0]
        if path == "/":
            self.path = "/demo.html"
        elif path == "/panel.js":
            data = PANEL.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/javascript")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        super().do_GET()


def main() -> None:
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8766
    http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(Handler, directory=str(HERE))).serve_forever()


if __name__ == "__main__":
    main()

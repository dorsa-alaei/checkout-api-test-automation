import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs

TESTDATA = Path(__file__).resolve().parent.parent / "testdata"

SCENARIOS = {
    "09120000001": "s1_happy_path.json",
    "09120000002": "s2_bnpl_blocked.json",
    "09120000003": "s3_insufficient_credit.json",
    "09120000004": "s4_inactive_option.json",
    "09120000005": "s5_multiple_defaults.json",
    "09120000006": "s6_missing_field.json",
    "09120000007": "s7_wrong_types.json",
    "09120000008": "s8_body_status_500.json",
    "09120000010": "s9_wallet_missing_source_id.json",
    "09120000011": "s10_bnpl_empty_options.json",
    "09120000012": "s11_lowercase_price_type.json",
    "09120000013": "s12_methods_not_array.json",
    "09120000014": "s13_option_not_object.json",
    "09120000015": "s14_option_missing_is_default.json",
    "09120000016": "s15_option_wrong_type.json",
    "09120000017": "s16_method_title_not_string.json",
}
HTTP_500_NUMBER = "09120000009"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlparse(self.path)
        if url.path != "/payment/":
            return self._send(404, {"error": "not found"})
        cell = parse_qs(url.query).get("CellNumber", [None])[0]
        if not cell:
            return self._send(400, {"error": "CellNumber is required"})
        if cell == HTTP_500_NUMBER:
            return self._send(500, {"error": "internal server error"})
        filename = SCENARIOS.get(cell)
        if filename is None:
            return self._send(404, {"error": "unknown CellNumber"})
        body = json.loads((TESTDATA / filename).read_text(encoding="utf-8"))
        self._send(200, body)

    def _send(self, code, payload):
        data = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt, *args):
        print(f"[mock] {fmt % args}")


def run(port=8080):
    server = HTTPServer(("127.0.0.1", port), Handler)
    print(f"Mock server on http://127.0.0.1:{port}")
    server.serve_forever()


if __name__ == "__main__":
    run(int(sys.argv[1]) if len(sys.argv) > 1 else 8080)
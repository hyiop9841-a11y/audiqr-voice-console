#!/usr/bin/env python3
"""AudiQR Local Bridge — standard-library-only Windows helper.
Listens on loopback only. It does not implement or guess Yarsa's proprietary protocol.
"""
import base64, ipaddress, json, socket, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

HOST, PORT = "127.0.0.1", 8765
VERSION = "0.1.0"
MAX_BODY = 8 * 1024 * 1024
ALLOWED_PORTS = {80, 443, 8080, 8000, 5000, 1883, 8883, 8888, 3000, 5001}

def private_ip(value):
    try:
        ip = ipaddress.ip_address(value)
    except ValueError:
        raise ValueError("Enter an IPv4 or IPv6 address, not a hostname.")
    if not ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_unspecified:
        raise ValueError("For safety, target must be a private LAN IP address.")
    return str(ip)

class Handler(BaseHTTPRequestHandler):
    server_version = "AudiQRLocalBridge/" + VERSION

    def log_message(self, fmt, *args):
        print("[bridge] " + (fmt % args))

    def headers_out(self, status=200, content_type="application/json; charset=utf-8"):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()

    def json_out(self, obj, status=200):
        raw = json.dumps(obj).encode("utf-8")
        self.headers_out(status)
        self.wfile.write(raw)

    def do_OPTIONS(self):
        self.headers_out(204)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/health":
            return self.json_out({"ok": True, "version": VERSION,
                                  "message": "Local bridge is ready."})
        if parsed.path == "/api/probe":
            q = parse_qs(parsed.query)
            try:
                ip = private_ip(q.get("ip", [""])[0])
                raw_ports = q.get("ports", ["80,443,8080,8000,5000,1883,8883"])[0]
                ports = []
                for token in raw_ports.split(","):
                    if token.strip():
                        p = int(token.strip())
                        if p not in ALLOWED_PORTS:
                            raise ValueError("Port %s is not in the permitted probe list." % p)
                        ports.append(p)
                if not ports or len(ports) > 12:
                    raise ValueError("Choose between 1 and 12 permitted ports.")
                opened = []
                for port in ports:
                    try:
                        with socket.create_connection((ip, port), timeout=0.8):
                            opened.append(port)
                    except OSError:
                        pass
                return self.json_out({"ok": True, "ip": ip, "open_ports": opened,
                                      "checked_ports": ports,
                                      "note": "TCP reachability only; not a device protocol check."})
            except Exception as e:
                return self.json_out({"error": str(e)}, 400)
        return self.json_out({"error": "Not found"}, 404)

    def do_POST(self):
        if urlparse(self.path).path != "/api/send":
            return self.json_out({"error": "Not found"}, 404)
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > MAX_BODY + 100000:
                raise ValueError("Request is empty or too large (maximum audio size 8 MB).")
            data = json.loads(self.rfile.read(length).decode("utf-8"))
            target = data.get("url", "")
            parsed = urlparse(target)
            if parsed.scheme != "http" or not parsed.hostname:
                raise ValueError("Use an http:// URL on your private LAN. HTTPS/device certificates are not handled.")
            ip = private_ip(parsed.hostname)
            port = parsed.port or 80
            if port not in ALLOWED_PORTS:
                raise ValueError("Target port is not in the permitted list: " + str(port))
            if parsed.username or parsed.password:
                raise ValueError("Do not put credentials in the URL.")
            mime = data.get("content_type", "application/octet-stream")
            allowed_mimes = {"audio/mpeg", "audio/wav", "audio/ogg",
                             "application/octet-stream", "text/plain; charset=utf-8",
                             "application/json"}
            if mime not in allowed_mimes:
                raise ValueError("Unsupported content type.")
            encoded = data.get("body_base64", "")
            try:
                payload = base64.b64decode(encoded, validate=True)
            except Exception:
                raise ValueError("Invalid base64 request body.")
            if not payload or len(payload) > MAX_BODY:
                raise ValueError("Payload must be between 1 byte and 8 MB.")
            path = parsed.path or "/"
            if parsed.query:
                path += "?" + parsed.query
            req = Request("http://%s:%d%s" % (ip, port, path), data=payload,
                          headers={"Content-Type": mime, "Content-Length": str(len(payload))},
                          method="POST")
            try:
                with urlopen(req, timeout=8) as response:
                    result = response.read(1200).decode("utf-8", "replace")
                    return self.json_out({"ok": True, "status": response.status,
                                          "response": result})
            except HTTPError as e:
                result = e.read(1200).decode("utf-8", "replace")
                return self.json_out({"error": "Device endpoint returned HTTP %s: %s" % (e.code, result),
                                      "status": e.code}, 502)
            except URLError as e:
                raise ValueError("Could not reach the configured endpoint: " + str(e.reason))
        except Exception as e:
            return self.json_out({"error": str(e)}, 400)

if __name__ == "__main__":
    print("AudiQR Local Bridge %s" % VERSION)
    print("Listening only on http://%s:%s" % (HOST, PORT))
    print("Keep this window open while using the GitHub Pages dashboard.")
    try:
        ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
    except KeyboardInterrupt:
        print("\nBridge stopped.")

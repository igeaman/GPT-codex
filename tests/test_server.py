import http.client
import os
import socketserver
import threading
import sys
import pathlib

# Ensure project root is on sys.path
sys.path.append(str(pathlib.Path(__file__).resolve().parents[1]))

from server import RecursiveFileHandler


def start_server(directory):
    handler = lambda *args, **kwargs: RecursiveFileHandler(*args, directory=directory, **kwargs)
    httpd = socketserver.TCPServer(("localhost", 0), handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd


def get(port, path):
    conn = http.client.HTTPConnection("localhost", port)
    conn.request("GET", path)
    return conn.getresponse()


def test_directory_traversal_forbidden(tmp_path):
    root = tmp_path / "root"
    root.mkdir()
    outside = tmp_path / "outside.txt"
    outside.write_text("outside")
    (root / "inside.txt").write_text("inside")

    httpd = start_server(str(root))
    port = httpd.server_address[1]
    try:
        resp = get(port, "/../")
        assert resp.status == 403
        body = resp.read().decode()
        assert "outside" not in body

        resp = get(port, "/%2e%2e/")
        assert resp.status == 403
    finally:
        httpd.shutdown()
        httpd.server_close()

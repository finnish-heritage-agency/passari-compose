"""
Minimal mock of the MuseumPlus (Zetcom RIA) web service for local development.

Serves the subset of the API used by Passari from a directory tree:

    GET  /ria-ws/application/session                    -> data/session.xml
    GET  /ria-ws/application/module/Object/<id>         -> data/module/Object/<id>.xml
    GET  /ria-ws/application/module/Object/<id>/export/<report> -> .../<report>.xml
    GET  /ria-ws/application/module/Multimedia/<id>     -> data/module/Multimedia/<id>.xml
    GET  /ria-ws/application/module/Multimedia/<id>/attachment
                                                        -> data/module/Multimedia/<id>/attachment
    POST /ria-ws/application/module/<Module>/search    -> built from all data/module/<Module>/*.xml
    PUT  /ria-ws/application/module/Object/<id>/<field> -> 204 if the object exists

Add an object by dropping its XML (and its Multimedia XML + attachment file)
into the data directory; no restart is needed.
"""
import os
import re
import sys
import xml.etree.ElementTree as ET
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

NS = "http://www.zetcom.com/ria/ws/module"
SEARCH_NS = "http://www.zetcom.com/ria/ws/module/search"
PREFIX = "/ria-ws/application"

DATA_DIR = Path(os.environ.get("MOCK_DATA_DIR", "/data")).resolve()

ET.register_namespace("", NS)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        sys.stderr.write("%s %s\n" % (self.address_string(), fmt % args))

    def _path(self):
        path = self.path.split("?")[0]
        if not path.startswith(PREFIX):
            return None
        return path[len(PREFIX):].strip("/")

    def _safe(self, relative):
        """Resolve a path inside DATA_DIR, refusing path traversal"""
        full = (DATA_DIR / relative).resolve()
        if DATA_DIR != full and DATA_DIR not in full.parents:
            return None
        return full

    def _send(self, status, body=b"", content_type="application/xml"):
        self.send_response(status)
        if body:
            self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, path, content_type):
        if path is None or not path.is_file():
            return self._send(404)
        self._send(200, path.read_bytes(), content_type)

    def do_GET(self):
        path = self._path()
        if path is None:
            return self._send(404)

        if path == "session":
            return self._send_file(self._safe("session.xml"), "application/xml")

        if path.endswith("/attachment"):
            return self._send_file(
                self._safe(path), "application/octet-stream"
            )

        self._send_file(self._safe(path + ".xml"), "application/xml")

    def do_PUT(self):
        path = self._path() or ""
        self.rfile.read(int(self.headers.get("Content-Length") or 0))
        match = re.fullmatch(r"module/Object/(\d+)/.+", path)
        exists = match and self._safe(f"module/Object/{match[1]}.xml")
        self._send(204 if exists and exists.is_file() else 404)

    def do_POST(self):
        path = self._path() or ""
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        match = re.fullmatch(r"module/(\w+)/search", path)
        if not match:
            return self._send(404)

        module = match[1]
        search = ET.fromstring(body).find(f".//{{{SEARCH_NS}}}search")
        limit = int(search.attrib.get("limit", 100))
        offset = int(search.attrib.get("offset", 0))

        items = []
        module_dir = self._safe(f"module/{module}")
        for file_ in sorted(module_dir.glob("*.xml")):
            item = ET.parse(file_).getroot().find(
                f".//{{{NS}}}moduleItem"
            )
            if item is not None:
                # Single-item documents copied from the unit tests have
                # unrelated __id values; Passari expects the search result
                # __id to match the id used in the module URL.
                value = item.find(
                    f"{{{NS}}}systemField[@name='__id']/{{{NS}}}value"
                )
                if value is not None:
                    value.text = item.attrib["id"]
                items.append(item)

        # Same ordering as the real search: ascending by __id
        items.sort(key=lambda item: int(item.attrib["id"]))

        root = ET.Element(f"{{{NS}}}application")
        modules = ET.SubElement(root, f"{{{NS}}}modules")
        module_elem = ET.SubElement(
            modules, f"{{{NS}}}module",
            name=module, totalSize=str(len(items))
        )
        module_elem.extend(items[offset:offset + limit])

        self._send(
            200, ET.tostring(root, encoding="utf-8", xml_declaration=True)
        )


if __name__ == "__main__":
    port = int(os.environ.get("MOCK_PORT", "8080"))
    print(f"Mock MuseumPlus serving {DATA_DIR} on port {port}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()

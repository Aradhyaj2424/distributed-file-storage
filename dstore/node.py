import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from socketserver import ThreadingMixIn
from typing import Optional

from .common import ensure_dir


class StorageNode:
    def __init__(self, node_id: str, host: str, port: int, storage_dir: str):
        self.node_id = node_id
        self.host = host
        self.port = port
        self.storage_dir = storage_dir
        self.chunks_dir = os.path.join(self.storage_dir, "chunks")
        ensure_dir(self.chunks_dir)

    def chunk_path(self, chunk_id: str) -> str:
        return os.path.join(self.chunks_dir, f"{chunk_id}.chunk")

    def store_chunk(self, chunk_id: str, data: bytes) -> None:
        path = self.chunk_path(chunk_id)
        with open(path, "wb") as handle:
            handle.write(data)

    def retrieve_chunk(self, chunk_id: str) -> Optional[bytes]:
        path = self.chunk_path(chunk_id)
        if not os.path.exists(path):
            return None
        with open(path, "rb") as handle:
            return handle.read()

    def has_chunk(self, chunk_id: str) -> bool:
        return os.path.exists(self.chunk_path(chunk_id))

    def list_chunks(self) -> list[str]:
        return [name[:-6] for name in os.listdir(self.chunks_dir) if name.endswith(".chunk")]

    def run_server(self) -> None:
        class NodeRequestHandler(BaseHTTPRequestHandler):
            def do_POST(self_inner):
                if not self_inner.path.startswith("/chunks/"):
                    self_inner.send_error(404, "Endpoint not found")
                    return

                chunk_id = self_inner.path[len("/chunks/") :].strip("/")
                content_length = int(self_inner.headers.get("Content-Length", "0"))
                chunk_data = self_inner.rfile.read(content_length)
                self.store_chunk(chunk_id, chunk_data)
                self_inner.send_response(201)
                self_inner.end_headers()

            def do_GET(self_inner):
                if self_inner.path == "/status":
                    response = {
                        "node_id": self.node_id,
                        "port": self.port,
                        "chunk_count": len(self.list_chunks()),
                        "chunks": self.list_chunks(),
                    }
                    body = json.dumps(response).encode("utf-8")
                    self_inner.send_response(200)
                    self_inner.send_header("Content-Type", "application/json")
                    self_inner.send_header("Content-Length", str(len(body)))
                    self_inner.end_headers()
                    self_inner.wfile.write(body)
                    return

                if self_inner.path.startswith("/chunks/"):
                    chunk_id = self_inner.path[len("/chunks/") :].strip("/")
                    chunk_data = self.retrieve_chunk(chunk_id)
                    if chunk_data is None:
                        self_inner.send_error(404, "Chunk not found")
                        return
                    self_inner.send_response(200)
                    self_inner.send_header("Content-Type", "application/octet-stream")
                    self_inner.send_header("Content-Length", str(len(chunk_data)))
                    self_inner.end_headers()
                    self_inner.wfile.write(chunk_data)
                    return

                self_inner.send_error(404, "Endpoint not found")

            def log_message(self_inner, format: str, *args) -> None:
                return

        class ThreadedHTTPServer(ThreadingMixIn, HTTPServer):
            daemon_threads = True

        server_address = (self.host, self.port)
        httpd = ThreadedHTTPServer(server_address, NodeRequestHandler)
        print(f"Storage node {self.node_id} starting at http://{self.host}:{self.port}")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("Shutting down storage node")
            httpd.server_close()


def create_node(node_id: str, host: str, port: int, storage_dir: str) -> StorageNode:
    return StorageNode(node_id=node_id, host=host, port=port, storage_dir=storage_dir)

import json
import os
import urllib.error
import urllib.request
from typing import Any

from .common import compute_hash, split_chunks


class DistributedStorageClient:
    def __init__(self, node_urls: list[str], metadata_path: str = "metadata.json"):
        if not node_urls:
            raise ValueError("At least one node URL is required")
        self.node_urls = [url.rstrip("/") for url in node_urls]
        self.metadata_path = metadata_path
        self.metadata = self._load_metadata()

    def _load_metadata(self) -> dict[str, Any]:
        if os.path.exists(self.metadata_path):
            with open(self.metadata_path, "r", encoding="utf-8") as handle:
                return json.load(handle)
        return {}

    def _save_metadata(self) -> None:
        with open(self.metadata_path, "w", encoding="utf-8") as handle:
            json.dump(self.metadata, handle, indent=2)

    def _upload_chunk(self, node_url: str, chunk_id: str, chunk_data: bytes) -> None:
        endpoint = f"{node_url}/chunks/{chunk_id}"
        request = urllib.request.Request(endpoint, data=chunk_data, method="POST")
        request.add_header("Content-Type", "application/octet-stream")
        try:
            with urllib.request.urlopen(request, timeout=10) as response:
                if response.status != 201:
                    raise RuntimeError(f"Failed to upload chunk {chunk_id} to {node_url}")
        except urllib.error.HTTPError as exc:
            raise RuntimeError(f"Upload failed for {endpoint}: {exc.code} {exc.reason}") from exc

    def _download_chunk(self, node_url: str, chunk_id: str) -> bytes:
        endpoint = f"{node_url}/chunks/{chunk_id}"
        request = urllib.request.Request(endpoint, method="GET")
        try:
            with urllib.request.urlopen(request, timeout=10) as response:
                return response.read()
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                raise FileNotFoundError(f"Chunk {chunk_id} not found on node {node_url}") from exc
            raise

    def upload_file(self, file_path: str, storage_name: str, replication_factor: int = 2) -> None:
        if replication_factor < 1:
            raise ValueError("Replication factor must be at least 1")

        with open(file_path, "rb") as handle:
            data = handle.read()

        chunks = split_chunks(data)
        file_metadata: dict[str, Any] = {"size": len(data), "chunks": []}

        for index, chunk in enumerate(chunks):
            chunk_id = compute_hash(chunk)
            node_targets = [
                self.node_urls[(index + offset) % len(self.node_urls)]
                for offset in range(min(replication_factor, len(self.node_urls)))
            ]
            for node_url in node_targets:
                self._upload_chunk(node_url, chunk_id, chunk)
            file_metadata["chunks"].append({"id": chunk_id, "nodes": node_targets})

        self.metadata[storage_name] = file_metadata
        self._save_metadata()

    def download_file(self, storage_name: str, output_path: str) -> None:
        if storage_name not in self.metadata:
            raise KeyError(f"File '{storage_name}' is not known in metadata")

        chunks_info = self.metadata[storage_name]["chunks"]
        assembled = bytearray()

        for chunk in chunks_info:
            chunk_id = chunk["id"]
            last_error: Exception | None = None
            for node_url in chunk["nodes"]:
                try:
                    assembled.extend(self._download_chunk(node_url, chunk_id))
                    last_error = None
                    break
                except Exception as exc:
                    last_error = exc
            if last_error is not None:
                raise RuntimeError(f"Unable to download chunk {chunk_id}: {last_error}") from last_error

        with open(output_path, "wb") as handle:
            handle.write(assembled)

    def list_files(self) -> list[str]:
        return list(self.metadata.keys())


def load_metadata(metadata_path: str = "metadata.json") -> dict[str, Any]:
    if os.path.exists(metadata_path):
        with open(metadata_path, "r", encoding="utf-8") as handle:
            return json.load(handle)
    return {}

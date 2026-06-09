import hashlib

CHUNK_SIZE = 1024 * 1024


def compute_hash(data: bytes) -> str:
    """Compute a SHA-256 hash for a chunk of bytes."""
    return hashlib.sha256(data).hexdigest()


def split_chunks(data: bytes, chunk_size: int = CHUNK_SIZE) -> list[bytes]:
    """Split bytes into fixed-size chunks."""
    return [data[i : i + chunk_size] for i in range(0, len(data), chunk_size)]


def ensure_dir(path: str) -> None:
    """Create a directory path if it does not exist."""
    import os

    os.makedirs(path, exist_ok=True)

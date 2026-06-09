# Distributed File Storage System

A lightweight Python project that demonstrates a distributed file storage system using multiple storage nodes.

## Features

- Chunked file upload
- Replication across multiple storage nodes
- Simple HTTP-based storage nodes
- Client-side metadata tracking and file retrieval
- Local metadata persistence in `metadata.json`

## Project layout

- `dstore/common.py` - hashing and chunking utilities
- `dstore/node.py` - storage node implementation and HTTP server
- `dstore/client.py` - distributed client for uploading/downloading files
- `dstore/cli.py` - command-line interface for node and client operations
- `tests/test_dstore.py` - basic node storage tests

## Quick start

1. Create and activate a virtual environment (recommended):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install the package in editable mode:

```powershell
pip install -e .
```

3. Start two or more storage nodes in separate terminals:

```powershell
python -m dstore node --port 8000 --storage-dir .\data\node1
python -m dstore node --port 8001 --storage-dir .\data\node2
```

4. Upload a file to the cluster:

```powershell
python -m dstore upload --nodes http://127.0.0.1:8000 http://127.0.0.1:8001 --file .\example.txt --name example.txt
```

5. Download the file again:

```powershell
python -m dstore download --nodes http://127.0.0.1:8000 http://127.0.0.1:8001 --name example.txt --output .\downloaded.txt
```

6. View known files and metadata:

```powershell
python -m dstore status --nodes http://127.0.0.1:8000 http://127.0.0.1:8001
```

## Running tests

```powershell
python -m unittest discover -s tests -v
```

## Notes

- This project is intended as an educational example and not a production-ready distributed storage system.
- Metadata is stored locally by the client in `metadata.json`.
- The replication factor is configurable in the upload command.

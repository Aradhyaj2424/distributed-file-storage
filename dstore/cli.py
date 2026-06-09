import argparse
import os
import sys

from .client import DistributedStorageClient
from .node import create_node


def run_node(args: argparse.Namespace) -> None:
    storage_dir = os.path.abspath(args.storage_dir)
    node_id = args.node_id or f"node-{args.port}"
    node = create_node(node_id=node_id, host=args.host, port=args.port, storage_dir=storage_dir)
    node.run_server()


def upload(args: argparse.Namespace) -> None:
    client = DistributedStorageClient(node_urls=args.nodes, metadata_path=args.metadata)
    client.upload_file(args.file, args.name, replication_factor=args.replication)
    print(f"Uploaded {args.file} as {args.name} to {len(args.nodes)} node(s)")


def download(args: argparse.Namespace) -> None:
    client = DistributedStorageClient(node_urls=args.nodes, metadata_path=args.metadata)
    client.download_file(args.name, args.output)
    print(f"Downloaded {args.name} to {args.output}")


def status(args: argparse.Namespace) -> None:
    client = DistributedStorageClient(node_urls=args.nodes, metadata_path=args.metadata)
    metadata = client.metadata
    print("Known files:")
    for name, info in metadata.items():
        print(f"- {name}: {info['size']} bytes, {len(info['chunks'])} chunk(s)")


def list_files(args: argparse.Namespace) -> None:
    client = DistributedStorageClient(node_urls=args.nodes, metadata_path=args.metadata)
    files = client.list_files()
    print("Stored files:")
    for file_name in files:
        print(f"- {file_name}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Distributed file storage CLI")
    parser.add_argument("--metadata", default="metadata.json", help="Path to local metadata file")

    subparsers = parser.add_subparsers(dest="command", required=True)

    node_parser = subparsers.add_parser("node", help="Start a storage node")
    node_parser.add_argument("--host", default="127.0.0.1", help="Host address to bind")
    node_parser.add_argument("--port", type=int, default=8000, help="Port for the storage node")
    node_parser.add_argument("--storage-dir", default="./data/node", help="Local storage directory for the node")
    node_parser.add_argument("--node-id", help="Identifier for the storage node")
    node_parser.set_defaults(func=run_node)

    upload_parser = subparsers.add_parser("upload", help="Upload a file to the distributed cluster")
    upload_parser.add_argument("--nodes", nargs="+", required=True, help="Storage node base URLs")
    upload_parser.add_argument("--file", required=True, help="Local file path to upload")
    upload_parser.add_argument("--name", required=True, help="Storage name for the file")
    upload_parser.add_argument("--replication", type=int, default=2, help="Replication factor for uploaded chunks")
    upload_parser.set_defaults(func=upload)

    download_parser = subparsers.add_parser("download", help="Download a file from the distributed cluster")
    download_parser.add_argument("--nodes", nargs="+", required=True, help="Storage node base URLs")
    download_parser.add_argument("--name", required=True, help="Storage name of the file")
    download_parser.add_argument("--output", required=True, help="Local output file path")
    download_parser.set_defaults(func=download)

    status_parser = subparsers.add_parser("status", help="Show known metadata and stored files")
    status_parser.add_argument("--nodes", nargs="+", required=True, help="Storage node base URLs")
    status_parser.set_defaults(func=status)

    list_parser = subparsers.add_parser("list", help="List tracked storage names")
    list_parser.add_argument("--nodes", nargs="+", required=True, help="Storage node base URLs")
    list_parser.set_defaults(func=list_files)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()

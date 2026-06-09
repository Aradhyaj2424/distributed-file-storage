import tempfile
import unittest

from dstore.common import compute_hash
from dstore.node import StorageNode


class TestStorageNode(unittest.TestCase):
    def test_node_roundtrip_storage(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            node = StorageNode(node_id="test-node", host="127.0.0.1", port=9000, storage_dir=temp_dir)
            content = b"distributed storage test"
            chunk_id = compute_hash(content)

            node.store_chunk(chunk_id, content)
            self.assertTrue(node.has_chunk(chunk_id))
            self.assertEqual(node.retrieve_chunk(chunk_id), content)
            self.assertIn(chunk_id, node.list_chunks())


if __name__ == "__main__":
    unittest.main()

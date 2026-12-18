import unittest,tempfile
from pathlib import Path
from toolkit import Vault,generate,strength,GROUPS
class Tests(unittest.TestCase):
    def test_generator(self):
        p=generate(16,GROUPS); self.assertEqual(len(p),16); self.assertTrue(all(any(c in g for c in p) for g in GROUPS))
    def test_strength(self): self.assertEqual(strength('abc'),'Weak'); self.assertEqual(strength('Abcdefgh123!'),'Strong')
    def test_vault(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'test.db'; v=Vault(p,'dummy-master-123'); v.add('example','demo','dummy-secret'); id=v.rows()[0][0]; self.assertEqual(v.reveal(id),'dummy-secret'); self.assertNotIn(b'dummy-secret',p.read_bytes()); v.db.close()
            with self.assertRaises(ValueError): Vault(p,'wrong-master-123')
            v=Vault(p,'dummy-master-123'); v.delete(id); self.assertEqual(v.rows(),[]); v.db.close()

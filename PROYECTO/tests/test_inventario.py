import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from proyecto_botilleria.app import initialize, inventory, movement


class InventoryTests(unittest.TestCase):
    def test_sale_purchase_and_rejection_preserve_inventory(self):
        with tempfile.TemporaryDirectory() as tmp:
            db=Path(tmp)/"demo.sqlite";initialize(db);initialize(db)
            self.assertEqual(len(inventory(db)),30)
            original=inventory(db)[0][4]
            movement("P001","venta",2,db);self.assertEqual(inventory(db)[0][4],original-2)
            movement("P001","compra",5,db);self.assertEqual(inventory(db)[0][4],original+3)
            with self.assertRaises(ValueError):movement("P001","venta",original+4,db)
            with self.assertRaises(ValueError):movement("P001","venta",-1,db)
            self.assertEqual(inventory(db)[0][4],original+3)
            with closing(sqlite3.connect(db)) as con:self.assertEqual(con.execute("SELECT COUNT(*) FROM movimientos").fetchone()[0],2)

if __name__ == "__main__":
    unittest.main()

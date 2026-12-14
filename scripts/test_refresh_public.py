import unittest
from refresh_public import parse_wdi

def row(value=42, year="2023", country="DOM"):
    return {"indicator":{"id":"EG.ELC.ACCS.ZS"},"countryiso3code":country,"date":year,"value":value}
class TestWDI(unittest.TestCase):
    def parse(self, rows):
        return parse_wdi([{"pages":1},rows],"EG.ELC.ACCS.ZS")
    def test_valid_and_null(self):
        self.assertEqual(self.parse([row(),row(None,"2024")]),[{"country":"DOM","year":2023,"value":42}])
    def test_invalid(self):
        for v in [-1,101,float("nan"),"42",True]:
            with self.assertRaises(ValueError):
                self.parse([row(v)])
    def test_missing_dom(self):
        with self.assertRaises(ValueError):
            self.parse([row(country="PAN")])
    def test_conflict(self):
        with self.assertRaises(ValueError):
            self.parse([row(40),row(41)])
    def test_pages(self):
        with self.assertRaises(ValueError):
            parse_wdi([{"pages":2},[row()]],"EG.ELC.ACCS.ZS")
if __name__ == "__main__":
    unittest.main()

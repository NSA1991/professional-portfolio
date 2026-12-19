import sys, unittest, io
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from extractor import *
from openpyxl import load_workbook
class DemoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=[extract_document(p.name,p.read_bytes()) for p in sorted((Path(__file__).resolve().parents[1]/'samples').iterdir())]
    def test_document_modes(self):
        self.assertEqual([r['method'] for r in self.rows],['Text','OCR','Text','Text','OCR'])
        self.assertFalse(any(r['error'] for r in self.rows))
        self.assertEqual(self.rows[0]['fields']['Total Amount']['value'],'1260.00')
        self.assertEqual(self.rows[1]['fields']['Total Amount']['value'],'84.500')
        self.assertEqual(self.rows[4]['fields']['Document Number']['value'],'REC-1005')
    def test_review_flags(self):
        self.assertNotIn('Customer',self.rows[2]['fields'])
        self.assertEqual(self.rows[3]['fields']['Total Amount']['status'],'conflict')
        self.assertEqual(self.rows[3]['fields']['Total Amount']['value'],'')
        self.assertEqual(self.rows[1]['fields']['Customer']['status'],'review')
    def test_workbook(self):
        wb=load_workbook(io.BytesIO(workbook_bytes(self.rows,DEFAULT_FIELDS)))
        self.assertEqual(wb.sheetnames,['Extracted data','Review log'])
        ws=wb.active
        self.assertEqual(ws.max_row,6)
        self.assertEqual(ws['H2'].value,'1260.00')
        self.assertIsNone(ws['F4'].value)
        self.assertIsNone(ws['H5'].value)
        self.assertEqual(ws['H5'].fill.fgColor.rgb[-6:],'FDE0DC')
        self.assertEqual(wb['Review log'].max_row,13)
    def test_injection(self):
        row={'name':'=BAD','method':'Text','pages':1,'fields':{'=FIELD':{'value':'=2+2','status':'confirmed','note':'test'}}}
        wb=load_workbook(io.BytesIO(workbook_bytes([row],['=FIELD'])))
        self.assertEqual(wb.active['A2'].data_type,'s')
        self.assertEqual(wb.active['D1'].data_type,'s')
        self.assertEqual(wb.active['D2'].data_type,'s')
    def test_bad_file(self):
        self.assertTrue(extract_document('bad.pdf',b'not a pdf')['error'])
if __name__=='__main__':unittest.main()

from pathlib import Path
import fitz
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent/'samples';ROOT.mkdir(exist_ok=True)
SAMPLES=[
('01_invoice_text.pdf','SALES INVOICE',[('Invoice Number','INV-1001'),('Invoice Date','2026-12-01'),('Customer','Cedar Example Trading'),('Currency','USD'),('Subtotal','1200.00'),('Tax Amount','60.00'),('Total Amount','1260.00'),('Supplier','Northwind Demo Supplies')],False),
('02_receipt_scanned.pdf','PAYMENT RECEIPT',[('Receipt Number','REC-1002'),('Date','2026-12-04'),('Customer','Harbour Sample Services'),('Currency','OMR'),('Total Amount','84.500')],True),
('03_invoice_missing.pdf','SALES INVOICE',[('Invoice Number','INV-1003'),('Date','2026-12-08'),('Currency','INR'),('Total Amount','7500.00'),('Supplier','Fictional Studio')],False),
('04_conflicting_total.pdf','UNRECONCILED INVOICE',[('Invoice Number','INV-1004'),('Date','2026-12-10'),('Customer','Maple Demo Industries'),('Currency','USD'),('Total Amount','550.00'),('Total Amount','570.00')],False),
('05_receipt_photo.png','PAYMENT RECEIPT',[('Receipt Number','REC-1005'),('Date','2026-12-11'),('Customer','Orchard Example Co'),('Currency','EUR'),('Total Amount','195.00')],True)]
def image(title,fields):
    im=Image.new('RGB',(1400,950),'#ffffff');d=ImageDraw.Draw(im)
    fontpath='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    f=ImageFont.truetype(fontpath,36); fs=ImageFont.truetype(fontpath,30)
    d.rectangle((0,0,1400,135),fill='#eaf0f1');d.text((72,35),title,font=f,fill='#163d42')
    d.text((72,155),'FICTIONAL TEST DOCUMENT - NOT A REAL INVOICE',font=fs,fill='#555555')
    for i,(k,v) in enumerate(fields):d.text((72,255+i*73),f'{k}: {v}',font=f,fill='#111111')
    return im
for name,title,fields,scan in SAMPLES:
    p=ROOT/name
    if scan:
        im=image(title,fields)
        if name.endswith('.png'): im.save(p)
        else: im.save(p,'PDF',resolution=150)
    else:
        doc=fitz.open();page=doc.new_page(width=595,height=842)
        page.draw_rect(fitz.Rect(0,0,595,100),color=None,fill=(.9,.94,.95))
        page.insert_text((48,55),title,fontsize=22,color=(.1,.25,.28))
        page.insert_text((48,125),'FICTIONAL TEST DOCUMENT - NOT A REAL INVOICE',fontsize=10)
        for i,(k,v) in enumerate(fields):page.insert_text((48,180+i*38),f'{k}: {v}',fontsize=14)
        doc.save(p);doc.close()

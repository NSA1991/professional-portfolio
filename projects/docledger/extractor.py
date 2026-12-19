"""Local document extraction and Excel workbook export."""
from __future__ import annotations
import io, re, os, shutil, subprocess, tempfile, pathlib
import fitz
from PIL import Image, ImageOps
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.comments import Comment
from openpyxl.utils import get_column_letter

MAX_FILE=12*1024*1024
MAX_PAGES=20
DEFAULT_FIELDS=['Document Number','Date','Customer','Currency','Total Amount']
ALIASES={
 'invoice no':'Document Number','invoice number':'Document Number','receipt no':'Document Number','receipt number':'Document Number','document no':'Document Number','document number':'Document Number','reference':'Document Number','invoice #':'Document Number',
 'invoice date':'Date','receipt date':'Date','document date':'Date','date':'Date',
 'customer name':'Customer','customer':'Customer','bill to':'Customer','client':'Customer',
 'currency':'Currency','invoice total':'Total Amount','grand total':'Total Amount','total amount':'Total Amount','amount due':'Total Amount','total':'Total Amount',
 'supplier':'Supplier','vendor':'Supplier','tax amount':'Tax Amount','vat amount':'Tax Amount','subtotal':'Subtotal','purchase order':'Purchase Order','po number':'Purchase Order'
}
def norm(v): return re.sub(r'\s+',' ',v.strip()).casefold()
def field_name(label):
    n=norm(label).strip(' .:#')
    return ALIASES.get(n, n.title())
def ocr_image(data: bytes)->str:
    if not shutil.which('tesseract'): raise RuntimeError('Tesseract OCR is not installed or is not on PATH.')
    with tempfile.TemporaryDirectory() as d:
        p=pathlib.Path(d)/'page.png'
        with Image.open(io.BytesIO(data)) as im:
            if im.width*im.height > 25_000_000: raise ValueError('Image is too large.')
            im=ImageOps.exif_transpose(im).convert('RGB')
            im.save(p)
        result=subprocess.run(['tesseract',str(p),'stdout','-l','eng','--psm','6'],capture_output=True,text=True,timeout=35)
        if result.returncode: raise RuntimeError('OCR could not read this page.')
        return result.stdout
def extract_text(data: bytes, name: str):
    if len(data)>MAX_FILE: raise ValueError('File exceeds 12 MB.')
    ext=pathlib.Path(name).suffix.lower()
    if ext=='.pdf':
        pages=[]; methods=[]
        with fitz.open(stream=data,filetype='pdf') as doc:
            if doc.needs_pass: raise ValueError('Password-protected PDF is not supported.')
            if len(doc)>MAX_PAGES: raise ValueError('PDF exceeds 20 pages.')
            for page in doc:
                txt=page.get_text(sort=True).strip()
                if len(re.findall(r'[A-Za-z0-9]',txt))>=35:
                    pages.append(txt); methods.append('Text')
                else:
                    pix=page.get_pixmap(matrix=fitz.Matrix(2,2),alpha=False)
                    if pix.width*pix.height>25_000_000: raise ValueError('Rendered page is too large.')
                    pages.append(ocr_image(pix.tobytes('png'))); methods.append('OCR')
        return '\n'.join(pages), 'Mixed' if len(set(methods))>1 else methods[0] if methods else 'Text', len(pages)
    if ext in ('.png','.jpg','.jpeg','.tif','.tiff'):
        return ocr_image(data),'OCR',1
    raise ValueError('Unsupported file format.')
def find_values(text):
    result={}
    # Recognize line-oriented labels, including the common "Label: Value" pattern.
    for line in text.splitlines():
        line=line.strip()
        m=re.match(r'^([A-Za-z][A-Za-z0-9 /#&()._-]{1,40}?)\s*[:=]\s*(\S.+|\S)$',line)
        if not m:
            m=re.match(r'^(Invoice\s+(?:No\.?|Number)|Receipt\s+(?:No\.?|Number)|Date|Customer|Currency|Grand\s+Total|Total\s+Amount|Amount\s+Due|Supplier|Subtotal)\s{2,}(\S.+|\S)$',line,re.I)
        if m:
            key=field_name(m.group(1)); value=m.group(2).strip()
            if len(value)<=180 and key and not re.fullmatch(r'[-—?]+',value):
                result.setdefault(key,[]).append(value)
    return result
def valid_field(field,val):
    if field=='Total Amount':
        return bool(re.fullmatch(r'(?:(?:[A-Z]{3}|[$€£₹])\s*)?[-+]?\d[\d,.]*(?:\s*[A-Z]{3})?',val))
    if field=='Currency': return bool(re.fullmatch(r'[A-Z]{3}|[$€£₹]',val))
    if field=='Date': return bool(re.search(r'\d',val)) and len(val)<=35
    return True
def extract_document(name,data):
    name=pathlib.Path(name).name
    try:
        text,method,pages=extract_text(data,name)
        raw=find_values(text); fields={}
        for k,v in raw.items():
            values=list(dict.fromkeys(v))
            if len(values)>1: fields[k]={'value':'','status':'conflict','note':'Multiple distinct values: '+' | '.join(values)[:200]}
            elif not valid_field(k,values[0]): fields[k]={'value':'','status':'invalid','note':'Unrecognised format: '+values[0]}
            else: fields[k]={'value':values[0],'status':'review' if method!='Text' else 'extracted','note':'OCR-derived; verify against source' if method!='Text' else 'Matched a document label'}
        return {'name':name,'method':method,'pages':pages,'fields':fields,'text':text[:15000],'error':''}
    except Exception as e:
        return {'name':name,'method':'Error','pages':0,'fields':{},'text':'','error':str(e)[:300]}
def workbook_bytes(rows,fields):
    wb=Workbook(); ws=wb.active; ws.title='Extracted data'; log=wb.create_sheet('Review log')
    ws.append(['Source file','Method','Pages']+fields+['Review status'])
    for header in ws[1]: header.data_type='s'
    log.append(['Source file','Field','Status','Value','Reason'])
    fills={'missing':'FFF1C2','conflict':'FDE0DC','invalid':'FDE0DC','review':'FFF1C2','confirmed':'DFF1E7'}
    def safe(cell,value):
        if isinstance(value,str): cell.value=value;cell.data_type='s'
        else: cell.value=value
    for row in rows:
        rr=ws.max_row+1
        for i,val in enumerate([str(row.get('name','')),str(row.get('method','')),int(row.get('pages',0))],1): safe(ws.cell(rr,i),val)
        flags=0
        for i,field in enumerate(fields,4):
            c=row.get('fields',{}).get(field,{'value':'','status':'missing','note':'Label not found'})
            status=str(c.get('status','missing')); value=str(c.get('value','')); note=str(c.get('note',''))
            cell=ws.cell(rr,i); safe(cell,value)
            if status not in ('extracted','confirmed'): flags+=1
            if status in fills: cell.fill=PatternFill('solid',fgColor=fills[status])
            if status!='extracted': cell.comment=Comment(note or status,'Review')
            if status!='extracted':
                for col,val in enumerate([row.get('name',''),field,status,value,note],1): safe(log.cell(log.max_row+1 if col==1 else log.max_row,col),str(val))
        if row.get('error'):
            flags+=1; log.append([row.get('name',''),'Document','error','',str(row['error'])])
            for cell in log[log.max_row]: cell.data_type='s'
        safe(ws.cell(rr,len(fields)+4),f'{flags} to review' if flags else 'Ready')
    for sheet in (ws,log):
        sheet.freeze_panes='A2';sheet.auto_filter.ref=sheet.dimensions
        for c in sheet[1]:
            c.font=Font(bold=True,color='FFFFFF');c.fill=PatternFill('solid',fgColor='174C4F');c.alignment=Alignment(wrap_text=True)
        sheet.row_dimensions[1].height=26
        for col in sheet.columns:
            width=min(52,max(13,max(len(str(c.value or '')) for c in col)+3))
            sheet.column_dimensions[get_column_letter(col[0].column)].width=width
    buf=io.BytesIO();wb.save(buf);return buf.getvalue()

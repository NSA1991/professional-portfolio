const $=s=>document.querySelector(s);
let rows=[], fields=[], selected=new Set(), active=null,busy=false;
const defaults=['Document Number','Date','Customer','Currency','Total Amount'];
const fb={value:'',status:'missing',note:'Label not found'};
const make=(tag,text,cls)=>{const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e};
function status(t){$('#status').textContent=t}
function init(data){rows=data.rows;fields=[...new Set([...data.defaults,...rows.flatMap(r=>Object.keys(r.fields))])].slice(0,30);selected=new Set(data.defaults);render();status(rows.some(r=>r.error)?'Some documents could not be read; see the results.':'Extraction complete. Review highlighted fields before exporting.')}
function render(){
  const fs=fields.filter(f=>selected.has(f)); $('#nDocs').textContent=rows.length;$('#nPages').textContent=rows.reduce((n,r)=>n+r.pages,0);let ready=0,review=0;
  rows.forEach(r=>fs.forEach(f=>['extracted','confirmed'].includes((r.fields[f]||fb).status)?ready++:review++));
  $('#nReady').textContent=ready;$('#nReview').textContent=review;$('#fieldCount').textContent=fs.length+' selected';
  const list=$('#fields');list.replaceChildren();fields.forEach(f=>{const label=make('label');const c=make('input');c.type='checkbox';c.checked=selected.has(f);c.addEventListener('change',()=>{c.checked?selected.add(f):selected.delete(f);render()});label.append(c,document.createTextNode(f));list.append(label)});
  const wrap=$('#resultTable');wrap.replaceChildren();$('#export').disabled=!rows.length||!fs.length||busy;
  if(!rows.length){const e=make('div',undefined,'empty');e.append(make('strong','No documents yet'),make('p','Load the fictional samples or select your own files.'));wrap.append(e);return}
  const table=make('table'),head=make('thead'),hr=make('tr');['Source file',...fs].forEach(f=>hr.append(make('th',f)));head.append(hr);table.append(head);const body=make('tbody');
  rows.forEach((r,i)=>{const tr=make('tr'),td=make('td',undefined,'filecell');td.append(make('strong',r.name),make('span',r.method+' · '+r.pages+' p','method'));if(r.error)td.append(make('p',r.error,'error'));tr.append(td);
    fs.forEach(f=>{const c=r.fields[f]||fb,td=make('td'),button=make('button',undefined,'fieldcell '+c.status);button.type='button';button.append(make('span',c.value||'—'));if(c.status!=='extracted')button.append(make('span',({missing:'Missing',review:'Verify OCR',conflict:'Conflict',invalid:'Invalid',confirmed:'Confirmed'})[c.status]||c.status,'mini'));button.addEventListener('click',()=>openReview(i,f));td.append(button);tr.append(td)});body.append(tr)});
  table.append(body);wrap.append(table)
}
function openReview(i,f){active={i,f};const row=rows[i],c=row.fields[f]||fb;$('#reviewTitle').textContent=f+' · '+row.name;$('#reviewNote').textContent=c.note||'Check the source text before confirming.';$('#reviewValue').value=c.value||'';$('#rawText').textContent=row.text||row.error||'No source text available';$('#reviewDialog').showModal()}
$('#closeReview').onclick=()=>$('#reviewDialog').close();
$('#reviewForm').onsubmit=e=>{e.preventDefault();if(!active)return;const v=$('#reviewValue').value.trim();if(!v){status('Enter a value or leave blank.');return}rows[active.i].fields[active.f]={value:v,status:'confirmed',note:'Manually confirmed or corrected'};$('#reviewDialog').close();render()};
$('#clearField').onclick=()=>{rows[active.i].fields[active.f]={value:'',status:'missing',note:'Manually left blank for review'};$('#reviewDialog').close();render()};
$('#addForm').onsubmit=e=>{e.preventDefault();const v=$('#extra').value.trim();if(!v||fields.length>=30)return;if(!fields.includes(v))fields.push(v);selected.add(v);$('#extra').value='';render()};
const setBusy=b=>{busy=b;$('#demo').disabled=b;$('#files').disabled=b;$('#export').disabled=b||!rows.length||!selected.size;$('.choose').style.opacity=b?'.5':'1'};
async function call(url,body){const res=await fetch(url,body?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}:{});const obj=await res.json();if(!res.ok)throw Error(obj.error||'Request failed');return obj}
$('#demo').onclick=async()=>{if(busy)return;setBusy(true);status('Reading five sample documents, including two OCR inputs…');try{init(await call('/api/demo'))}catch(e){status('Error: '+e.message)}finally{setBusy(false);render()}};
const getData=f=>new Promise((resolve,reject)=>{const fr=new FileReader();fr.onload=()=>resolve({name:f.name,data:fr.result.split(',')[1]});fr.onerror=reject;fr.readAsDataURL(f)});
async function upload(files){if(busy||!files.length)return;if(files.length>10||files.some(f=>f.size>12*1024*1024)||files.reduce((n,f)=>n+f.size,0)>45*1024*1024){status('Choose up to 10 files, 12 MB each and 45 MB total.');return}setBusy(true);status('Extracting documents… OCR can take a little longer.');try{init(await call('/api/extract',{files:await Promise.all(files.map(getData))}))}catch(e){status('Error: '+e.message)}finally{setBusy(false);render();$('#files').value=''}}
$('#files').onchange=e=>upload([...e.target.files]);const drop=$('#drop');drop.ondragover=e=>{e.preventDefault();drop.classList.add('drag')};drop.ondragleave=()=>drop.classList.remove('drag');drop.ondrop=e=>{e.preventDefault();drop.classList.remove('drag');upload([...e.dataTransfer.files])};
$('#export').onclick=async()=>{setBusy(true);try{const res=await fetch('/api/export',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({rows,fields:fields.filter(f=>selected.has(f))})});if(!res.ok)throw Error((await res.json()).error);const blob=await res.blob(),a=make('a');a.href=URL.createObjectURL(blob);a.download='extracted_documents.xlsx';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);status('Excel exported: extracted data and review log.')}catch(e){status('Export error: '+e.message)}finally{setBusy(false);render()}};
fields=[...defaults];selected=new Set(fields);render();

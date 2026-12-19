const sample = [{id:'WO-101',asset:'Loader 01',task:'Hydraulic inspection',priority:'High',status:'In progress'},{id:'WO-102',asset:'Truck 02',task:'Oil service',priority:'Normal',status:'Open'},{id:'WO-103',asset:'Forklift 03',task:'Battery check',priority:'Low',status:'Complete'},{id:'WO-104',asset:'Excavator 04',task:'Track inspection',priority:'Normal',status:'Open'},{id:'WO-105',asset:'Truck 05',task:'Brake inspection',priority:'High',status:'In progress'},{id:'WO-106',asset:'Generator 06',task:'Replace filter',priority:'Normal',status:'Open'}];
let jobs=sample.map(x=>({...x})), next=107;
const $=id=>document.getElementById(id), statuses=['Open','In progress','Complete'];
const el=(tag,text)=>{const e=document.createElement(tag);if(text!==undefined)e.textContent=text;return e};
function render(){
 $('stats').replaceChildren(...statuses.map(s=>{const d=el('div');d.className='stat';d.append(el('b',jobs.filter(j=>j.status===s).length),el('span',s));return d}));
 $('orders').replaceChildren(...jobs.filter(j=>$('filter').value==='All'||j.status===$('filter').value).map(j=>{const tr=el('tr');for(const k of ['id','asset','task','priority'])tr.append(el('td',j[k]));const td=el('td'),sel=el('select');sel.setAttribute('aria-label','Status for '+j.id);for(const s of statuses){const o=el('option',s);o.value=s;sel.append(o)}sel.value=j.status;sel.onchange=()=>{j.status=sel.value;render()};td.append(sel);tr.append(td);return tr}));
}
$('job').onsubmit=e=>{e.preventDefault();const f=new FormData(e.currentTarget);const asset=f.get('asset').trim(),task=f.get('task').trim();if(!asset||!task)return;jobs.push({id:'WO-'+next++,asset,task,priority:f.get('priority'),status:'Open'});e.currentTarget.reset();$('filter').value='All';render()};
$('filter').onchange=render;
$('reset').onclick=()=>{jobs=sample.map(x=>({...x}));next=107;$('filter').value='All';render()};
const csv=v=>{let s=String(v);if(/^[\s]*[=+\-@]/.test(s))s="'"+s;return '"'+s.replaceAll('"','""')+'"'};
$('export').onclick=()=>{const keys=['id','asset','task','priority','status'];const result=[keys.join(','),...jobs.map(j=>keys.map(k=>csv(j[k])).join(','))].join('\r\n');const url=URL.createObjectURL(new Blob([result],{type:'text/csv;charset=utf-8'}));const a=el('a');a.href=url;a.download='fictional-workshop-jobs.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)};
render();

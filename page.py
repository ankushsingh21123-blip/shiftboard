PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ShiftBoard</title><style>
body{font-family:system-ui,sans-serif;max-width:720px;margin:22px auto;padding:0 14px;background:#f4f6f8;color:#1b2733}
h1{margin:0 0 2px}.card{background:#fff;border-radius:12px;padding:14px;margin:12px 0;box-shadow:0 1px 4px #0001}
input,select{padding:7px;border:1px solid #ccd6df;border-radius:7px;box-sizing:border-box;margin:3px 0}
.row{display:flex;gap:6px;flex-wrap:wrap}.row>*{flex:1;min-width:90px}
button{padding:8px 12px;border:0;border-radius:7px;background:#1f5f8b;color:#fff;cursor:pointer}
button.alt{background:#8b9aa8}small{color:#5d6f7d}#msg{color:#a3240f;min-height:1.2em}
table{width:100%;border-collapse:collapse;font-size:14px}td,th{padding:4px 6px;border-bottom:1px solid #eef2f5;text-align:left}</style></head><body>
<h1>ShiftBoard</h1><small>Demo project, synthetic data. Add shifts, catch overlaps, see weekly coverage.</small>
<div class="card"><b>Add a shift</b>
<div class="row"><input id="person" placeholder="Name"><select id="day"><option>Mon</option><option>Tue</option><option>Wed</option><option>Thu</option><option>Fri</option><option>Sat</option><option>Sun</option></select>
<input id="start" type="number" min="0" max="23" placeholder="Start (0-23)"><input id="end" type="number" min="1" max="24" placeholder="End (1-24)"></div>
<button id="mk">Add shift</button></div><div id="msg"></div>
<div class="card"><b>Weekly coverage</b><div id="sum"></div></div>
<div class="card"><b>Shifts</b><div id="list"></div></div>
<script>
const msg=t=>document.getElementById('msg').textContent=t||'';
async function api(u,m,b){const r=await fetch(u,{method:m||'GET',headers:{'Content-Type':'application/json'},body:b?JSON.stringify(b):undefined});
const j=await r.json();if(!r.ok)throw new Error(j.error);return j}
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
async function load(){const d=await api('/api/shifts');
document.getElementById('sum').innerHTML='<table><tr><th>Day</th><th>Shifts</th><th>Hours</th><th>People</th></tr>'+
d.summary.map(s=>'<tr><td>'+s.day+'</td><td>'+s.shifts+'</td><td>'+s.hours+'</td><td>'+esc(s.people.join(', '))+'</td></tr>').join('')+'</table>';
document.getElementById('list').innerHTML='<table><tr><th>Name</th><th>Day</th><th>Hours</th><th></th></tr>'+
d.shifts.map(s=>'<tr><td>'+esc(s.person)+'</td><td>'+s.day+'</td><td>'+String(s.start).padStart(2,'0')+':00-'+String(s.end).padStart(2,'0')+':00</td><td><button class="alt" data-del="'+s.id+'">Remove</button></td></tr>').join('')+'</table>'}
document.getElementById('mk').onclick=async()=>{try{msg();await api('/api/shifts','POST',{person:person.value,day:day.value,start:+start.value,end:+end.value});person.value=start.value=end.value='';load()}catch(e){msg(e.message)}};
document.getElementById('list').onclick=async e=>{if(!e.target.dataset.del)return;try{msg();await api('/api/shifts/'+e.target.dataset.del,'DELETE');load()}catch(x){msg(x.message)}};
load();</script></body></html>"""

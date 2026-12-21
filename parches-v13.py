# Parches de la v13 (21 dic). Se ejecuta desde build.py con sus mismos globales (h, sub, re...).
import re as _re

def _rx(pattern, repl, flags=_re.S, count=1):
    global h
    new, n = _re.subn(pattern, lambda m: repl, h, count=count, flags=flags)
    if n != count:
        sys.exit(f'PARCHE REGEX NO ENCAJA ({n}): {pattern[:70]!r}')
    h = new

# ---------------------------------------------------------------- 1. entrenadores
_body = open('entrenadores.js', encoding='utf-8').read().split('const COACH_RAW=[', 1)[1].rstrip()
_rx(r"const COACH_RAW=\[.*?\n\];\nfunction coPlan", 'const COACH_RAW=[' + _body + '\nfunction coPlan')

# ---------------------------------------------------------------- 2. material: cama, orden, pesos exactos
CAMA = 'cama-tobillos cama-puente cama-elev-pierna cama-abd-lateral cama-aductores cama-toques cama-bici cama-curl cama-angeles cama-codos cama-press-almohada cama-perro-pajaro est-cama-estiron est-cama-resp est-cama-cuello-giro est-cama-pecho-cruz est-cama-hombro est-cama-torsion est-cama-isquios est-cama-gemelo est-cama-mariposa est-cama-banana est-cama-borde-cadera'
_cama_js = "REQ.cama='" + CAMA + "';REQ.cama.split(' ').forEach(id=>{if(X[id])X[id].eq=['cama']});\n"


sub('// material de los ejercicios nuevos\n', '// material de los ejercicios nuevos\n' + _cama_js)

# orden de «Mi material»: de lo más accesible a lo menos
sub("const STEP={mach:5,kb:4};",
    "const STEP={mach:5};\n"
    "EQ.splice(0,EQ.length,...[['cama','Cama',1],['silla','Silla firme',1],['esterilla','Esterilla',1],['gomas','Gomas elásticas',1],['roller','Rodillo de espuma',0],['comba','Comba',0],['manc','Mancuernas',1],['tobilleras','Tobilleras lastradas',0],['kb','Kettlebell',0],['fitball','Fitball',0],['soportes','Soportes de flexiones',0],['rueda','Rueda abdominal',0],['balon','Balón medicinal de 6 kg',0],['barra','Barra de puerta multiagarre',1],['trx','TRX',1],['cinta','Cinta de andar',1],['multi','Silla multifunción',1],['banco','Banco con rack plegable (Corength)',1],['barral','Barra larga y discos (kit de 50 kg)',1],['manc10','Mancuernas de 10 kg',0]]);\n"
    "const WOPT={manc:[1,2,3,4,5,6,7.5,8,10,12.5,15,20],kb:[4,6,8,10,12,14,16,20,24],tobilleras:[0.5,1,1.5,2,2.5,3,4,5]}, WDEF={manc:[2,3,5,7.5],kb:[12],tobilleras:[2.5]};\n"
    "const WNAME={manc:'Mancuernas',kb:'Kettlebells',tobilleras:'Tobilleras'};")
sub("const FHE=[['none','Sin material'],", "const FHE=[['none','Sin material'],['cama','Cama'],")

# pesos elegidos (se crean al arrancar; quien tenía las de 10 kg las conserva)
sub("if(S.cinta===false){S.eq.cinta=0}delete S.cinta;",
    "if(S.cinta===false){S.eq.cinta=0}delete S.cinta;\n"
    "  if(!S.wt){S.wt={manc:WDEF.manc.slice().concat(S.eq.manc10?[10]:[]),kb:WDEF.kb.slice(),tobilleras:WDEF.tobilleras.slice()}}\n"
    "  S.wt.manc=S.wt.manc||[];S.wt.kb=S.wt.kb||[];S.wt.tobilleras=S.wt.tobilleras||[];")

_rx(r"function lad\(k\)\{.*?\n", """function wsel(q){return (S.wt&&S.wt[q]||[]).slice().sort((a,b)=>a-b)}
function wsums(){const s=wsel('manc'),o={};s.forEach((a,i)=>{o[a]=a+' ';for(let j=i;j<s.length;j++){const t=a+s[j];if(t<=25&&!o[t])o[t]=a+' + '+s[j]}});for(const t in o)if(o[t]===t+' ')delete o[t];return o}
function lad(k){
  if(k==='bar')return BARLAD;
  if(k==='pair')return [0].concat(wsel('manc'));
  if(k==='single'){const s=wsel('manc'),o=wsums(),r={0:1};s.forEach(v=>{r[v]=1});for(const t in o)r[t]=1;return Object.keys(r).map(Number).sort((a,b)=>a-b)}
  if(k==='kb')return [0].concat(wsel('kb'));
  return null}
""")
_rx(r"function combo\(k\)\{.*?\n", "function combo(k){const o=wsums();return o[k]||''}\n")

# lista de «Mi material»: una fila por aparato y, en los que tienen pesos, un desplegable para elegirlos
_rx(r"function drawCfg\(\)\{.*?\n\}\n(?=\n/\* ---------- Meditación)", r"""function drawCfg(){
  $('#eqList').innerHTML=EQ.filter(q=>q[0]!=='manc10').map(q=>{
    const ids=(REQ[q[0]]||'').split(' ').filter(Boolean), names=ids.map(id=>X[id].es);
    const sub=q[0]==='cinta'?'Para el calentamiento':q[0]==='esterilla'?'Para el suelo y los estiramientos':q[0]==='cama'?'Ejercicios y estiramientos tumbado':q[0]==='silla'?'Ejercicios sentado y apoyo para el equilibrio':names.length?names.length+(names.length===1?' ejercicio: ':' ejercicios: ')+names.slice(0,4).join(', ')+(names.length>4?'…':''):'';
    let r='<button type="button" class="eq" role="switch" aria-checked="'+!!S.eq[q[0]]+'" data-eq="'+q[0]+'">'+(EQIMG.has(q[0])?'<img src="img/eq-'+q[0]+'.jpg" alt="" loading="lazy">':q[0]==='cama'?'<em class="ce" aria-hidden="true">🛏️</em>':'<em></em>')+'<span><b>'+q[1]+'</b><small>'+sub+'</small></span><i></i></button>';
    if(WOPT[q[0]]&&S.eq[q[0]]){const s=wsel(q[0]);
      r+='<details class="wts" data-w="'+q[0]+'"'+(WOPEN===q[0]?' open':'')+'><summary>Mis pesos: <b>'+(s.length?s.map(fmt).join(', ')+' kg':'ninguno')+'</b></summary><div class="wl">'+WOPT[q[0]].map(v=>'<label><input type="checkbox" data-wt="'+q[0]+'" value="'+v+'"'+(s.includes(v)?' checked':'')+'><span>'+fmt(v)+' kg</span></label>').join('')+'</div></details>'}
    return '<div class="eqw">'+r+'</div>'
  }).join('');
}
let WOPEN='';
document.addEventListener('toggle',e=>{const d=e.target;if(d.dataset&&d.dataset.w)WOPEN=d.open?d.dataset.w:''},true);
document.addEventListener('change',e=>{const el=e.target;if(!el.dataset||!el.dataset.wt)return;const q=el.dataset.wt,v=Number(el.value),a=S.wt[q];WOPEN=q;
  if(el.checked){if(!a.includes(v))a.push(v)}else{const i=a.indexOf(v);if(i>=0)a.splice(i,1)}
  if(q==='manc')S.eq.manc10=a.some(x=>x>=10)?1:0;
  save();drawCfg();render()});
""")

# ---------------------------------------------------------------- 3. entreno General a mano y sin tiempos repetidos
_rx(r"function svDraw\(\)\{", "function svDraw0(){")
sub("function svLoad(i){",
 """function svMig(){let ch=0;for(const k in (S.sv||{})){(S.sv[k]||[]).forEach(e=>{
    let m=/^(\\d+) min · (.+)$/.exec(e.n||'');
    if(m){const W={15:'corto',30:'medio',45:'largo',60:'completo'};e.m=Number(m[1]);e.n=(m[2]==='Estirar'?'Estirar':m[2])+' · '+(W[m[1]]||'medio');ch=1}
    else if(/^En la cama · \\d+ min$/.test(e.n||'')){e.n='En la cama';ch=1}})}
  if(ch)save()}
function svGen(){ // el entreno General (el que se eligió en el cuestionario) va el primero y destacado
  const box=$('#svBox');if(!box||mode==='m')return;const k=svK(),L=S.sv[k]||[];
  const g=box.querySelector('.svg');if(g)g.remove();const off=$('#svOff');if(off)off.remove();
  if(!L.length)return;
  let gi=L.findIndex(e=>e.m&&S.ob&&e.m===S.ob.min);if(gi<0)gi=L.findIndex(e=>e.m);if(gi<0)return;
  if(S.svOn[k]==null){svLoad(gi);return}
  const b=box.querySelector('[data-svl="'+gi+'"]');if(!b)return;
  b.classList.add('svgen');b.insertAdjacentHTML('afterbegin','<em class="svstar">★ General</em>');
  const l=box.querySelector('.svl');if(l)l.insertBefore(b,l.firstChild);
  if(S.svOn[k]===gi){const d=$('#svDel');if(d)d.remove()}
}
function svLoad(i){""")
sub("function svK(){return mode+cur}", "function svK(){return mode+cur}\nfunction svDraw(){svMig();svDraw0();svGen()}")

# ---------------------------------------------------------------- 4. nivel desde la pantalla de entreno
sub('<div class="gtag" id="gTag"></div>',
    '<div class="glvl" id="gLvl"><button type="button" class="glb" data-a="glvm" aria-label="Bajar de nivel">−</button><div class="gtag" id="gTag"></div><button type="button" class="glb" data-a="glvp" aria-label="Subir de nivel">+</button></div>')
sub("$('#gTag').classList.toggle('glv',!!on)}", "$('#gTag').classList.toggle('glv',!!on);$('#gLvl').classList.toggle('on',!!on)}")
sub("  $('#gaKg').hidden=!!ex.st;", "  $('#gaKg').hidden=!!ex.st||ex.k==='none';")
sub("  if(a==='gkm'||a==='gkp'){if(!T||!T.g||T.fin)return;",
    "  if(a==='glvm'||a==='glvp'){if(!T||!T.g||T.fin)return;const ph=T.p[T.pi],ex=ph.ex;\n"
    "    if(lvStep(ex,a==='glvp'?1:-1)){T.p.forEach(q=>{if(q.ex.id!==ex.id)return;if(q.k==='reps'){q.n=q.min=repAt(ex,q.s);q.d=q.n*q.tp}else if(q.k==='hold')q.d=repAt(ex,q.s)});\n"
    "      if(isDone(ex)){lgSet(ex,1);const h=S.hist[ex.id];if(h&&h.length&&h[h.length-1][0]===TODAY)h[h.length-1][1]=kgOf(ex);save()}\n"
    "      refreshHead(ph.i);draw()}return}\n"
    "  if(a==='gkm'||a==='gkp'){if(!T||!T.g||T.fin)return;")

# ---------------------------------------------------------------- CSS
_CSS = """
/* v13 */
.glvl{display:none;align-items:center;justify-content:center;gap:10px}.glvl.on{display:flex}
.glvl .glb{width:40px;height:40px;border-radius:12px;border:1px solid var(--line);background:var(--card);color:inherit;font:700 22px/1 var(--disp);display:grid;place-items:center}
.eqw{display:grid;gap:6px}
.wts{margin:-2px 4px 6px;padding:8px 12px;border:1px solid var(--line);border-radius:12px;background:var(--card)}
.wts summary{cursor:pointer;font-size:14px;list-style:none}.wts summary::after{content:' ▾';opacity:.7}.wts[open] summary::after{content:' ▴'}
.wts .wl{display:grid;grid-template-columns:repeat(auto-fill,minmax(98px,1fr));gap:6px;margin-top:10px}
.wts .wl label{display:flex;align-items:center;gap:8px;padding:10px;border:1px solid var(--line);border-radius:10px;font-size:15px;min-height:44px}
.wts .wl input{width:20px;height:20px}
.svl .svgen{grid-column:1/-1;border:2px solid var(--accent,#AAC811)!important;background:var(--accent-soft,rgba(170,200,17,.14))!important}
.svl .svgen .svstar{display:block;font:800 12px/1 var(--disp);letter-spacing:.1em;text-transform:uppercase;color:#1d2a05;font-style:normal;margin-bottom:4px}
.eq em.ce{display:grid;place-items:center;font-size:30px;font-style:normal;line-height:1}
"""
sub('</style>', _CSS + '</style>', h.count('</style>')) if False else None
_i = h.index('</style>'); h = h[:_i] + _CSS + h[_i:]

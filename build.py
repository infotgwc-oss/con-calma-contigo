#!/usr/bin/env python3
"""Genera la versión de pacientes (web app instalable) a partir de la app Body and Mindfulness.
Uso: python3 build.py   ->  site/ (lo ejecuta el workflow de GitHub)
No toca la app original: parte de una copia y falla si algún parche no encuentra su sitio."""
import os, re, json, shutil, sys
from PIL import Image

SRC = 'full/app/src/main/assets/www'
OUT = 'site'
LOGO = '/tmp/isotipo-negro.png'
LOGO_LIME = '/tmp/isotipo-verde.png'
import cairosvg
cairosvg.svg2png(bytestring=open('isotipo.svg',encoding='utf-8').read().replace('#AAC811','#000000').encode(), write_to=LOGO, output_width=900)
cairosvg.svg2png(bytestring=open('isotipo.svg',encoding='utf-8').read().encode(), write_to=LOGO_LIME, output_width=900)
LIME = (170, 200, 17)          # #AAC811, verde de la marca
DARK = (17, 25, 15)            # #11190f, fondo de la app (el mismo del arranque)
HIDE_FUERZA = False            # True = quitar la pestaña Fuerza de la versión de pacientes
THEME = '#11190f'; BG = '#11190f'
VERSION = 'v23'
NAME = 'Cuerpo y Mente'
# Versión que se ve al abrir la app: VERSION + número de publicación + fecha. VERSION solo sube en los cambios grandes
# (renueva lo guardado en el móvil); el número de publicación sube solo cada vez que se publica, así dos móviles se pueden comparar.
import datetime
try:
    from zoneinfo import ZoneInfo; _hoy = datetime.datetime.now(ZoneInfo('Europe/Madrid'))
except Exception: _hoy = datetime.datetime.now()
_MES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']
VER_TXT = 'Versión %s.%s · %d %s %d, %s' % (VERSION[1:], os.environ.get('GITHUB_RUN_NUMBER', '0'), _hoy.day, _MES[_hoy.month - 1], _hoy.year, _hoy.strftime('%H:%M'))

if os.path.exists(OUT): shutil.rmtree(OUT)
shutil.copytree(SRC, OUT)

# ---------------------------------------------------------------- iconos
def icon(size, scale, bg=LIME, logo=LOGO):
    im = Image.new('RGBA', (size, size), bg + (255,))
    lg = Image.open(logo).convert('RGBA')
    bbox = lg.getbbox(); lg = lg.crop(bbox)
    w = int(size * scale); h = int(lg.size[1] * w / lg.size[0])
    lg = lg.resize((w, h), Image.LANCZOS)
    im.alpha_composite(lg, ((size - w) // 2, (size - h) // 2))
    return im.convert('RGB')
from PIL import ImageDraw
def app_icon(size, bleed=False, safe=False):
    """Icono con la forma de las apps del móvil (cuadrado redondeado) y borde blanco; bleed=True: a sangre, para que el móvil lo recorte con su forma"""
    S = 1024
    base = Image.open('icono-base.png').convert('RGBA').crop((110, 110, 970, 970))
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if bleed:
        d.rectangle((0, 0, S, S), fill=(255, 255, 255, 255)); m = int(S * (.213 if safe else .075)); r = int(S * (.125 if safe else .19))
        if safe:   # línea negra en el borde exterior: negro hasta el límite de lo que enseña el móvil y, dentro, el borde blanco
            d.rectangle((0, 0, S, S), fill=(0, 0, 0, 255)); mw = int(S * .180); d.rounded_rectangle((mw, mw, S - mw, S - mw), int(S * .142), fill=(255, 255, 255, 255))   # safe: el móvil solo enseña los 2/3 centrales; el recuadro verde queda dentro con su borde blanco
    else:
        d.rounded_rectangle((0, 0, S - 1, S - 1), int(S * .225), fill=(255, 255, 255, 255)); m = int(S * .055); r = int(S * .19)
    d.rounded_rectangle((m, m, S - m, S - m), r, fill=(0, 0, 0, 255))
    k = int(S * .008)
    box = (m + k, m + k, S - m - k, S - m - k)
    w = box[2] - box[0]
    mk = Image.new('L', (w, w), 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, w - 1, w - 1), r - k, fill=255)
    green = Image.new('RGBA', (w, w), (170, 200, 17, 255))
    cm = Image.new('L', (860, 860), 0); ImageDraw.Draw(cm).ellipse((0, 0, 859, 859), fill=255)
    green = green.resize((w, w), Image.LANCZOS)
    lw = int(w * (.94 if safe else .78)); lg = Image.new('RGBA', (860, 860), (170, 200, 17, 255)); lg.paste(base, (0, 0), cm); lg = lg.resize((lw, lw), Image.LANCZOS)
    green.paste(lg, ((w - lw) // 2, (w - lw) // 2))   # el logo más pequeño: respira dentro del recuadro y no lo recorta la esquina
    im.paste(green, box[:2], mk)
    return im.resize((size, size), Image.LANCZOS)
app_icon(512).save(f'{OUT}/icon-512.png')
app_icon(512, True, True).save(f'{OUT}/icon-512-maskable-{VERSION}.png')   # el nombre lleva la versión: así ni el navegador ni el móvil reutilizan el icono anterior
app_icon(192).save(f'{OUT}/icon-192.png')
app_icon(180, True).convert('RGB').save(f'{OUT}/apple-touch-icon.png')
# icono que usa la pantalla de arranque: logo verde sobre el mismo fondo oscuro de la app, así se ve solo el logo
icon(512, .55, bg=DARK, logo=LOGO_LIME).save(f'{OUT}/icon-splash-512.png')
icon(192, .55, bg=DARK, logo=LOGO_LIME).save(f'{OUT}/icon-splash-192.png')
shutil.copy(f'{OUT}/icon-192.png', f'{OUT}/icon.png')      # cabecera de la app
if os.path.exists(f'{OUT}/logo.png'): os.remove(f'{OUT}/logo.png')

# ---------------------------------------------------------------- index.html
p = f'{OUT}/index.html'
h = open(p, encoding='utf-8').read()

def sub(old, new, count=1):
    global h
    n = h.count(old)
    if n != count:
        sys.exit(f'PARCHE NO ENCAJA ({n} veces, esperaba {count}): {old[:80]!r}')
    h = h.replace(old, new)

# imágenes de ejercicios que estaban en un servidor externo: ahora van dentro de la app
for f in os.listdir('remote-img'):
    assert not os.path.exists(f'{OUT}/img/{f}'), f
    shutil.copy(f'remote-img/{f}', f'{OUT}/img/{f}')
for f in (os.listdir('img-nuevas') if os.path.isdir('img-nuevas') else []):
    shutil.copy(f'img-nuevas/{f}', f'{OUT}/img/{f}')
# cabecera, título, zoom permitido, manifest e iconos
sub('<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover, user-scalable=no">',
    '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
    '<meta http-equiv="Content-Security-Policy" content="default-src \'self\'; script-src \'self\' \'unsafe-inline\'; style-src \'self\' \'unsafe-inline\'; '
    'img-src \'self\' data: blob:; media-src \'self\' blob: https://jleiuojdkcsqhedsibza.supabase.co; font-src \'self\' data:; connect-src \'self\'; '
    'worker-src \'self\'; manifest-src \'self\'; form-action \'none\'; base-uri \'self\'">\n'
    f'<meta name="theme-color" content="{THEME}">\n<meta name="mobile-web-app-capable" content="yes">\n'
    f'<meta name="apple-mobile-web-app-capable" content="yes">\n<meta name="apple-mobile-web-app-title" content="{NAME}">\n'
    '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">\n'
    '<link rel="manifest" href="manifest.webmanifest">\n<link rel="icon" href="icon-192.png">\n<link rel="apple-touch-icon" href="apple-touch-icon.png">\n'
    # ninguna conexión a otro sitio: si algo lo intentara, se rechaza
    '<script>(function(){var f=window.fetch;if(!f)return;window.fetch=function(u,o){try{var x=new URL(typeof u==="string"?u:u.url,location.href);'
    'if(x.origin!==location.origin)return Promise.reject(new TypeError("blocked"))}catch(e){}return f.apply(this,arguments)}})();</script>')
sub('<title>Body and Mindfulness</title>', f'<title>{NAME} · The Green Wellness Center</title>')

# vídeos 3D de los ejercicios: en la app original se cargan de GitHub; aquí van en el propio sitio (carpeta vid/) y se guardan en el móvil al verlos
if os.path.isdir('v3/vid'):
    shutil.copytree('v3/vid', f'{OUT}/vid')
    sub("const V3B='https://raw.githubusercontent.com/infotgwc-oss/body-and-mindfulness/vid3d/vid/';", "const V3B='vid/';")
else:
    sys.exit('FALTAN LOS VÍDEOS 3D (v3/vid): el workflow debe descargar la rama vid3d de body-and-mindfulness')

# vídeo de demostración: al abrirlo se ve ya la foto del ejercicio y arranca solo (antes salía un recuadro negro hasta pulsar el play)
sub("""'<details class="vid"><summary>▶ Ver vídeo de demostración</summary><video src="'+vidURL(vidId(e))+'" controls loop muted playsinline preload="none"></video></details>'""",
    """'<details class="vid" ontoggle="var v=this.querySelector(\\'video\\');if(this.open){v.play().catch(function(){})}else v.pause()"><summary>▶ Ver vídeo de demostración</summary><video src="'+vidURL(vidId(e))+'" poster="'+picSrc(e.pic||e.id)+'" controls loop muted playsinline preload="none"></video></details>'""")
sub('.vid video{width:100%;border-radius:12px;background:#000;margin-top:6px}', '.vid video{width:100%;aspect-ratio:1/1;object-fit:contain;border-radius:12px;background:#fff;margin-top:6px}')

sub("const picSrc=p=>IMR.has(p)?'https://jleiuojdkcsqhedsibza.supabase.co/storage/v1/object/public/sug/ex/'+p+'.jpg':'img/'+p+'.jpg';",
    "const picSrc=p=>'img/'+p+'.jpg?%s';" % VERSION)   # la versión en la dirección: un móvil con fotos antiguas guardadas pide las nuevas aunque no haya renovado su caché

# marca en la cabecera
sub('<h1>body and <span>mindfulness</span></h1>', '<h1><i class="b1">cuerpo</i><b class="b2">y mente</b></h1>')

# la hoja de Puntos sirve para ver y copiar los entrenos de los entrenadores: se llama Entrenadores
sub('<div class="sh"><b>Puntos</b><button type="button" data-close="ptSheet">', '<div class="sh"><b>Entrenadores</b><button type="button" data-close="ptSheet">')

# tema por defecto: el de la marca (sustituye al neón morado/fosforito)
sub(" neon:{n:'Neón original',d:'Morado, amarillo y naranja fosforito'},",
    " tgwc:{n:'The Green Wellness',d:'Verde de la marca, crema y negro',y:[72,.3,.6,.02],o:[56,.3,.45,.12],v:[142,.3,.32,-.03],g:[140,.05],x:''},")
n = h.count("'neon'"); assert n >= 6, n
h = h.replace("'neon'", "'tgwc'")
h = h.replace('SK.neon', 'SK.tgwc')

# abre en Relajación
# abre en Fuerza (con el botón flotante de empezar entreno visible)
sub("mode='f'; // 12 dic: la app abre siempre en Fuerza", "mode='f'; // versión pacientes: abre en Fuerza")

# ejercicios nuevos (sentado y de pie con apoyo)
NUEVOS = open('nuevos-ejercicios.js', encoding='utf-8').read() + open('nuevos-cuerpo.js', encoding='utf-8').read()
_ids = [i for i in open('ids-cuerpo.txt').read().split() if os.path.exists(f'{OUT}/img/{i}.jpg')]
NUEVOS += "['" + "','".join(_ids) + "'].forEach(i=>{if(X[i])X[i].img=true});\n" if _ids else ''
sub("for(const id in X)if(!X[id].eq)X[id].eq=", NUEVOS + "\nfor(const id in X)if(!X[id].eq)X[id].eq=")

# etiquetas de los días para pacientes
sub("DS=['Pierna','Torso','Total','Pierna','Torso','Circuito','Suave'];", "DS=['Piernas','Movilidad','Brazos','Equilibrio','Cuerpo','Suave','Suave'];")

# primer arranque limpio: una sola vez por versión se borran los datos antiguos del navegador
RESET = '<script>try{if(localStorage.getItem("tgwc_rel")!=="2026-12-20b"){["entreno-casa-v1","bm_skin","tgwc_aviso_1"].forEach(function(k){localStorage.removeItem(k)});localStorage.setItem("tgwc_rel","2026-12-20b")}}catch(e){}</script>'
sub(f'<title>{NAME} · The Green Wellness Center</title>', RESET + f'<title>{NAME} · The Green Wellness Center</title>')

# sin nombre/ranking al abrir
sub("const w=$('#hola');if(!w||S.nm)return;", "const w=$('#hola');if(1||!w||S.nm)return;")

# pie de página
sub('<p class="foot" id="sync">Tus pesos y marcas se guardan en este dispositivo.</p>',
 '<p class="foot" id="sync">Tus datos se guardan solo en este dispositivo. La aplicación no recoge ni envía información personal.</p>\n'
 '<section class="tgbox" id="tgBox" aria-label="Instalar y uso sin conexión">\n'
 '  <div class="tgi" id="tgInst" hidden><p id="tgInstT"></p><button type="button" class="cusbtn" id="tgInstB" hidden>Instalar en mi móvil</button></div>\n'
 '  <button type="button" class="cusbtn" id="tgOff">Guardar las sesiones para usar sin conexión</button>\n'
 '  <p class="tgm" id="tgOffM">Las sesiones no van dentro de la app: cada una se descarga la primera vez que la escuchas y se queda guardada. Con este botón, que es opcional, las bajas todas de una vez (unos @@MB@@ MB, mejor con wifi).</p>\n'
 '  <button type="button" class="cusbtn" id="tgRedo">Rehacer mi plan</button>\n'
 '  <p class="tgm">Esta app no sustituye el consejo médico.</p>\n'
 '  <p class="tgm" id="tgVer">' + VER_TXT + '</p>\n'
 '  <button type="button" class="tgl" id="tgAviso">Aviso importante</button>\n'
 '</section>')

# aviso médico + estilos + registro del service worker
extra_html = '''
<div class="tgav" id="tgAv" hidden role="dialog" aria-modal="true" aria-labelledby="tgAvT">
  <div class="tgavb">
    <h2 id="tgAvT">Antes de empezar</h2>
    <p>Esta aplicación ofrece sesiones de relajación, movilidad y ejercicio suave como apoyo al bienestar. No sustituye el diagnóstico, el consejo ni el tratamiento de un profesional sanitario, y no debe usarse para dejar o cambiar un tratamiento.</p>
    <p>Si tienes alguna enfermedad, dolor o limitación, consulta con tu médico antes de empezar un programa de ejercicio. Detén la actividad y busca atención médica si notas dolor intenso, mareo, falta de aire u otro síntoma que te preocupe.</p>
    <p>No escuches las sesiones de relajación mientras conduces o manejas maquinaria.</p>
    <p>Tus datos (ejercicios, pesos y marcas) se guardan solo en este dispositivo. La aplicación no recoge ni envía información personal.</p>
    <button type="button" class="cusgo" id="tgAvOk">Lo he leído y lo entiendo</button>
  </div>
</div>
<div class="tgver" id="tgVerT" aria-hidden="true">@@VER@@</div>
<style id="pacientes">
/* la versión se enseña unos segundos al abrir la app (y queda siempre escrita al final de la pantalla) */
.tgver{position:fixed;left:50%;bottom:calc(84px + env(safe-area-inset-bottom,0px));transform:translateX(-50%);z-index:12000;max-width:92vw;white-space:nowrap;padding:9px 16px;border-radius:999px;background:rgba(17,25,15,.94);color:#eef2e8;border:1px solid #AAC811;font:600 14px/1.2 var(--body,system-ui);pointer-events:none;animation:tgver 6s ease forwards}
@keyframes tgver{0%{opacity:0}8%,80%{opacity:1}100%{opacity:0;visibility:hidden}}
.top h1{gap:1px!important}.top h1 .b1{font:600 11px/1 "Quicksand",var(--body);font-style:normal;color:#fff;letter-spacing:.08em}.top h1 .b2{font:800 22px/1 "Quicksand",var(--body);color:#AAC811;letter-spacing:.01em}
/* versión de pacientes: sin ranking, puntos, niveles ni sugerencias */
.ptbar,.lvpill,#lvSheet,.sugbtn,#sugSheet,.hola{display:none!important}
/* el «General» original es un entreno de gimnasio: no se ofrece */
.svl .svg[data-svg="1"]{display:none!important}
/* la hoja de Puntos solo se usa para «Entrenadores»: se esconden los puntos y el ranking */
#ptSheet .lvbig,#ptSheet .ptwk,#ptSheet>p.mut,#ptSheet>h4,#ptSheet .rkmain{display:none!important}
.tgbox{display:grid;gap:10px;margin:18px 0 8px;padding:0 2px}
.tgbox .cusbtn{width:100%;justify-content:center;text-align:center}
.tgi{display:grid;gap:10px}
.tgi p,.tgm{margin:0;font-size:14px;line-height:1.45;color:var(--mute,#a3b09b)}
.tgm{text-align:center}
.tgl{background:none;border:0;color:var(--mute,#a3b09b);text-decoration:underline;font:600 14px/1.2 var(--body,system-ui);padding:10px;justify-self:center}
.tgav{position:fixed;inset:0;z-index:10000;display:grid;place-items:center;padding:18px;background:rgba(5,10,5,.82)}
.tgav[hidden]{display:none}
.tgavb{width:min(460px,100%);max-height:100%;overflow:auto;box-sizing:border-box;padding:22px 20px;border-radius:20px;background:var(--card,#1c271d);color:var(--ink,#eef2e8);border:1px solid var(--line,#2f3d2f);display:grid;gap:12px}
.tgavb h2{margin:0;font:700 28px/1.05 var(--disp,sans-serif);text-transform:uppercase;letter-spacing:.03em}
.tgavb p{margin:0;font-size:16px;line-height:1.5}
.tgavb .cusgo{width:100%;margin-top:6px}
</style>
<script>
(function(){
  var $=function(i){return document.getElementById(i)};
  var KEY='tgwc_aviso_1';
  function seen(){try{return localStorage.getItem(KEY)==='1'}catch(e){return false}}
  var av=$('tgAv');
  $('tgAvOk').addEventListener('click',function(){try{localStorage.setItem(KEY,'1')}catch(e){}av.hidden=true});
  $('tgAviso').addEventListener('click',function(){av.hidden=false});
  try{if(navigator.storage&&navigator.storage.persist)navigator.storage.persist()}catch(e){}

  /* instalar */
  var standalone=(window.matchMedia&&matchMedia('(display-mode: standalone)').matches)||navigator.standalone;
  var inst=$('tgInst'),instT=$('tgInstT'),instB=$('tgInstB'),dp=null;
  var ios=/iphone|ipad|ipod/i.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1);
  /* Brave, Firefox y DuckDuckGo en Android solo crean un acceso directo, y Android le pone encima el símbolo del navegador */
  var otro=!ios&&/android/i.test(navigator.userAgent)&&(!!navigator.brave||/Firefox|DuckDuckGo/i.test(navigator.userAgent));
  var avisoNav='Para que el icono salga limpio, sin el símbolo del navegador, abre esta misma dirección en Chrome e instálala desde allí. Hazlo antes de empezar: lo que guardes en este navegador no pasa a Chrome.';
  if(!standalone){
    inst.hidden=false;
    if(ios){instT.textContent='Para tenerla como una aplicación: pulsa el botón Compartir (el cuadrado con una flecha) y elige «Añadir a pantalla de inicio». Así tus datos se conservan.'}
    else if(otro){instT.textContent=avisoNav}
    else{instT.textContent='Puedes instalarla para abrirla como una aplicación más: menú del navegador (tres puntos) y «Instalar aplicación» o «Añadir a pantalla de inicio».'}
  }
  window.addEventListener('beforeinstallprompt',function(e){e.preventDefault();dp=e;if(!standalone){inst.hidden=false;instT.textContent=otro?avisoNav:'Instálala para abrirla como una aplicación más.';instB.hidden=otro}});
  instB.addEventListener('click',function(){if(!dp)return;dp.prompt();dp.userChoice.finally(function(){dp=null;instB.hidden=true})});
  window.addEventListener('appinstalled',function(){inst.hidden=true});

  /* sin conexión */
  var off=$('tgOff'),offM=$('tgOffM'),busy=false;
  function say(t){offM.textContent=t}
  if(!('serviceWorker' in navigator)){off.hidden=true;offM.hidden=true}
  else{
    navigator.serviceWorker.register('sw.js').catch(function(){off.hidden=true;offM.hidden=true});
    navigator.serviceWorker.addEventListener('message',function(e){var d=e.data||{};
      if(d.type==='relax-prog'){say('Guardando… '+d.done+' de '+d.total)}
      if(d.type==='relax-done'){busy=false;off.disabled=false;say(d.fail?'Se han guardado '+(d.total-d.fail)+' de '+d.total+'. Vuelve a intentarlo con mejor conexión.':'Listo: ya puedes usar todas las sesiones sin conexión.')}
    });
    off.addEventListener('click',function(){
      if(busy)return;
      navigator.serviceWorker.ready.then(function(r){var w=r.active;if(!w){say('Todavía se está preparando. Espera un momento y vuelve a pulsar.');return}
        busy=true;off.disabled=true;say('Empezando…');w.postMessage({type:'cache-relax'})});
    });
  }
})();
</script>
'''
exec(open('parches-v13.py', encoding='utf-8').read(), globals())

# «Mi material»: botón para generar entrenos nuevos con el material marcado (la lógica va en cuestionario.html)
sub('<p class="mut">Marca lo que tienes. La rutina cambia sola los ejercicios que no puedas hacer y el botón de cambiar solo ofrece los que sí.</p>',
    '<p class="mut">Marca lo que tienes. Si quitas algo, la rutina cambia sola los ejercicios que ya no puedas hacer. Si añades material, pulsa «Generar entrenos nuevos» para que tus entrenos lo usen.</p>')
sub('<div class="eqlist" id="eqList"></div>',
    '<div class="eqlist" id="eqList"></div>\n'
    '  <div class="eqgen" id="eqGen"><p id="eqGenM" hidden role="status"></p>'
    '<button type="button" id="eqGenB">✨ Generar entrenos nuevos con este material</button>'
    '<button type="button" id="eqGenNo" hidden>Cancelar</button></div>')
# al generar el plan, en cada grupo muscular van primero los ejercicios que usan el material marcado (no cuentan la silla ni la cama)
sub("Object.values(by).forEach(l=>l.sort((a,b)=>(b.k!=='none')-(a.k!=='none')));",
    "const gr=e=>window.TGW_GEAR&&e.eq.some(k=>k!=='silla'&&k!=='cama')?1:0;Object.values(by).forEach(l=>l.sort((a,b)=>gr(b)-gr(a)||(b.k!=='none')-(a.k!=='none')));")
CUEST = open('cuestionario.html', encoding='utf-8').read()
# serie y lado en grande durante el ejercicio guiado
SERIE = open('serie-lado.html', encoding='utf-8').read()
sub('</body>', extra_html.replace('@@VER@@', VER_TXT) + CUEST + SERIE + '</body>')

if HIDE_FUERZA:
    sub('<button type="button" id="mF">', '<button type="button" id="mF" hidden style="display:none">')

open(p, 'w', encoding='utf-8').write(h)

exec(open('aperturas.py', encoding='utf-8').read(), globals())
aperturas(f'{OUT}/relax')

# ---------------------------------------------------------------- voces más ligeras
# Las voces de relajación (relax/*.mp3) son lo que más pesa. Se recomprimen aquí, al generar la versión de pacientes:
# MP3 mono, 24 kHz, VBR calidad 4 (las pausas largas casi no ocupan). Mismo nombre y misma duración; la app original no se toca.
import subprocess
def _dur(f):
    return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True,check=True).stdout.strip())
_antes = _despues = 0
for f in sorted(os.listdir(f'{OUT}/relax')):
    if not f.endswith('.mp3'): continue
    src = f'{OUT}/relax/{f}'; tmp = f'{OUT}/relax/_{f}'
    d0 = _dur(src)
    subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-map_metadata','-1','-ac','1','-ar','24000','-c:a','libmp3lame','-q:a','4',tmp],check=True)
    if abs(_dur(tmp) - d0) > 0.3: sys.exit(f'LA DURACIÓN CAMBIA en {f}: {d0} -> {_dur(tmp)}')
    a, b = os.path.getsize(src), os.path.getsize(tmp)
    if b < a: os.replace(tmp, src); _antes += a; _despues += b
    else: os.remove(tmp); _antes += a; _despues += a
print(f'voces: {_antes/1e6:.1f} MB -> {_despues/1e6:.1f} MB')
# El aviso del botón de guardar sin conexión lleva el peso real de las voces, medido aquí (antes ponía 70 MB a mano).
_h = open(p, encoding='utf-8').read()
if _h.count('@@MB@@') != 1: sys.exit('NO ENCUENTRO el aviso del peso de las sesiones')
open(p, 'w', encoding='utf-8').write(_h.replace('@@MB@@', str(round(_despues/1e6))))

# ---------------------------------------------------------------- manifest
man = {
  "name": NAME,
  "short_name": NAME,
  "description": "Relajación guiada, movilidad y ejercicio suave de The Green Wellness Center.",
  "lang": "es", "start_url": "./", "scope": "./", "display": "standalone", "orientation": "portrait",
  "background_color": BG, "theme_color": THEME,
  "icons": [
    {"src": "icon-splash-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
    {"src": "icon-splash-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
    {"src": "icon-512-maskable-%s.png" % VERSION, "sizes": "512x512", "type": "image/png", "purpose": "maskable"}
  ]
}
json.dump(man, open(f'{OUT}/manifest.webmanifest', 'w'), ensure_ascii=False, indent=2)

# ---------------------------------------------------------------- service worker
files = []
for root, _, fs in os.walk(OUT):
    for f in fs:
        rel = os.path.relpath(os.path.join(root, f), OUT).replace(os.sep, '/')
        if rel != 'sw.js': files.append(rel)
relax = sorted(f for f in files if f.startswith('relax/'))
shell = ['./'] + sorted((f + '?' + VERSION if f.startswith('img/') and not f.startswith('img/eq-') else f) for f in files if not f.startswith(('relax/', 'vid/')))   # los vídeos no se bajan al instalar: cada uno se guarda la primera vez que se ve
sw = '''/* The Green Wellness Center · Cuerpo y Mente — service worker (%(v)s) */
const V='tgwc-%(v)s';
const SHELL=%(shell)s;
const RELAX=%(relax)s;
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(SHELL)).then(()=>self.skipWaiting()))});
// al cambiar de versión se conservan las sesiones de relajación ya guardadas en el móvil; lo demás se renueva
self.addEventListener('activate',e=>{e.waitUntil((async()=>{const n=await caches.open(V);for(const k of await caches.keys()){if(!k.startsWith('tgwc-')||k===V)continue;try{const o=await caches.open(k);for(const q of await o.keys()){if(q.url.includes('/relax/')&&!(await n.match(q))){const r=await o.match(q);if(r)await n.put(q,r)}}}catch(err){}await caches.delete(k)}await self.clients.claim()})())});
async function ranged(e,r){
  const c=await caches.open(V);
  const m=await c.match(r.url);
  if(!m){e.waitUntil(c.add(r.url).catch(()=>{}));return fetch(r)}
  const buf=await m.arrayBuffer(),size=buf.byteLength;
  const mm=/bytes=(\\d*)-(\\d*)/.exec(r.headers.get('range')||'');
  let s=0,en=size-1;
  if(mm){if(mm[1]!==''){s=+mm[1];if(mm[2]!=='')en=+mm[2]}else if(mm[2]!==''){s=Math.max(0,size-+mm[2])}}
  en=Math.min(en,size-1);
  if(s>en)return new Response(null,{status:416,headers:{'Content-Range':'bytes */'+size}});
  return new Response(buf.slice(s,en+1),{status:206,statusText:'Partial Content',headers:{'Content-Type':m.headers.get('Content-Type')||'audio/mpeg','Content-Length':String(en-s+1),'Content-Range':'bytes '+s+'-'+en+'/'+size,'Accept-Ranges':'bytes'}});
}
self.addEventListener('fetch',e=>{
  const r=e.request;
  if(r.method!=='GET')return;
  const u=new URL(r.url);
  if(u.origin!==location.origin)return;
  if(r.headers.has('range')){e.respondWith(ranged(e,r));return}
  const nav=r.mode==='navigate'||u.pathname.endsWith('/')||u.pathname.endsWith('/index.html');
  if(nav){
    e.respondWith((async()=>{
      const c=await caches.open(V);
      const m=await c.match(r,{ignoreSearch:true})||await c.match('index.html');
      try{const res=await Promise.race([fetch(r,{cache:'no-cache'}),new Promise((_,j)=>setTimeout(j,4000))]);
        if(res&&res.ok){c.put(m?r:'index.html',res.clone());return res}}catch(err){}
      return m||new Response('Sin conexión',{status:503});
    })());
    return;
  }
  e.respondWith(caches.match(r).then(m=>m||fetch(r).then(res=>{if(res.ok&&res.status===200){const cp=res.clone();caches.open(V).then(c=>c.put(r,cp))}return res})));
});
self.addEventListener('message',e=>{
  if(!e.data||e.data.type!=='cache-relax')return;
  e.waitUntil((async()=>{
    const c=await caches.open(V);let done=0,fail=0;
    const say=async t=>{const cs=await self.clients.matchAll({includeUncontrolled:true});cs.forEach(x=>x.postMessage(t))};
    for(const f of RELAX){
      try{if(!(await c.match(f)))await c.add(f)}catch(err){fail++}
      done++;await say({type:'relax-prog',done,total:RELAX.length});
    }
    await say({type:'relax-done',total:RELAX.length,fail});
  })());
});
''' % {'v': VERSION, 'shell': json.dumps(shell), 'relax': json.dumps(relax)}
open(f'{OUT}/sw.js', 'w').write(sw)
print('version:', VER_TXT)
print('OK', len(shell), 'archivos de la app +', len(relax), 'audios de relajación')

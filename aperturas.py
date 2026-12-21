# ---------------------------------------------------------------- aperturas de las relajaciones (v13)
# Las 30 sesiones antiguas empezaban todas por «Bienvenida. Bienvenido.». Aquí se sustituye ese saludo por una
# frase distinta en cada una (aperturas/NN.mp3, voz Fernando, ralentizada un 7 % como el resto).
# El resto del audio no se mueve: misma duración y mismos tiempos. En «rcs» solo se quita el saludo.
import subprocess, re, os
_AP = [f'a{i:02d}' for i in range(1, 19)] + [f'e{i}' for i in range(1, 5)] + [f'm{i}' for i in range(1, 9)]
def _sil(f, t=14):
    o = subprocess.run(['ffmpeg','-hide_banner','-t',str(t),'-i',f,'-af','silencedetect=n=-38dB:d=0.3','-f','null','-'],capture_output=True,text=True).stderr
    ev = [(a, float(b)) for a, b in re.findall(r'silence_(start|end): ([0-9.]+)', o)]
    out = []; s = None
    for a, b in ev:
        if a == 'start': s = b
        elif s is not None: out.append((s, b)); s = None
    return out
def _lufs(f, extra=()):
    o = subprocess.run(['ffmpeg','-hide_banner','-nostats',*extra,'-i',f,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s+(-?[0-9.]+) LUFS', o)[-1])
def _dur2(f):
    return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True,check=True).stdout.strip())
def aperturas(relax_dir, ap_dir='aperturas'):
    n = 0
    for k, sid in enumerate(_AP + ['rcs'], 1):
        src = f'{relax_dir}/{sid}.mp3'
        if not os.path.exists(src): sys.exit(f'aperturas: falta {src}')
        sl = _sil(src)
        if not sl or sl[0][0] > 0.05: sys.exit(f'aperturas: {sid} no empieza en silencio')
        lead = sl[0][1]                                   # fin del silencio inicial = empieza el saludo
        larga = [x for x in sl[1:] if x[0] > lead + 0.8 and x[1] - x[0] >= 1.2]
        if not larga: sys.exit(f'aperturas: no encuentro la pausa tras el saludo en {sid}')
        cut, fin = larga[0]                               # la pausa larga que sigue al saludo
        if not (2.9 < cut < 6.0) or cut - lead > 3.4: sys.exit(f'aperturas: saludo inesperado en {sid}: {lead:.2f}-{cut:.2f}')
        tmp = f'{relax_dir}/_{sid}.mp3'; d0 = _dur2(src)
        mute = f"volume=0:enable='between(t,{lead-0.05:.3f},{cut+0.05:.3f})'"
        enc = ['-map_metadata','-1','-ac','1','-ar','44100','-c:a','libmp3lame','-b:a','96k',tmp]
        if sid == 'rcs':
            subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-af',mute,*enc],check=True)
        else:
            ph = f'{ap_dir}/{k:02d}.mp3'
            L = _dur2(ph) / 0.93; ini = max(0.9, lead - 0.15)
            if ini + L > fin - 0.35: sys.exit(f'aperturas: la frase {k:02d} no cabe en {sid} ({ini+L:.2f} > {fin:.2f})')
            g = max(-9, min(9, _lufs(src, ('-ss','5','-t','90')) - _lufs(ph)))
            fc = (f"[0:a]{mute}[o];"
                  f"[1:a]atempo=0.93,aresample=44100,volume={g:.2f}dB,afade=t=in:d=0.03,adelay={int(ini*1000)}:all=1[p];"
                  f"[o][p]amix=inputs=2:duration=first:normalize=0[m]")
            subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-i',ph,'-filter_complex',fc,'-map','[m]',*enc],check=True)
        if abs(_dur2(tmp) - d0) > 0.3: sys.exit(f'aperturas: cambia la duración de {sid}')
        os.replace(tmp, src); n += 1
    print('aperturas nuevas en', n, 'relajaciones')

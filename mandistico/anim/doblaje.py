"""Re-render con voces. Uso: python3 doblaje.py <modulo> <A|B> <salida.mp4>
Cada línea de diálogo suena con su audio de ../voces. Si un audio dura más que su ventana, esa parte de la
escena se estira (cámara lenta suave) para que la voz entre completa sin pisar la siguiente."""
import importlib, json, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.abspath(__file__))
VOC = os.path.join(ROOT, '..', 'voces')
IDX = json.load(open(os.path.join(VOC, 'index.json'), encoding='utf-8'))
_cache = {}


def clip(code, ver, SR):
    for name in ([code + 'A', code + 'B', code] if ver == 'A' else [code + 'B', code, code + 'A']):
        p = os.path.join(VOC, name + '.mp3')
        if os.path.exists(p):
            break
    if p not in _cache:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                             capture_output=True, check=True).stdout
        a = np.frombuffer(raw, np.float32).astype(np.float64)
        # recorte de silencio al principio y al final
        nz = np.where(np.abs(a) > 0.01)[0]
        if len(nz):
            a = a[max(0, nz[0] - int(0.02 * SR)): nz[-1] + int(0.05 * SR)]
        a = a / max(1e-6, np.abs(a).max()) * 0.9
        _cache[p] = a
    return _cache[p]


class Warp:
    def __init__(self, knots):
        self.s = np.array([k[0] for k in knots])
        self.r = np.array([k[1] for k in knots])

    def fwd(self, t):
        if t >= self.s[-1]:
            return self.r[-1] + (t - self.s[-1])
        if t <= self.s[0]:
            return t
        return float(np.interp(t, self.s, self.r))

    def inv(self, T):
        if T >= self.r[-1]:
            return self.s[-1] + (T - self.r[-1])
        return float(np.interp(T, self.r, self.s))


class WarpAu:
    def __init__(self, au, w):
        self.au, self.w = au, w

    def __getattr__(self, name):
        f = getattr(self.au, name)
        if not callable(f) or name in ('env', 'noise', 'filt', 'x'):
            return f

        def g(at, *a, **k):
            if 'until' in k and k['until'] is not None:
                k['until'] = self.w.fwd(k['until'])
            return f(self.w.fwd(at), *a, **k)
        return g


def dub(scenes, ver, engine):
    SR = engine.SR
    out = []
    for sc in scenes:
        lines = sorted(sc.lines, key=lambda l: l[0])
        voc = []
        knots = [(0.0, 0.0)]
        extra = 0.0
        for k, ln in enumerate(lines):
            t0, t1, sp, tx = ln[:4]
            code = IDX.get(sp + '|' + tx)
            if not code:
                continue
            a = clip(code, ver, SR)
            L = len(a) / SR + 0.15
            nxt = lines[k + 1][0] if k + 1 < len(lines) else sc.dur
            win = max(t1, min(nxt, t1 + 0.6)) - t0     # ventana: hasta el fin de la línea (o un poquito más)
            win = min(win, nxt - t0) if nxt > t0 else win
            stretch = max(0.0, L - win)
            knots.append((t0, t0 + extra))
            extra += stretch
            knots.append((t0 + win, t0 + win + extra))
            voc.append((t0, a, sp))
        knots.append((sc.dur, sc.dur + extra))
        w = Warp(knots)
        newdur = sc.dur + extra

        def draw(cr, T, sc=sc, w=w):
            sc.draw(cr, w.inv(T))

        def sound(au, t0, sc=sc, w=w, voc=voc, newdur=newdur):
            sub = engine.Audio(newdur + 1)
            if sc.sound:
                sc.sound(WarpAu(sub, w), 0.0)
            duck = np.ones(sub.n)
            V = np.zeros(sub.n)
            for (vt, a, sp) in voc:
                i = int(w.fwd(vt) * SR)
                m = min(len(a), sub.n - i)
                if m <= 0:
                    continue
                V[i:i + m] += a[:m]
                lo, hi = max(0, i - int(0.15 * SR)), min(sub.n, i + m + int(0.25 * SR))
                duck[lo:hi] = np.minimum(duck[lo:hi], 0.45)
            ker = np.ones(int(0.12 * SR)) / int(0.12 * SR)
            duck = np.convolve(duck, ker, 'same')
            mx = max(1e-6, np.abs(np.stack([sub.L, sub.R])).max())
            g = 0.5 / mx
            au.mix_in(sub.L * g * duck + V * 0.95, sub.R * g * duck + V * 0.95, t0)

        nl = [(w.fwd(l[0]), max(w.fwd(l[1]), w.fwd(l[0]) + (len(clip(IDX[l[2] + '|' + l[3]], ver, SR)) / SR
                                                         if (l[2] + '|' + l[3]) in IDX else 0)), l[2], l[3])
              for l in sc.lines]
        out.append(engine.Scene(sc.name, newdur, draw, sound, nl))
    return out


def main():
    mod, ver, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    m = importlib.import_module(mod)
    import engine
    scenes = dub(m.SCENES, ver, engine)
    if len(sys.argv) > 4 and sys.argv[4] == 'info':
        for a, b in zip(m.SCENES, scenes):
            print(f'{a.name:12s} {a.dur:6.1f} -> {b.dur:6.1f}')
        return
    reuse = os.environ.get('REUSE')
    if reuse:   # mismo video, solo cambia el audio
        total = sum(s.dur for s in scenes)
        au = engine.Audio(total)
        acc = 0.0
        for s in scenes:
            s.sound(au, acc)
            acc += s.dur
        wav = outp.replace('.mp4', '.wav')
        au.write(wav, total)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', reuse, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                        '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '44100', '-c:a', 'aac', '-b:a', '192k',
                        '-movflags', '+faststart', outp], check=True)
        os.remove(wav)
        print('listo', outp)
        return
    total, _ = engine.render_episode(scenes, outp)
    print('listo', outp, round(total, 1))


if __name__ == '__main__':
    main()

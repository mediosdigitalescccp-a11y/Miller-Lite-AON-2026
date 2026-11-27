# Genera datos.js para el dashboard Miller Lite Nicaragua · Always On 2026.
# Fuente: hoja "Data Miller 2026" (pestañas Data_FB_Ads, Data_FB_REACH_Ads, Data_FB_ENG_Ads, Data_DEM_FB_Ads,
# Data_GA_Ads, Data_DEM_GA_Ads). Los volcados crudos de la hoja se leen de la carpeta que se pase como argumento
# (fb.json, rch.json, eng.json, demfb.json, ga.json, gacre.json, demga.json).
# Uso: python3 datos/build_data.py /ruta/a/volcados
import json, os, sys, collections
D0 = os.path.dirname(os.path.abspath(__file__)); SRC = sys.argv[1] if len(sys.argv) > 1 else D0
L = lambda f: (lambda o: o['values'] if isinstance(o, dict) else o)(json.load(open(os.path.join(SRC, f + '.json'), encoding='utf-8')))
g = lambda r, i: r[i] if i < len(r) else ''
N = lambda x: float(str(x or '0').replace(',', ''))
I = lambda x: int(round(N(x)))
fb, rc, en, dfb, ga, gc, dga = L('fb'), L('rch'), L('eng'), L('demfb'), L('ga'), L('gacre'), L('demga')
mes = lambda f: f[:7]
obj = lambda c: 'Alcance' if '_RCH_' in c else 'Interacción'

# Link clicks por fecha+campaña (pestañas REACH y ENG)
lk = {}
for r in rc[1:]:
    if g(r, 1): lk[(r[1], r[2])] = I(g(r, 12))
for r in en[1:]:
    if g(r, 1): lk[(r[1], r[2])] = I(g(r, 12))

diario = []
for r in fb[1:]:
    if not g(r, 1): continue
    f, c = r[1], r[2]
    diario.append(dict(canal='Meta', objetivo=obj(c), campana=c, fecha=f, mes=mes(f), alcance=I(r[3]), impresiones=I(r[4]), interacciones=I(r[5]),
                       clics=I(r[6]), costo=round(N(r[10]), 2), visitas_ig=I(g(r, 9)), v25=I(g(r, 11)), v75=I(g(r, 12)), v100=I(g(r, 13)),
                       reacciones=I(g(r, 14)), link_clicks=lk.get((f, c), 0)))
for r in ga[1:]:
    if not g(r, 1): continue
    f = r[1]
    diario.append(dict(canal='Display', objetivo='Display', campana=r[2], fecha=f, mes=mes(f), alcance=I(r[3]), impresiones=I(r[4]), clics=I(r[5]), costo=round(N(r[9]), 2)))
diario.sort(key=lambda x: (x['fecha'], x['canal'], x['campana']))

# Alcance, frecuencia y CPM mensuales tal cual la hoja (no se suman entre meses)
def mensual(V, cm, cf, cp):
    out = {}
    for r in V[1:]:
        if g(r, cm): out.setdefault(mes(r[cm]), {})['alcance'] = I(r[cm + 1])
    for r in V[1:]:
        if g(r, cf): out.setdefault(mes(r[cf]), {})['frecuencia'] = N(r[cf + 1])
    for r in V[1:]:
        if g(r, cp): out.setdefault(mes(r[cp]), {})['cpm'] = N(r[cp + 1])
    return out
resumen = dict(meta=mensual(fb, 18, 30, 34), alcance=mensual(rc, 21, 25, 29), interaccion=mensual(en, 25, 29, 33))
gm = {}
for r in ga[1:]:
    if g(r, 22): gm.setdefault(mes(r[22]), {})['cpm'] = N(r[23])
    if g(r, 26): gm.setdefault(mes(r[26]), {})['frecuencia'] = N(r[27])
    if g(r, 30): gm.setdefault(mes(r[30]), {})['alcance'] = I(r[31])
resumen['display'] = gm

# Creativos Meta (bloque global) con objetivo según la pestaña donde aparece
objc = {}
for r in rc[1:]:
    if g(r, 15): objc.setdefault(r[17], set()).add('Alcance')
for r in en[1:]:
    if g(r, 17): objc.setdefault(r[19], set()).add('Interacción')
reac = collections.Counter()
for r in en[1:]:
    if g(r, 17): reac[(r[17], r[19])] += I(r[20])
cm = []
for r in fb[1:]:
    if not g(r, 22): continue
    f, u, n = r[22], r[23], r[24]
    cm.append(dict(fecha=f, mes=mes(f), anuncio=n, url=u, alcance=I(r[25]), impresiones=I(r[26]), reacciones=reac.get((f, n), 0)))
# Agregado por mes y anuncio (impresiones y reacciones se suman; el alcance diario no se suma, se guarda el máximo diario como referencia)
agg = collections.OrderedDict(); url = {}
for x in sorted(cm, key=lambda x: x['fecha']):
    k = (x['mes'], x['anuncio']); a = agg.setdefault(k, dict(mes=x['mes'], anuncio=x['anuncio'], impresiones=0, reacciones=0, desde=x['fecha'], hasta=x['fecha']))
    a['impresiones'] += x['impresiones']; a['reacciones'] += x['reacciones']; a['hasta'] = x['fecha']; url[x['anuncio']] = x['url']
creativos_meta = list(agg.values())
obj_creativo = {k: ' y '.join(sorted(v)) for k, v in objc.items()}

ag = collections.OrderedDict()
for f, u, i, k, c in sorted(gc):
    a = ag.setdefault((mes(f), u), dict(mes=mes(f), url=u, impresiones=0, clics=0, costo=0.0, desde=f, hasta=f))
    a['impresiones'] += I(i); a['clics'] += I(k); a['costo'] = round(a['costo'] + N(c), 2); a['hasta'] = f
creativos_gdn = list(ag.values())

NIC = {'Boaco', 'Carazo', 'Chinandega', 'Chontales', 'Estelí', 'Esteli', 'Granada', 'Jinotega', 'León', 'Leon', 'Madriz', 'Managua', 'Masaya', 'Matagalpa',
       'Nueva Segovia', 'Rivas', 'Río San Juan', 'Rio San Juan', 'Región Autónoma del Atlántico Norte', 'Región Autónoma del Atlántico Sur',
       'North Caribbean Coast Autonomous Region', 'South Caribbean Coast Autonomous Region'}
REG = {'Región Autónoma del Atlántico Norte': 'RACCN', 'North Caribbean Coast Autonomous Region': 'RACCN', 'Región Autónoma del Atlántico Sur': 'RACCS',
       'South Caribbean Coast Autonomous Region': 'RACCS', 'Leon': 'León', 'Esteli': 'Estelí', 'Rio San Juan': 'Río San Juan'}
reg = lambda x: REG.get(x.replace(' Department', ''), x.replace(' Department', ''))
GEN = {'male': 'Hombres', 'female': 'Mujeres', 'MALE': 'Hombres', 'FEMALE': 'Mujeres'}
age = lambda x: {'65_UP': '65+'}.get(x, x.replace('_', '-'))
col = lambda V, i, n: [[g(r, i + j) for j in range(n)] for r in V[1:] if g(r, i)]
aud = dict(
    meta=dict(genero=[(GEN[k], I(a), I(im), I(e)) for k, a, im, e, c in col(dfb, 1, 5) if k in GEN],
              edad=[(age(k), I(a), I(im), I(e)) for k, a, im, e, c in col(dfb, 7, 5) if k != 'Unknown'],
              region=sorted([(reg(k), I(a), I(im), I(e)) for k, a, im, e, c in col(dfb, 13, 5) if k.replace(' Department', '') in NIC], key=lambda x: -x[1])),
    display=dict(genero=[(GEN[k], I(im), I(c)) for k, im, c in col(dga, 1, 3) if k in GEN],
                 edad=sorted([(age(k), I(im), I(c)) for k, im, c in col(dga, 5, 3) if k != 'UNDETERMINED']),
                 region=sorted([(reg(k), I(im), I(c)) for k, im, c in col(dga, 9, 3) if k in NIC], key=lambda x: -x[1])))

ult = max(r['fecha'] for r in diario)
out = dict(actualizado=ult, diario=diario, resumen=resumen, creativos_meta=creativos_meta, url_meta=url, obj_creativo=obj_creativo, creativos_gdn=creativos_gdn, audiencia=aud)
open(os.path.join(D0, '..', 'datos.js'), 'w', encoding='utf-8').write('window.ML_DATA = ' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';\n')
t = collections.defaultdict(lambda: [0, 0.0])
for r in diario: t[r['canal']][0] += r['impresiones']; t[r['canal']][1] += r['costo']
print('ultimo dia', ult, {k: (v[0], round(v[1], 2)) for k, v in t.items()}, 'meses', sorted(resumen['meta']), 'creativos', len(creativos_meta), len(creativos_gdn))

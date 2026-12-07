import contextlib,io,json
import numpy as np
import contrafactual as C
from contrafactual import SUP, BCF_TO_MMM3, PROFILE, evaluar, resumen, npv, mmmcd_from_bcf_year
with contextlib.redirect_stdout(io.StringIO()):
    import escenarios_2026 as e
F=0.947
BASE40=dict(e.BASE_1P); BASE40.update({2036:3.90,2037:3.04,2038:2.66,2039:2.12,2040:1.80})
BASE40={y:round(v*F,2) for y,v in BASE40.items()}
DEM40=dict(e.DEM_Y); DEM40.update({2036:14.50,2037:14.12,2038:14.44,2039:14.93,2040:15.41})
RENTA={2026:1025.8,2027:989.9,2028:726.1,2029:562.1,2030:378.1,2031:334.7,2032:295.4,2033:272.4,2034:245.7,2035:222.4,2036:200.6,2037:181.2,2038:160.0,2039:142.3,2040:128.2}
SHARE=1956.4/4839.0
def set_years(last):
    C.YEARS=list(range(2026,last+1))
def prof(total,start,last):
    w=np.array(PROFILE+[0.36,0.32,0.28,0.25,0.22]); w9=np.array(PROFILE); w=w/w9.sum()  # cola de declinación ~12%
    out={y:0.0 for y in range(2026,last+1)}
    for i,y in enumerate(range(start,start+len(w))):
        if y in out: out[y]=total*w[i]
    return out
def sanmrg(start,last,scale=1.0):
    return prof(156.45*scale,start,last)
def run(q,last,s=SUP,imp=True,extra_take=0.0,base=None,dem=None,inc=2.0):
    set_years(last); b=base or BASE40; d=dem or DEM40
    rows=evaluar(q,inc,s=s,base=b,dem=d,imp_cubierto=imp,extra_take=extra_take)
    return rows,resumen(rows,s['r'])
def fondo(rows,last,cofin=0.0):
    saldo=638.7; agota=None; fl=[]
    for i,y in enumerate(range(2026,last+1)):
        inflow=0.12*SHARE*RENTA[y]+rows[i]['fpieeh_extra']+cofin*rows[i]['importacion_evitada']
        out=20+(67 if y==2026 else 0)+rows[i]['costo_incentivo']; saldo+=inflow-out
        fl.append((y,round(inflow,1),round(out,1),round(saldo,1)))
        if saldo<0 and agota is None: agota=y
    return round(saldo,1),agota,fl
R={}
# 1) horizonte 2035 vs 2040, central y demora
for last in [2035,2040]:
    for st in [2027,2028,2029,2030]:
        rows,t=run(sanmrg(st,last),last)
        R[f'demora_{last}_{st}']=(round(t['dq_bcf'],1),round(t['neto'],1),round(t['vpn_neto'],1))
rows,t=run(sanmrg(2027,2040),2040); R['central_2040']={k:round(v,1) for k,v in t.items()}; R['fondo_central_2040']=fondo(rows,2040)[:2]
for lab,tot in [('2C',410),('3C',690)]:
    rows,t=run(prof(tot,2028,2040),2040); R[f'{lab}_2040']=(round(t['dq_bcf'],1),round(t['neto'],1),round(t['vpn_neto'],1))
    R[f'fondo_{lab}_2040']=fondo(rows,2040)[:2]
    for c in [x/100 for x in range(0,101,5)]:
        if fondo(rows,2040,c)[1] is None: R[f'cofin_{lab}_2040']=c; break
# 2) tornado (horizonte 2035, VPN)
last=2035; q=sanmrg(2027,last)
_,base_t=run(q,last); basev=base_t['vpn_neto']
def v(**kw):
    s=dict(SUP); scale=kw.pop('scale',1.0); st=kw.pop('start',2027); ex=kw.pop('extra_take',0.0); up=kw.pop('uplift',0.0); s.update(kw)
    b={y:x+up for y,x in BASE40.items()}
    return round(run(sanmrg(st,last,scale),last,s=s,extra_take=ex,base=b,inc=s['inc_incr'])[1]['vpn_neto'],1)
T=[('Precio de importación (US$5,6 / 11 por MMBtu)',v(p_imp=5.6),v(p_imp=11.0)),
   ('Precio de exportación (US$5,5 / 7,5 por MMBtu)',v(p_exp=5.5),v(p_exp=7.5)),
   ('Tasa de descuento (12% / 8%)',v(r=0.12),v(r=0.08)),
   ('Inicio de producción SAN y MRG (2029 / 2027)',v(start=2029),basev),
   ('Volumen incremental (−30% / +30%)',v(scale=0.7),v(scale=1.3)),
   ('Participación fiscal (50% / 75%)',basev,v(extra_take=0.25)),
   ('Producción base (+2 / −2 MMmcd)',v(uplift=2.0),v(uplift=-2.0))]
R['tornado_base']=round(basev,1); R['tornado']=T
# 3) precio: ver precio_equivalente.py (cadena de distribución de la Ley 3058)
# 4) distribución por nivel (central, 2027-2035 nominal)
set_years(2035); rows,t=run(q,2035)
renta=t['ingreso_export']+t['ingreso_mi']; idh=t['idh_extra']; reg=renta-idh; cost=t['costo_incentivo']; imp=t['importacion_evitada']
idh_dist=idh*0.88
dep=0.4375; tgn=0.5625; pref,mun,univ=0.5690,0.3448,0.0862
L={'Gobernaciones':reg*12/18+idh_dist*dep*pref-cost*dep*pref,
   'Municipios':idh_dist*dep*mun-cost*dep*mun,
   'Universidades':idh_dist*dep*univ-cost*dep*univ,
   'TGN y YPFB':imp+reg*6/18+idh_dist*tgn-cost*tgn,
   'FPIEEH (12% del IDH adicional)':idh*0.12}
R['niveles']={k:round(x,1) for k,x in L.items()}; R['niveles_suma']=round(sum(L.values()),1)
R['niveles_detalle']=dict(regalias=round(reg,1),idh=round(idh,1),costo=round(cost,1),imp=round(imp,1))
for k,x in R.items(): print(k,x)
json.dump(R,open('resultados_revision.json','w'),indent=1,default=float)

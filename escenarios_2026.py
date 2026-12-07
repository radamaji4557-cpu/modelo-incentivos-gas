"""Re-estimación con la línea base de la certificación de reservas al 31/12/2025 (GLJ, 1P) y la demanda
interna del pronóstico YPFB publicado en nov-2026. Series digitalizadas del gráfico 'Pronósticos de
producción gas natural' (YPFB, 2026). MMmcd."""
import json
from contrafactual import *

BASE_1P = {2025:27.0,2026:27.62,2027:24.72,2028:21.33,2029:18.64,2030:16.06,2031:13.96,2032:12.02,2033:10.03,2034:6.75,2035:5.08}
# Conversión a gas de venta: entregado/producción, julio 2025 (13,25+13,02+1,26)/29,06 = 0,947 (Correo del Sur, 19/08/2025)
FACTOR_VENTA = 0.947
BASE_1P_VENTA = {y: round(v*FACTOR_VENTA,2) for y,v in BASE_1P.items()}
DEM_Y   = {2025:14.9,2026:14.87,2027:15.09,2028:15.73,2029:16.11,2030:14.93,2031:15.09,2032:15.09,2033:13.69,2034:13.10,2035:13.37}
# demanda alternativa: consumo publicado 2025 (12,7 MMmcd) creciendo 3%/año
DEM_PUB = {y:12.7*1.03**(y-2025) for y in range(2025,2036)}

def tot_from(start, scale=1.0):
    a=incr_profile(INCR_BCF['SAN']*scale,start); b=incr_profile(INCR_BCF['MRG']*scale,start)
    return {y:a[y]+b[y] for y in YEARS}

def correr(base, dem, tag):
    R={}
    central=evaluar(tot_from(2027), 2.0, base=base, dem=dem)
    R['central_anual']=[{k:(round(v,1) if isinstance(v,float) else v) for k,v in x.items()} for x in central]
    R['central']={k:round(v,1) for k,v in resumen(central).items()}
    R['sin_import']=round(resumen(evaluar(tot_from(2027),2.0,base=base,dem=dem,imp_cubierto=False))['vpn_neto'],1)
    san=incr_profile(INCR_BCF['SAN']); mrg=incr_profile(INCR_BCF['MRG'])
    rs=evaluar(san,2.0,base=base,dem=dem)
    for r_,y in zip(rs,YEARS): r_['neto']-=2*mrg[y]
    t=resumen(rs); R['adic_parcial']=(round(t['vpn_neto'],1),round(t['neto'],1))
    def sens(**kw):
        s=dict(SUP); scale=kw.pop('scale',1.0); uplift=kw.pop('uplift',0.0); ex=kw.pop('extra_take',0.0); s.update(kw)
        b={y:v+uplift for y,v in base.items()}
        t=resumen(evaluar(tot_from(2027,scale), s['inc_incr'], s=s, base=b, dem=dem, extra_take=ex), r=s['r'])
        return round(t['vpn_neto'],1), round(t['neto'],1)
    R['sens']={'p_imp 5.6':sens(p_imp=5.6),'p_imp 11':sens(p_imp=11.0),'p_exp 6.3':sens(p_exp=6.3),'p_exp 7.09':sens(p_exp=7.09),
        'take .75':sens(extra_take=0.25),'vol x0.5':sens(scale=0.5),'vol x1.5':sens(scale=1.5),'r 6%':sens(r=0.06),'r 12%':sens(r=0.12),
        'base -2':sens(uplift=-2.0),'base +2':sens(uplift=2.0),'inc 1':sens(inc_incr=1.0)}
    D={}
    for st in [2027,2028,2029,2030]:
        t=resumen(evaluar(tot_from(st),2.0,base=base,dem=dem)); D[st]=(round(t['vpn_neto'],1),round(t['neto'],1),round(t['dq_bcf'],1))
    R['demora']=D
    obs=[]
    for y in YEARS:
        sur=base[y]-dem[y]; d=max(0,-sur)*365/BCF_TO_MMM3
        obs.append((y,round(sur,2),round(d,1),round(d*(SUP['p_imp']*SUP['hv']-SUP['p_final_mi']),1)))
    R['observado']=obs; R['obs_total']=(round(sum(o[2] for o in obs),1), round(sum(o[3] for o in obs),1))
    # valor medio por MPC
    c=R['central']; R['valor_mpc']=round((c['ingreso_export']+c['ingreso_mi']+c['importacion_evitada'])/c['dq_bcf'],2)
    # FPIEEH
    def idh_base(y):
        sur=base[y]-dem[y]; bx=max(0,sur)*365/BCF_TO_MMM3; bm=min(base[y],dem[y])*365/BCF_TO_MMM3
        return SUP['idh']*(SUP['p_exp']*SUP['hv']*bx+SUP['p_pf_mi']*bm)
    saldo=638.7; f=[]
    for i,y in enumerate(YEARS):
        inflow=SUP['fpieeh']*idh_base(y)+central[i]['fpieeh_extra']; out_=20+(67 if y==2026 else 0)+central[i]['costo_incentivo']
        saldo+=inflow-out_; f.append((y,round(inflow,1),round(out_,1),round(saldo,1)))
    R['fpieeh']=f
    print('\n=====',tag); [print(k,v) for k,v in R.items() if k!='central_anual']
    for x in R['central_anual']: print(x['anio'],x['dq_mmmcd'],x['superavit_base'],x['ingreso_export'],x['ingreso_mi'],x['importacion_evitada'],x['costo_incentivo'],x['neto'],x['idh_extra'])
    return R

OUT={'ypfb2026_venta':correr(BASE_1P_VENTA,DEM_Y,'CENTRAL: 1P GLJ en gas de venta + demanda YPFB'),
     'ypfb2026_bruta':correr(BASE_1P,DEM_Y,'1P GLJ sin convertir'),
     'ypfb2026_dempub':correr(BASE_1P_VENTA,DEM_PUB,'Base 1P GLJ + consumo publicado 12,7 +3%'),
     'mhe2025':correr(BASE_PROD,DEM_MI,'Base anterior (MHE 2025)')}
json.dump(OUT,open('resultados_2026.json','w'),indent=1,default=float)

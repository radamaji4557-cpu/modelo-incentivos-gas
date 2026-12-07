import json, copy
from contrafactual import *

san = incr_profile(INCR_BCF['SAN']); mrg = incr_profile(INCR_BCF['MRG'])
def tot_from(start, scale=1.0):
    a=incr_profile(INCR_BCF['SAN']*scale,start); b=incr_profile(INCR_BCF['MRG']*scale,start)
    return {y:a[y]+b[y] for y in YEARS}
central = evaluar(tot_from(2027), SUP['inc_incr'])
R = {}
R['central_anual'] = [{k:(round(v,1) if isinstance(v,float) else v) for k,v in x.items()} for x in central]
R['central'] = resumen(central)
R['sin_import'] = resumen(evaluar(tot_from(2027), SUP['inc_incr'], imp_cubierto=False))
# adicionalidad parcial
rs = evaluar(san, SUP['inc_incr'])
for r_,y in zip(rs,YEARS): r_['costo_incentivo']+=2*mrg[y]; r_['neto']-=2*mrg[y]
R['adic_parcial']=resumen(rs)
# sensibilidades sobre VPN central
def sens(**kw):
    s=dict(SUP); extra=kw.pop('extra_take',0.0); scale=kw.pop('scale',1.0); uplift=kw.pop('uplift',0.0); imp=kw.pop('imp',True)
    s.update(kw)
    base={y:v+uplift for y,v in BASE_PROD.items()}
    rows=evaluar(tot_from(2027,scale), s['inc_incr'], s=s, base=base, extra_take=extra, imp_cubierto=imp)
    t=resumen(rows, r=s['r']); return round(t['vpn_neto'],1), round(t['neto'],1)
S={}
S['p_imp=5.6']=sens(p_imp=5.6); S['p_imp=11 (GNL)']=sens(p_imp=11.0)
S['p_exp=6.3']=sens(p_exp=6.3); S['p_exp=7.09']=sens(p_exp=7.09)
S['take=0.75']=sens(extra_take=0.25)
S['volumen x0.5']=sens(scale=0.5); S['volumen x1.5']=sens(scale=1.5)
S['r=6%']=sens(r=0.06); S['r=12%']=sens(r=0.12)
S['base +2 MMmcd']=sens(uplift=2.0); S['base +4 MMmcd']=sens(uplift=4.0)
S['incentivo 1 USD/MPC']=sens(inc_incr=1.0)
S['sin importación (racionamiento)']=sens(imp=False)
R['sens']=S
# costo de la demora (vigencia 2026 -> producción 2027; demoras de 1-3 años, horizonte 2035)
D={}
for st in [2027,2028,2029,2030]:
    t=resumen(evaluar(tot_from(st), SUP['inc_incr'])); D[st]=dict(vpn=round(t['vpn_neto'],1), neto=round(t['neto'],1), bcf=round(t['dq_bcf'],1))
R['demora']=D
# escenario observado (sin ley): déficit base y costo fiscal de cubrirlo con importación
obs=[]
for y in YEARS:
    sur=BASE_PROD[y]-DEM_MI[y]; d=max(0,-sur)*365/BCF_TO_MMM3
    obs.append(dict(anio=y, superavit=round(sur,2), deficit_bcf=round(d,1), costo_import=round(d*(SUP['p_imp']*SUP['hv']-SUP['p_final_mi']),1)))
R['observado']=obs
# FPIEEH: saldo feb-2025 638,7; flujos 2025-2035 base (IDH sobre export + MI); salidas: Ley 767 vigente ~20/año + pendiente 67
def idh_base(y):
    sur=BASE_PROD[y]-DEM_MI[y]; ex=max(0,sur); mi=min(BASE_PROD[y],DEM_MI[y])
    bx=ex*365/BCF_TO_MMM3; bm=mi*365/BCF_TO_MMM3
    return SUP['idh']*(SUP['p_exp']*SUP['hv']*bx+SUP['p_pf_mi']*bm)
saldo=638.7; f=[]
for i,y in enumerate(YEARS):
    inflow=SUP['fpieeh']*(idh_base(y))+central[i]['fpieeh_extra']
    out_=20.0+(67.0 if y==2026 else 0)+central[i]['costo_incentivo']
    saldo=saldo+inflow-out_
    f.append(dict(anio=y, idh_base=round(idh_base(y),1), aporte=round(inflow,1), egreso=round(out_,1), saldo=round(saldo,1)))
R['fpieeh']=f
# exploración ilustrativa: 5 pozos 2027-2029 (Pg 20% según caso VMEERE: 5 de 25), 4 secos x 16,1 MMUSD; 1 descubrimiento tipo Vitiacua desde 2032
dry_cost={2028:32.2,2029:16.1,2030:16.1}
expq={2032:1.0,2033:2.0,2034:3.0,2035:3.0}
exb={y:expq.get(y,0)*365/BCF_TO_MMM3 for y in YEARS}
rex=evaluar(exb, SUP['inc_exp'])
for r_ in rex: c=dry_cost.get(r_['anio'],0); r_['costo_incentivo']+=c; r_['neto']-=c
R['exploracion']=resumen(rex); R['exploracion_dry']=sum(dry_cost.values())
json.dump(R, open('resultados.json','w'), indent=1, default=float)
for k in ['central','sin_import','adic_parcial','exploracion']:
    print(k,{a:round(float(b),1) for a,b in R[k].items()})
print('sens',S); print('demora',D); print('obs',obs); print('fpieeh',f)

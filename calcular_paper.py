"""Recalcula todas las cifras que cita el paper. Uso: python3 calcular_paper.py [hv]"""
import sys, contextlib, io, json
import numpy as np
import contrafactual as C
hv=float(sys.argv[1]) if len(sys.argv)>1 else C.SUP['hv']
C.SUP['hv']=hv
with contextlib.redirect_stdout(io.StringIO()):
    import sensibilidad as P
    import escenarios_2026 as e
from contrafactual import SUP, resumen, evaluar
R={'hv':hv}
last=2035; q=P.sanmrg(2027,last)
rows,t=P.run(q,last); R['central']={k:round(float(v),1) for k,v in t.items()}
R['anual']=[(2026+i,round(r['ingreso_export'],1),round(r['ingreso_mi'],1),round(r['importacion_evitada'],1),round(r['costo_incentivo'],1),round(r['neto'],1),round(r['idh_extra'],1)) for i,r in enumerate(rows)]
R['valor_mpc']=dict(exp=round(0.5*SUP['p_exp']*hv,3),imp=round(SUP['p_imp']*hv-SUP['p_final_mi']+0.5*SUP['p_pf_mi'],3),ni=round(0.5*SUP['p_pf_mi'],3),prom=round((t['neto']+t['costo_incentivo'])/t['dq_bcf'],2))
R['pct_renta']=round(t['neto']/sum(P.RENTA[y] for y in range(2027,2036))*100,1)
def V(s_over=None,**kw):
    s=dict(SUP); s.update(s_over or {})
    rr,tt=P.run(kw.pop('q',q),last,s=s,**kw); return (round(float(tt['vpn_neto']),1),round(float(tt['neto']),1))
S={}
S['imp5.6']=V({'p_imp':5.6}); S['imp11']=V({'p_imp':11.0})
S['exp6.30']=V({'p_exp':6.30}); S['exp7.09']=V({'p_exp':7.09})
S['take75']=V(extra_take=0.25)
S['vol0.5']=V(q=P.sanmrg(2027,last,0.5)); S['vol1.5']=V(q=P.sanmrg(2027,last,1.5))
S['r6']=V({'r':0.06}); S['r12']=V({'r':0.12})
S['base-2']=V(base={y:x-2 for y,x in P.BASE40.items()}); S['base+2']=V(base={y:x+2 for y,x in P.BASE40.items()})
S['dem13.25']=V(dem={y:13.25*1.03**(y-2025) for y in range(2026,2041)})
S['inc1']=V(inc=1.0)
mrg=P.prof(51.4,2027,last); qs=P.prof(105.05,2027,last)
# MRG no adicional: se paga el incentivo por MRG pero su volumen no agrega valor
rr,tt=P.run(qs,last); cost_mrg=sum(2.0*mrg[y]*1e6/1e6 for y in range(2026,last+1))
r_=SUP['r']; pv=sum(2.0*mrg[y]/(1+r_)**(y-2026) for y in range(2026,last+1))
S['mrg_no_adic']=(round(float(tt['vpn_neto'])-pv,1),round(float(tt['neto'])-cost_mrg,1))
S['sin_import']=V(imp=False)
S['sin_export']=V({'p_exp':0.0})
S['ninguno']=V({'p_exp':0.0},imp=False)
S['base_mhe2025']=None
R['sens']=S
# base MHE 2025 (escenarios_2026)
P.set_years(2035)
C.YEARS=list(range(2026,2036))
tt=resumen(evaluar(e.tot_from(2027),2.0,base=e.BASE_PROD,dem=e.DEM_MI)); S['base_mhe2025']=(round(float(tt['vpn_neto']),1),round(float(tt['neto']),1))
# demora
D={}
for st in [2027,2028,2029,2030]:
    a=P.run(P.sanmrg(st,2035),2035)[1]; b=P.run(P.sanmrg(st,2040),2040)[1]; c=P.run(P.sanmrg(st,2040),2040,imp=False)[1]
    D[st]=(round(float(a['vpn_neto']),1),round(float(b['vpn_neto']),1),round(float(c['vpn_neto']),1))
R['demora']=D
b=P.run(P.sanmrg(2027,2040),2040)[1]; R['central_2040']=(round(float(b['neto']),1),round(float(b['vpn_neto']),1))
# fondo central 2035
rows,_=P.run(q,2035); f=P.fondo(rows,2035); R['fondo_central']=f
# contingentes 2035
K={}
for lab,tot in [('1C',250),('2C',410),('3C',690)]:
    rows,tt=P.run(P.prof(tot,2028,2035),2035)
    fs,ag,_=P.fondo(rows,2035)
    cof=None
    for c in [x/100 for x in range(0,101,1)]:
        if P.fondo(rows,2035,c)[1] is None: cof=c; break
    K[lab]=dict(bcf=round(float(tt['dq_bcf']),1),neto=round(float(tt['neto']),1),vpn=round(float(tt['vpn_neto']),1),costo=round(float(tt['costo_incentivo']),1),imp=round(float(tt['importacion_evitada']),1),saldo=fs,agota=ag,cofin2035=cof)
    if lab=='2C':
        rows40,_=P.run(P.prof(tot,2028,2040),2040)
        for c in [x/100 for x in range(0,101,1)]:
            if P.fondo(rows40,2040,c)[1] is None: K[lab]['cofin2040']=c; break
R['contingentes']=K
# tornado
R['tornado']=[(n,float(a),float(bb)) for n,a,bb in P.T] if hv==P.SUP['hv'] else None
# niveles
R['niveles']=P.R['niveles']
# subsidio importacion observado 2031-2035
obs=0.0
for y in range(2031,2036):
    d=max(0,P.DEM40[y]-P.BASE40[y])*365*35.3147/1000  # MMmcd -> Bcf
    obs+=d*(SUP['p_imp']*hv-SUP['p_final_mi'])
R['subsidio_import_obs']=round(obs,1)
R['tope87']=round(0.5*6.5*hv,2)
print(json.dumps(R,indent=0,default=float))

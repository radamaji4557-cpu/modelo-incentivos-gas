"""Tercer escenario: incentivo como puente + convergencia del precio interno + ajuste del government take.
El incentivo se ajusta cada año para que el productor reciba lo mismo que con US$2 (s_t = max(0, 2 + f0*p0 - f1*p_t)).
"""
import contextlib, io, json
import contrafactual as C
with contextlib.redirect_stdout(io.StringIO()):
    import sensibilidad as P
SUP=C.SUP; hv=SUP['hv']
p0=SUP['p_pf_mi']; m=SUP['p_final_mi']-p0          # margen transporte/procesamiento/YPFB
f0=0.5*0.5*0.75                                    # fracción del titular hoy (campo maduro, y=50%)
PPI=SUP['p_imp']*hv-m                              # paridad de importación neta en punto de fiscalización
TOPE=0.5*SUP['p_exp']*hv                           # tope art. 87
MMMCD_BCF=35.3147*365/1000
def path(target,start=2030,end=2035,last=2040):
    out={}
    for y in range(2026,last+1):
        if y<start: out[y]=p0
        elif y>=end: out[y]=target
        else: out[y]=p0+(target-p0)*(y-start+1)/(end-start+1)
    return out
def run(target,f1,last=2035,start=2030,end=2035):
    pr=path(target,start,end,last); q=P.sanmrg(2027,last)
    rows=[]; inc_tot=0; zero=None; cons=st=prod=0; inc_pv=0
    for y in range(2026,last+1):
        f=f0 if y<start else f1
        s=max(0.0,2+f0*p0-f*pr[y])
        if s==0 and zero is None and y>=start: zero=y
        inc=s*q[y]; inc_tot+=inc; inc_pv+=inc/(1.1)**(y-2026)
        dp=pr[y]-p0
        prod_d=min(P.BASE40[y],P.DEM40[y])*MMMCD_BCF   # gas nacional vendido en el país (Bcf)
        imp=max(0,P.DEM40[y]-P.BASE40[y])*MMMCD_BCF     # gas importado (Bcf)
        c=dp*(prod_d+imp); g=(1-f0)*dp*prod_d+dp*imp; pp=f0*dp*prod_d
        cons+=c; st+=g; prod+=pp
        rows.append((y,round(pr[y],2),round(s,2),round(inc,1),round(c,1),round(g,1)))
    return dict(rows=rows,incentivo=round(inc_tot,1),incentivo_vp=round(inc_pv,1),anio_sin_incentivo=zero,
                costo_consumidores=round(cons,1),recaudacion_estado=round(st,1),productores_base=round(prod,1))
R={'PPI':round(PPI,2),'tope87':round(TOPE,2),'f0':f0}
for lab,tgt in [('tope87',TOPE),('ppi',PPI)]:
    for flab,f1 in [('regimen_actual',f0),('ypfb_cero',0.375),('take50',0.5)]:
        for last in (2035,2040):
            R[f'{lab}_{flab}_{last}']=run(tgt,f1,last)
print(json.dumps({k:(v if not isinstance(v,dict) else {a:b for a,b in v.items() if a!='rows'}) for k,v in R.items()},indent=1))
print(json.dumps(R['ppi_take50_2035']['rows']))
print(json.dumps(R['tope87_take50_2035']['rows']))
json.dump(R,open('resultados_transicion.json','w'),indent=1)

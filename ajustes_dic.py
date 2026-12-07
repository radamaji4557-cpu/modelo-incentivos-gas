import contextlib,io,json
with contextlib.redirect_stdout(io.StringIO()):
    import escenarios_2026 as e
from contrafactual import *
B=e.BASE_1P_VENTA; D=e.DEM_Y
def prof(total,start):
    w=np.array(PROFILE); w=w/w.sum(); out={y:0.0 for y in YEARS}
    for i,y in enumerate(range(start,start+len(PROFILE))):
        if y in out: out[y]=total*w[i]
    return out
R={}
for lab,tot in [('1C',250),('2C',410),('3C',690)]:
    q=prof(tot,2028); rows=evaluar(q,2.0,base=B,dem=D); t=resumen(rows)
    imp_cov=t['importacion_evitada']/(SUP['p_imp']*SUP['hv']-SUP['p_final_mi'])
    reform={y:round(B[y]+mmmcd_from_bcf_year(q[y]),2) for y in YEARS}
    first_def=next((y for y in YEARS if reform[y]<D[y]),None)
    ti=resumen(evaluar(q,2.0,base=B,dem=D,imp_cubierto=False))
    R[lab]=dict(bcf_horiz=round(t['dq_bcf'],1),neto=round(t['neto'],1),vpn=round(t['vpn_neto'],1),export=round(t['ingreso_export'],1),
               imp=round(t['importacion_evitada'],1),costo=round(t['costo_incentivo'],1),cov_pct=round(imp_cov/322.7*100,1),
               first_def=first_def, sin_imp_vpn=round(ti['vpn_neto'],1), idh=round(t['idh_extra'],1),fp=round(t['fpieeh_extra'],1),
               peak=round(max(mmmcd_from_bcf_year(v) for v in q.values()),2))
    # FPIEEH saldo
    saldo=638.7
    for i,y in enumerate(YEARS):
        sur=B[y]-D[y]; bx=max(0,sur)*365/BCF_TO_MMM3; bm=min(B[y],D[y])*365/BCF_TO_MMM3
        idh=SUP['idh']*(SUP['p_exp']*SUP['hv']*bx+SUP['p_pf_mi']*bm)
        saldo+=SUP['fpieeh']*idh+rows[i]['fpieeh_extra']-20-(67 if y==2026 else 0)-rows[i]['costo_incentivo']
        if saldo<0 and 'agota' not in R[lab]: R[lab]['agota']=y
    R[lab]['saldo2035']=round(saldo,1)
for k,v in R.items(): print(k,v)
# Equivalencia precio vs incentivo
mi_bcf={y:D[y]*365/BCF_TO_MMM3 for y in YEARS}
avg_mi=np.mean([mi_bcf[y] for y in range(2027,2036)])
s=2.0
for tau in [0.5,0.75]:
    dp=s/(1-tau); cost=dp*avg_mi
    print(f'tau {tau}: dp {dp:.2f} USD/MPC (pi 0.57 -> {0.57+dp:.2f}, x{(0.57+dp)/0.57:.1f}); costo anual consumidores {cost:.0f}; Estado {tau*cost:.0f}; productores {(1-tau)*cost:.0f}')
print('MI promedio Bcf/año 2027-35', round(avg_mi,1), 'incentivo anual medio', round(312.9/9,1), 'max', 53.7)
# electricidad: 65% del gas MI a generación; heat rate 10 MMBtu/MWh
for tau in [0.5,0.75]:
    dp=s/(1-tau)/SUP['hv']; print('tau',tau,'USD/MMBtu',round(dp,2),'-> +USD/MWh',round(dp*10,1))
json.dump(R,open('resultados_contingentes.json','w'),indent=1,default=float)

"""Modelo contrafactual: ingresos netos del Estado con y sin la reforma a la Ley 767 (PL-001/2024-2025).
Todas las cifras en millones de USD (MMUSD) salvo indicación. Ver supuestos en SUP."""
import json, math
import numpy as np

YEARS = list(range(2026, 2036))
BCF_TO_MMM3 = 28.3168  # 1 Bcf = 28,3168 millones de m3
def mmmcd_from_bcf_year(bcf): return bcf*BCF_TO_MMM3/365
def mpc_from_mmmcd_year(q): return q*365/28.3168*1e6/1e6  # millones de MPC (= Bcf) por año -> Bcf

SUP = dict(
    hv=1.10,            # MMBtu por MPC (valor usual en Bolivia: 1.100 MMBtu/MMPC)
    p_pf_mi=0.57,       # USD/MPC precio MI en punto de fiscalización (DGPRI 2024)
    p_final_mi=1.17,    # USD/MPC precio final medio MI 2021 (DGPRI 2024: 171,47 MMUSD / 146,07 MMMPC)
    p_exp=6.5,          # USD/MMBtu exportación a Brasil (YPFB, 1er sem. 2025)
    p_imp=7.0,          # USD/MMBtu importación de gas por gasoducto (ref. contrato Tecpetrol 5,6/7,79)
    take=0.50,          # regalías 18% + IDH 32% sobre valor en fiscalización
    inc_incr=2.0,       # USD/MPC art. 9 bis II
    inc_exp=1.0,        # USD/MPC art. 9 bis I
    r=0.10,             # tasa de descuento social para VPN
    idh=0.32, fpieeh=0.12,
)
# Base: producción de gas de venta sin nuevos proyectos (MHE con datos YPFB, "Histórico/Desarrollo"), MMmcd
BASE_PROD = {2025:26.51,2026:22.34,2027:18.91,2028:16.33,2029:13.97,2030:12.14,2031:10.58,2032:9.18,2033:7.93,2034:7.10,2035:6.28}
# Demanda mercado interno proyectada (MHE, +3%/año), MMmcd
DEM_MI = {2025:15.55,2026:16.02,2027:16.79,2028:17.00,2029:17.51,2030:18.03,2031:18.57,2032:19.13,2033:19.70,2034:20.29,2035:20.90}

# Incremental explotación: SAN 105,05 Bcf + MRG 51,4 Bcf (vol. MI implícito en costo nominal del incentivo, VMEERE 2024)
INCR_BCF = {'SAN':105.05,'MRG':51.4}
PROFILE = [0.5,1,0.88,0.77,0.68,0.60,0.53,0.46,0.41]  # 2027-2035, supuesto (rampa 2027, declinación ~12%)
def incr_profile(total_bcf, start=2027):
    w = np.array(PROFILE); w = w/w.sum()
    out = {y:0.0 for y in YEARS}
    for i,y in enumerate(range(start, start+len(PROFILE))):
        if y in out: out[y] = total_bcf*w[i]
    return out  # Bcf/año

def evaluar(dq_bcf, inc_rate, s=SUP, base=BASE_PROD, dem=DEM_MI, imp_cubierto=True, extra_take=0.0, label=''):
    """dq_bcf: dict año->Bcf incremental destinado a MI. Devuelve filas anuales."""
    rows=[]
    tau = s['take']+extra_take
    for y in YEARS:
        dq_b = dq_bcf.get(y,0.0)           # Bcf = millones de MPC
        dq_q = mmmcd_from_bcf_year(dq_b)   # MMmcd
        surplus = base[y]-dem[y]
        if surplus>=0:
            exp_extra = dq_b; deficit_cov = 0.0
        else:
            deficit_b = (-surplus)*365/BCF_TO_MMM3
            deficit_cov = min(dq_b, deficit_b); exp_extra = dq_b-deficit_cov
        # ingresos fiscales adicionales
        g_exp = tau*s['p_exp']*s['hv']*exp_extra                # take sobre gas liberado a exportación
        g_mi = tau*s['p_pf_mi']*deficit_cov                     # take sobre gas MI que sustituye importación
        g_imp = (s['p_imp']*s['hv']-s['p_final_mi'])*deficit_cov if imp_cubierto else 0.0  # subsidio a importación evitado
        cost = inc_rate*dq_b
        idh_extra = s['idh']*(s['p_exp']*s['hv']*exp_extra + s['p_pf_mi']*deficit_cov)
        rows.append(dict(anio=y, dq_mmmcd=round(dq_q,3), dq_bcf=dq_b, superavit_base=round(surplus,2),
            ingreso_export=g_exp, ingreso_mi=g_mi, importacion_evitada=g_imp, costo_incentivo=cost,
            neto=g_exp+g_mi+g_imp-cost, idh_extra=idh_extra, fpieeh_extra=s['fpieeh']*idh_extra))
    return rows

def npv(vals, r, y0=2026): return sum(v/(1+r)**(y-y0) for y,v in vals)
def resumen(rows, r=SUP['r']):
    t = {k: sum(x[k] for x in rows) for k in ['dq_bcf','ingreso_export','ingreso_mi','importacion_evitada','costo_incentivo','neto','idh_extra','fpieeh_extra']}
    t['vpn_neto'] = npv([(x['anio'],x['neto']) for x in rows], r)
    return t

if __name__=='__main__':
    out={}
    san = incr_profile(INCR_BCF['SAN']); mrg = incr_profile(INCR_BCF['MRG'])
    tot = {y: san[y]+mrg[y] for y in YEARS}
    out['central'] = evaluar(tot, SUP['inc_incr'])
    out['sin_import'] = evaluar(tot, SUP['inc_incr'], imp_cubierto=False)
    # adicionalidad parcial: MRG se habría hecho igual (VAN base ~ -3 MMUSD): se paga su incentivo sin beneficio
    rows_san = evaluar(san, SUP['inc_incr'])
    for r_,y in zip(rows_san, YEARS):
        r_['costo_incentivo'] += SUP['inc_incr']*mrg[y]; r_['neto'] -= SUP['inc_incr']*mrg[y]
    out['adic_parcial'] = rows_san
    for k,v in out.items():
        print(k, {a:round(b,1) for a,b in resumen(v).items()})
    print('base balance', {y: round(BASE_PROD[y]-DEM_MI[y],2) for y in YEARS})
    print('dq mmmcd', {y: round(mmmcd_from_bcf_year(tot[y]),2) for y in YEARS})
    json.dump({k:v for k,v in out.items()}, open('/home/claude/modelo/resultados.json','w'), indent=1)

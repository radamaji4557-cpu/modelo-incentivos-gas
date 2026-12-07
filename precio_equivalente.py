"""Aumento del precio interno equivalente al incentivo de US$2/MPC bajo el régimen de la Ley 3058.

Cadena de distribución de un dólar adicional de ingreso neto comercializado (INC):
  - 50% al Estado: regalías departamentales 11%, compensatorias Beni y Pando 1%, TGN 6%, IDH 32%.
  - 50% al contrato: una parte c cubre costos recuperables (reembolso al titular) y el resto (1 - c)
    es utilidad, repartida entre YPFB (y) y el titular (1 - y).
  - IUE de 25% sobre la utilidad del titular. Las patentes no cambian con el precio.
Fracción que llega al titular: f = 0,5 * [c + (1 - c) * (1 - y) * (1 - IUE)].
El incentivo no pasa por esa cadena: lo cobra el titular completo, sin reparto con YPFB y sin IUE.
Aumento equivalente en punto de fiscalización: dp = incentivo / f.

Ejercicio teórico con parámetros representativos, no la liquidación de un contrato: en cada contrato
la participación de YPFB (y) sale de una tabla que depende del volumen entregado y del índice B, y los
costos recuperables tienen un tope sobre el valor remanente (60% en San Alberto, 95% en Caipipendi).
"""
import json

INCENTIVO = 2.0        # US$/MPC
IUE = 0.25
P_FISC = 0.57          # US$/MPC, precio interno en punto de fiscalización (DGPRI, 2024)
P_FINAL = 1.17         # US$/MPC, precio final medio (con transporte, procesamiento y margen de YPFB)
VOL_MI = 189.3         # Bcf/año, demanda interna promedio 2027-2035 (YPFB, 2026a)
COSTO_INC = 312.9 / 9  # US$ millones/año, costo medio del incentivo en el escenario central
SECTORES = {'generacion_electrica': 0.37, 'redes': 0.42, 'consumidores_directos': 0.20}  # UDAPE (2024), datos 2023
GWH = 10600            # generación total aproximada (eju.tv, 2026d)

def fraccion_titular(c, y, iue=IUE):
    return 0.5 * (c + (1 - c) * (1 - y) * (1 - iue))

def equivalente(c, y):
    f = fraccion_titular(c, y)
    dp = INCENTIVO / f
    costo = dp * VOL_MI
    return dict(c=c, y=y, fraccion_titular=round(f, 3), participacion_estatal_marginal=round(1 - f, 3),
                aumento_usd_mpc=round(dp, 2), multiplo_precio=round((P_FISC + dp) / P_FISC, 1),
                costo_anual_musd=round(costo), veces_incentivo=round(costo / COSTO_INC))

def con_demanda(dp, elasticidades=(-0.1, -0.2, -0.3)):
    out = []
    p1 = P_FINAL + dp
    for e in elasticidades:
        q1 = VOL_MI * (p1 / P_FINAL) ** e
        gasto = p1 * q1 - P_FINAL * VOL_MI
        out.append(dict(elasticidad=e, caida_consumo_pct=round((1 - q1 / VOL_MI) * 100),
                        gasto_adicional_musd=round(gasto), veces_incentivo=round(gasto / COSTO_INC)))
    return out

if __name__ == '__main__':
    tabla = [equivalente(c, y) for c in (0.0, 0.25, 0.35) for y in (0.3, 0.5, 0.7)]
    central = equivalente(0.0, 0.5)   # campo maduro sin costos pendientes, YPFB con 50% de la utilidad
    sin_ypfb = equivalente(0.0, 0.0)  # caso extremo: YPFB renuncia a su participación en el gas incremental
    dp = central['aumento_usd_mpc']
    res = dict(central=central, sin_participacion_ypfb=sin_ypfb, anexo_d=tabla,
               respuesta_demanda=con_demanda(dp),
               costo_por_sector_musd={k: round(v * VOL_MI * dp) for k, v in SECTORES.items()},
               electricidad_usd_mwh=round(SECTORES['generacion_electrica'] * VOL_MI * dp / (GWH / 1000), 1))
    for k, v in res.items():
        print(k, v)
    json.dump(res, open('resultados_precio.json', 'w'), indent=1)

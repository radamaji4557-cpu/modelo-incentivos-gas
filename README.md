# Incentivos al gas: modelo contrafactual (Bolivia, 2026–2040)

Modelo que acompaña el paper *Incentivos al gas: resultado fiscal y distributivo de aplicar desde 2026 la reforma a la Ley 767 (2026–2035)* (Raúl Mayta Jiménez, Maestría en Gestión y Políticas Públicas, Universidad Católica Boliviana, 2026).

## Paper

El paper completo está en [`paper/Incentivos_al_gas_paper.pdf`](paper/Incentivos_al_gas_paper.pdf).

## Póster

El póster de la defensa (A1) está en [`poster/Poster_incentivos_gas_A1.pdf`](poster/Poster_incentivos_gas_A1.pdf).

![Vista previa del póster](poster/vista_previa.png)

## Qué calcula

- El efecto fiscal neto, para el Estado consolidado, del incentivo del PL-106/2025-2026: US$2 por MPC de gas incremental destinado al mercado interno, sobre la línea base del plan de desarrollo.
- Cada MPC adicional se valora según el balance de gas del año: renta fiscal del gas liberado para exportar (si hay excedente) o subsidio a la importación evitado (si hay déficit), menos el costo del incentivo.
- La sostenibilidad del FPIEEH, el escenario ampliado con recursos contingentes, la sensibilidad (tornado), el horizonte 2040 y la distribución por nivel de gobierno.
- La equivalencia con un aumento del precio interno según la cadena de distribución de la Ley 3058: 50% al Estado (regalías, TGN e IDH), costos recuperables, utilidad repartida entre YPFB y el titular, e IUE. El incentivo, en cambio, llega completo al titular.
- Un escenario de transición: incentivo desde 2026 y, desde 2030, un precio interno que sube gradualmente hasta 2035, con y sin cambios en el régimen fiscal del gas nuevo.

## Resultados principales (poder calorífico 1,10 MMBtu/MPC)

| Indicador | Valor |
|---|---|
| Efecto fiscal neto 2026–2035 | +US$479 M |
| VPN al 10% / 15% / 17% | US$288 M / 231 M / 213 M |
| Costo del incentivo | US$313 M |
| Aumento de precio equivalente al incentivo | ×19,7 (a US$11,2/MPC) |

## Archivos

| Archivo | Contenido |
|---|---|
| `contrafactual.py` | Núcleo del modelo: parámetros, perfil de producción, función `evaluar` y VPN |
| `escenarios_2026.py` | Línea base de la certificación de reservas al 31/12/2025 (1P, gas de venta) |
| `sensibilidad.py` | Sensibilidad (tornado), horizonte 2040 y distribución por nivel de gobierno |
| `ajustes_dic.py` | Escenario ampliado con recursos contingentes (1C, 2C, 3C) |
| `precio_equivalente.py` | Aumento del precio interno equivalente al incentivo (Ley 3058) |
| `escenario_transicion.py` | Escenario de transición del incentivo al precio (2030–2035) |
| `calcular_paper.py` | Recalcula todas las cifras citadas en el paper |
| `analisis.py` | Versión inicial con la línea base del MHE de 2025 (referencia) |
| `resultados_*.json` | Resultados guardados de cada script |

## Cómo correrlo

Requiere Python 3 con `numpy`.

```
python calcular_paper.py          # todas las cifras del paper
python escenario_transicion.py    # escenario de transición
python precio_equivalente.py      # equivalencia de precio
```

Cada script imprime sus resultados y guarda un archivo `.json`.

## Supuestos clave

- Poder calorífico: 1,10 MMBtu/MPC.
- Tasa de descuento: 10% central; sensibilidad con 6%, 12%, 15% y 17%.
- Volumen incremental: Sábalo (bloque San Antonio) y Margarita, 156 Bcf entre 2027 y 2035.
- Precios de exportación e importación: rango oficial y referencias citadas en el paper.

## Fuentes de datos

- Producción 1P y demanda interna: YPFB (2026), certificación de reservas al 31/12/2025, leídas del gráfico publicado y convertidas a gas de venta con un factor de 0,947.
- Proyectos de Sábalo y Margarita: evaluaciones económicas del VMEERE (2024).
- Renta petrolera e IDH proyectados: YPFB (2026).

Los supuestos están documentados en la sección 6 y en los anexos del paper. El autor participó en el diseño del proyecto de ley como viceministro; el modelo se publica para que cualquier supuesto pueda revisarse y el cálculo reproducirse.

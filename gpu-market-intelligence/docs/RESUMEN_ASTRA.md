# gpu-market-intelligence — resumen ejecutivo

**Proyecto:** analizar el mercado de renta de GPUs en Vast.ai y evaluar si conviene operar
GPUs propias en **Texas** o **México (Nuevo León)**.
**Repositorio:** `javierbax/ia-flowbuilder`, rama `claude/jolly-franklin-9foe4x`, carpeta `gpu-market-intelligence/`.
**Fecha:** 2026-12-19.

**Etiquetas:** **[M]** medido de la API de Vast.ai · **[A]** supuesto (con fuente o estimación propia) ·
**[E]** estimación del modelo calculada con [M] y [A].

---

## 1. Estado

| Fase | Estado |
|---|---|
| 1. Investigación de la API | Terminada |
| 2. Colector de datos | **Funcionando con la API real desde el 19-dic 00:10 UTC**, sin errores. Hubo un hueco de 00:30 a 04:42 UTC porque se reinició el contenedor de la sesión; los datos históricos están intactos, porque el colector solo agrega archivos. Para que corra de forma permanente falta la Fase 4 (VPS) |
| 3. Análisis | Modelo de rentabilidad terminado. **Análisis de piloto de 1–2 GPU terminado** (sección 10). En total 35 tests. Falta el análisis de mercado con datos de varios días |
| 4. Despliegue (Docker/VPS) | No iniciada |

---

## 2. Hallazgos clave de la API de Vast.ai (medidos el 18-dic-2026)

- **Endpoint útil:** `POST /api/v0/bundles/` (búsqueda de ofertas). Es de solo lectura, no renta nada y
  no cuesta. Funciona incluso sin clave.
- **Clave API:** se usa una con permiso **`misc`** únicamente (búsqueda de ofertas). Ya está configurada
  y se verificó que no tiene acceso a facturación ni a la cuenta.
- **Cuota diaria:** **20,000 filas al día**, se reinicia a las 00:00 UTC. Eso da unas 208 filas por cada
  ciclo de 15 minutos. **No alcanza para una foto completa del mercado cada 15 minutos.**
- **Muestreo:** cuando una consulta coincide con muchas ofertas, la API devuelve una **muestra**, no todo.
  Solución: consultas pequeñas por rangos de precio. Aun así, los conteos de oferta son **mínimos**, no totales.
- **Alquileres confirmados: no disponibles.** Las métricas de rentados contra disponibles
  (`/metrics/gpu/*`) exigen el permiso `machine_read`, que solo tienen las cuentas **host**. Esta cuenta
  es de cliente. Se desbloquearían si se registra una máquina como host en Vast.ai.
- **Estados que se registran:**
  - `available`: se podía rentar en ese momento.
  - `unavailable`: publicada pero no rentable; la API no dice si está rentada, reservada o bloqueada.
  - `unknown`: la máquina desapareció entre dos recorridos.
  - **Nunca se infiere una renta confirmada.**
- **Datos por oferta (100 campos):** modelo, VRAM, número de GPUs, precio, país, IDs de máquina y oferta,
  disponibilidad, confiabilidad, PCIe, velocidad de internet y límite de potencia de la GPU.

---

## 3. Colector (Fase 2)

- Corre cada 15 minutos y gasta ~150–180 filas por ciclo, ajustándose a lo que queda del día y dejando
  10% de reserva. Si se agota la cuota, se detiene hasta las 00:00 UTC.
- **Frecuencia por modelo:**
  - H100, H200, B200, L40S, RTX PRO 6000 y A100: cada ~3 h.
  - RTX 3090, 4090 y 5090: cada ~12 h.
- **Almacenamiento:** JSON crudo (sin IPs de hosts), Parquet particionado por fecha UTC y consultas con
  DuckDB. Incluye controles de calidad de datos y logs que ocultan la clave.
- **Comandos:**
  - `gpumi collect-once`: un ciclo.
  - `gpumi run`: modo continuo.
  - `gpumi status`, `gpumi dq`, `gpumi sql "..."`: estado, calidad de datos y consultas.

---

## 4. Precios publicados en Vast.ai [M] (foto del 18-dic, 17:47–18:12 UTC)

Mediana en USD por GPU-hora, de todos los anuncios. Son precios **publicados**, no de transacción.

| Modelo | 1 GPU | 8 GPUs | Límite de potencia |
|---|---|---|---|
| RTX 3090 | 0.174 | 0.184 | 350 W |
| RTX 4090 | 0.441 | 0.460 | 450 W |
| RTX 5090 | 0.588 | 0.600 | 575 W |
| RTX PRO 6000 WS | 1.448 | 1.594 | 600 W |
| L40S | 0.681 | 0.467 | 350 W |
| A100 PCIe | 0.802 | 0.800 | ~300 W |
| H100 SXM (8 GPUs) | — | 2.318* | 700 W |
| H200 (8 GPUs) | — | 4.507 | 700 W |
| B200 (8 GPUs) | — | 7.501 | 1000 W |

\* calculado con anuncios de todos los tamaños, porque hay pocos de exactamente 8 GPUs.

---

## 5. Rentabilidad (Fase 3), caso base

**Supuestos [A]:**
- Ocupación 60% (**no medible** con la API).
- Comisión de Vast.ai 25%, según su FAQ oficial. Hay versiones no confirmadas de 0%.
- Caída del precio de renta 15% al año.
- Horizonte de 3 años; reventa al 35% de la inversión; tasa de descuento 12%.

**Resultados [E]:**

| Configuración | Inversión | TIR Texas | TIR México | Ocupación mínima para no perder |
|---|---|---|---|---|
| **B200 ×8** | $450,000 | **19%** | **14%** | 53–58% |
| H200 ×8 | $370,000 | 3% | 1% | 73–80% |
| H100 ×8 | $285,000 | −12% | −14% | >100% |
| RTX PRO 6000 ×8 | $174,000 | −9% | −10% | >100% |
| RTX 4090 ×8 | $38,000 | −11% | −13% | 99–100% |
| RTX 5090 ×8 | $70,000 | −17% | −18% | >100% |

**Conclusiones:**
1. Con los precios de hardware de finales de 2026, **solo el B200 ×8 es rentable en el caso base**.
   El H200 queda cerca del punto de equilibrio.
2. **Las tarjetas de consumo y profesionales pierden dinero.** La 5090 cuesta unos $7,000 (3.5 veces su
   precio de lista) y se renta en ~$0.60/h.
3. **Texas sale un poco mejor que México** en casi todo: luz más barata ($0.090 contra ~$0.105/kWh), sin
   costo de importación y depreciación fiscal inmediata (contra ISR 30% y depreciación de 30% al año).
4. **Lo que más mueve el resultado:**
   - Comisión: 0% contra 25% cambia la TIR 10–20 puntos.
   - Tendencia del precio de renta: ~20 puntos.
   - Ocupación: 10–20 puntos por cada ±20 puntos de ocupación.
   - La electricidad pesa ~4% del ingreso en B200/H200 y ~20% en 8× 4090/5090.

---

## 6. Supuestos principales y fuentes [A]

- **Electricidad en Texas:** $0.090/kWh comercial (EIA, vía sitios secundarios); $0.072 industrial
  como sensibilidad.
- **Electricidad en México:** tarifa GDMTH de CFE, diciembre 2026 (base 1.047, intermedia 1.715,
  punta 2.000 MXN/kWh), más distribución de 115.34 MXN/kW-mes, más 0.35 MXN/kWh de otros cargos
  (estimado propio, sin fuente). Total ~2.08 MXN/kWh al FIX de 19.87 (Banxico, 14-dic-2026).
  **No se confirmó la división de CFE de Nuevo León.**
- **Precio del hardware:**
  - 3090 usada: $1,500
  - 4090 usada: $3,000
  - 5090 nueva: $7,000
  - RTX PRO 6000: $19,999 (**solo 5 anuncios**)
  - L40S usada: $7,300
  - A100 PCIe usada: $15,700
  - Servidores de 8 GPUs: HGX H100 $285k, H200 $370k, B200 $450k
- **Impuestos:**
  - Texas: 21% federal con depreciación del 100% el primer año.
  - México: ISR 30% con depreciación de 30% al año, importación con 0% de arancel más 5% de flete y agente.
  - **Validar con un contador o asesor fiscal.**
- Todos los supuestos, con fuente y fecha, están en `src/gpumi/profit/assumptions.toml`.

---

## 7. Lo que el modelo NO captura

- Ocupación real (no es medible) y precios reales de transacción.
- Descuentos por rentas reservadas e ingresos por almacenamiento y ancho de banda.
- Caídas del servicio, fallas y penalizaciones por confiabilidad.
- Financiamiento, el momento en que se recupera el IVA, PTU, impuesto de franquicia de Texas y colocation.

---

## 8. Decisiones abiertas y próximos pasos

1. **¿Registrar una máquina como host en Vast.ai?** Según la documentación, daría acceso a las métricas *globales*
   de GPUs rentadas y disponibles, con historia. **No está verificado**, y probablemente exige al menos una
   máquina activa (sección 10).
2. **La comisión real sigue sin confirmarse.** La única forma de medirla es publicar una máquina a un precio
   conocido y comparar ese precio con el que ven los clientes.
3. **Conseguir cotizaciones reales** de hardware (sobre todo B200, H200 y RTX PRO 6000) y la tarifa CFE
   de la división correcta.
4. **Pendientes técnicos:**
   - Acumular días de datos con el colector (ya está corriendo).
   - Análisis de mercado: tendencias de precio y oferta, geografía y comparación 1/2/4/8 GPUs.
   - Despliegue con Docker en Ubuntu o VPS (Fase 4).

---

## 9. Documentos de referencia (en el repositorio)

- `docs/phase1_api_discovery.md`: detalle técnico de la API.
- `docs/phase1_baseline_summary.md`: foto inicial del mercado.
- `docs/phase3_profitability_initial.md`: reporte completo (todas las configuraciones y sensibilidades).
- `docs/phase3_profitability_notes.md`: interpretación.
- `docs/phase3_host_research.md`: requisitos para ser host, acceso a métricas, comisión y precios de hardware revalidados.
- `docs/phase3_pilot_viability.md`: piloto de 1–2 GPU, análisis inverso y sensibilidades (`gpumi pilot`).
- `docs/phase3_profitability_20261219.md`: modelo completo actualizado con los datos del colector y los precios revalidados.
- `README.md`: instalación y comandos.

---

## 10. Piloto pequeño (1–2 GPU) — investigación del 19-dic-2026

### Requisitos para ser host [D = documentación oficial]
- Se necesita una **cuenta separada** de la de cliente, y aceptar el acuerdo de host.
- Ubuntu Server 22.04 o 24.04. La verificación es automática.
- **RAM del sistema de al menos 0.95 × la VRAM total.** Por ejemplo, 2× RTX PRO 6000 requieren 192 GB. Con la RAM DDR5
  en máximos (dic-2026), esto encarece mucho los pilotos con tarjetas grandes.
- 2 núcleos de CPU por GPU, SSD con 200 GB dedicados a Docker.
- **Internet de 500/500 Mbps con IPv4 pública** (CGNAT no sirve) y 5 puertos por GPU.
- Confiabilidad mayor al 90%.

### Métricas globales (machine_read)
- [V] Nuestra key de cliente recibe 401 en `/metrics/gpu/current|history|locations` (re-probado el 19-dic).
- [D] La documentación dice que **una "host API key"** da datos de **todo el marketplace**: GPUs rentadas y disponibles
  (verificadas y no verificadas) y precios p10/mediana/p90 de las rentadas, con historia por rango de fechas.
  No son solo los datos de tu máquina.
- El SDK oficial maneja la respuesta `needs_machine`, lo que indica que **un host sin máquina activa no las recibe**.
- **No verificado**: el acceso real, cuánta historia se conserva y si "rented" significa renta confirmada.
  No se debe asumir que registrarse da acceso.

### Comisión
- FAQ oficial (sin fecha): el host recibe el 75%.
- Actualización oficial de junio 2024: se eliminó la comisión al host y se reemplazó por un "recargo interno"
  cuyo monto no se publica.
- El JSON de la API no separa la comisión.
- **Desconocida, entre 0% y ~25% del precio publicado.** El modelo usa 25% como caso conservador y muestra 0/10/15%.

### Precios de hardware revalidados [A] (por tarjeta, usada; ventas completadas cuando las hay)
| GPU | Precio | GPU | Precio |
|---|---|---|---|
| RTX 3090 | $1,625 | RTX PRO 6000 | $15,750 (nueva $18,000) |
| RTX 4090 | $3,250 | L40S | $8,500 (solo precios pedidos) |
| RTX 5090 | $5,000 (nueva ~$7,000) | A100 80GB PCIe | $15,500 |

Los distribuidores mayoristas no publican precios (solo dan cotización). Los precios de tarjetas usadas subieron entre septiembre y diciembre de 2026.

### Resultado del piloto [E]
Supuestos: sin renta de local, internet existente ($0), sin personal, uso del 60%, comisión del 25% y caída de precio de renta del 15% anual.
Payback = mes en que el flujo acumulado llega a 0, **sin contar la reventa** del equipo.

- **Ningún piloto de 1 o 2 GPU recupera la inversión en 36 meses en el caso base**, ni en Texas ni en México.
- **Precio de renta necesario para recuperar en 24 meses**, contra el precio medido hoy [M]:
  - RTX 4090: ~$0.90–0.97/h contra $0.44 (2.0–2.2×).
  - RTX 5090: ~$1.25 contra $0.60 (2.0–2.2×).
  - RTX PRO 6000: ~$3.25 contra $1.42 (2.3×).
  - L40S: 2.7–2.9×.
  - A100 y 3090: ~4×.
- **Precio máximo de tarjeta para recuperar en 24 meses** (Texas, comisión del 25%, 2 GPU):
  - 4090: $518 contra $3,250.
  - 5090: $1,071 contra $5,000.
  - PRO 6000: $4,371 contra $15,750.
  - Con comisión 0%: 4090 $1,467, 5090 $2,327, PRO 6000 $7,359.
  - **La tarjeta tendría que costar entre el 15% y el 47% de lo que cuesta hoy.**
- **2 GPU es un poco mejor que 1** porque reparte la plataforma, pero no cambia la conclusión.
- **Mejor escenario simultáneo** (comisión 0% y uso del 90%, 1 GPU): payback de ~29–31 meses con 4090, 5090 o PRO 6000.
  Es el único caso de la matriz de sensibilidad que entra en 36 meses, y no en 24.
- Las variables que más mueven el resultado, en orden: uso, comisión, caída del precio de renta, internet dedicado
  (si hay que contratarlo, ningún piloto funciona) y reutilizar una PC que ya tienes (la 4090 baja a ~52 meses).
- La 3090 no cubre ni la plataforma: la renta, ~$0.17/h, es demasiado baja.

**Conclusión:** con los precios de hardware de dic-2026, que están inflados por la escasez de memoria, y los precios de renta
publicados en Vast, **un piloto pequeño no se paga en 18 ni en 24 meses**. Solo tendría sentido como **experimento
barato para obtener datos**: registrarse como host con una tarjeta que ya tengas, para verificar el acceso a las métricas globales,
la comisión real y el uso real de una máquina nueva. No conviene como negocio rentable en sí. En el modelo de 8 GPU, solo **B200×8**
sale positivo en el caso base (TIR ~22% en Texas).

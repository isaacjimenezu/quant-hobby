# Bitácora del hobby quant

## Módulo 1 · Semana 1 (13–18 nov 2026)

**Qué aprendí:**
- Aprendí (más bien recordé o reaprendí) a usar las lubrerías numpy y pandas
- Aprendí que resolver ejercicios de quant interview questions es muy entretenido
- Aprendí (recordé) sobre esperanza de varias variables
- Aprendí que los rendimientos diarios lineales no se suman en el tiempo, los logaritmicos sí y ayudan a dar el rendimiento logaritmico anual
- Aprendí qué son los ETFs y cuales son los más populares

**Qué me sorprendió:**
- Me sorprendió que puedo recordar cosas de programación o probabilidad con facilidad
- Me sorprendió la manera de resolver ejercicios de probabilidad con python

**Qué quiero probar:**
- Quiero probar que puedo reaprender python y probabilidad
- Qué ETFs de los 10 fue el más volatil

**Pregunta de la semana:** ¿El 14.8 % anual de SPY en los últimos 10 años es una buena estimación de lo que rendirá en los próximos 10?
- El promedio nos serviría. Si suponemos que el promedio es ese 14.8%, entonces más bien mientras mayor sea el periodo de tiempo, mejor podríamos aproximar la media ya que crece a ritmo más rápido que la volatilidad. En el caso de 10 años, domina la tendencia.
- Ahora, no saber el promedio puede implicar que el promedio se ubica entre 14.8%+-6%. Ese es un rango grande. Entonces no nos da una buena estimación para los próximos 10 sin saber el promedio.

## Módulo 1 · Semana 2 (18–20 nov 2026)

**Qué aprendí:**
- Aprendí por qué los precios de algunas ETFs están ajustados. La razón de fondo son los dividendos. Hay unos ETFs que no pagan dividendos y por eso no se ajustan. Yahoo ajusta los precios del pasado para que los rendimientos los incluyan. GLD no paga dividendos, por eso su precio no se ajusta; y como cada dividendo nuevo modifica todos los precios anteriores, el precio de una fecha pasada depende de cuándo bajes los datos.
- La autocorrelación te dijo que a los días malos de SPY les suelen seguir rebotes, y eso explicaba por qué la volatilidad mensual salía más baja.
- Aprendí a usar resample
- Aprendí que es la autocorrelación

**Qué me sorprendió:**
- Me sorprendió la volatilidad de los ETFs, en particular el de los bonds a largo plazo

**Qué quiero probar:**
- ¿Hay algún ETF, o alguna frecuencia, donde los rendimientos se parezcan a una normal?

**Pregunta de la semana:** Encontraste 38 días en que SPY se movió más de 4 sigmas, cuando una normal predice 0.3. Si alguien te dice "la volatilidad de SPY es de 19 %, así que es muy raro perder más de 5 % en un día", ¿qué le contestarías y por qué?
- Contestaría que sí es raro. Esto es porque recordemos que la sigma de la SPY es 0.0121. Es decir 1.21%. Decir que pierda (baje) 5% es que se mueva más de 4 sigmas. La realidad es que sí es raro, solo pasó 38 veces desde 2006. De 2006 a 2026 hay alrededor de 252*21 = 5000+250+40+2 = 5292 días. Pasó 38/5292 < 0.6% de los días. Entonces sí lo considero como que es algo raro que pase.
- Es raro, pero mucho menos raro de lo que la volatilidad sugiere, y por qué eso importa

# Bitácora · Módulo 2 · Semanas 1 y 2

## 1. Qué hice
- **Lecturas:** Harris, *Trading and Exchanges*, caps. 3, 4 y 6 (semana 1) y 10, 13 y 14 (semana 2).
- **Matching engine** (`modulo2/order_book.py`): libro de órdenes con prioridad precio-tiempo,
  limit y market orders, cancelación con lazy deletion e iceberg. Pasa las pruebas del ejercicio en papel (pasos 7 a 15).
- **Datos reales:** cuenta de paper en Alpaca y keys protegidas en `.env`. Script `modulo2/descargar_quotes.py`
  que baja el NBBO histórico (feed SIP) de SPY y ONEY.
- **Análisis** (`modulo2/spreads.ipynb`): spread en centavos y bps, tamaños y costo de ida y vuelta,
  en 8 ventanas de 5 minutos (SPY y ONEY; 18 y 25 de nov; 10:00 y 14:00 NY).

## 2. Qué aprendí
1. **El spread tiene componentes:** costos de operar, riesgo de inventario, adverse selection y poder de mercado.
2. **Más informados → spread más ancho.** En el modelo 99/101, spread = 2π. El informado gana 1 − π por operación
   y el no informado pierde π. El spread es cómo los no informados les pagan a los informados, con el dealer en medio.
3. **La liquidez de un ETF viene de su canasta, no de su volumen.** ONEY opera ~1,800 acciones al día
   y aun así tiene spreads de 11 a 22 bps, porque el market maker se cubre con acciones grandes muy líquidas.
4. **El mercado está fragmentado.** El mejor bid de SPY apareció en 16 exchanges en 5 minutos.
   El NBBO combina lo mejor de todos.
5. **Una limit order le regala una opción al mercado.** Se ejecuta justo cuando no te conviene (adverse selection).

## 3. Predicciones contra resultados
| Predicción (antes de ver los datos) | Qué salió | ¿Acerté? |
|---|---|---|
| ONEY cambia menos de cotización que SPY | 154–1,588 contra 49,000–176,000 cotizaciones en 5 min. Pero ONEY cambia aunque nadie opere: sigue a su canasta. | Sí |
| ONEY tiene un spread más ancho en centavos | 15–30¢ contra 3–5¢ | Sí |
| ONEY tiene más tamaño en el bid y el ask | En acciones, parecido (100–400 contra 80–200). En dinero, SPY tiene 3 a 6 veces más. | A medias |
| La mediana por tiempo de SPY sería menor que por cotización | Igual: 5¢ en las dos | No |
| (Expectativa inicial) SPY cotiza casi siempre a 1¢ | Solo 1–7% de las cotizaciones | No |

## 4. Qué me sorprendió
- Que comprar y vender no es a un solo precio: siempre hay un bid y un ask.
- El poder de estar bien informado, y que el spread incluye el riesgo de operar contra quien sabe más.
- Que el spread de ONEY se reduce casi a la mitad de la mañana a la tarde.

## 5. Errores que cometí (repasar antes del examen)
- **Lado de la orden:** traté a una vendedora como compradora, y pensé que una compra en el bid se ejecuta
  cuando alguien compra (es cuando alguien **vende**).
- **Limit orders:** pensé que "si el precio baja, qué bueno". En realidad es cuando te ejecutan contra alguien informado.
- **Cotizaciones ≠ operaciones:** `n_quotes` cuenta actualizaciones del NBBO, no compraventas.
- **Informados y spread:** creí que más informados lo cerraban. Lo abren.
- **Unidades:** bps contra centavos; tamaño en acciones contra dinero; `fill` es cantidad, no precio.
- **Responder sin números** y **saltarme predicciones** antes de ver los datos.
- **Python:** `self.` al llamar métodos, `return` olvidado, `.median` sin paréntesis, `++`, tabs mezclados con espacios,
  `break` contra `continue`, y estructuras que deben coincidir (orden fantasma en `self.orders`).

## 6. Números que quiero recordar
- **SPY:** spread típico de 3–5¢ (0.4–0.7 bps). Un tick de 1¢ a $703 son 0.14 bps.
- **ONEY:** 26–30¢ (19–22 bps) en la mañana y 15–17¢ (11–13 bps) en la tarde. Oficial: 10 bps.
- **ONEY entre SPY:** 31–47 veces más caro en la mañana y 23–26 veces en la tarde.
- **Ida y vuelta de $1,000:** SPY ≈ $0.04–0.07; ONEY ≈ $1.1–2.2.
- **Regla rápida:** 1 bp sobre $10,000 = $1.
- **Cabe en el mejor precio** (mediana): hasta ≈ $13,000 en ONEY y ≈ $86,000 en SPY.
- **Lote:** 40 acciones si el precio está entre $250 y $1,000; 100 si está por debajo de $250.

## 7. Qué me gustaría probar
- **Operar solo con spread angosto:** si espero a que el spread esté angosto para comprar **y** para vender,
  ¿cuánto me ahorro contra operar a cualquier hora? Con mis datos, en ONEY la tarde parece más barata que la mañana.
  Habría que medirlo en muchos días, no solo en ventanas de 5 minutos.
- **Cobrar el spread en lugar de pagarlo:** cuando el spread está ancho, poner limit orders en lugar de market orders,
  como un market maker. La duda: ¿lo que me ahorro de spread compensa la adverse selection
  (que me ejecuten justo cuando el precio va en mi contra) y las veces que no me ejecutan?
  Podría simularlo con mi matching engine y datos de Alpaca.
# earnings-calendar · Calendario de resultados de tu lista

**Haz fork, edita un solo archivo de lista y cada semana se genera automáticamente un calendario con las fechas de resultados de tu lista para los próximos 30 días: una tabla Markdown y un archivo .ics importable. Sin clave API, sin servidor.**

> ⚠️ **No es asesoramiento de inversión / Not investment advice**
> Esta herramienta solo convierte fechas de resultados anunciadas públicamente en un calendario: sin calificaciones, sin pronósticos, sin sugerencias de compra o venta. Las fechas son provisionales: las empresas las reprograman; confírmalas siempre en la página de relaciones con inversores (IR) de la empresa.
> Solo hechos.

[中文](README.md) · [English](README.en.md) · [Português](README.pt.md)

## Cómo se ve el calendario

`calendar.md` se agrupa por semana. De una ejecución real del 2026-11-27 (lista de verificación CRM / AVGO / NKE, fechas devueltas en vivo por la fuente de datos):

```markdown
## Week of 2026-11-30

| Date | Symbol | Company | Time (ET) | Fiscal quarter ending |
|---|---|---|---|---|
| 2026-12-02 | CRM | Salesforce, Inc. | After market close | Oct/2026 |

## Week of 2026-12-07

| Date | Symbol | Company | Time (ET) | Fiscal quarter ending |
|---|---|---|---|---|
| 2026-12-09 | AVGO | Broadcom Inc. | After market close | Oct/2026 |

## Week of 2026-12-14

| Date | Symbol | Company | Time (ET) | Fiscal quarter ending |
|---|---|---|---|---|
| 2026-12-17 | NKE | Nike, Inc. | After market close | Nov/2026 |
```

En `earnings.ics`, cada fecha de resultados es un evento de todo el día con un recordatorio integrado 3 días antes (VALARM): impórtalo en tu aplicación de calendario y listo.

Los símbolos sin fecha de resultados en la ventana aparecen con honestidad al final del calendario («No earnings date found in this window»). La lista de ejemplo incluida (AAPL / MSFT / SPY) presenta resultados a finales de enero de 2027, fuera de la ventana de 30 días, por lo que su calendario generado muestra actualmente ese estado vacío: pon tu propia lista y se llena.

## Instalación (5 minutos)

1. **Haz fork de este repositorio.**
2. **Edita `watchlist.txt`**: un símbolo de EE. UU. por línea.
3. **Activa el flujo de trabajo**: en tu fork, abre la pestaña **Actions** y habilita «Earnings calendar» (GitHub desactiva los flujos programados en los forks por defecto).
4. Listo. Actualiza `calendar.md` y `earnings.ics` cada lunes a las 13:00 UTC y los confirma de vuelta; también puedes ejecutarlo manualmente (workflow_dispatch).
5. **Suscríbete**: añade el enlace raw de `earnings.ics` de tu fork a la opción «suscribirse a un calendario» de tu aplicación, o descarga e importa el archivo.

Prueba local:

```bash
python3 earnings.py   # Solo biblioteca estándar de Python, sin pip install
cat calendar.md
```

## Opcional: un Issue cuando falten 3 días o menos

Desactivado por defecto. Para activarlo, añade la variable del repositorio `CREATE_REMINDER_ISSUE` = `true` (Settings → Secrets and variables → Actions → Variables). El flujo abrirá un Issue cuando una empresa de tu lista presente resultados dentro de 3 días.

## Definiciones y límites

- **Ventana**: los 30 días a partir de hoy (31 días incluyendo hoy), consultados día por día.
- **Time (ET)**: `Before market open` (antes de la apertura), `After market close` (después del cierre) o `Time not announced` cuando la fuente no indica hora.
- **No encontrado ≠ no presenta**: una empresa puede no haber anunciado fecha aún o presentar fuera de la ventana; los ETF (p. ej., SPY) no presentan resultados. Un símbolo inválido aparece en la sección «no encontrado» y nunca detiene la ejecución.
- **Fallos de la fuente**: si la fuente de datos falla algunos días, el calendario indica exactamente cuáles, y esos días pueden estar incompletos.
- **Fechas provisionales**: las empresas reprograman o confirman tarde; para lo importante, revisa la página de IR de la empresa.

## Fuente de datos

El endpoint público del calendario de resultados de Nasdaq (`api.nasdaq.com/api/calendar/earnings`, no oficial, sin clave). La herramienta consulta con ritmo prudente: 31 solicitudes por ejecución, con 0,35 s de separación. Si el endpoint desapareciera, el calendario indicaría qué días fallaron en lugar de inventar fechas.

Ejemplo de contraste: la fecha de AVGO de arriba (2026-12-09, después del cierre) coincide con la página de resultados de Broadcom en MarketBeat; ambas la marcan como estimada.

## Proyectos hermanos

- [stock-review-lite](https://github.com/Ezra-Zhao/stock-review-lite): una tabla diaria de repaso factual de tu lista tras cada cierre.
- [watchlist-alerts](https://github.com/Ezra-Zhao/watchlist-alerts): abre un Issue cuando un símbolo de tu lista supera los umbrales que defines.

## Licencia

MIT © 2026 Guangyi Zhao

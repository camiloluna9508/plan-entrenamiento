# Plan de Entrenamiento — Contexto del proyecto

> Este archivo existe para que puedas pegarlo en otra conversación (Claude en
> VS Code, ChatGPT, o cualquier asistente) y que entienda de inmediato qué es
> este proyecto, qué se ha hecho, y qué falta — sin tener que repetir todo el
> historial de chat.

## Qué es esto

Una **ficha de entrenamiento interactiva de una sola página** (HTML/CSS/JS
vanilla, sin build tools, sin frameworks, sin dependencias de servidor).
Está pensada para un usuario específico: 31 años, 92kg, 175cm, nivel
intermedio, objetivo de recomposición corporal (perder grasa + ganar
músculo), 5 días de gimnasio + 1 día funcional, molestias ocasionales
(no limitantes) en rodilla y hombro derecho.

Se construyó de forma **iterativa dentro de una conversación con Claude**,
pidiendo mejoras sucesivas. No hay backend, no hay build step: es un único
`.html` autocontenido.

## Estado del despliegue

**Ya está en producción**, en GitHub Pages:

- Repo: https://github.com/camiloluna9508/plan-entrenamiento (**público**)
- App en vivo: https://camiloluna9508.github.io/plan-entrenamiento/
- Para actualizar el sitio después de un cambio: `git add`, `git commit`,
  `git push` desde `gym app/` — GitHub Pages reconstruye solo en 1-2 min.
- El repo es público **con conocimiento y decisión explícita del usuario**
  de que incluye los gifs de Gym Visual (ver sección de licencia más abajo)
  — no es un descuido, se preguntó y se optó por esto en vez de excluirlos.

## Estructura de archivos

```
gym app/                        ← raíz del repo git (todo lo de abajo se sube)
├── index.html                  ← la app completa (HTML+CSS+JS inline)
├── media-config.js             ← 96 ejercicios de la rutina fija → su gif real
├── dataset-catalog.js          ← GENERADO: los 1324 ejercicios del dataset
├── videos/                     ← GENERADO/vendorizado: 1324 gifs (© Gym visual)
├── generate_dataset_catalog.py ← genera dataset-catalog.js desde exercises.json
├── generate_media_config.py    ← genera media-config.js desde image-mapping-suggestions.md
├── image-mapping-suggestions.md
├── .gitignore
└── PROJECT_CONTEXT.md          ← este archivo

exercises-dataset/               ← carpeta HERMANA, fuera del repo git, solo
                                    necesaria para volver a correr los scripts
                                    generate_*.py si el dataset cambia (no la
                                    necesita la app en producción, ya está
                                    vendorizada en gym app/videos/)
```

`index.html` es autocontenido: todo el CSS y JS están inline en el mismo
archivo (`<style>` y `<script>` en el `<head>`/`<body>`), sin imports
externos salvo:
- Google Fonts (Anton, IBM Plex Sans, IBM Plex Mono) vía `<link>` a
  `fonts.googleapis.com`
- Imágenes de diagramas musculares vía `<img src="https://commons.wikimedia.org/...">`
  (licencia libre, ver sección "Imágenes" abajo)
- `<script src="media-config.js">` y `<script src="dataset-catalog.js">` —
  ambos opcionales, si no existen la página sigue funcionando igual (cae al
  diagrama muscular de respaldo)

## Sobre las imágenes/videos y su licencia (importante)

La app usa **gifs animados reales de cada ejercicio**, tomados del dataset
`hasaneyldrm/exercises-dataset`. Esos medios son **propiedad de Gym Visual**
(https://gymvisual.com/), cedidos con permiso escrito específicamente a ese
repo — su `NOTICE.md`/`LICENSE` dicen textualmente que **clonar ese repo no
da licencia sobre el medio** a terceros.

**Se le explicó esto al usuario antes de desplegar** (repo público con gifs
vs. repo público sin gifs, cayendo a diagramas de Wikimedia, vs. repo privado
— que requeriría GitHub Pro para Pages). El usuario eligió explícitamente
**mantener los gifs en el repo público**, entendiendo el riesgo. Por eso:
- El footer de `index.html` lleva la atribución exigida:
  **© Gym visual — gymvisual.com**, con link al dataset origen.
- Si en algún momento Gym Visual pide bajar el contenido, la forma más rápida
  de volver a modo "solo diagramas musculares" es borrar `gym app/videos/`,
  vaciar `media-config.js`/`dataset-catalog.js` (o no cargarlos) y hacer push
  — la página sigue funcionando sin romperse, solo pierde las fotos/gifs
  reales (ver "Sistema de medios locales" más abajo, es "mejora progresiva").

`image-mapping-suggestions.md` tiene la tabla de coincidencias automáticas
(por palabra clave en inglés) entre nuestros 96 ejercicios de la rutina y el
dataset. **92 de 96 ya están resueltos en `media-config.js`** (82 automáticos
+ 10 buscados a mano); los 4 restantes (Bird dog, Hip thrust con barra,
Plancha con marcha, Rodillas al pecho en banco) no tienen equivalente
confiable en el dataset y muestran el diagrama muscular de respaldo.

## Cómo regenerar `dataset-catalog.js` / `media-config.js`

Solo hace falta si el dataset (`exercises-dataset/data/exercises.json`)
cambia, o si quieres ajustar el mapeo de músculos/equipo. Requiere tener
`exercises-dataset/` clonada como carpeta **hermana** de `gym app/` (no hace
falta para correr la app, solo para regenerar estos dos archivos):

```bash
cd "gym app"
python generate_dataset_catalog.py   # -> dataset-catalog.js (1324 ejercicios)
python generate_media_config.py      # -> media-config.js (96 de la rutina fija)
```

Ambos scripts escriben rutas `videos/XXXX.gif` (relativas a `gym app/`, ya
vendorizada) — si agregas coincidencias nuevas a mano en
`generate_media_config.py` (diccionario `MANUAL_MATCHES`), el gif
correspondiente también debe existir en `gym app/videos/` (cópialo desde
`exercises-dataset/videos/` si falta).

## Arquitectura del JS (dentro de `index.html`)

Todo el estado y datos viven en un único `<script>` al final del `<body>`.
Piezas principales, en orden de aparición:

1. **`MUSCLE_IMG`** — diccionario de diagramas musculares (Wikimedia Commons,
   Anatomography/BodyParts3D) por grupo muscular: `pectorals`, `deltoids`,
   `triceps`, `biceps`, `lats`, `quadriceps`, `hamstrings`, `glutes`,
   `calves`, `abs`, `lumbar`, `functional`, más 5 agregados para el catálogo
   ampliado: `upperback`, `forearms`, `traps`, `adductors`, `abductors`.
   Sirven como **imagen de respaldo** cuando no hay gif real disponible.

2. **`WARMUP_BANK`** — banco de movimientos de calentamiento, organizado por
   el mismo grupo muscular que arriba. Cada día muestrea su calentamiento
   según qué músculos va a trabajar; botón "Cambiar" vuelve a muestrear.

3. **`DAYS_DATA`** — el corazón de la rutina fija. Objeto con claves `"1"` a
   `"5"` (días de la semana). Cada día tiene `blocks`, cada bloque tiene
   `items` (ejercicios). Días: 1=Empuje, 2=Tirón, 3=Piernas, 4=Brazos y
   Hombros, 5=Funcional completo (circuito, admite impacto con normalidad).
   Cada ejercicio original trae 2-4 `variants` curadas a mano.

4. **Variantes aleatorias (`DATASET_BY_MUSCLE`, `pickRandomVariants`,
   `ensureRandomVariants`, `getEffectiveVariants`, `reshuffleSlot`)** — cada
   ejercicio de D1-D5 combina sus variantes curadas + variantes al azar del
   catálogo de 1324 hasta llegar a **mínimo 5 opciones** (`MIN_VARIANTS`),
   filtradas por el mismo músculo objetivo (nunca cambia qué músculo se
   entrena). `EQUIP_PRIORITY` prioriza el equipo que el usuario dijo tener:
   `dumbbell, sled machine, smith machine, barbell, kettlebell, medicine ball`.
   Botón "Nuevas variantes" rebaraja un ejercicio; "Cambiar todos los
   ejercicios" (en el header de cada día) rebaraja el día completo. Persiste
   en `localStorage` (`plan_v1_randomvariants`). Este bloque va **antes** de
   construir los paneles de día en el script — `exerciseCardHTML` ya necesita
   el pool con datos reales al armar el HTML inicial de cada tarjeta.

5. **`SLOT_DATA`** — aplana `DAYS_DATA` en `{slotId: ejercicio}` donde
   `slotId` = `d{día}-b{bloqueIndex}-i{itemIndex}`. Todo el resto del código
   (checkboxes, variante activa, registro de progreso) trabaja sobre
   `slotId`, no directamente sobre `DAYS_DATA`.

6. **`CUSTOM_CATALOG` / catálogo ampliado ("Entreno a medida")** — dedupe de
   `SLOT_DATA` + los **1324 ejercicios** de `DATASET_CATALOG` (generado por
   `generate_dataset_catalog.py`). El constructor deja elegir uno o más
   músculos **y** equipo con chips; la lista de resultados es **desplegable**
   (`builderExpanded`, botón "Desplegar/Recoger ejercicios") — arranca
   recogida porque puede haber 100+ tarjetas para un solo músculo.

7. **Sistema de tarjetas de ejercicio** (`exerciseCardHTML`,
   `renderSlotContent`) — cada ejercicio se renderiza como tarjeta
   expandible: checkbox, nombre, series/reps, chevron, imagen/gif (clickeable
   → lightbox a pantalla completa, cierra con click en cualquier parte o
   `Esc`), instrucciones paso a paso, chips de variante, widget de registro
   de peso.

8. **Sistema de medios** (`LOCAL_MEDIA_MAP`, `mediaColHTML`) — fusiona
   `DATASET_MEDIA_MAP` (1324 gifs) + `LOCAL_MEDIA` de `media-config.js` (96
   de la rutina, con prioridad si hay conflicto). Si la ruta falla al cargar
   o no hay entrada, cae automáticamente al diagrama muscular de Wikimedia
   sin romper el layout — **mejora progresiva**: funciona sin ningún gif
   local, y mejora a medida que hay más cobertura.

9. **Progreso**:
   - `weightLog` (`plan_v8_weightlog`, últimos 20 registros): peso/reps por
     ejercicio, alimenta el análisis de "Ganancia de fuerza".
   - `timeLog` (`plan_v8_timelog`, últimos 20 registros): tiempo por circuito
     funcional (`d1-finisher`, `d3-finisher`, `d5-circuitoB`), alimenta
     "Ritmo y resistencia".
   - `bodyweightLog` (`plan_v1_bodyweight`, nuevo): peso corporal semanal,
     con stats (cambio total, ritmo kg/semana) y sparkline SVG.
   - Sección "06 Progreso" arma estos tres análisis solos comparando primer
     vs. último registro — sube peso/baja tiempo → bueno (verde); estable →
     neutro; retrocede → neutro/atención (no "malo", puede ser descarga).
     Ejercicios de peso corporal (peso=0, ej. burpees) comparan reps en vez
     de kg.
   - Checks semanales y variante elegida: `localStorage` (`plan_v6_checks`,
     `plan_v6_variant`).
   - **Nada del historial (peso, tiempo, peso corporal) se borra** con
     "Reiniciar progreso" — solo limpia casillas, variantes y el sorteo de
     variantes aleatorias.

## Decisiones de diseño (por qué se ve así)

Paleta oscura tipo "ficha de gimnasio": fondo casi negro (`#14171A`),
tipografía condensada de impacto (Anton) para títulos + monoespaciada
(IBM Plex Mono) para datos/series/reps, acento óxido (`#C1552C`), verde
musgo (`#5C8A6A`) reservado para estados "positivos" (progreso, medio local
disponible). Se siguió deliberadamente un proceso de diseño (paleta con
nombres, tipos por rol, elemento "firma") para evitar los defaults típicos de
IA. El elemento "firma" es la barra de progreso semanal estilo placas de
barra.

## Qué falta / próximos pasos posibles

- [ ] Traducir los nombres de los 1324 ejercicios del dataset (hoy están en
      inglés; solo las instrucciones/pasos están en español, ya traducidos
      por el dataset original) — no se hizo por ser 1324 items, poco
      práctico a mano.
- [ ] Resolver los 4 ejercicios de la rutina fija sin gif (Bird dog, Hip
      thrust con barra, Plancha con marcha, Rodillas al pecho en banco).
- [ ] Revisar accesibilidad: foco de teclado visible, `prefers-reduced-motion`,
      contraste de texto (mencionado pero no verificado a fondo).
- [ ] Posible: exportar/importar el progreso (hoy solo vive en `localStorage`
      del navegador — si el usuario cambia de dispositivo o borra datos, se
      pierde; no sincroniza entre dispositivos pese a estar en la nube).
- [ ] Dominio propio (opcional): Settings → Pages → "Custom domain" en el
      repo, apuntando un CNAME de tu proveedor hacia `camiloluna9508.github.io`.

## Cómo pedirle a Claude (en VS Code / Claude Code) que continúe esto

Ejemplo de mensaje inicial en la nueva conversación:

> "Aquí está `PROJECT_CONTEXT.md` con el contexto completo de mi plan de
> entrenamiento (ya está en https://camiloluna9508.github.io/plan-entrenamiento/).
> Quiero [lo que necesites]. Lee primero `index.html` para ver el código
> actual, y recuerda hacer `git push` al terminar para que se refleje en el
> sitio en vivo."

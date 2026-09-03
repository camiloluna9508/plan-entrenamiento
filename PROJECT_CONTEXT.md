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
pidiendo mejoras sucesivas. No hay backend, no hay build step: son dos
`.html` autocontenidos (`index.html` la rutina, `progreso.html` el
seguimiento — ver "Dos páginas" más abajo).

**Diseñado mobile-first**: es donde se usa la mayoría del tiempo. Cualquier
cambio de layout debe revisarse en un viewport angosto (~360px) — filas con
texto + botón de acción deben poder envolver (`flex-wrap:wrap`) en vez de
comprimir el botón hasta hacerlo inútil. El texto explicativo se mantiene al
mínimo a propósito (ver "Filosofía de texto" abajo): esta ficha se usa a
media sesión de gym, no se lee de corrido.

## Filosofía de texto: mínimo indispensable

Se recortó deliberadamente todo el texto que no cambia la decisión del
usuario en el momento de entrenar: eyebrow/subtítulo del header, chips
descriptivos ("Gimnasio completo", "Trabajo sedentario"), la sección
"Calentamiento" (el calentamiento real ya vive dentro de cada día, esa
sección solo repetía en prosa lo que la UI ya muestra), "Cuidado articular"
(consejos generales, no accionables en el momento), y el disclaimer médico
del footer. **Antes de agregar un párrafo nuevo, preguntar si esa
información ya se puede inferir de la UI misma** (ej. no hace falta explicar
qué días cambia el calentamiento — el usuario lo ve al abrir el día).
Excepción que si se mantiene: la atribución a Gym Visual en el footer, que
no es texto de relleno sino una condición de la licencia de los gifs (ver
más abajo) — se dejó en una sola línea, lo más corta posible sin dejar de
cumplirla.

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
├── index.html                  ← rutina, calentamiento, entreno a medida (HTML+CSS+JS inline)
├── progreso.html                ← peso corporal, fuerza, ritmo — página aparte (ver abajo)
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

## Dos páginas: `index.html` (rutina) + `progreso.html` (seguimiento)

Al principio el seguimiento de progreso vivía como una sección más al final
de `index.html`. Se movió a una página aparte para que la pantalla principal
(la que se usa en pleno entrenamiento, en el celular) no cargue con el peso
extra de gráficos y análisis que solo interesan de vez en cuando.

- `index.html` tiene un link **"Progreso →"** en el `quicknav` del header que
  apunta a `progreso.html`.
- Ambas páginas leen/escriben **las mismas claves de `localStorage`**
  (`plan_v8_weightlog`, `plan_v8_timelog`, `plan_v1_bodyweight`) porque están
  en el mismo origen — no hace falta ninguna sincronización especial, solo
  que ambos archivos sigan siendo servidos desde la misma carpeta/dominio.
- `progreso.html` **duplica** un puñado de utilidades pequeñas
  (`loadJSON`/`saveJSON`/`todayStr`/`fmtTime`) en vez de importarlas de
  `index.html` — es intencional, mantiene cada página autocontenida sin
  necesitar un `<script src>` compartido ni módulos ES.
- `progreso.html` **hardcodea** `TIMELOG_META` (los 3 circuitos con tiempo:
  `d1-finisher`, `d3-finisher`, `d5-circuitoB`) en vez de derivarlo de
  `DAYS_DATA` como hacía el código viejo (`getAllTimeLogKeys`/`timeLogLabel`,
  ya eliminados de `index.html`) — evita duplicar toda la rutina en la
  segunda página. **Si cambian los bloques de circuito en `index.html`,
  actualizar `TIMELOG_META` a mano.**
- Registrar peso/reps de un ejercicio o tiempo de un circuito **sigue
  haciéndose desde `index.html`** (dentro de cada tarjeta/circuito, sin
  cambios) — `progreso.html` solo agrega el registro de **peso corporal**
  (que antes vivía en la sección movida) y **lee** los otros dos para
  graficarlos, no los edita.

### Gráficos de línea (`progreso.html`)

Reemplazan el sparkline simple y las listas de texto ("Ganancia de fuerza",
"Ritmo y resistencia") que había antes. `lineChartSVG(points, opts)` es la
única función de gráfico, reusada en las 3 secciones:

- **Un eje por gráfico, siempre** — peso y repeticiones de un mismo ejercicio
  son dos gráficos separados apilados, nunca un solo gráfico con doble eje Y
  (regla no-negociable de la skill de dataviz: dos magnitudes con escalas
  distintas son dos gráficos, no un dual-axis).
- Serie única por gráfico → sin leyenda (el título de la sección ya dice qué
  es); etiqueta directa solo en el último punto.
- **Interacción pensada para tacto, no para mouse**: en vez de hover, cada
  punto tiene un círculo invisible más grande (`r=14`) que al tocarlo/hacer
  click muestra fecha+valor en un `<div class="chart-caption">` debajo del
  gráfico. Un hover de escritorio no sirve de nada si el uso real es móvil.
- Ejercicios de peso corporal (peso siempre 0, ej. burpees) muestran **solo**
  el gráfico de repeticiones, se omite el de peso (evita un gráfico
  degenerado en 0 todo el tiempo).
- Fuerza: selector `<select>` nativo (mejor UX móvil que chips cuando puede
  haber muchos ejercicios con historial). Ritmo: chips (máximo 3 circuitos,
  no justifica un select).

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
   `generate_dataset_catalog.py`). Toda la sección arranca **cerrada** detrás
   de un botón "Abrir entreno a medida" (`builderSectionToggle` /
   `builderSectionBody`) — los pickers de músculo/equipo ni se muestran hasta
   que se abre. Una vez abierto, el constructor deja elegir uno o más
   músculos **y** equipo con chips; la lista de resultados en sí es **otro**
   desplegable independiente (`builderExpanded`, botón "Desplegar/Recoger
   ejercicios") — arranca recogida porque puede haber 100+ tarjetas para un
   solo músculo. Dos niveles de colapso a propósito: uno para no cargar la
   sección si no se va a usar, otro para no inundar de tarjetas al elegir un
   músculo.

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

9. **Registro de datos (se escribe desde `index.html`, se analiza en
   `progreso.html`)**:
   - `weightLog` (`plan_v8_weightlog`, últimos 20 registros): peso/reps por
     ejercicio, se llena desde el widget "Registrar peso de hoy" de cada
     tarjeta.
   - `timeLog` (`plan_v8_timelog`, últimos 20 registros): tiempo por circuito
     funcional (`d1-finisher`, `d3-finisher`, `d5-circuitoB`), se llena desde
     "Registrar tiempo del circuito".
   - Checks semanales y variante elegida: `localStorage` (`plan_v6_checks`,
     `plan_v6_variant`).
   - **Nada del historial (peso, tiempo, peso corporal) se borra** con
     "Reiniciar progreso" — solo limpia casillas, variantes y el sorteo de
     variantes aleatorias.
   - Ver "Dos páginas" más arriba para cómo se **muestra**/grafica todo esto
     (`progreso.html`, gráficos de línea).

10. **Animación de "hecho" al marcar una tarjeta** — al tildar el checkbox de
    un ejercicio, la cabecera de la tarjeta (`.ex-head`) se rellena de
    naranja (`--rust`) con una animación de barrido izquierda→derecha
    (`.ex-head::before` con `transform:scaleX()`, no un simple fade) y el
    checkbox pasa a blanco/naranja invertido. Mismo criterio de color que ya
    usaban las placas D1-D5 de la barra semanal (`.plate.done`). Se sincroniza
    con `syncCardDone(cb)`, llamado en cada punto donde se pinta o restaura
    el estado de un checkbox (carga inicial, click del usuario, render del
    constructor personalizado, botón "Reiniciar progreso") — si se agrega un
    lugar nuevo donde se setea `cb.checked` a mano, hay que llamar a
    `syncCardDone(cb)` ahí también o la tarjeta no reflejará el estado.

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

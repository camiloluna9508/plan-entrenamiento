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

Se construyó de forma **iterativa dentro de una conversación con Claude**
(claude.ai), pidiendo mejoras sucesivas. No hay backend, no hay build step:
es un único `.html` que se abre directo en el navegador.

## Estructura de archivos

```
proyecto/
├── plan_entrenamiento.html   ← la app completa (HTML+CSS+JS inline)
├── media-config.js            ← config opcional de imágenes/videos locales
├── images/                    ← (la crea el usuario) fotos de ejercicios
├── videos/                    ← (la crea el usuario) gifs/videos de ejercicios
├── image-mapping-suggestions.md  ← sugerencias de qué archivo del dataset
│                                    corresponde a cada uno de nuestros ejercicios
└── PROJECT_CONTEXT.md         ← este archivo
```

`plan_entrenamiento.html` es autocontenido: todo el CSS y JS están inline en
el mismo archivo (`<style>` y `<script>` en el `<head>`/`<body>`), sin
imports externos salvo:
- Google Fonts (Anton, IBM Plex Sans, IBM Plex Mono) vía `<link>` a
  `fonts.googleapis.com`
- Imágenes de diagramas musculares vía `<img src="https://commons.wikimedia.org/...">`
  (licencia libre, ver sección "Imágenes" abajo)
- `<script src="media-config.js">` — opcional, si no existe la página sigue
  funcionando igual

## Arquitectura del JS (dentro de `plan_entrenamiento.html`)

Todo el estado y datos viven en un único `<script>` al final del `<body>`.
Piezas principales, en orden de aparición:

1. **`MUSCLE_IMG`** — diccionario de diagramas musculares (Wikimedia Commons,
   Anatomography/BodyParts3D) por grupo muscular: `pectorals`, `deltoids`,
   `triceps`, `biceps`, `lats`, `quadriceps`, `hamstrings`, `glutes`,
   `calves`, `abs`, `lumbar`, `functional`. Sirven como **imagen de
   respaldo** cuando no hay foto/video local configurado.

2. **`WARMUP_BANK`** — banco de movimientos de calentamiento, organizado
   por el mismo grupo muscular que arriba. `DAY_MUSCLES` dice qué músculos
   trabaja cada día, y `sampleWarmup(day)` arma un calentamiento aleatorio
   tomando del banco correspondiente. Hay un botón "Cambiar" que vuelve a
   muestrear.

3. **`DAYS_DATA`** — el corazón de la rutina. Objeto con claves `"1"` a
   `"5"` (días de la semana). Cada día tiene `blocks` (ej. "Core y zona
   lumbar", "Finisher funcional"), y cada bloque tiene `items` (ejercicios).
   Cada ejercicio tiene:
   - `muscle`: la clave que apunta a `MUSCLE_IMG`
   - `variants`: array de 2-4 formas de hacer ese ejercicio (barra,
     mancuernas, máquina, peso corporal...), cada una con `name`, `equip`,
     `sets`, `steps` (instrucciones paso a paso)
   - `link` (opcional): URL externa con más detalle técnico

   Días actuales: 1=Empuje, 2=Tirón, 3=Piernas, 4=Brazos y Hombros
   (día dedicado, no repite pecho/espalda de los otros días), 5=Funcional
   completo (circuito, admite saltos/impacto con normalidad).

4. **`SLOT_DATA`** — aplana `DAYS_DATA` en un diccionario `{slotId: ejercicio}`
   donde `slotId` = `d{día}-b{bloqueIndex}-i{itemIndex}`. Todo el resto del
   código (checkboxes, cambio de variante, registro de progreso) trabaja
   sobre estos `slotId`, no directamente sobre `DAYS_DATA`.

5. **`CUSTOM_CATALOG`** — deduplica todos los ejercicios únicos de
   `SLOT_DATA` (por nombre de la primera variante) para alimentar el
   **constructor personalizado** ("Entreno a medida"): el usuario elige
   uno o más músculos con chips, y se listan todos los ejercicios que
   coinciden, reusando exactamente el mismo sistema de tarjetas/variantes.

6. **Sistema de tarjetas de ejercicio** (`exerciseCardHTML`,
   `renderSlotContent`) — cada ejercicio se renderiza como una tarjeta
   expandible: checkbox, nombre, series/reps, chevron para expandir,
   imagen (local o diagrama muscular), instrucciones paso a paso, chips
   de variante, y el widget de registro de peso.

7. **Sistema de medios locales** (`LOCAL_MEDIA_MAP`, `mediaColHTML`) — si
   `media-config.js` define `LOCAL_MEDIA["Nombre exacto del ejercicio"]`
   con una ruta (`images/xxx.jpg` o `videos/xxx.mp4`), esa imagen/video se
   muestra en vez del diagrama muscular. Si la ruta falla al cargar
   (`onerror`) o no existe la entrada, cae automáticamente al diagrama
   muscular sin romper el layout. **Esto es clave**: el sistema es
   "mejora progresiva" — funciona sin ninguna imagen local, y mejora a
   medida que se completa `media-config.js`.

8. **Registro de progreso**:
   - Por ejercicio: `weightLog` en `localStorage` (`plan_v8_weightlog`),
     guarda `{fecha, peso, reps}` por nombre de ejercicio (variante activa).
     Muestra últimas 3 entradas + sugerencia ("sube peso" si el peso se
     repite con reps altas).
   - Por circuito: `timeLog` en `localStorage` (`plan_v8_timelog`), guarda
     tiempo total del circuito por bloque (`d1-finisher`, `d3-finisher`,
     `d5-circuitoB`). Sugiere subir el ritmo si el tiempo bajó.
   - Progreso semanal (casillas marcadas) y variante elegida por ejercicio
     también persisten en `localStorage` (`plan_v6_checks`, `plan_v6_variant`).
   - **Nada de esto se borra** con el botón "Reiniciar progreso" excepto
     casillas/variantes — el historial de peso/tiempo es permanente salvo
     que el usuario limpie el localStorage del navegador manualmente.

## Decisiones de diseño (por qué se ve así)

Paleta oscura tipo "ficha de gimnasio": fondo casi negro (`#14171A`),
tipografía condensada de impacto (Anton) para títulos + monoespaciada
(IBM Plex Mono) para datos/series/reps, acento óxido (`#C1552C`).
Se siguió deliberadamente un proceso de diseño (paleta con nombres, tipos
por rol, elemento "firma") para evitar los defaults típicos de IA
(crema+serif+terracota, negro+acento ácido genérico, o estilo periódico).
El elemento "firma" es la barra de progreso semanal estilo placas de barra.

## Sobre las imágenes/videos (importante)

**No usamos las imágenes del dataset `hasaneyldrm/exercises-dataset`
directamente en el código que Claude entregó.** Ese repo redistribuye
medios (`images/`, `videos/`) que son propiedad de **Gym Visual**, cedidos
específicamente a ese proyecto — su `NOTICE.md` dice que terceros
necesitan licencia propia de Gym Visual para reusar esos archivos. Por eso
la página usa diagramas musculares de Wikimedia Commons (licencia libre)
como base, y el sistema `media-config.js` permite que **el usuario mismo**
(bajo su propia responsabilidad, no como redistribución de Claude) agregue
localmente los archivos que descargue de ese u otro dataset.

`image-mapping-suggestions.md` tiene una tabla con sugerencias automáticas
(por coincidencia de palabras clave en inglés) de qué archivo del dataset
podría corresponder a cada uno de nuestros 96 ejercicios. **82 de 96 ya
están pre-rellenados en `media-config.js`** — solo falta que el usuario:
1. Descargue `images/` y `videos/` del repo (ver instrucciones abajo)
2. Los coloque junto al HTML
3. Revise/ajuste las rutas en `media-config.js` (algunas sugerencias pueden
   no ser exactas — nombres en inglés vs español no siempre matchean 1:1)
4. Complete manualmente los 14 que quedaron sin sugerencia automática

### Cómo descargar las carpetas del dataset
```bash
# Clonar todo el repo (incluye images/ ~12MB y videos/ ~126MB)
git clone https://github.com/hasaneyldrm/exercises-dataset.git

# o descargar solo una carpeta sin clonar todo, con:
# https://download-directory.github.io/
# pegando: https://github.com/hasaneyldrm/exercises-dataset/tree/main/images
```

## Media real (gif) para los 96 ejercicios de la rutina fija

`media-config.js` ya no apunta a una carpeta `images/` local inexistente (rutas
rotas) ni a fotos estáticas: apunta directo a `../exercises-dataset/videos/…`
(gif animado real), igual que el catálogo ampliado. Se regenera con
`generate_media_config.py` (lee `image-mapping-suggestions.md` + un diccionario
de coincidencias resueltas a mano). **92 de 96 ejercicios de la rutina** ya
muestran su gif real; los 4 restantes (Bird dog, Hip thrust con barra, Plancha
con marcha, Rodillas al pecho en banco) no tienen equivalente confiable en el
dataset y siguen mostrando el diagrama muscular de respaldo.

## Sección "Progreso" (06): peso corporal + análisis de fuerza y ritmo

Nueva sección al final de la página, con tres bloques independientes:

1. **Peso corporal semanal** — registro nuevo (`plan_v1_bodyweight` en
   `localStorage`, un valor por fecha, se sobreescribe si ya registraste hoy).
   Muestra 4 stats (peso actual, cambio total, ritmo kg/semana, # registros) y
   un sparkline SVG (línea + punto por registro, tooltip nativo `<title>` por
   punto, etiqueta directa solo en el último valor — sigue el patrón de la
   skill de dataviz: un solo hue, sin leyenda por ser una sola serie).
2. **Ganancia de fuerza** — no es un registro nuevo: lee `weightLog` (el mismo
   que ya llenaba cada tarjeta de ejercicio con "📊 Registrar peso de hoy").
   Por cada ejercicio con ≥2 registros compara primero vs. último: sube peso →
   bueno (verde), mismo peso pero más reps → bueno, estable → neutro, baja →
   neutro/atención (no se trata como "malo", puede ser una descarga normal).
   Ejercicios de peso corporal (peso=0, ej. burpees, planchas) comparan reps
   en vez de kg.
3. **Ritmo y resistencia (funcional)** — lee `timeLog` (el mismo que llenan
   los circuitos de D1/D3/D5 con "⏱ Registrar tiempo del circuito"). Compara
   primero vs. último tiempo por circuito: más rápido → bueno (mejora
   cardiovascular), igual → neutro, más lento → neutro/atención.

Detalles de implementación (`plan_entrenamiento.html`):
- `weightLog`/`timeLog` ahora retienen los últimos **20** registros (antes 6)
  para poder ver tendencia real de varias semanas/meses, no solo la última.
- Los tres bloques se recalculan solos cada vez que se guarda un peso de
  ejercicio o un tiempo de circuito (sin recargar la página) — ver
  `renderStrengthAnalysis()`/`renderPaceAnalysis()` llamados dentro de los
  handlers `[data-role="log-save"]` y `[data-role="tl-save"]`.
- `getAllTimeLogKeys()`/`timeLogLabel()` derivan la lista de circuitos y su
  nombre legible directo de `DAYS_DATA` (no están hardcodeados) — hoy son
  `d1-finisher`, `d3-finisher`, `d5-circuitoB`.
- El peso corporal **no se borra** con "Reiniciar progreso" (mismo criterio ya
  existente para `weightLog`/`timeLog`: es historial permanente, no estado de
  sesión).

## Lightbox de fotos/gif de ejercicio

Click en cualquier miniatura de ejercicio la amplía en un overlay a pantalla
completa; click en cualquier parte de la pantalla (o `Esc`) cierra. Implementado
con `.lightbox-overlay`/`#lightboxOverlay` + `cloneNode` del `<img>`/`<video>`
original — no depende de ninguna librería.

## Variantes aleatorias en la rutina fija (D1-D5)

Cada ejercicio de la rutina semanal ya no se limita a sus 2-4 variantes curadas
originales: siempre muestra **mínimo 5 opciones** (`MIN_VARIANTS` en el script)
combinando esas variantes curadas + variantes tomadas al azar del catálogo
ampliado del dataset, filtradas por el mismo músculo objetivo del slot (nunca
cambia qué músculo se entrena, solo con qué ejercicio).

- `EQUIP_PRIORITY` prioriza el equipo que el usuario dijo tener disponible:
  `dumbbell, sled machine, smith machine, barbell, kettlebell, medicine ball`.
- Botón **"Nuevas variantes"** junto a cada ejercicio: rebaraja solo ese slot.
- Botón **"Cambiar todos los ejercicios"** en el encabezado de cada día:
  rebaraja todos los slots de ese día de una vez.
- La selección aleatoria persiste en `localStorage` (`plan_v1_randomvariants`)
  hasta que el usuario la rebaraja o usa "Reiniciar progreso" (que también la
  limpia).
- Implementado en `plan_entrenamiento.html`: `DATASET_BY_MUSCLE`,
  `pickRandomVariants`, `ensureRandomVariants`, `getEffectiveVariants`,
  `reshuffleSlot`. Este bloque va **antes** de construir los paneles de día en
  el script — `exerciseCardHTML` ya necesita el pool con datos reales al armar
  el HTML inicial de cada tarjeta.
- Alcance: solo aplica a los slots `d1`-`d5` de la rutina fija. El constructor
  "Entreno a medida" (`dcustom-*`) no se toca — ahí cada ejercicio del dataset
  ya se lista individualmente vía los filtros de músculo/equipo.

## Catálogo ampliado del dataset ("Entreno a medida")

El constructor personalizado ya no se limita a los ~96 ejercicios de la rutina:
también incluye los **1324 ejercicios** de `exercises-dataset/data/exercises.json`
(cada uno con su gif animado real, equipo y pasos en español), filtrables por
músculo **y** equipo.

- `gym app/generate_dataset_catalog.py` lee `exercises-dataset/data/exercises.json`
  y genera `gym app/dataset-catalog.js` (`DATASET_CATALOG`, `DATASET_MEDIA_MAP`,
  `DATASET_EQUIP_LABELS`). **No se edita a mano** — se vuelve a correr el script
  si el dataset cambia (`python generate_dataset_catalog.py` parado en `gym app/`).
- `plan_entrenamiento.html` carga `dataset-catalog.js` como `<script>` opcional
  (igual que `media-config.js`: si no existe, la página sigue funcionando solo
  con la rutina fija), fusiona `DATASET_CATALOG` dentro de `CUSTOM_CATALOG` y
  `DATASET_MEDIA_MAP` dentro de `LOCAL_MEDIA_MAP` (con prioridad para lo que el
  usuario haya puesto a mano en `media-config.js`).
- Las imágenes/gifs se referencian con ruta relativa `../exercises-dataset/videos/…`
  — **asume que la carpeta `exercises-dataset/` sigue siendo hermana de
  `gym app/`**. Si se despliega solo `gym app/` a un hosting estático (GitHub
  Pages, Vercel…), esas rutas se rompen a menos que `exercises-dataset/` (o al
  menos `images/`/`videos/`) se copie dentro de `gym app/` antes de subir.
- Los nombres de ejercicio del dataset se dejaron **en inglés** (así vienen en
  `exercises.json`; solo las instrucciones paso a paso están en español, ya
  traducidas por el dataset) — traducir los 1324 nombres no se hizo por ser
  poco práctico a mano.
- El target/equipo del dataset (en inglés) se mapea a los grupos musculares y
  etiquetas en español dentro del script Python (`TARGET_MAP`, `EQUIP_MAP`).
  Se agregaron 5 grupos musculares nuevos a `MUSCLE_IMG` que no existían antes:
  `upperback`, `forearms`, `traps`, `adductors`, `abductors`.

## Qué falta / próximos pasos posibles

- [ ] Completar `media-config.js` con imágenes/videos reales (usuario)
- [ ] Revisar accesibilidad: foco de teclado visible, `prefers-reduced-motion`,
      contraste de texto (mencionado pero no verificado a fondo)
- [ ] Posible: permitir ajustar cuántos ejercicios trae el calentamiento
- [ ] Posible: exportar/importar el progreso (actualmente solo vive en
      `localStorage` del navegador — si el usuario cambia de dispositivo
      o borra datos del navegador, se pierde)
- [ ] Desplegar a un dominio propio (ver siguiente sección)

## Cómo subir esto a GitHub y ponerlo en la nube

Este proyecto **no necesita servidor ni build step** — es un sitio estático,
así que cualquier hosting estático gratuito funciona (GitHub Pages, Vercel,
Netlify, Cloudflare Pages).

### 1. Subir a GitHub (desde VS Code o terminal)
```bash
cd tu-carpeta-del-proyecto
git init
git add .
git commit -m "Plan de entrenamiento inicial"
git branch -M main
git remote add origin https://github.com/TU_USUARIO/NOMBRE_REPO.git
git push -u origin main
```
> Nota: si vas a subir `images/`/`videos/` descargadas del dataset a un
> repo **público**, ten en cuenta la restricción de licencia de Gym Visual
> mencionada arriba — considera dejarlas en un repo privado, o usar
> `.gitignore` para no subir esas carpetas y solo guardarlas localmente.

### 2. Desplegar con GitHub Pages (gratis, más simple)
1. En GitHub → tu repo → **Settings → Pages**
2. Source: rama `main`, carpeta `/ (root)`
3. Si tu archivo principal no se llama `index.html`, renómbralo a
   `index.html` (GitHub Pages busca ese nombre por defecto)
4. Espera 1-2 minutos → tu sitio queda en
   `https://TU_USUARIO.github.io/NOMBRE_REPO/`

### 3. Dominio propio
- **Con GitHub Pages**: Settings → Pages → "Custom domain", apunta un
  registro `CNAME` de tu proveedor de dominio hacia
  `TU_USUARIO.github.io`
- **Alternativa más simple**: Vercel o Netlify — conectas el repo de
  GitHub, deploy automático en cada push, y permiten dominio propio gratis
  también (arrastrar y soltar la carpeta también funciona en Netlify sin
  ni siquiera usar git)

## Cómo pedirle a Claude (en VS Code / Claude Code) que continúe esto

Ejemplo de mensaje inicial en la nueva conversación:

> "Aquí está `PROJECT_CONTEXT.md` con el contexto completo de mi plan de
> entrenamiento. Quiero [lo que necesites: agregar tal feature / arreglar
> tal cosa / terminar de poblar media-config.js / desplegarlo]. Lee primero
> `plan_entrenamiento.html` para ver el código actual."

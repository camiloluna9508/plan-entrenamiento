# -*- coding: utf-8 -*-
"""Genera media-config.js con gifs reales del dataset (exercises-dataset/videos)
para los 96 ejercicios de la rutina fija, en vez de fotos estáticas o el
diagrama muscular de respaldo. Vuelve a correr este script si cambian las
coincidencias abajo."""
import re
import json

MAPPING_MD = "image-mapping-suggestions.md"
OUT = "media-config.js"

# Coincidencias resueltas a mano para los que quedaron sin match automático
# (buscadas por palabra clave en exercises-dataset/data/exercises.json).
MANUAL_MATCHES = {
    "Apertura en pec deck (máquina)": "0596-v3xmPAR.gif",  # lever seated fly
    "Apertura posterior en máquina (peck-deck invertido)": "0602-myfUsKf.gif",  # lever seated reverse fly
    "Crunch sentado en polea": "0212-8xUv4J7.gif",  # cable seated crunch
    "Curl de bíceps con barra EZ": "0447-6TG6x2w.gif",  # ez barbell curl
    "Extensión de tríceps en polea (cuerda)": "0194-2IxROQ1.gif",  # cable overhead triceps extension (rope)
    "Face pull en polea": "0203-wqNPGCg.gif",  # cable rear delt row (with rope)
    "Hiperextensión en banco romano": "0488-zkgRrbK.gif",  # hyperextension (on bench)
    "Plancha con elevación de pierna": "3663-tFToB7l.gif",  # reverse plank with leg lift
    "Plancha con toque de hombro": "0699-qEse6fe.gif",  # mismo gif que "Plancha alta con toque de hombro" (shoulder tap push-up)
    "Sentadilla búlgara": "0410-qx4fgX7.gif",  # dumbbell single leg split squat — el dataset no tiene "rear foot elevated" exacto
}

# Sin coincidencia confiable en el dataset — se quedan en "" (cae al diagrama muscular).
STILL_EMPTY = [
    "Bird dog",
    "Hip thrust con barra",
    "Plancha con marcha",
    "Rodillas al pecho en banco",
]


def main():
    with open(MAPPING_MD, encoding="utf-8") as f:
        content = f.read()
    rows = re.findall(
        r"^\| (.+?) \| .+? \| .+? \| `images/(.+?)` \| `videos/(.+?)` \|$",
        content, re.M
    )
    media = {}
    for name, _img, gif in rows:
        media[name] = f"videos/{gif}"
    for name, gif in MANUAL_MATCHES.items():
        media[name] = f"videos/{gif}"
    for name in STILL_EMPTY:
        media[name] = ""

    lines = []
    lines.append("/*")
    lines.append("  CONFIGURACIÓN DE MEDIOS LOCALES — gif real por ejercicio de la rutina fija")
    lines.append("  ==========================================================================")
    lines.append("  GENERADO por generate_media_config.py a partir de image-mapping-suggestions.md")
    lines.append("  + coincidencias manuales. Apunta a videos/ (carpeta vendorizada dentro de esta")
    lines.append("  misma carpeta, ver PROJECT_CONTEXT.md) — no hace falta descargar ni copiar nada.")
    lines.append("")
    lines.append("  Si borras la carpeta videos/, estas rutas se rompen y la página cae")
    lines.append("  automáticamente al diagrama muscular de respaldo (no rompe el layout, solo")
    lines.append("  pierde la foto/gif real).")
    lines.append("")
    lines.append(f"  {len([1 for v in media.values() if v])} de {len(media)} ejercicios con gif real.")
    lines.append("  Sin coincidencia todavía (quedan con diagrama muscular): " + ", ".join(STILL_EMPTY))
    lines.append("*/")
    lines.append("")
    lines.append("const LOCAL_MEDIA = {")
    for name, path in media.items():
        lines.append(f"  {json.dumps(name, ensure_ascii=False)}: {json.dumps(path, ensure_ascii=False)},")
    lines.append("};")
    lines.append("")

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"OK: {len(media)} ejercicios, {len([1 for v in media.values() if v])} con gif real")


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""Genera dataset-catalog.js a partir de exercises-dataset/data/exercises.json.
Uso: python generate_dataset_catalog.py
Vuelve a correr este script si exercises.json cambia; dataset-catalog.js se
sobreescribe por completo (no se edita a mano)."""
import json
import re

SRC = "../exercises-dataset/data/exercises.json"
OUT = "dataset-catalog.js"

TARGET_MAP = {
    "abs": "abs",
    "pectorals": "pectorals",
    "biceps": "biceps",
    "glutes": "glutes",
    "delts": "deltoids",
    "triceps": "triceps",
    "upper back": "upperback",
    "lats": "lats",
    "calves": "calves",
    "quads": "quadriceps",
    "forearms": "forearms",
    "cardiovascular system": "functional",
    "hamstrings": "hamstrings",
    "spine": "lumbar",
    "traps": "traps",
    "adductors": "adductors",
    "serratus anterior": "upperback",
    "abductors": "abductors",
    "levator scapulae": "upperback",
}

EQUIP_MAP = {
    "body weight": "Peso corporal",
    "dumbbell": "Mancuerna",
    "cable": "Polea (cable)",
    "barbell": "Barra",
    "leverage machine": "Máquina de palanca",
    "band": "Banda elástica",
    "smith machine": "Máquina Smith",
    "kettlebell": "Kettlebell",
    "weighted": "Con peso añadido",
    "stability ball": "Balón de estabilidad",
    "ez barbell": "Barra EZ",
    "assisted": "Asistido (máquina)",
    "sled machine": "Máquina de trineo",
    "medicine ball": "Balón medicinal",
    "rope": "Cuerda",
    "roller": "Rodillo",
    "resistance band": "Banda de resistencia",
    "bosu ball": "Bosu",
    "olympic barbell": "Barra olímpica",
    "wheel roller": "Rueda abdominal",
    "upper body ergometer": "Ergómetro tren superior",
    "skierg machine": "Máquina SkiErg",
    "hammer": "Martillo (accesorio)",
    "stationary bike": "Bicicleta estática",
    "tire": "Neumático",
    "trap bar": "Barra hexagonal",
    "elliptical machine": "Elíptica",
    "stepmill machine": "Escalera (stepmill)",
}

DEFAULT_SETS = "3-4 x 8-15 (ajusta a tu nivel)"


def title_name(name):
    parts = name.split(" ")
    out = []
    for p in parts:
        if p.isupper() and len(p) <= 3:
            out.append(p)
        else:
            out.append(p[:1].upper() + p[1:] if p else p)
    return " ".join(out)


def main():
    with open(SRC, encoding="utf-8") as f:
        data = json.load(f)

    seen_names = {}
    catalog = []
    media_map = {}
    equip_set = {}

    for ex in data:
        muscle = TARGET_MAP.get(ex["target"])
        if not muscle:
            continue  # target no mapeado a ningún grupo muscular de la app

        display_name = title_name(ex["name"])
        count = seen_names.get(display_name, 0)
        seen_names[display_name] = count + 1
        if count > 0:
            display_name = f"{display_name} ({ex['id']})"

        equip_label = EQUIP_MAP.get(ex["equipment"], ex["equipment"].capitalize())
        equip_set[ex["equipment"]] = equip_label

        steps = ex["instruction_steps"].get("es") or ex["instruction_steps"].get("en") or []

        variant = {
            "name": display_name,
            "equip": equip_label,
            "sets": DEFAULT_SETS,
            "steps": steps,
        }
        catalog.append({
            "muscle": muscle,
            "equipRaw": ex["equipment"],
            "variants": [variant],
        })

        media_map[display_name] = ex['gif_url']  # ya es "videos/XXXX.gif" — vendorizado en gym app/videos/

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("/* GENERADO AUTOMÁTICAMENTE por generate_dataset_catalog.py desde\n")
        f.write("   exercises-dataset/data/exercises.json — no editar a mano, volver a\n")
        f.write("   correr el script si el dataset cambia. Amplía 'Entreno a medida' con\n")
        f.write(f"   los {len(catalog)} ejercicios del dataset (imagen/gif real + instrucciones\n")
        f.write("   en español), filtrables por músculo y equipo. */\n\n")
        f.write("const DATASET_CATALOG = ")
        json.dump(catalog, f, ensure_ascii=False, indent=None, separators=(",", ":"))
        f.write(";\n\n")
        f.write("const DATASET_MEDIA_MAP = ")
        json.dump(media_map, f, ensure_ascii=False, indent=None, separators=(",", ":"))
        f.write(";\n\n")
        f.write("const DATASET_EQUIP_LABELS = ")
        json.dump(equip_set, f, ensure_ascii=False, indent=None, separators=(",", ":"))
        f.write(";\n")

    print(f"OK: {len(catalog)} ejercicios escritos en {OUT}")
    skipped = len(data) - len(catalog)
    if skipped:
        print(f"Aviso: {skipped} ejercicios omitidos (target sin mapeo)")


if __name__ == "__main__":
    main()

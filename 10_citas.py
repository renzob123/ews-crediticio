"""
Tesis EWS Crediticio - v2 (Tesis_v2)
Script 10: Lista de citas pendientes

Recorre los capítulos (docs/capitulo*.md) y arma docs/citas_pendientes.md con:
  1. las obras sugeridas (autor, año) agrupadas, con los lugares donde se citan;
  2. las citas sin autor (solo describen qué hace falta), por capítulo y sección;
  3. los datos marcados [verificar].
Se vuelve a correr a medida que se reemplazan las marcas, para ver qué queda.

Uso:  python 10_citas.py
"""
import re
from collections import defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
DOCS = RAIZ / "docs"
MARCA = re.compile(r"\[(CITA|verificar)([^\]]*)\]")
AUTOR_ANIO = re.compile(r"^\s*([A-ZÁÉÍÓÚ][^;]*?,\s*\d{4})\b")


def recorrer():
    for f in sorted(DOCS.glob("capitulo*.md")):
        seccion = "(inicio)"
        for n, linea in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if linea.startswith("## "):
                seccion = linea[3:].strip()
            if linea.startswith(">"):          # nota de borrador del encabezado
                continue
            for m in MARCA.finditer(linea):
                yield f.name, n, seccion, m.group(1), m.group(2).lstrip(": ").strip(), linea


def contexto(linea: str, inicio: int, ancho: int = 90) -> str:
    antes = re.sub(r"\*\*|\s+", " ", linea[:inicio]).strip()
    return ("…" + antes[-ancho:]) if len(antes) > ancho else antes


def main() -> None:
    obras = defaultdict(list)
    genericas, verificar = [], []
    total = 0
    for archivo, n, seccion, tipo, texto, linea in recorrer():
        total += 1
        lugar = f"`{archivo}:{n}` ({seccion})"
        if tipo == "verificar":
            verificar.append((lugar, texto or "dato marcado", contexto(linea, linea.find("[verificar"))))
            continue
        autores = [m.group(1) for parte in texto.split(";") if (m := AUTOR_ANIO.match(parte))]
        if autores:
            for a in autores:
                obras[a.strip()].append(lugar)
        else:
            genericas.append((lugar, texto or "(sin descripción)", contexto(linea, linea.find("[CITA"))))

    out = ["# Citas pendientes", "",
           "> Generado por `10_citas.py` a partir de los capítulos. No editar a mano: corregir los capítulos y "
           "volver a correr el script.", "",
           f"Total de marcas: **{total}** ({sum(map(len, obras.values()))} con obra sugerida, "
           f"{len(genericas)} sin obra, {len(verificar)} datos a verificar).", "",
           "## 1. Obras sugeridas (verificar que existan y que digan lo que se les atribuye)", "",
           "| Obra sugerida | Veces | Dónde |", "|---|---|---|"]
    for obra in sorted(obras):
        lugares = obras[obra]
        out.append(f"| {obra} | {len(lugares)} | {'<br>'.join(lugares)} |")
    out += ["", "## 2. Citas sin obra sugerida (hay que buscar la fuente)", "",
            "| Dónde | Qué hace falta | Texto que la precede |", "|---|---|---|"]
    out += [f"| {l} | {t} | {c} |" for l, t, c in genericas]
    out += ["", "## 3. Datos a verificar", "", "| Dónde | Qué verificar | Texto que lo precede |", "|---|---|---|"]
    out += [f"| {l} | {t} | {c} |" for l, t, c in verificar]
    (DOCS / "citas_pendientes.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"{total} marcas: {len(obras)} obras sugeridas, {len(genericas)} sin obra, {len(verificar)} a verificar")


if __name__ == "__main__":
    main()

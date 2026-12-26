#!/usr/bin/env python3
"""Arma los datos del mapa. Solo usa la biblioteca estándar de Python.

  python programa/construir.py                 usa datos/escuelas.csv, que ya está en el repositorio
  python programa/construir.py --descargar     antes baja el directorio más nuevo del Mineduc
  python programa/construir.py --directorio X  antes lee un directorio .csv o .rar que ya tengas

Entradas: datos/valores_regiones.csv, datos/capas.json, datos/escuelas.csv
Salidas:  docs/datos/mapa.json, docs/datos/escuelas.json, docs/datos/valores_regiones.csv
"""
import argparse, csv, datetime, io, json, re, shutil, subprocess, sys, tempfile, unicodedata, urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DATOS, SALIDA = RAIZ / "datos", RAIZ / "docs" / "datos"
PAGINA = "https://datosabiertos.mineduc.cl/directorio-de-establecimientos-educacionales/"
AGENTE = {"User-Agent": "mapa-ea (robertolayi.art)"}
MINIMO_ESCUELAS = 9000   # si un directorio trae menos, algo falló y no se reemplaza nada
GRUPOS = {"1": "publica", "2": "publica", "6": "publica", "3": "subvencionada", "4": "pagada", "5": "delegada"}
# Palabras que delatan una vocación artística en el nombre de la escuela.
NOMBRE = re.compile(r"ARTISTIC|BELLAS ARTES|DE MUSICA|DE ARTES?\b|DE LAS ARTES|ARTES Y CULTURA|ARTE Y CULTURA|DIFUSION ART")


def plano(s):
    return unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode()


def bajar(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=AGENTE), timeout=300) as r:
        return r.read()


def ultimo_directorio(html):
    """Busca en la página del Mineduc el enlace del año más nuevo, así no hay que cambiarlo cada enero."""
    hallados = []
    for u in re.findall(r'https?://[^"\'\s<>]+\.(?:rar|zip|csv)', html, re.I):
        nombre = u.rsplit("/", 1)[1]
        anio = re.search(r"(20\d\d)", nombre)
        if anio and re.search(r"directorio", nombre, re.I):
            hallados.append((int(anio[1]), u))
    if not hallados:
        raise RuntimeError("no encontré enlaces al directorio en " + PAGINA)
    return max(hallados)


def abrir(archivo):
    if archivo.suffix.lower() in (".csv", ".txt"):
        return archivo.read_bytes()
    carpeta = Path(tempfile.mkdtemp())
    for orden in (["unar", "-q", "-f", "-o", str(carpeta), str(archivo)], ["7z", "x", "-y", f"-o{carpeta}", str(archivo)]):
        if shutil.which(orden[0]):
            subprocess.run(orden, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            csvs = [p for p in carpeta.rglob("*") if p.suffix.lower() == ".csv" and p.stat().st_size]
            if csvs:
                return max(csvs, key=lambda p: p.stat().st_size).read_bytes()
    raise RuntimeError(f"no pude abrir {archivo.name}; hace falta unar o 7z")


def leer_directorio(crudo, anio):
    try:
        texto = crudo.decode("utf-8-sig")
    except UnicodeDecodeError:
        texto = crudo.decode("latin-1")
    lector = csv.DictReader(io.StringIO(texto), delimiter=";" if texto[:5000].count(";") > texto[:5000].count(",") else ",")
    lector.fieldnames = [plano(c).strip().lower() for c in lector.fieldnames]
    faltan = {"rbd", "nom_rbd", "cod_com_rbd", "nom_com_rbd", "cod_depe", "latitud", "longitud", "estado_estab"} - set(lector.fieldnames)
    if faltan:
        raise RuntimeError(f"el directorio cambió de columnas; faltan {sorted(faltan)}")
    filas = []
    for f in lector:
        if f["estado_estab"].strip() != "1":
            continue
        dep = f["cod_depe"].strip()
        if dep not in GRUPOS:
            raise RuntimeError(f"código de dependencia desconocido: {dep}")
        filas.append([anio, f["rbd"].strip(), f["nom_rbd"].strip(), f["nom_com_rbd"].strip(), f["cod_com_rbd"].strip(),
                      GRUPOS[dep], f["latitud"].strip().replace(",", "."), f["longitud"].strip().replace(",", ".")])
    if len(filas) < MINIMO_ESCUELAS:
        raise RuntimeError(f"solo {len(filas)} escuelas en funcionamiento; se esperaban al menos {MINIMO_ESCUELAS}")
    filas.sort(key=lambda x: int(x[1]))
    return filas


def guardar_escuelas(filas):
    with open(DATOS / "escuelas.csv", "w", newline="", encoding="utf-8") as a:
        w = csv.writer(a)
        w.writerow("anio rbd nombre comuna cod_comuna administracion lat lon".split())
        w.writerows(filas)


def celda(v, donde):
    """Número, 'sd' (se buscó y no hay dato) o 'nb' (no se ha buscado)."""
    v = v.strip().lower()
    if v in ("sd", "nb"):
        return v
    try:
        n = float(v.replace(",", "."))
    except ValueError:
        sys.exit(f"ERROR en {donde}: '{v}'. Escribe un número, sd (sin dato) o nb (no buscado).")
    if n < 0:
        sys.exit(f"ERROR en {donde}: un valor no puede ser negativo.")
    return int(n) if n == int(n) else n


def construir():
    capas = json.load(open(DATOS / "capas.json", encoding="utf-8"))
    filas = list(csv.DictReader(open(DATOS / "valores_regiones.csv", encoding="utf-8-sig")))
    if len(filas) != 16:
        sys.exit(f"ERROR: valores_regiones.csv debe tener 16 regiones y tiene {len(filas)}.")
    por_codigo = {int(f["codigo"]): f["id"] for f in filas}
    regiones = {f["id"]: {"nombre": f["region"], "poblacion": int(f["poblacion_2024"])} for f in filas}

    puntos = {g: [] for g in ("publica", "subvencionada", "pagada", "delegada")}
    admin = {i: {g: 0 for g in puntos} for i in regiones}
    nombres, cuenta, sin_punto = [], {i: 0 for i in regiones}, 0
    escuelas = list(csv.DictReader(open(DATOS / "escuelas.csv", encoding="utf-8")))
    for e in escuelas:
        reg = por_codigo[int(e["cod_comuna"]) // 1000]
        admin[reg][e["administracion"]] += 1
        try:
            p = [round(float(e["lat"]), 4), round(float(e["lon"]), 4)]
            ok = -90 < p[0] < -17 and -110 < p[1] < -53
        except ValueError:
            ok = False
        if ok:
            puntos[e["administracion"]].append(p)
        else:
            sin_punto += 1
        if NOMBRE.search(plano(e["nombre"]).upper()):
            cuenta[reg] += 1
            nombres.append({"rbd": e["rbd"], "nombre": re.sub(r"\s+", " ", e["nombre"]), "comuna": e["comuna"], "region": reg,
                            "administracion": e["administracion"], "punto": p if ok else None})

    for c in capas:
        k = c["id"]
        if k == "escuelas":
            c["anio"] = escuelas[0]["anio"]
            c["valores"] = {i: sum(admin[i].values()) for i in regiones}
            c["administracion"], c["sin_punto"] = admin, sin_punto
        elif k == "nombre_artistico":
            c["anio"], c["valores"] = escuelas[0]["anio"], cuenta
        else:
            c["valores"] = {f["id"]: celda(f[k], f"{k}, {f['region']}") for f in filas}
            if c.get("extra"):
                c["valores_extra"] = {f["id"]: celda(f[c["extra"]], c["extra"]) for f in filas}
        nums = [v for v in c["valores"].values() if not isinstance(v, str)]
        if c["tipo"] != "porcentaje":
            c["suma"] = sum(nums)
        if "total" in c and c["suma"] != c["total"]:
            sys.exit(f"ERROR: {k} suma {c['suma']} y su fuente declara {c['total']}. Corrige valores_regiones.csv o capas.json.")
        if nums and not c["fuente"]:
            sys.exit(f"ERROR: {k} tiene cifras pero no tiene fuente en capas.json.")

    SALIDA.mkdir(parents=True, exist_ok=True)
    contenido = {"regiones": regiones, "capas": capas}
    destino = SALIDA / "mapa.json"
    hoy = datetime.date.today().isoformat()
    if destino.exists():  # la fecha solo cambia si cambian los datos
        antes = json.load(open(destino, encoding="utf-8"))
        if {k: antes.get(k) for k in contenido} == contenido:
            hoy = antes["actualizado"]
    json.dump({"actualizado": hoy, **contenido}, open(destino, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    json.dump({"puntos": puntos, "nombres": nombres}, open(SALIDA / "escuelas.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    shutil.copy(DATOS / "valores_regiones.csv", SALIDA / "valores_regiones.csv")
    casillas = [v for c in capas for v in c["valores"].values()]
    print(f"{len(escuelas)} escuelas ({sin_punto} sin coordenadas), {len(nombres)} con nombre artístico, {len(capas)} capas")
    print(f"casillas: {sum(not isinstance(v, str) for v in casillas)} con dato, {casillas.count('sd')} sin dato, {casillas.count('nb')} no buscadas, de {len(casillas)}")


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--descargar", action="store_true")
    a.add_argument("--directorio")
    o = a.parse_args()
    if o.directorio:
        p = Path(o.directorio)
        anio = re.search(r"20\d\d", p.name)
        guardar_escuelas(leer_directorio(abrir(p), anio[0] if anio else str(datetime.date.today().year)))
    elif o.descargar:
        anio, url = ultimo_directorio(bajar(PAGINA).decode("utf-8", "replace"))
        print("directorio", anio, url)
        p = Path(tempfile.mkdtemp()) / url.rsplit("/", 1)[1]
        p.write_bytes(bajar(url))
        guardar_escuelas(leer_directorio(abrir(p), str(anio)))
    construir()

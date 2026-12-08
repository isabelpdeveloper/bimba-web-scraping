
"""Ejecuta el scraper diario y notifica sus resultados."""

import csv
import logging
import re
import subprocess
import sys
from collections import Counter
from datetime import date
from pathlib import Path

from notificaciones import enviar_correo


BASE_DIR = Path(__file__).resolve().parent
FECHA = date.today().isoformat()

CARPETA_DATOS = BASE_DIR / "datos"
CARPETA_LOGS = BASE_DIR / "logs"

CARPETA_DATOS.mkdir(exist_ok=True)
CARPETA_LOGS.mkdir(exist_ok=True)

ARCHIVO_CSV = CARPETA_DATOS / f"fecha{FECHA}-bimba.csv"
ARCHIVO_TEMP = CARPETA_DATOS / f"temporal-{FECHA}-bimba.csv"
ARCHIVO_LOG = CARPETA_LOGS / f"fecha{FECHA}-bimba.log"

CATEGORIAS = {
    "Camisas",
    "Camisetas y tops",
    "Pantalones y shorts",
}

MINIMO_PRODUCTOS = 50

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(
            CARPETA_LOGS / f"ejecucion-{FECHA}.log",
            encoding="utf-8"
        ),
        logging.StreamHandler(),
    ],
)

logger = logging.getLogger(__name__)


def validar_csv(ruta: Path, contenido_log: str) -> dict[str, int]:
    """Valida los productos y los recuentos por categoría."""

    if not ruta.exists():
        raise RuntimeError("No se ha generado el CSV")

    with ruta.open(encoding="utf-8", newline="") as archivo:
        productos = list(csv.DictReader(archivo))

    total = len(productos)

    if total < MINIMO_PRODUCTOS:
        raise RuntimeError(
            f"Extracción insuficiente: {total} productos"
        )

    categorias = Counter(
        p["categoria"] for p in productos
    )

    if set(categorias) != CATEGORIAS:
        raise RuntimeError(
            f"Categorías incorrectas o incompletas: {dict(categorias)}"
        )

    identificadores = [
        p["id_unico"] for p in productos
    ]

    if not all(identificadores):
        raise RuntimeError("Existen identificadores vacíos")

    if len(set(identificadores)) != total:
        raise RuntimeError("Se han encontrado IDs duplicados")

    # Recuperar los recuentos anunciados por la tienda.
    patron = r"Categoría: (.+?) \| Total productos: (\d+)"

    esperados = {
        categoria: int(cantidad)
        for categoria, cantidad in re.findall(
            patron, contenido_log
        )
    }

    if set(esperados) != CATEGORIAS:
        raise RuntimeError(
            "No se han obtenido todos los recuentos esperados"
        )

    for categoria, esperado in esperados.items():
        obtenido = categorias[categoria]

        if obtenido != esperado:
            raise RuntimeError(
                f"Categoría {categoria}: "
                f"esperados {esperado}, obtenidos {obtenido}"
            )

        logger.info(
            "Categoría validada: %s | %s/%s productos",
            categoria,
            obtenido,
            esperado,
        )

    logger.info("Identificadores únicos: %s", total)

    return dict(categorias)


def ejecutar() -> bool:
    """Ejecuta la extracción y comunica sus resultados."""

    logger.info("Inicio de la extracción diaria")

    try:
        # Eliminar restos de una ejecución anterior.
        if ARCHIVO_TEMP.exists():
            ARCHIVO_TEMP.unlink()

        comando = [
            sys.executable,
            "-m",
            "scrapy",
            "crawl",
            "bimba",
            "-O",
            str(ARCHIVO_TEMP),
            "-s",
            f"LOG_FILE={ARCHIVO_LOG}",
            "-s",
            "LOG_FILE_APPEND=False",
        ]

        resultado = subprocess.run(
            comando,
            cwd=BASE_DIR,
            timeout=900,
            check=False,
        )

        if resultado.returncode != 0:
            raise RuntimeError(
                "Scrapy terminó con un código de error"
            )

        contenido_log = ARCHIVO_LOG.read_text(
            encoding="utf-8"
        )

        if (
            "Spider closed (finished)" not in contenido_log
            or " ERROR:" in contenido_log
            or " CRITICAL:" in contenido_log
        ):
            raise RuntimeError(
                "La extracción presenta errores. Revisar log."
            )

        categorias = validar_csv(
            ARCHIVO_TEMP,
            contenido_log,
        )

        total = sum(categorias.values())

        # Sustituir el CSV definitivo solo si es válido.
        ARCHIVO_TEMP.replace(ARCHIVO_CSV)

        logger.info(
            "Extracción completada: %s productos", total
        )

        desglose = "\n".join(
            f"- {categoria}: {cantidad}"
            for categoria, cantidad in sorted(categorias.items())
        )

        asunto = f"[OK] Web Scraping Bimba - {FECHA}"

        cuerpo = (
            f"Fecha: {FECHA}\n"
            "Estado: Extracción correcta\n"
            f"Productos obtenidos: {total}\n\n"
            "Productos por categoría:\n"
            f"{desglose}\n\n"
            f"Identificadores únicos: {total}\n"
            "Duplicados: 0\n"
            "Validación de categorías: correcta\n\n"
            f"Archivo CSV: {ARCHIVO_CSV.name}\n"
            f"Archivo log: {ARCHIVO_LOG.name}\n\n"
            "Proyecto de Web Scraping\n"
            "Big Data Aplicado - IES Abastos"
        )

        return enviar_correo(asunto, cuerpo)

    except (
        subprocess.TimeoutExpired,
        OSError,
        RuntimeError,
        csv.Error,
        KeyError,
        ValueError,
    ) as error:

        logger.error("Error en la extracción: %s", error)

        asunto = f"[ERROR] Web Scraping Bimba - {FECHA}"

        cuerpo = (
            f"Fecha: {FECHA}\n"
            "Estado: Extracción fallida o incompleta\n"
            f"Motivo: {error}\n"
            f"Consultar log: {ARCHIVO_LOG.name}\n\n"
            "Proyecto de Web Scraping\n"
            "Big Data Aplicado - IES Abastos"
        )

        enviar_correo(asunto, cuerpo)
        return False


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)

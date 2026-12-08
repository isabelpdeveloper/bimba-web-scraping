
"""Spider para extraer productos del catálogo de Bimba y Lola."""

import hashlib
from datetime import datetime, timezone
from typing import Optional, AsyncIterator, Iterator
from urllib.parse import (
    urljoin,
    urlsplit,
    urlunsplit,
    parse_qsl,
    urlencode,
)

import scrapy
from scrapy.http import Response
from scrapy.exceptions import CloseSpider
from twisted.python.failure import Failure

from bimba_scraper.items import ProductoItem

class BimbaSpider(scrapy.Spider):
    """Extrae información pública de productos de Bimba y Lola."""

    name = "bimba"
    allowed_domains = ["www.bimbaylola.com"]

    base_url = "https://www.bimbaylola.com"

    categorias = {
        "Camisas": "/es_es/camisas-mujer",
        "Camisetas y tops": "/es_es/camisetas-mujer",
        "Pantalones y shorts": "/es_es/pantalones-y-shorts",
    }

    def extraer_producto(
        self, datos: dict, categoria: str
    ) -> Optional[ProductoItem]:
        """Transforma los datos JSON en un producto estructurado."""

        producto = datos.get("product") or {}
        urls = datos.get("urls") or {}

        referencia = producto.get("id")
        nombre = producto.get("productName")

        if not referencia or not nombre:
            self.logger.warning("Producto sin referencia o nombre")
            return None

        precios = producto.get("price") or {}
        venta = precios.get("sales") or {}
        original = precios.get("list") or {}

        precio = venta.get("value")
        precio_original = original.get("value")

        descuento = None

        if (
            precio is not None
            and precio_original is not None
            and precio_original > 0
            and precio_original >= precio
        ):
            descuento = round(
                (precio_original - precio)
                / precio_original * 100,
                2,
            )

        imagenes = (
            producto.get("bylImages") or {}
        ).get("medium") or []

        url_imagen = (
            imagenes[0].get("url") if imagenes else None
        )

        descripcion = producto.get("longDescription") or ""
        descripcion = " ".join(descripcion.split())

        ruta_producto = urls.get("product")

        item = ProductoItem()

        item["nombre"] = nombre
        item["descripcion"] = descripcion
        item["categoria"] = categoria
        item["precio"] = precio
        item["moneda"] = venta.get("currency")
        item["referencia"] = referencia
        item["url_imagen"] = url_imagen

        item["url_producto"] = (
            urljoin(self.base_url, ruta_producto)
            if ruta_producto else None
        )

        item["fecha_extraccion"] = datetime.now(
            timezone.utc
        ).isoformat(timespec="seconds")

        item["id_unico"] = hashlib.sha256(
            f"bimba:{referencia}".encode("utf-8")
        ).hexdigest()

        item["stock"] = producto.get("available")
        item["precio_original"] = precio_original
        item["descuento"] = descuento

        return item


    async def start(self) -> AsyncIterator[scrapy.Request]:
        """Inicia las peticiones de las categorías seleccionadas."""

        for categoria, ruta in self.categorias.items():

            url = (
                self.base_url + ruta
                + "?start=0&sz=12&format=json&platform=web"
            )

            yield scrapy.Request(
                url=url,
                callback=self.parse_categoria,
                errback=self.gestionar_error,
                cb_kwargs={"categoria": categoria},
            )

    def parse_categoria(
        self, response: Response, categoria: str
    ) -> Iterator[scrapy.Request]:
        """Obtiene la información de paginación de una categoría."""

        try:
            datos = response.json()
            busqueda = datos["productSearch"]

            total = int(busqueda["count"])
            tamano = int(busqueda["pageSize"])

            url_api = urljoin(
                self.base_url,
                datos["urlToProductSearchJson"]
            )

            if total < 0 or tamano <= 0:
                raise ValueError("Paginación no válida")

        except (ValueError, KeyError, TypeError) as error:
            self.logger.error(
                "Error analizando categoría %s: %s",
                categoria, error
            )
            return

        self.logger.info(
            "Categoría: %s | Total productos: %s",
            categoria, total
        )

        for inicio in range(0, total, tamano):

            partes = urlsplit(url_api)
            parametros = dict(parse_qsl(partes.query))

            parametros["start"] = str(inicio)
            parametros["sz"] = str(tamano)

            url = urlunsplit(
                partes._replace(
                    query=urlencode(parametros)
                )
            )

            yield scrapy.Request(
                url=url,
                callback=self.parse_productos,
                errback=self.gestionar_error,
                cb_kwargs={"categoria": categoria},
            )

    def parse_productos(
        self, response: Response, categoria: str
    ) -> Iterator[ProductoItem]:
        """Extrae los productos de una página del catálogo."""

        try:
            datos = response.json()
            productos = datos["products"]

            if not isinstance(productos, list):
                raise ValueError("Lista de productos no válida")

        except (ValueError, KeyError, TypeError) as error:
            self.logger.error(
                "Error procesando %s: %s",
                response.url, error
            )
            return

        self.logger.info(
            "Categoría: %s | Productos recibidos: %s",
            categoria, len(productos)
        )

        if not productos:
            self.logger.warning(
                "Página sin productos: %s", response.url
            )

        for datos_producto in productos:

            try:
                item = self.extraer_producto(
                    datos_producto, categoria
                )

                if item is not None:
                    yield item

            except (ValueError, TypeError, KeyError, AttributeError) as error:
                self.logger.error(
                    "Error extrayendo producto: %s", error
                )

    def gestionar_error(self, failure: Failure) -> None:
        """Registra errores HTTP y problemas de conexión."""

        respuesta = getattr(failure.value, "response", None)

        self.logger.error(
            "Error en petición %s: %s",
            failure.request.url,
            failure.getErrorMessage()
        )

        if respuesta is not None:
            if respuesta.status in (403, 429):
                self.logger.error(
                    "Acceso restringido. Deteniendo spider."
                )
                raise CloseSpider("acceso_restringido")


"""Normalización, validación y eliminación de duplicados."""

from decimal import Decimal, InvalidOperation

from itemadapter import ItemAdapter
from scrapy.exceptions import DropItem

from bimba_scraper.items import ProductoItem


class ProductoPipeline:
    """Procesa y valida los productos antes de su exportación."""

    def __init__(self) -> None:
        """Inicializa el conjunto de identificadores procesados."""

        self.ids_vistos = set()

    def process_item(
        self, item: ProductoItem
    ) -> ProductoItem:
        """Normaliza, valida y comprueba duplicados."""

        datos = ItemAdapter(item)

        # 1. Normalización de campos de texto
        campos_texto = [
            "nombre",
            "descripcion",
            "categoria",
            "moneda",
            "referencia",
        ]

        for campo in campos_texto:
            valor = datos.get(campo)

            if valor is not None:
                datos[campo] = " ".join(str(valor).split())

        # 2. Validación de campos obligatorios
        obligatorios = [
            "nombre",
            "categoria",
            "precio",
            "moneda",
            "referencia",
            "url_producto",
            "fecha_extraccion",
            "id_unico",
        ]

        for campo in obligatorios:
            if datos.get(campo) in (None, ""):
                raise DropItem(
                    f"Producto sin campo obligatorio: {campo}"
                )

        # 3. Normalización de precios
        for campo in ("precio", "precio_original"):

            valor = datos.get(campo)

            if valor is not None:
                try:
                    precio = Decimal(str(valor))

                    if not precio.is_finite() or precio < 0:
                        raise ValueError("Precio no válido")

                    datos[campo] = precio.quantize(
                        Decimal("0.01")
                    )

                except (InvalidOperation, ValueError):
                    raise DropItem(
                        f"Precio incorrecto: {valor}"
                    )

        datos["moneda"] = datos["moneda"].upper()

        # 4. Control de duplicados
        identificador = datos["id_unico"]

        if identificador in self.ids_vistos:
            raise DropItem(
                f"Producto duplicado: {datos['referencia']}"
            )

        self.ids_vistos.add(identificador)

        return item

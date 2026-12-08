
"""Definición de los campos de los productos extraídos."""

import scrapy


class ProductoItem(scrapy.Item):
    """Representa un producto del catálogo de Bimba y Lola."""

    nombre = scrapy.Field()
    descripcion = scrapy.Field()
    categoria = scrapy.Field()
    precio = scrapy.Field()
    moneda = scrapy.Field()
    referencia = scrapy.Field()
    url_imagen = scrapy.Field()
    url_producto = scrapy.Field()
    fecha_extraccion = scrapy.Field()
    id_unico = scrapy.Field()
    stock = scrapy.Field()
    precio_original = scrapy.Field()
    descuento = scrapy.Field()

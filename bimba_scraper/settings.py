
"""Configuración del proyecto de web scraping de Bimba y Lola."""

BOT_NAME = "bimba_scraper"

SPIDER_MODULES = ["bimba_scraper.spiders"]
NEWSPIDER_MODULE = "bimba_scraper.spiders"

# Identificación del scraper
USER_AGENT = "BimbaScraper/1.0 (Educational project)"

# Respetar las restricciones de la web
ROBOTSTXT_OBEY = True

# Limitar la frecuencia de las peticiones
CONCURRENT_REQUESTS = 1
CONCURRENT_REQUESTS_PER_DOMAIN = 1
DOWNLOAD_DELAY = 3
DOWNLOAD_DELAY_JITTER = 0.5

# Gestión de tiempos de espera y errores
DOWNLOAD_TIMEOUT = 30
RETRY_ENABLED = True
RETRY_TIMES = 2
RETRY_HTTP_CODES = [500, 502, 503, 504, 408]

# Ajuste automático de la velocidad
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 3
AUTOTHROTTLE_MAX_DELAY = 30
AUTOTHROTTLE_TARGET_CONCURRENCY = 1.0

# No almacenar cookies
COOKIES_ENABLED = False

# Configuración de la exportación
FEED_EXPORT_ENCODING = "utf-8"

# Configuración de los registros
LOG_ENABLED = True
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s [%(name)s] %(levelname)s: %(message)s"
LOG_DATEFORMAT = "%Y-%m-%d %H:%M:%S"

# Procesamiento y validación de productos
ITEM_PIPELINES = {
    "bimba_scraper.pipelines.ProductoPipeline": 300,
}


# Orden de las columnas del CSV
FEED_EXPORT_FIELDS = [
    "nombre",
    "descripcion",
    "categoria",
    "precio",
    "moneda",
    "referencia",
    "url_imagen",
    "url_producto",
    "fecha_extraccion",
    "id_unico",
    "stock",
    "precio_original",
    "descuento",
]

# No generar archivos CSV vacíos
FEED_STORE_EMPTY = False

# Desactivar la consola Telnet de Scrapy
TELNETCONSOLE_ENABLED = False
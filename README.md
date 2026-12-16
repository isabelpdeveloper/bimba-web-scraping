# Web Scraping – Bimba y Lola
> **Nota:** Proyecto educativo sin afiliación con Bimba y Lola. El código respeta robots.txt, aplica pausas entre peticiones y se detiene ante respuestas 403/429; úsalo solo conforme a los términos del sitio.

**Autora:** Isabel Paredes  
**Asignatura:** Big Data Aplicado  
**Curso:** Especialización en Inteligencia Artificial y Big Data  
**Actividad:** RA1 – Web Scraping

## 1. Descripción del proyecto

El objetivo del proyecto es desarrollar un sistema automatizado de extracción de información de productos de una tienda online del sector de la moda.

La web seleccionada es Bimba y Lola:

https://www.bimbaylola.com/es_es/

El sistema extrae diariamente los datos públicos del catálogo, los normaliza, comprueba su calidad y los almacena en un archivo CSV. Al finalizar, envía una notificación por correo electrónico con el resultado de la ejecución.

## 2. Categorías seleccionadas

| Categoría | Ruta | Productos iniciales |
|---|---|---:|
| Camisas | /es_es/camisas-mujer | 47 |
| Camisetas y tops | /es_es/camisetas-mujer | 126 |
| Pantalones y shorts | /es_es/pantalones-y-shorts | 93 |
| **Total** | | **266** |

Los recuentos corresponden a la extracción realizada el 8 de diciembre de 2026. El número de productos puede variar según la disponibilidad del catálogo.

## 3. Tecnologías utilizadas

- Python.
- Scrapy 2.20.0.
- Python-dotenv.
- Visual Studio Code.
- Ubuntu y WSL.
- SSH y SCP.
- SMTP de Gmail.
- Cron.

El proyecto se ha desarrollado en un entorno local Ubuntu mediante WSL con Python 3.12 y se ha desplegado en el servidor Ubuntu del centro con Python 3.14.

## 4. Estructura del proyecto

```text
practica_webscraping/
├── bimba_scraper/
│   ├── spiders/
│   │   ├── __init__.py
│   │   └── bimba.py
│   ├── __init__.py
│   ├── items.py
│   ├── middlewares.py
│   ├── pipelines.py
│   └── settings.py
├── datos/
├── logs/
├── ejecutar_scraper.py
├── notificaciones.py
├── requirements.txt
├── scrapy.cfg
├── README.md
├── .gitignore
└── .env
```

### Archivos principales

| Archivo | Función |
|---|---|
| bimba.py | Extracción de productos y gestión de la paginación. |
| items.py | Definición de los campos de los productos. |
| pipelines.py | Normalización, validación y eliminación de duplicados. |
| settings.py | Configuración de Scrapy y control de peticiones. |
| ejecutar_scraper.py | Ejecución, validación final y coordinación del proceso. |
| notificaciones.py | Envío de correos mediante SMTP. |
| requirements.txt | Dependencias del proyecto. |
| .env | Configuración privada del correo electrónico. |

## 5. Instalación

Desde el directorio raíz del proyecto, crear un entorno virtual:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Instalar las dependencias:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Comprobar la instalación:

```bash
python -m pip check
scrapy version
scrapy list
```

El spider disponible debe aparecer con el nombre `bimba`.

## 6. Configuración del correo electrónico

Crear un archivo `.env` en el directorio raíz con las siguientes variables:

```text
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=correo@gmail.com
SMTP_PASSWORD=contraseña_de_aplicacion
EMAIL_DESTINO=destinatario@gmail.com
```

Para utilizar Gmail es necesario configurar la verificación en dos pasos y generar una contraseña de aplicación, siempre que la cuenta permita esta opción.

Proteger el archivo:

```bash
chmod 600 .env
```

Por motivos de seguridad, el archivo `.env` real no se incluye en la entrega. Las credenciales tampoco se almacenan directamente en el código fuente.

## 7. Ejecución manual

Activar el entorno virtual y ejecutar el programa principal:

```bash
source .venv/bin/activate
python ejecutar_scraper.py
```

El programa realiza las siguientes operaciones:

1. Ejecuta el spider de Scrapy.
2. Consulta las categorías seleccionadas.
3. Recupera el número de productos y calcula la paginación.
4. Extrae los datos de las respuestas JSON.
5. Normaliza y valida los productos.
6. Comprueba los recuentos por categoría y los identificadores únicos.
7. Genera el CSV definitivo si la extracción es válida.
8. Envía un correo electrónico con el resultado.

Si la extracción falla, se registra el error y se envía una notificación de aviso.

## 8. Datos extraídos

El archivo CSV contiene los siguientes campos:

| Campo | Descripción |
|---|---|
| nombre | Nombre del producto. |
| descripcion | Descripción normalizada. |
| categoria | Categoría del catálogo. |
| precio | Precio de venta con dos decimales. |
| moneda | Código de moneda. |
| referencia | Identificador del producto en la tienda. |
| url_imagen | URL de la imagen. |
| url_producto | URL absoluta del producto. |
| fecha_extraccion | Fecha y hora de extracción en UTC. |
| id_unico | Identificador generado mediante SHA-256. |
| stock | Disponibilidad del producto: True o False. |
| precio_original | Precio anterior, cuando está disponible. |
| descuento | Porcentaje de descuento calculado. |

El identificador único se genera a partir de la referencia del producto y el nombre de la tienda, permitiendo identificar el mismo producto en distintas extracciones.

El campo stock representa la disponibilidad, no el número de unidades existentes.

## 9. Archivos generados

Los archivos CSV se almacenan en el directorio `datos/` con el siguiente formato:

```text
fechaYYYY-MM-DD-bimba.csv
```

Ejemplo:

```text
fecha2026-12-08-bimba.csv
```

Los registros de actividad se almacenan en `logs/`:

```text
fecha2026-12-08-bimba.log
ejecucion-2026-12-08.log
cron.log
```

Los logs permiten consultar información sobre las peticiones, los productos extraídos, las advertencias y los errores.

## 10. Validación y tratamiento de errores

El sistema incorpora los siguientes controles:

- Validación de campos obligatorios.
- Normalización de textos y precios.
- Eliminación de productos duplicados.
- Comprobación de identificadores únicos.
- Extracción de un mínimo de 50 productos.
- Comprobación de las tres categorías.
- Comparación entre los recuentos anunciados por la tienda y los obtenidos.
- Gestión de errores HTTP, conexión, tiempo de espera y procesamiento de datos.
- Conservación del CSV definitivo anterior cuando una nueva extracción no supera las validaciones.

## 11. Automatización mediante cron

Ejemplo genérico de automatización en un servidor Linux mediante cron:

Ejemplo de tarea cron para ejecutar el programa todos los días a las 08:00, en la zona horaria Europe/Madrid:

```bash
0 8 * * * /ruta/a/tu/proyecto/.venv/bin/python /ruta/a/tu/proyecto/ejecutar_scraper.py >> /ruta/a/tu/proyecto/logs/cron.log 2>&1
```

Para consultar la configuración:

```bash
crontab -l
```

Para consultar los resultados:

```bash
ls -lh datos/
tail -n 50 logs/cron.log
```

La automatización no requiere que el ordenador local permanezca encendido.

## 12. Buenas prácticas de scraping

El proyecto tiene una finalidad educativa y trabaja exclusivamente con información pública del catálogo.

Se han establecido las siguientes medidas:

- Consulta previa del archivo robots.txt.
- Activación de ROBOTSTXT_OBEY.
- Identificación del scraper mediante User-Agent.
- Una única petición concurrente.
- Retardo base de tres segundos entre peticiones.
- Regulación automática de la velocidad mediante AutoThrottle.
- Detención del spider ante respuestas HTTP 403 o 429.
- No utilización de mecanismos para eludir restricciones de acceso.
- No recopilación de datos personales.

## 13. Resultados y verificación de la automatización

El proyecto se ha probado mediante una ejecución manual en el servidor el 8 de diciembre de 2026 y una ejecución automática mediante cron el 9 de diciembre de 2026.

Ambas ejecuciones han finalizado correctamente.

| Indicador | Ejecución manual | Ejecución automática |
|---|---:|---:|
| Fecha | 08/12/2026 | 09/12/2026 |
| Camisas | 47 | 47 |
| Camisetas y tops | 126 | 126 |
| Pantalones y shorts | 93 | 93 |
| Total de productos | 266 | 266 |
| Identificadores únicos | 266 | 266 |
| Duplicados | 0 | 0 |
| Peticiones HTTP correctas | 27/27 | 27/27 |
| Duración del scraping | 96,32 s | 94,07 s |
| Cobertura del catálogo anunciado | 100 % | 100 % |

### Verificación de cron

La primera ejecución automática se realizó el 9 de diciembre de 2026:

- 08:00:01 — Inicio de la extracción.
- 08:01:39 — Extracción y validación completadas.
- 08:01:39 — Generación del CSV definitivo.
- 08:01:42 — Envío correcto de la notificación por correo electrónico.

Se comprobó la existencia de los siguientes archivos en el servidor:

- `fecha2026-12-08-bimba.csv`
- `fecha2026-12-09-bimba.csv`

Cada archivo contiene 266 productos y una fila de cabecera.

### Incidencias y calidad de los datos

Durante el desarrollo se resolvieron problemas de compatibilidad entre versiones de Python, advertencias de configuración de Scrapy y errores asociados a la consola Telnet.

En la ejecución automática únicamente se registró una advertencia correspondiente a un registro sin referencia o nombre. Este registro fue descartado sin afectar al número de productos esperados.

La automatización ha quedado verificada y permanece activa para continuar recopilando datos diariamente.

## 14. Fuente de los datos

Bimba y Lola — Catálogo público de productos.

https://www.bimbaylola.com/es_es/

Proyecto desarrollado exclusivamente con fines académicos.

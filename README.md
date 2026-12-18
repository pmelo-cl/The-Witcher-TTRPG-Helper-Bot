<div align="center">

# DropBot — The Witcher TRPG

**Bot de Discord para gestionar botines, artesanía y alquimia en The Witcher: Tabletop RPG**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white) ![discord.py](https://img.shields.io/badge/discord.py-2.x-5865F2?logo=discord&logoColor=white) ![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)

</div>

| | |
|:--|:--|
| **Tipo** | Proyecto personal |
| **Stack** | Python 3.10+ · discord.py ≥ 2.3 · python-dotenv · Docker Compose |
| **Datos** | CSV con separador `;` en `data/` |
| **Idioma de los comandos** | Español (`/drops`, `/artesania`, `/alquimia`…) |

## Índice

- [Descripción](#descripción)
- [Instalación](#instalación)
- [Datos](#archivos-de-datos)
- [Comandos](#comandos)
- [Notación de dados](#notación-de-dados)
- [Docker](#despliegue-con-docker)
- [Estructura](#estructura-del-proyecto)
- [Ampliar el bot](#añadir-comandos)

## Descripción

Automatiza dentro de Discord las tiradas de dados, la consulta de objetos y la comprobación de recetas de **The Witcher TRPG**: calcula el botín de uno o varios enemigos, busca de dónde sale cada sustancia alquímica y comprueba qué recetas de artesanía y alquimia puede preparar un jugador con su inventario actual.

## Instalación

Requisitos: Python 3.10+ y una aplicación de bot en el [Discord Developer Portal](https://discord.com/developers/applications).

```bash
pip install -r requirements.txt
```

Crea un `.env` en la raíz:

```env
DISCORD_BOT_TOKEN=tu_token
APPLICATION_ID=tu_application_id
```

```bash
python bot.py
```

## Archivos de datos

Los CSV viven en `data/`, usan **`;` como separador** e incluyen cabecera.

| Archivo | Columnas | Notas |
|:--|:--|:--|
| `drops.csv` | `nombre;localizacion;cantidad;peso;precio;sustancia` | `cantidad` admite número fijo o dados (`2d6`, `1d4/2`); `Comprado` marca objetos de tienda |
| `runas.csv` | `nombre;peso;precio` | |
| `Artesania.csv` | `nombre;tiempo;componentes;inversion;precio` | `componentes`: `Nombre:cant/Nombre:cant` |
| `Alquimia.csv` | `nombre;tiempo;sustancias;precio` | `sustancias`: `Nombre:cant/Nombre:cant` |

## Comandos

| Comando | Descripción |
|:--|:--|
| `/drops enemigos:"Lobos:2, Comprado"` | Tira el botín de uno o varios enemigos con multiplicador opcional |
| `/enemigos` | Lista enemigos y localizaciones registrados |
| `/componente componente:"Piel" multiplicador:3` | Tira dados para un componente concreto |
| `/sustancia sustancia:"Rebis"` | Objetos que producen una sustancia alquímica |
| `/artesania [archivo.tsv] [componentes:"Piel de vaca: 2, Hierba: 5"]` | Recetas de artesanía posibles con tu inventario |
| `/alquimia [archivo.tsv] [componentes:"Caparazón: 3, Sangre: 1"]` | Convierte ingredientes en sustancias y muestra las pociones preparables |
| `/recetas nombre:"espada"` | Búsqueda parcial de recetas (artesanía y alquimia) |
| `/receta nombre:"Espada de acero"` | Detalle completo de una receta |
| `/ayuda` | Referencia de comandos con ejemplos |

Formato de `/drops`: `Enemigo:multiplicador` (el multiplicador es opcional y vale 1 por defecto). La localización `Comprado` muestra peso y precio unitarios sin tirar.

**Importar inventario (TSV).** Pensado para una plantilla de Google Sheets: exporta la pestaña **EQUIPO** como TSV; el bot lee desde la **fila 45**, une las columnas **S–X** (índices 18–23) como nombre del objeto y toma la columna **Y** (índice 24) como cantidad.

## Notación de dados

| Notación | Significado |
|:--|:--|
| `3d6` | Tres dados de seis caras |
| `4d6/2` | Tira 4d6 y divide el total entre 2 (mínimo 1) |
| `5` | Cantidad fija |

Todas las cantidades se multiplican por el multiplicador del enemigo antes de tirar.

## Despliegue con Docker

El repositorio incluye `Dockerfile` (Python 3.13-slim) y `docker-compose.yml` con reinicio automático, logs rotados y `./data` montado como volumen. El *compose* usa la red del host porque el kernel del NAS donde se ejecuta no incluye los módulos `bridge`/`veth`.

```bash
make build · make up · make logs · make status
make restart · make rebuild · make shell · make down
make help      # lista todas las reglas
```

## Estructura del proyecto

```text
bot.py                  # Punto de entrada: inicialización y registro de comandos
models/items.py         # Clases de datos: Item, Runa, Receta
calculators/            # loader.py (CSV) · drop_calculator.py (tiradas y recetas)
commands/               # drops · items · crafting · recipes · help
utils/                  # text.py (normalización, dados, TSV) · embeds.py (embeds de Discord)
data/                   # CSV de datos
Dockerfile · docker-compose.yml · Makefile · requirements.txt
```

## Añadir comandos

1. Crea `commands/mi_comando.py` con una función `register(tree, calculator)`.
2. Impórtalo y llámalo en `setup_hook` de `bot.py`.

```python
# commands/mi_comando.py
def register(tree, calculator):
    @tree.command(name="micomando", description="Hace algo útil.")
    async def mi_slash(interaction):
        ...
```

## Autoría

**Pau Meló Climent** · [@pmelo-cl](https://github.com/pmelo-cl) · [LinkedIn](https://linkedin.com/in/pau-mel%C3%B3-climent-b6b42b254)

## Licencia

MIT — ver [LICENSE](LICENSE).

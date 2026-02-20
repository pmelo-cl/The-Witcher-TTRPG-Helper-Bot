# 🗡️ DropBot — The Witcher TRPG

A Discord bot for managing loot drops, crafting recipes, and alchemy for **The Witcher Tabletop RPG**.  
Automates dice rolling, item lookup, and recipe availability checks directly in Discord.

---

## 📁 Project Structure

```
dropbot/
├── bot.py                     # Entry point — bot init, command registration, startup
├── .env                       # Secret tokens (not committed)
├── requirements.txt
│
├── models/
│   ├── __init__.py
│   └── items.py               # Data classes: Item, Runa, Receta
│
├── calculators/
│   ├── __init__.py
│   ├── loader.py              # CSV loaders (drops, runas, artesanía, alquimia)
│   └── drop_calculator.py     # Core game logic — rolling, recipe matching
│
├── commands/
│   ├── __init__.py
│   ├── drops.py               # /drops, /enemigos
│   ├── items.py               # /sustancia, /componente
│   ├── crafting.py            # /artesania, /alquimia
│   ├── recipes.py             # /recetas, /receta
│   └── help.py                # /ayuda
│
├── utils/
│   ├── __init__.py
│   ├── text.py                # Normalization, dice parser, TSV parser, input parsers
│   └── embeds.py              # All Discord embed builders
│
└── data/                      # (not included — add your own)
    ├── drops.csv
    ├── runas.csv
    ├── Artesania.csv
    └── Alquimia.csv
```

---

## ⚙️ Setup

### 1. Prerequisites

- Python 3.10+
- A Discord bot application ([Discord Developer Portal](https://discord.com/developers/applications))

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment

Create a `.env` file in the project root:

```env
DISCORD_BOT_TOKEN=your_bot_token_here
APPLICATION_ID=your_application_id_here
```

### 4. Prepare data files

Place the following CSV files in the **project root** (same level as `bot.py`).  
All CSVs use **semicolon (`;`)** as delimiter and include a header row.

#### `drops.csv`
```
nombre;localizacion;cantidad;peso;precio;sustancia
Piel de lobo;Lobos;2d6;0.5;15;
Raíz de mandrágora;Bosque oscuro;1d4;0.1;30;Rebis
```

| Column | Description |
|---|---|
| `nombre` | Item name |
| `localizacion` | Enemy or location name (use `Comprado` for shop items) |
| `cantidad` | Fixed number or dice expression (`2d6`, `1d4/2`) |
| `peso` | Unit weight |
| `precio` | Unit price in crowns |
| `sustancia` | Alchemy substance produced (optional) |

#### `runas.csv`
```
nombre;peso;precio
Runa de fuego;0.1;50
```

#### `Artesania.csv`
```
nombre;tiempo;componentes;inversion;precio
Espada de acero;8;Lingote de acero:2/Cuero:1;100;350
```

`componentes` format: `ComponentName:qty/ComponentName:qty`

#### `Alquimia.csv`
```
nombre;tiempo;sustancias;precio
Golondrina;1;Rebis:1/Vermis:2;80
```

`sustancias` format: `SubstanceName:qty/SubstanceName:qty`

### 5. Run the bot

```bash
python bot.py
```

---

## 🤖 Commands

### 🎯 Drops & Exploration

| Command | Description |
|---|---|
| `/drops enemigos:"Lobos:2, Comprado"` | Roll loot for one or more enemies with optional multipliers |
| `/enemigos` | List all registered enemies and locations |
| `/componente componente:"Piel" multiplicador:3` | Roll dice for a specific component |
| `/sustancia sustancia:"Rebis"` | Find all items that yield a given alchemy substance |

**Drop format:** `Enemy:multiplier` — multiplier is optional (defaults to 1).  
**Special location:** `Comprado` shows unit weight and price without rolling.

---

### 🛠️ Crafting

```
/artesania [archivo: file.tsv] [componentes: "Piel de vaca: 2, Hierba: 5"]
```

Checks which crafting recipes you can make with your current inventory.  
Accepts either a TSV export from the **EQUIPO** spreadsheet tab or a manual component list.

---

### 🧪 Alchemy

```
/alquimia [archivo: file.tsv] [componentes: "Caparazón: 3, Sangre: 1"]
```

Converts your ingredients into their substances, then shows which alchemy recipes you can brew.

---

### 📜 Recipes

| Command | Description |
|---|---|
| `/recetas nombre:"espada"` | Search recipes by partial name (crafting + alchemy) |
| `/receta nombre:"Espada de acero"` | Show full details of a specific recipe |

---

### ❓ Help

```
/ayuda
```

Displays the full command reference with examples.

---

## 📤 TSV Inventory Format

The TSV import is designed for a Google Sheets inventory template.

- Export the **EQUIPO** tab as TSV (`File → Download → TSV`)
- The bot reads rows **from line 45 onward**
- Columns **S–X** (indices 18–23) are joined to form the item name
- Column **Y** (index 24) is the quantity

---

## 🔢 Dice Notation

| Notation | Meaning |
|---|---|
| `3d6` | Roll 3 six-sided dice |
| `2d8` | Roll 2 eight-sided dice |
| `4d6/2` | Roll 4d6, divide total by 2 (minimum 1) |
| `5` | Fixed quantity |

All quantities are multiplied by the enemy's **multiplier** before rolling.

---

## 🧩 Adding New Commands

1. Create a new file in `commands/` (e.g. `commands/myfeature.py`)
2. Define a `register(tree, calculator)` function inside it
3. Import and call it in `bot.py` inside `setup_hook`

```python
# commands/myfeature.py
def register(tree, calculator):
    @tree.command(name="mycommand", description="Does something cool.")
    async def my_slash(interaction):
        ...
```

```python
# bot.py — inside setup_hook
import commands.myfeature as myfeature_cmds
myfeature_cmds.register(self.tree, self.calculator)
```

---

## 📦 Dependencies

```
discord.py>=2.3.0
python-dotenv>=1.0.0
```

Install with:
```bash
pip install discord.py python-dotenv
```

---

## 📄 License

MIT — do whatever you want, just don't blame us if the Nekkers still kill you.

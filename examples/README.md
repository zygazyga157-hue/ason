# CLI Examples

This directory contains example programs demonstrating the Ancient Science of Numbers library.

## CLI Example (`cli_example.py`)

A command-line interface program that demonstrates various features of the library using CLI flags.

### Usage

```bash
python examples/cli_example.py [OPTIONS]
```

### Options

#### Main Actions

- `--name NAME` - Analyze a name
- `--birth DAY [MONTH] [YEAR]` - Analyze birth date
- `--full NAME --birth DAY [MONTH] [YEAR]` - Full analysis combining name and birth
- `--letter LETTER` - Get information about a specific letter
- `--cycles NAME` - Show cycle information for a name
- `--harmony NUM1 [NUM2]` - Check harmony between numbers

#### Additional Options

- `--age AGE` - Age for cycle calculation (used with --cycles)
- `--no-master` - Do not preserve master numbers (11, 22, 33)
- `--reduce NUMBER` - Reduce a number to single digit
- `--letter-value LETTER` - Get numerical value of a letter

### Examples

#### Analyze a Name

```bash
python examples/cli_example.py --name "John Doe"
```

Output includes:
- Name number
- Cornerstone, Keystone, Capstone
- Harmony group
- Color and keynote
- All cycles

#### Analyze Birth Date

```bash
# Day only
python examples/cli_example.py --birth 15

# Day and month
python examples/cli_example.py --birth 15 8

# Full date
python examples/cli_example.py --birth 15 8 1990
```

#### Full Analysis

```bash
python examples/cli_example.py --full "John Doe" --birth 15 8 1990
```

This combines name and birth analysis and shows:
- Complete name analysis
- Complete birth analysis
- Harmony check between name and birth numbers
- Recommendations

#### Letter Information

```bash
python examples/cli_example.py --letter A
```

Shows:
- Numerical value
- Harmony group
- Whether it's a Living Letter
- Characteristics
- Color and keynote

#### Cycle Analysis

```bash
# All cycles
python examples/cli_example.py --cycles "John Doe"

# Current cycle at specific age
python examples/cli_example.py --cycles "John Doe" --age 25
```

#### Harmony Check

```bash
# Single number harmony info
python examples/cli_example.py --harmony 5

# Check if two numbers are in harmony
python examples/cli_example.py --harmony 5 7
```

#### Utility Functions

```bash
# Reduce a number
python examples/cli_example.py --reduce 38

# Get letter value
python examples/cli_example.py --letter-value J
```

### Example Output

```bash
$ python examples/cli_example.py --full "Napoleon Bonaparte" --birth 15 8 1769

============================================================
NAME ANALYSIS: Napoleon Bonaparte
============================================================
Name Number: 2
...
```

### Notes

- All letter inputs are case-insensitive
- Master numbers (11, 22, 33) are preserved by default unless `--no-master` is used
- The `--full` option requires both `--full NAME` and `--birth` to be specified

## WebGL Pattern Recognition Demo (`webgl_pattern_system/`)

A production-style dashboard demo that uses the library as a numeric engine and maps
analysis outputs into a live WebGL visualization and a Nine-Point Circle pattern system.

Theme direction:
- Ancient ceremonial dashboard style with freemasonry-inspired geometry
- User-first wording and workflow (`Analyze My Pattern`)
- Nine-Point Circle model as the main pattern capture interface
- Nine-Point Circle node order starts with `9` at the top, then `1..8` clockwise
- Card-based core numbers and downloadable personal artifacts (PDF + GIF)

### Run

```bash
python examples/webgl_pattern_system/server.py
```

Open:

```text
http://127.0.0.1:8765
```

PWA assets:
- Icons and manifest are served from `examples/webgl_pattern_system/icons/`
- Service worker entry is `examples/webgl_pattern_system/sw.js`

### API Endpoints

- `GET /api/case-studies` - preloaded case studies (GW, JA, JM, ZZ) with full analysis payloads
- `GET /api/case-studies` also returns dashboard theme metadata
- `GET /api/analyze?name=...&day=...&month=...&year=...` - custom analysis output for the UI
- `GET /api/report?name=...&day=...&month=...&year=...` - downloadable personalized PDF report (formatted to mirror case-study TXT output style)
- `GET /api/visualization-gif?name=...&day=...&month=...&year=...` - server-generated animated WebGL float-field GIF visualization
- `POST /api/visualization-gif-capture` - GIF export built from captured frames of the live `#patternCanvas` WebGL view (used by the UI with progress feedback: capture -> upload -> processing -> download)
- `GET /api/original-book-pdf` - serves the floating "Original Book PDF" button artifact when configured
- UI capture quality selector: `Fast`, `Balanced`, `High` controls frame count and max resolution to manage payload size and render time
- If capture POST is not available on a stale server process (`501 Unsupported method`), the UI automatically falls back to `GET /api/visualization-gif`
- Original book PDF configuration: set env var `ASON_BOOK_PDF_PATH` or place `examples/webgl_pattern_system/assets/ancient-science-of-numbers-original.pdf`
- Service worker caches app shell and icons for offline resilience while keeping heavy artifact endpoints network-only

# Pennsylvania Fishing Regulations Tools

Tools for working with Pennsylvania fishing regulations, including water body lookups and structured regulation data.

## Setup

### Prerequisites

- Python 3.8 or higher
- [uv](https://github.com/astral-sh/uv) package manager

### Installing uv

If you don't have uv installed:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Virtual Environment Setup

#### Option 1: Activate the virtual environment

```bash
# Sync dependencies and create .venv (if not already created)
uv sync

# Activate the virtual environment
source .venv/bin/activate

# Now you can run scripts directly
python get_waterbody_name.py 41.339205 -75.038762

# Deactivate when done
deactivate
```

#### Option 2: Use uv run (no activation needed)

```bash
# Run scripts directly with uv
uv run python get_waterbody_name.py 41.339205 -75.038762
```

## Scripts

### get_waterbody_name.py

Look up water body names from GPS coordinates using OpenStreetMap data.

**Features:**
- Searches for nearby water bodies using Overpass API
- Falls back to reverse geocoding with Nominatim API
- Configurable search radius
- JSON export option

**Usage:**

```bash
# Basic usage
python get_waterbody_name.py <latitude> <longitude>

# With custom search radius (in meters)
python get_waterbody_name.py <latitude> <longitude> --radius 500

# Save detailed JSON output
python get_waterbody_name.py <latitude> <longitude> --json
```

**Examples:**

```bash
# Find McConnell Pond
python get_waterbody_name.py 41.339205 -75.038762

# Search wider area (500m radius)
python get_waterbody_name.py 41.339205 -75.038762 --radius 500

# Save full results to waterbody_result.json
python get_waterbody_name.py 41.339205 -75.038762 --json
```

**Output:**

```
Looking up water body at coordinates: 41.339205, -75.038762
Searching within 200m radius...

Searching for nearby water bodies...

Found 1 nearby water body/bodies:
  1. McConnell Pond (water)

Reverse geocoding...

Location: 41.339205, -75.038762
------------------------------------------------------------
Water Body: Hemlock Farms
Type: hamlet

Full Location: Hemlock Farms, Blooming Grove Township, Pike County, Pennsylvania, 18425, United States of America
```

## File Structure

```
fish/
├── README.md                          # This file
├── pyproject.toml                     # Python project dependencies
├── .venv/                             # Virtual environment (created by uv sync)
├── get_waterbody_name.py              # Water body lookup script
├── waterbody_result.json              # JSON output (created with --json flag)
└── mcps/
    └── regulations/
        ├── summarybook.pdf            # 2025 PA Fishing Summary (source PDF)
        └── pa-inland-waterways-regulations.txt  # Parsed regulations
```

## Regulations Data

### pa-inland-waterways-regulations.txt

Comprehensive text file containing all Pennsylvania inland waterways fishing regulations, including:

- **Species Regulations**: Seasons, size limits, creel limits for all fish species
- **Regional Information**: Regulations for all 6 PFBC regions
- **Special Regulation Areas**: Big Bass Program, Delayed Harvest, Trophy Trout, Catch and Release areas
- **Fish Consumption Advisories**: Organized by drainage basin with contaminant information
- **Water Body Specific Rules**: Lake Erie, Delaware River, Pymatuning, Conowingo
- **General Regulations**: Tackle, bait, unlawful acts, licenses

The data is structured to be easily searchable by:
- Species name
- Water body name
- Region
- Drainage basin
- Regulation type

## Data Sources

- **Regulations**: Pennsylvania Fish & Boat Commission 2025 Fishing Summary
- **Water Bodies**: OpenStreetMap via Nominatim and Overpass APIs

## Example MCPs
For Claude Desktop, add the following to your claude_desktop_config.json:
```
{
    "mcpServers": {
      "fish-regulations": {
        "command": "<FULL PATH TO UV>",
        "args": [
          "--directory",
          "<FULL PATH TO REPO>/mcps",
          "run",
          "regulations-resources.py"
        ]
    }
  }
}
```

## Dependencies

Dependencies are managed in `pyproject.toml`:

- `requests` - HTTP library for API calls

Install with:
```bash
uv sync
```

## License

This project uses data from:
- Pennsylvania Fish & Boat Commission (public regulations)
- OpenStreetMap (ODbL license)


## TODOs

* Write validation set/test cases to verify questions and answers
  - consumption warnings 
  - creel limit
  - seasons to keep
  - seasons to catch
  - what fish are in this body of water
  - what fish are near me
  - citations (what page, with link)

* Make front-end chat bot
  - add suggested replies to bot (where can I fish today? how many <fish> can I keep during the current season?)

* Experimentation with tools to make MCP more efficient
  - full text is ineffient, we can use it as baseline
  - run a search tool to feed in A lines after and B lines before
  - index the data into a data structure and return the object
  - chunk the full pdf document text and add embeddings to it, then search question embedded vs chunks in DB

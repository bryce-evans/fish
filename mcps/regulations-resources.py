from typing import Any
import json
from pathlib import Path
from mcp.server.fastmcp import FastMCP

# Initialize FastMCP server
mcp = FastMCP("fish-regulations")

# Get the data directory path
DATA_DIR = Path(__file__).parent.parent / "data"

def load_json_file(filename: str) -> dict[str, Any] | None:
    """Load a JSON file from the data directory."""
    filepath = DATA_DIR / filename
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None

def load_text_file(filename: str) -> str | None:
    """Load a text file from the data directory."""
    filepath = DATA_DIR / filename
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return f.read()
    except Exception:
        return None

# Main data file resources with more descriptive URIs and names
@mcp.resource(
    uri="regulations://fish-info",
    name="Fish Information Database",
    description="Complete database of Pennsylvania fish species with regulations, seasons, size limits, daily limits, and consumption advisories"
)
async def fish_info() -> str:
    """Complete fish information database in JSON format."""
    data = load_json_file("fish-info.json")
    if not data:
        return "Unable to load fish-info.json"
    return json.dumps(data, indent=2)

@mcp.resource(
    uri="regulations://waterways",
    name="Pennsylvania Waterways List",
    description="Complete list of all Pennsylvania waterways including rivers, lakes, and tributaries"
)
async def waterways_list() -> str:
    """Complete list of Pennsylvania waterways."""
    text = load_text_file("pa-waterways.txt")
    if not text:
        return "Unable to load pa-waterways.txt"
    return text

@mcp.resource(
    uri="regulations://regulations-text",
    name="Pennsylvania Fishing Regulations",
    description="Complete official Pennsylvania inland waterways fishing regulations document with all legal requirements, seasons, and restrictions"
)
async def regulations_text() -> str:
    """Complete Pennsylvania inland waterways regulations document."""
    text = load_text_file("pa-inland-waterways-regulations.txt")
    if not text:
        return "Unable to load pa-inland-waterways-regulations.txt"
    return text

@mcp.resource(
    uri="regulations://waterbody-info",
    name="Waterbody Location Information",
    description="Geocoding and location data for waterbodies including coordinates and address information"
)
async def waterbody_info() -> str:
    """Waterbody geocoding and location information."""
    data = load_json_file("waterbody_result.json")
    if not data:
        return "Unable to load waterbody_result.json"
    return json.dumps(data, indent=2)

@mcp.resource(
    uri="regulations://fish-species-list",
    name="Fish Species List",
    description="Categorized list of all fish species found in Pennsylvania waters"
)
async def fish_species_list() -> str:
    """List of all fish species by category."""
    text = load_text_file("pa-fish.txt")
    if not text:
        return "Unable to load pa-fish.txt"
    return text

def main():
    # Initialize and run the server
    mcp.run(transport='stdio')

if __name__ == "__main__":
    main()

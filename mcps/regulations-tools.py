from typing import Any
import json
import os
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

@mcp.tool()
async def get_fish_species(category: str | None = None) -> str:
    """Get list of fish species, optionally filtered by category.

    Args:
        category: Optional category to filter by (e.g., "Trout", "Bass", "Panfish")
    """
    data = load_json_file("fish-info.json")
    if not data or "fish_species" not in data:
        return "Unable to load fish species data."

    species_list = data["fish_species"]
    
    if category:
        # Filter by category (case-insensitive)
        filtered = [s for s in species_list if s.get("category", "").lower() == category.lower()]
        if not filtered:
            return f"No species found in category '{category}'."
        species_list = filtered

    result = []
    for species in species_list:
        result.append(f"- {species['species']} ({species.get('category', 'Unknown')})")
    
    return "\n".join(result) if result else "No species found."

@mcp.tool()
async def get_species_regulations(species: str, waterway: str | None = None) -> str:
    """Get fishing regulations for a specific fish species.

    Args:
        species: Name of the fish species (e.g., "Brook Trout", "Largemouth Bass")
        waterway: Optional waterway to filter by (e.g., "commonwealth_inland_waters", "lake_erie", "delaware_river")
    """
    data = load_json_file("fish-info.json")
    if not data or "fish_species" not in data:
        return "Unable to load fish species data."

    # Find the species (case-insensitive partial match)
    species_lower = species.lower()
    matching_species = [
        s for s in data["fish_species"]
        if species_lower in s["species"].lower() or s["species"].lower() in species_lower
    ]

    if not matching_species:
        return f"Species '{species}' not found."

    result = []
    for fish in matching_species:
        result.append(f"\n{'='*60}")
        result.append(f"Species: {fish['species']}")
        result.append(f"Category: {fish.get('category', 'Unknown')}")
        result.append(f"{'='*60}\n")

        regulations = fish.get("regulations_by_waterway", {})
        
        if waterway:
            # Filter by specific waterway
            waterway_lower = waterway.lower().replace(" ", "_")
            matching_waterways = {
                k: v for k, v in regulations.items()
                if waterway_lower in k.lower() or k.lower() in waterway_lower
            }
            if not matching_waterways:
                result.append(f"No regulations found for waterway '{waterway}'.\n")
            else:
                regulations = matching_waterways

        for waterway_name, regs in regulations.items():
            result.append(f"\nWaterway: {waterway_name.replace('_', ' ').title()}")
            result.append(f"  Season: {regs.get('season', 'N/A')}")
            result.append(f"  Minimum Size: {regs.get('minimum_size', 'N/A')}")
            if regs.get('maximum_size'):
                result.append(f"  Maximum Size: {regs.get('maximum_size', 'N/A')}")
            result.append(f"  Daily Limit: {regs.get('daily_limit', 'N/A')}")
            if regs.get('special_notes'):
                result.append(f"  Special Notes: {regs.get('special_notes')}")

        # Add advisories if any
        advisories = fish.get("advisories", [])
        if advisories:
            result.append(f"\nConsumption Advisories:")
            for advisory in advisories:
                result.append(f"  - {advisory.get('waterbody', 'Unknown')}: {advisory.get('restriction', 'N/A')} ({advisory.get('contaminant', 'Unknown')})")

    return "\n".join(result)

@mcp.tool()
async def get_waterway_regulations(waterway: str) -> str:
    """Get all fishing regulations for a specific waterway.

    Args:
        waterway: Name of the waterway (e.g., "lake_erie", "delaware_river", "commonwealth_inland_waters")
    """
    data = load_json_file("fish-info.json")
    if not data or "fish_species" not in data:
        return "Unable to load fish species data."

    waterway_lower = waterway.lower().replace(" ", "_")
    result = []
    result.append(f"Regulations for: {waterway.replace('_', ' ').title()}\n")
    result.append("="*60)

    found_any = False
    for species in data["fish_species"]:
        regulations = species.get("regulations_by_waterway", {})
        
        # Find matching waterways (case-insensitive partial match)
        matching_waterways = {
            k: v for k, v in regulations.items()
            if waterway_lower in k.lower() or k.lower() in waterway_lower
        }

        if matching_waterways:
            found_any = True
            for waterway_name, regs in matching_waterways.items():
                result.append(f"\n{species['species']} ({species.get('category', 'Unknown')})")
                result.append(f"  Season: {regs.get('season', 'N/A')}")
                result.append(f"  Minimum Size: {regs.get('minimum_size', 'N/A')}")
                if regs.get('maximum_size'):
                    result.append(f"  Maximum Size: {regs.get('maximum_size', 'N/A')}")
                result.append(f"  Daily Limit: {regs.get('daily_limit', 'N/A')}")
                if regs.get('special_notes'):
                    result.append(f"  Special Notes: {regs.get('special_notes')}")

    if not found_any:
        return f"No regulations found for waterway '{waterway}'."

    return "\n".join(result)

@mcp.tool()
async def get_consumption_advisories(waterbody: str | None = None, species: str | None = None) -> str:
    """Get fish consumption advisories, optionally filtered by waterbody or species.

    Args:
        waterbody: Optional waterbody name to filter by
        species: Optional species name to filter by
    """
    data = load_json_file("fish-info.json")
    if not data or "fish_species" not in data:
        return "Unable to load fish species data."

    result = []
    result.append("Fish Consumption Advisories")
    result.append("="*60)

    found_any = False
    for fish in data["fish_species"]:
        advisories = fish.get("advisories", [])
        
        if not advisories:
            continue

        # Filter by species if provided
        if species and species.lower() not in fish["species"].lower():
            continue

        for advisory in advisories:
            # Filter by waterbody if provided
            if waterbody and waterbody.lower() not in advisory.get("waterbody", "").lower():
                continue

            found_any = True
            result.append(f"\n{fish['species']}")
            result.append(f"  Waterbody: {advisory.get('waterbody', 'Unknown')}")
            result.append(f"  Restriction: {advisory.get('restriction', 'N/A')}")
            result.append(f"  Contaminant: {advisory.get('contaminant', 'Unknown')}")

    if not found_any:
        filter_msg = []
        if waterbody:
            filter_msg.append(f"waterbody '{waterbody}'")
        if species:
            filter_msg.append(f"species '{species}'")
        if filter_msg:
            return f"No advisories found for {', '.join(filter_msg)}."
        return "No consumption advisories found."

    return "\n".join(result)

@mcp.tool()
async def search_waterways(query: str) -> str:
    """Search for waterways by name.

    Args:
        query: Search term to find in waterway names
    """
    text = load_text_file("pa-waterways.txt")
    if not text:
        return "Unable to load waterways data."

    query_lower = query.lower()
    lines = text.split("\n")
    result = []
    current_section = None
    found_any = False

    for line in lines:
        line_stripped = line.strip()
        
        # Check if this is a section header
        if line_stripped and not line_stripped.startswith("-") and line_stripped.isupper():
            current_section = line_stripped
            continue

        # Check if this line matches the query
        if query_lower in line.lower():
            found_any = True
            if current_section:
                result.append(f"{current_section}: {line_stripped}")
            else:
                result.append(line_stripped)

    if not found_any:
        return f"No waterways found matching '{query}'."

    return "\n".join(result) if result else f"No waterways found matching '{query}'."

@mcp.tool()
async def search_regulations_text(query: str, max_results: int = 20) -> str:
    """Search the regulations text document for a specific query.

    Args:
        query: Search term to find in regulations text
        max_results: Maximum number of matching lines to return (default: 20)
    """
    text = load_text_file("pa-inland-waterways-regulations.txt")
    if not text:
        return "Unable to load regulations text."

    query_lower = query.lower()
    lines = text.split("\n")
    result = []
    result.append(f"Search results for: '{query}'")
    result.append("="*60)

    count = 0
    for i, line in enumerate(lines):
        if query_lower in line.lower():
            count += 1
            if count > max_results:
                result.append(f"\n... (showing first {max_results} results, more available)")
                break
            
            # Include some context (previous and next line if available)
            context_lines = []
            if i > 0:
                context_lines.append(f"  {lines[i-1].strip()}")
            context_lines.append(f"> {line.strip()}")
            if i < len(lines) - 1:
                context_lines.append(f"  {lines[i+1].strip()}")
            
            result.append("\n".join(context_lines))
            result.append("")

    if count == 0:
        return f"No results found for '{query}'."

    return "\n".join(result)

@mcp.tool()
async def get_waterbody_info() -> str:
    """Get information about a waterbody from the geocoding data."""
    data = load_json_file("waterbody_result.json")
    if not data:
        return "Unable to load waterbody data."

    result = []
    result.append("Waterbody Information")
    result.append("="*60)
    
    if "waterbody_name" in data:
        result.append(f"Name: {data['waterbody_name']}")
    if "waterbody_type" in data:
        result.append(f"Type: {data['waterbody_type']}")
    if "display_name" in data:
        result.append(f"Display Name: {data['display_name']}")
    if "lat" in data and "lon" in data:
        result.append(f"Location: {data['lat']}, {data['lon']}")
    
    if "raw_response" in data:
        raw = data["raw_response"]
        if "address" in raw:
            result.append("\nAddress:")
            addr = raw["address"]
            for key, value in addr.items():
                result.append(f"  {key.replace('_', ' ').title()}: {value}")

    return "\n".join(result)

def main():
    # Initialize and run the server
    mcp.run(transport='stdio')

if __name__ == "__main__":
    main()

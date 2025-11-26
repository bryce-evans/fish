#!/usr/bin/env python3
"""
Get water body name from latitude/longitude coordinates using OpenStreetMap APIs.

This script uses both Nominatim (reverse geocoding) and Overpass API (nearby search)
to find water bodies.

Usage:
    python get_waterbody_name.py <latitude> <longitude> [--json] [--radius METERS]

Example:
    python get_waterbody_name.py 41.339205 -75.038762
    python get_waterbody_name.py 41.339205 -75.038762 --radius 500
"""

import requests
import sys
import json
import time
import argparse


def get_nearby_waterbodies(lat, lon, radius=200, user_agent="FishingRegulationsApp/1.0"):
    """
    Search for nearby water bodies using Overpass API.

    Args:
        lat (float): Latitude
        lon (float): Longitude
        radius (int): Search radius in meters (default 200)
        user_agent (str): User agent string

    Returns:
        list: List of nearby water bodies
    """
    url = "https://overpass-api.de/api/interpreter"

    # Overpass QL query to find water features near the point
    query = f"""
    [out:json][timeout:25];
    (
      node["natural"="water"](around:{radius},{lat},{lon});
      way["natural"="water"](around:{radius},{lat},{lon});
      relation["natural"="water"](around:{radius},{lat},{lon});
      node["water"](around:{radius},{lat},{lon});
      way["water"](around:{radius},{lat},{lon});
      relation["water"](around:{radius},{lat},{lon});
    );
    out body;
    >;
    out skel qt;
    """

    headers = {'User-Agent': user_agent}

    try:
        response = requests.post(url, data={'data': query}, headers=headers, timeout=30)
        response.raise_for_status()
        data = response.json()

        waterbodies = []
        for element in data.get('elements', []):
            if 'tags' in element and 'name' in element['tags']:
                waterbodies.append({
                    'name': element['tags']['name'],
                    'type': element['tags'].get('water', element['tags'].get('natural', 'unknown')),
                    'osm_type': element['type'],
                    'osm_id': element['id'],
                    'tags': element['tags']
                })

        return waterbodies

    except requests.exceptions.RequestException as e:
        print(f"Error querying Overpass API: {e}", file=sys.stderr)
        return []


def get_waterbody_name(lat, lon, user_agent="FishingRegulationsApp/1.0"):
    """
    Get the name of a water body at the given coordinates using Nominatim reverse geocoding.

    Args:
        lat (float): Latitude
        lon (float): Longitude
        user_agent (str): User agent string for the API request

    Returns:
        dict: Dictionary containing water body information, or None if not found
    """
    url = "https://nominatim.openstreetmap.org/reverse"
    headers = {
        'User-Agent': user_agent
    }

    # Try multiple zoom levels to find water body
    # Lower zoom = less detail, more likely to get the water body instead of features on it
    zoom_levels = [14, 16, 18]
    results = []

    try:
        for zoom in zoom_levels:
            params = {
                'format': 'json',
                'lat': lat,
                'lon': lon,
                'zoom': zoom,
                'addressdetails': 1,
                'extratags': 1,
                'namedetails': 1
            }

            # Nominatim requires 1 second between requests
            time.sleep(1)

            response = requests.get(url, params=params, headers=headers, timeout=10)
            response.raise_for_status()

            data = response.json()
            results.append({'zoom': zoom, 'data': data})

        # Try to find the best water body result by checking all zoom levels
        # Prioritize results that have water body information
        best_result = None
        best_data = None

        for result_data in results:
            data = result_data['data']
            zoom = result_data['zoom']

            # Check if this result has water body information
            has_waterbody = False

            if 'address' in data:
                address = data['address']
                for key in ['water', 'lake', 'river', 'stream', 'reservoir', 'pond', 'creek']:
                    if key in address:
                        has_waterbody = True
                        break

            # Prefer results with water body info, and lower zoom (less detail) when available
            if has_waterbody and (best_result is None or zoom < best_result['zoom']):
                best_result = result_data
                best_data = data

        # If no water body found, use the lowest zoom result
        if best_data is None:
            best_result = results[0]
            best_data = best_result['data']

        # Extract water body information
        result = {
            'lat': lat,
            'lon': lon,
            'zoom_used': best_result['zoom'],
            'raw_response': best_data,
            'all_results': results
        }

        # Try to find water body name in various fields
        if 'address' in best_data:
            address = best_data['address']

            # Check for water-specific fields
            for key in ['water', 'lake', 'river', 'stream', 'reservoir', 'pond', 'creek']:
                if key in address:
                    result['waterbody_name'] = address[key]
                    result['waterbody_type'] = key
                    break

        # Check name field
        if 'name' in best_data and 'waterbody_name' not in result:
            result['waterbody_name'] = best_data['name']
            result['waterbody_type'] = best_data.get('type', 'unknown')

        # Check display name
        result['display_name'] = best_data.get('display_name', 'No location found')

        # Check extra tags for natural features
        if 'extratags' in best_data and best_data['extratags']:
            if 'natural' in best_data['extratags']:
                result['natural_feature'] = best_data['extratags']['natural']
            if 'water' in best_data['extratags']:
                result['water_type'] = best_data['extratags']['water']

        return result

    except requests.exceptions.RequestException as e:
        print(f"Error making request: {e}", file=sys.stderr)
        return None
    except json.JSONDecodeError as e:
        print(f"Error parsing response: {e}", file=sys.stderr)
        return None


def format_result(result):
    """Format the result for display."""
    if not result:
        return "No result found"

    output = []
    output.append(f"\nLocation: {result['lat']}, {result['lon']}")
    output.append("-" * 60)

    if 'waterbody_name' in result:
        output.append(f"Water Body: {result['waterbody_name']}")
        output.append(f"Type: {result['waterbody_type']}")
    else:
        output.append("Water Body: Not identified as a water body")

    if 'natural_feature' in result:
        output.append(f"Natural Feature: {result['natural_feature']}")

    if 'water_type' in result:
        output.append(f"Water Type: {result['water_type']}")

    output.append(f"\nFull Location: {result['display_name']}")

    return "\n".join(output)


def main():
    parser = argparse.ArgumentParser(
        description='Get water body name from coordinates using OpenStreetMap',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python get_waterbody_name.py 41.339205 -75.038762
  python get_waterbody_name.py 41.339205 -75.038762 --json
  python get_waterbody_name.py 41.339205 -75.038762 --radius 500
        """
    )

    parser.add_argument('latitude', type=float, help='Latitude (-90 to 90)')
    parser.add_argument('longitude', type=float, help='Longitude (-180 to 180)')
    parser.add_argument('--json', action='store_true', help='Save full JSON response to file')
    parser.add_argument('--radius', type=int, default=200,
                       help='Search radius in meters for nearby search (default: 200)')

    args = parser.parse_args()

    # Validate coordinates
    if not (-90 <= args.latitude <= 90):
        print("Error: Latitude must be between -90 and 90")
        sys.exit(1)

    if not (-180 <= args.longitude <= 180):
        print("Error: Longitude must be between -180 and 180")
        sys.exit(1)

    print(f"Looking up water body at coordinates: {args.latitude}, {args.longitude}")
    print(f"Searching within {args.radius}m radius...\n")

    # Try Overpass API first for nearby water bodies
    print("Searching for nearby water bodies...")
    nearby = get_nearby_waterbodies(args.latitude, args.longitude, args.radius)

    if nearby:
        print(f"\nFound {len(nearby)} nearby water body/bodies:")
        for i, wb in enumerate(nearby, 1):
            print(f"  {i}. {wb['name']} ({wb['type']})")

    # Also try reverse geocoding
    print("\nReverse geocoding...")
    result = get_waterbody_name(args.latitude, args.longitude)

    if result:
        print(format_result(result))

        # Combine results
        combined = {
            'coordinates': {'lat': args.latitude, 'lon': args.longitude},
            'nearby_waterbodies': nearby,
            'reverse_geocoding': result
        }

        # Optionally save full JSON response
        if args.json:
            with open('waterbody_result.json', 'w') as f:
                json.dump(combined, f, indent=2)
            print("\nFull JSON response saved to waterbody_result.json")
    else:
        print("Failed to retrieve reverse geocoding information")

        if nearby:
            print(f"\nBest guess: {nearby[0]['name']}")
        else:
            sys.exit(1)


if __name__ == "__main__":
    main()

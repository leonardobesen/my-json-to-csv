#!/usr/bin/env python3
"""JSON to CSV Converter

This script converts nested JSON data into CSV format with flexible configuration:
1. Specify any path to the list of objects in your JSON
2. Select which fields to extract using dot notation
3. Handle nested objects and arrays

Examples:
    # Basic usage:
    python json_to_csv.py input.json output.csv --path data.nodes --fields "id,name,type"
    
    # Nested fields:
    python json_to_csv.py input.json output.csv --path data.clusters.edges --fields "id,name,cluster.name"
"""
import json
import csv
import sys
import argparse
from typing import List, Dict, Any

def get_nested_value(obj: Dict, path: str, default: Any = "") -> Any:
    """
    Get a value from a nested dictionary using dot notation.
    
    Args:
        obj: Dictionary to search in
        path: Dot-separated path (e.g., 'cluster.name' or 'metadata.created')
        default: Value to return if path doesn't exist
    """
    try:
        parts = path.split('.')
        current = obj
        for part in parts:
            if isinstance(current, dict):
                current = current.get(part, default)
            else:
                return default
        return current if current is not None else default
    except:
        return default

def get_data_list(data: Dict, path: str) -> List:
    """
    Get list of objects from JSON data using specified path.
    
    Args:
        data: Loaded JSON data
        path: Dot-separated path to list (e.g., 'data.nodes' or 'data.edges')
    """
    if not path:
        return []
        
    current = data
    for part in path.split('.'):
        if isinstance(current, dict):
            current = current.get(part, {})
        elif isinstance(current, list) and part.isdigit():
            idx = int(part)
            current = current[idx] if idx < len(current) else {}
        else:
            return []
            
    return current if isinstance(current, list) else []

def write_dict_to_csv(data: List[Dict], output_file: str, fields: List[str], delimiter: str = ','):
    """
    Write data to CSV with specified fields.
    
    Args:
        data: List of dictionaries to write
        output_file: Output CSV file path
        fields: List of field paths to extract
        delimiter: CSV delimiter character
    """
    if not data:
        print("Warning: No data to write to CSV")
        return
        
    try:
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f, delimiter=delimiter)
            # Write headers
            writer.writerow(fields)
            # Write data rows
            for item in data:
                row = [get_nested_value(item, field) for field in fields]
                writer.writerow(row)
        print(f"Successfully wrote {len(data)} rows to {output_file}")
    except IOError as e:
        print(f"Error writing to CSV file: {e}", file=sys.stderr)
        sys.exit(1)

def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Convert JSON data to CSV with flexible path and field selection",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument('input', help='Input JSON file')
    parser.add_argument('output', help='Output CSV file')
    parser.add_argument(
        '--path',
        required=True,
        help='Dot-separated path to the list of objects (e.g., "data.clusters.nodes")'
    )
    parser.add_argument(
        '--fields',
        required=True,
        help='Comma-separated list of fields to extract (supports dot notation, e.g. "cluster.name")'
    )
    parser.add_argument(
        '--delimiter',
        default=',',
        help='CSV delimiter character (default: comma)'
    )

    args = parser.parse_args(argv)

    try:
        # Load JSON data
        with open(args.input, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        print(f"Error reading JSON file: {e}", file=sys.stderr)
        sys.exit(1)
    except IOError as e:
        print(f"Error opening input file: {e}", file=sys.stderr)
        sys.exit(1)

    # Get list of objects at specified path
    data_list = get_data_list(data, args.path)
    if not data_list:
        print(f"Warning: No data found at path '{args.path}'", file=sys.stderr)
        sys.exit(1)

    # Parse fields
    fields = [f.strip() for f in args.fields.split(',') if f.strip()]
    if not fields:
        print("Error: No fields specified", file=sys.stderr)
        sys.exit(1)

    # Write to CSV
    write_dict_to_csv(data_list, args.output, fields, args.delimiter)

if __name__ == "__main__":
    main()

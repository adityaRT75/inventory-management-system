"""Data export utilities"""
import csv
import io
from typing import List, Dict
from datetime import datetime


def export_to_csv(data: List[Dict], filename: str = "export.csv") -> bytes:
    """Export data to CSV format"""
    if not data:
        return b""
    
    output = io.StringIO()
    
    # Get all unique keys from all dictionaries
    fieldnames = set()
    for row in data:
        fieldnames.update(row.keys())
    
    fieldnames = sorted(list(fieldnames))
    
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(data)
    
    return output.getvalue().encode('utf-8')


def format_datetime_for_export(dt_string: str) -> str:
    """Format datetime string for export"""
    try:
        dt = datetime.fromisoformat(dt_string)
        return dt.strftime('%Y-%m-%d %H:%M:%S')
    except:
        return dt_string

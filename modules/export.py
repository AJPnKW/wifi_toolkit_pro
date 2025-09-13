# ============================================================
# File: export.py
# Version: 0.1.0
# Author: Andrew (AJPnKW)
# Created: 2025-09-13
# Description: Export module for wifi_toolkit_pro
# ============================================================

import json
import csv
import logging

# [1] JSON Export

# [1.1] Export to JSON
# [1.1.1] export_to_json(data, filepath)
def export_to_json(data, filepath):
    """
    Exports data to a JSON file.
    """
    logging.debug(f"Exporting data to JSON at {filepath}")
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=4)

# [2] CSV Export

# [2.1] Export to CSV
# [2.1.1] export_to_csv(data, filepath)
def export_to_csv(data, filepath):
    """
    Exports data to a CSV file.
    """
    logging.debug(f"Exporting data to CSV at {filepath}")
    with open(filepath, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)

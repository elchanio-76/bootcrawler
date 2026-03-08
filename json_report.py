"""
Functions for writing reports in JSON format.
"""

import json


def write_json_report(page_data: dict, filename: str = "report.json"):
    """
    Write a list of page data to a file as JSON.
    Args:
        page_data: A dictionary of page data.
        filename: The name of the file to write the JSON data to.
    """

    if not page_data:
        return

    pages = sorted(page_data.values(), key=lambda p: p["url"])
    with open(filename, "w", encoding="utf-8") as report_file:
        json.dump(pages, report_file, indent=2)

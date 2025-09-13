# ============================================================
# File: workflow.py
# Version: 0.1.0
# Author: Andrew (AJPnKW)
# Created: 2025-09-13
# Description: Workflow logic for wifi_toolkit_pro GUI
# ============================================================

# [0] Imports
import logging
from modules import diagnostics, tuning, export

# [1] Run Workflow

# [1.1] run_workflow(mode)
def run_workflow(mode):
    """
    Executes the workflow based on selected mode.
    """
    logging.debug(f"Workflow started in {mode} mode.")

    # [1.1.1] Diagnostics
    networks = diagnostics.scan_networks()
    results = []
    for net in networks:
        signal = diagnostics.check_signal_strength(net)
        results.append(signal)

    # [1.1.2] Tuning
    for net in networks:
        tuning.optimize_channel(net)
        tuning.adjust_power(net, level="medium")

    # [1.1.3] Export
    export.export_to_json(results, "data/output/diagnostics.json")
    export.export_to_csv(results, "data/output/diagnostics.csv")

    logging.debug("Workflow completed.")

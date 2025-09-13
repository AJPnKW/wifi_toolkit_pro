# ============================================================
# File: utils.py
# Version: 0.1.0
# Author: Andrew (AJPnKW)
# Created: 2025-09-13
# Description: Utility functions for wifi_toolkit_pro
# ============================================================

# [1] Validation Utilities

# [1.1] Validate Network Name
# [1.1.1] validate_network_name(name)
def validate_network_name(name):
    """
    Validates that a network name is lowercase and identifier-safe.
    """
    return name.isidentifier() and name.islower()

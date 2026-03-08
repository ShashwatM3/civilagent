from .code_tables import LIVE_LOADS_KN_M2

def get_live_load(occupancy: str) -> float:
    """Returns the live load for a given occupancy type per ASCE 7-22."""
    if not occupancy:
        return 0.0
    return LIVE_LOADS_KN_M2.get(occupancy, 0.0)

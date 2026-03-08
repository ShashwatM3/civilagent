from .code_tables import LOAD_COMBINATIONS

def calculate_combinations(dead_load: float, live_load: float) -> dict:
    """
    Computes all load combinations given D and L.
    Returns individual results and the governing ULS and SLS.
    """
    results = {}
    governing_uls = 0.0
    governing_sls = 0.0
    
    for combo_key, data in LOAD_COMBINATIONS.items():
        val = data["factors"]["D"] * dead_load + data["factors"]["L"] * live_load
        val = round(val, 2)
        results[combo_key] = val
        
        if data["limit_state"] == "ULS":
            if val > governing_uls:
                governing_uls = val
        elif data["limit_state"] == "SLS":
            if val > governing_sls:
                governing_sls = val
                
    return {
        "combinations": results,
        "governing_uls": governing_uls,
        "governing_sls": governing_sls
    }

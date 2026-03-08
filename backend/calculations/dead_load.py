def calculate_dead_load(buildup_layers: list[dict]) -> float:
    """
    Calculates total dead load from a floor buildup.
    buildup_layers is a list of dicts: { layer, thickness_mm, density_kN_m3, load_kN_m2 }
    """
    total = 0.0
    for layer in buildup_layers:
        t_m = (layer.get("thickness_mm") or 0.0) / 1000.0
        d_kn = layer.get("density_kN_m3") or 0.0
        load = layer.get("load_kN_m2") or 0.0
        total += (t_m * d_kn) + load
    return round(total, 2)

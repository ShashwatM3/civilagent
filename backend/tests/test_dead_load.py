from calculations.dead_load import calculate_dead_load

def test_calculate_dead_load():
    # 250mm concrete 25kN/m³ (0.25 * 25 = 6.25)
    # 75mm screed 22kN/m³ (0.075 * 22 = 1.65)
    # services 0.5 kN/m² direct
    # total = 6.25 + 1.65 + 0.5 = 8.4
    layers = [
        {"layer": "Concrete", "thickness_mm": 250, "density_kN_m3": 25.0, "load_kN_m2": 0.0},
        {"layer": "Screed", "thickness_mm": 75, "density_kN_m3": 22.0, "load_kN_m2": 0.0},
        {"layer": "Services", "thickness_mm": 0, "density_kN_m3": 0.0, "load_kN_m2": 0.5}
    ]
    assert calculate_dead_load(layers) == 8.40
    
def test_calculate_dead_load_empty():
    assert calculate_dead_load([]) == 0.0

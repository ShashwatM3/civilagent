from calculations.combinations import calculate_combinations

def test_calculate_combinations():
    # Dead = 8.4, Live = 2.4
    # ULS-1 = 1.4 * 8.4 = 11.76
    # ULS-2 = 1.2 * 8.4 + 1.6 * 2.4 = 10.08 + 3.84 = 13.92
    # SLS = 1.0 * 8.4 + 1.0 * 2.4 = 10.8
    results = calculate_combinations(8.4, 2.4)
    
    assert results["combinations"]["ULS-1"] == 11.76
    assert results["combinations"]["ULS-2"] == 13.92
    assert results["combinations"]["SLS"] == 10.8
    
    assert results["governing_uls"] == 13.92
    assert results["governing_sls"] == 10.8

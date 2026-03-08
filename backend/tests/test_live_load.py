from calculations.live_load import get_live_load

def test_get_live_load():
    assert get_live_load("office") == 2.40
    assert get_live_load("residential") == 1.92
    assert get_live_load("plant_room") == 7.18
    assert get_live_load("unknown") == 0.0
    assert get_live_load(None) == 0.0

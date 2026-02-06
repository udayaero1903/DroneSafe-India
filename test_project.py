from project import check_zone_safety, validate_coordinates_format, calculate_haversine
from colorama import Fore

def test_check_zone_safety():
    """
    Tests the zone classification logic based on distance.
    """
    # Test Red Zone (< 5km)
    status, color = check_zone_safety(3.0)
    assert status == "RED ZONE"
    assert color == Fore.RED

    # Test Yellow Zone (5km to 12km)
    status, color = check_zone_safety(8.5)
    assert status == "YELLOW ZONE"
    assert color == Fore.YELLOW

    # Test Green Zone (> 12km)
    status, color = check_zone_safety(20.0)
    assert status == "GREEN ZONE"
    assert color == Fore.GREEN

def test_validate_coordinates_format():
    """
    Tests the Regex validation for latitude and longitude inputs.
    """
    # Valid Coordinate Cases
    assert validate_coordinates_format("28.55", "77.10") == True
    assert validate_coordinates_format("-12.00", "55.5") == True
    assert validate_coordinates_format("0", "0") == True

    # Invalid Coordinate Cases
    assert validate_coordinates_format("abc", "77.10") == False  # Text input
    assert validate_coordinates_format("100.00", "0.0") == False # Latitude > 90
    assert validate_coordinates_format("28.55", "200.00") == False # Longitude > 180

def test_calculate_haversine():
    """
    Tests the Haversine math formula for accuracy.
    """
    # Test 1: Distance from a point to itself should be 0.0
    assert calculate_haversine(12.0, 77.0, 12.0, 77.0) == 0.0

    # Test 2: Known Distance Check (approximate)
    # Distance between (0,0) and (0,1) degree longitude at equator is ~111.32 km
    dist = calculate_haversine(0.0, 0.0, 0.0, 1.0)

    # Allow a small margin of error (e.g., between 110km and 112km) for float precision
    assert 110.0 < dist < 112.0

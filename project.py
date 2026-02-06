import sys
import math
import re
import csv
from typing import Tuple, List, Dict
from colorama import init, Fore, Style
from tabulate import tabulate

# Initialize Colorama (autoreset ensures color doesn't bleed into next line)
init(autoreset=True)

# --- CONFIGURATION CONSTANTS ---
# Mock Database of Airports (Lat, Long)
AIRPORTS: Dict[str, Tuple[float, float]] = {
    "DELHI_IGIA": (28.5562, 77.1000),
    "MUMBAI_CSMIA": (19.0896, 72.8656),
    "BANGALORE_KIA": (13.1986, 77.7066),
    "HYDERABAD_RGIA": (17.2403, 78.4294),
    "CHENNAI_MAA": (12.9941, 80.1709),
}

class DroneSession:
    """
    OOP Representation of a single Drone Flight Session.

    This class handles the storage of operator details and encapsulates
    the business logic for drone categorization and rule retrieval based
    on the DGCA (Directorate General of Civil Aviation) guidelines.
    """
    def __init__(self, name: str, weight: float, purpose: str, lat: float, lon: float):
        """
        Initializes a new drone session.

        Args:
            name (str): Name of the pilot.
            weight (float): Weight of the drone in grams.
            purpose (str): Flight purpose ('Personal' or 'Commercial').
            lat (float): Current latitude.
            lon (float): Current longitude.
        """
        self.pilot_name = name
        self.weight = weight
        self.purpose = purpose
        self.lat = lat
        self.lon = lon
        self.category = self._determine_category()

    def _determine_category(self) -> str:
        """
        Internal helper to classify the drone based on weight rules.

        Returns:
            str: The category name (NANO, MICRO, SMALL, or LARGE).
        """
        if self.weight < 250:
            return "NANO"
        elif self.weight < 2000:
            return "MICRO"
        elif self.weight < 25000:
            return "SMALL"
        else:
            return "LARGE"

    def get_compliance_rules(self, zone_status: str) -> List[str]:
        """
        Generates a list of mandatory compliance rules.

        The rules are derived dynamically based on:
        1. Drone Category (Weight)
        2. Flight Purpose (Commercial/Personal)
        3. Zone Status (Yellow Zones require specific ATC clearance)

        Args:
            zone_status (str): The classification of the current zone
                               (e.g., 'YELLOW ZONE', 'GREEN ZONE').

        Returns:
            List[str]: A list of formatted strings representing rules.
        """
        rules = []

        # Rule Set 1: Zone Specific Rules
        if zone_status == "YELLOW ZONE":
            rules.append(f"{Fore.YELLOW}[!] Air Traffic Control (ATC) Clearance: REQUIRED")

        # Rule Set 2: Registration (UIN)
        if self.category == "NANO":
            rules.append(f"{Fore.GREEN}[✓] UIN Registration: EXEMPT (Nano)")
        else:
            rules.append(f"{Fore.YELLOW}[!] UIN Registration: REQUIRED")

        # Rule Set 3: License (RPC)
        if self.category == "NANO" and self.purpose == "Personal":
            rules.append(f"{Fore.GREEN}[✓] Remote Pilot License: EXEMPT")
        else:
            rules.append(f"{Fore.YELLOW}[!] Remote Pilot License: REQUIRED")

        # Rule Set 4: Insurance
        if self.purpose == "Commercial":
            rules.append(f"{Fore.RED}[!] Third-Party Insurance: MANDATORY (Commercial)")

        return rules


# --- REQUIRED TOP-LEVEL FUNCTIONS ---

def main() -> None:
    """
    Main controller function for the DroneSafe application.

    Orchestrates the full lifecycle of the program:
    1. Collecting and Validating User Input.
    2. Analyzing Geofencing Risks using Haversine math.
    3. Checking Compliance Rules via the DroneSession class.
    4. generating Reports and logging data to CSV.
    """
    print(f"{Fore.CYAN}{Style.BRIGHT}==========================================")
    print(f"{Fore.CYAN}{Style.BRIGHT}       DRONESAFE INDIA: COMPLIANCE CORE   ")
    print(f"{Fore.CYAN}{Style.BRIGHT}==========================================\n")

    try:
        name, weight, purpose, lat, lon = get_user_input()
    except ValueError:
        sys.exit(f"{Fore.RED}Error: Invalid input format. System exiting.")

    # Initialize the session object
    session = DroneSession(name, weight, purpose, lat, lon)

    # Perform Geographic Analysis
    dist_km, nearest_airport = get_nearest_airport_distance(lat, lon)
    zone_status, zone_color = check_zone_safety(dist_km)

    # --- REPORT GENERATION ---
    print(f"\n{Fore.WHITE}--- [SYSTEM ANALYSIS REPORT] ---")

    flight_data = [
        ["Pilot", session.pilot_name],
        ["Drone Category", f"{session.category} ({session.weight}g)"],
        ["Purpose", session.purpose],
        ["Nearest Airport", nearest_airport],
        ["Distance", f"{dist_km:.2f} km"]
    ]
    print(tabulate(flight_data, tablefmt="fancy_grid"))

    print(f"\nZONE STATUS: {zone_color}{zone_status}")

    # --- CRITICAL CHECK: RED ZONE ---
    if zone_status == "RED ZONE":
        print(f"{Fore.RED}{Style.BRIGHT}CRITICAL: FLIGHT STRICTLY PROHIBITED.")
        # Log the denied flight attempt
        save_flight_log(session, "DENIED", nearest_airport)
        sys.exit(1)

    # Display Compliance Rules
    print("\n--- [COMPLIANCE CHECKLIST] ---")
    for rule in session.get_compliance_rules(zone_status):
        print(rule)

    # --- FINAL VERDICT LOGIC ---
    if zone_status == "YELLOW ZONE":
        print(f"\n{Fore.YELLOW}{Style.BRIGHT}! FINAL VERDICT: RESTRICTED (Requires ATC Clearance)")
        save_flight_log(session, "RESTRICTED", nearest_airport)
    else:
        # Green Zone
        print(f"\n{Fore.GREEN}{Style.BRIGHT}✓ FINAL VERDICT: PERMISSION GRANTED (Subject to rules)")
        save_flight_log(session, "GRANTED", nearest_airport)


def save_flight_log(session: DroneSession, status: str, airport: str) -> None:
    """
    Appends the flight session details to a CSV log file.

    Args:
        session (DroneSession): The session object containing user details.
        status (str): The final permission status ('GRANTED', 'DENIED', 'RESTRICTED').
        airport (str): The name of the nearest airport.
    """
    filename = "flight_logs.csv"

    # Check if file exists to decide on writing headers
    file_exists = False
    try:
        with open(filename, "r"):
            file_exists = True
    except FileNotFoundError:
        file_exists = False

    with open(filename, "a", newline="") as file:
        writer = csv.writer(file)

        # Write Header if new file
        if not file_exists:
            writer.writerow(["Pilot", "Drone", "Weight", "Purpose", "Lat", "Long", "Zone_Status", "Nearest_Airport"])

        # Write Data Row
        writer.writerow([
            session.pilot_name,
            session.category,
            session.weight,
            session.purpose,
            session.lat,
            session.lon,
            status,
            airport
        ])


def get_user_input() -> Tuple[str, float, str, float, float]:
    """
    Collects and validates raw input from the command line interface.

    Returns:
        Tuple: Contains (Name, Weight, Purpose, Latitude, Longitude).

    Raises:
        ValueError: If weight is not a valid number.
        SystemExit: If coordinates are in an invalid format.
    """
    name = input("Enter Pilot Name: ").strip()

    w_str = input("Enter Drone Weight (grams): ").strip()
    if not w_str.isdigit():
        raise ValueError("Weight must be a number")
    weight = float(w_str)

    p_input = input("Purpose (C = Commercial, P = Personal): ").strip().upper()
    purpose = "Commercial" if p_input == "C" else "Personal"

    lat_str = input("Enter Latitude (e.g., 28.55): ").strip()
    lon_str = input("Enter Longitude (e.g., 77.10): ").strip()

    if not validate_coordinates_format(lat_str, lon_str):
        print(f"{Fore.RED}Invalid coordinate format.")
        sys.exit(1)

    return name, weight, purpose, float(lat_str), float(lon_str)


def validate_coordinates_format(lat: str, lon: str) -> bool:
    """
    Validates if the provided latitude/longitude strings match standard formats.

    Uses Regex to ensure the input looks like a valid coordinate
    (e.g., '28.55', '-10.0', '90.0').

    Args:
        lat (str): Latitude string.
        lon (str): Longitude string.

    Returns:
        bool: True if format is valid, False otherwise.
    """
    # Regex allows optional minus sign, 1-2 digits (or 90), decimal point
    pattern = r"^-?([0-8]?[0-9]|90)(\.[0-9]+)?$"
    if re.match(pattern, lat) and re.match(r"^-?((1[0-7][0-9])|([0-9]?[0-9]))(\.[0-9]+)?$", lon):
        return True
    return False


def calculate_haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculates the great-circle distance between two points on the Earth's surface.

    Uses the Haversine formula to account for the Earth's curvature.

    Args:
        lat1 (float): Latitude of the first point.
        lon1 (float): Longitude of the first point.
        lat2 (float): Latitude of the second point.
        lon2 (float): Longitude of the second point.

    Returns:
        float: The distance in kilometers.
    """
    R = 6371.0  # Earth radius in km

    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2) ** 2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
         math.sin(dlon / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return R * c


def get_nearest_airport_distance(lat: float, lon: float) -> Tuple[float, str]:
    """
    Identifies the closest airport from the internal database.

    Args:
        lat (float): User's current latitude.
        lon (float): User's current longitude.

    Returns:
        Tuple[float, str]: The minimum distance in km and the airport name.
    """
    min_dist = float('inf')
    nearest_name = "Unknown"

    for name, coords in AIRPORTS.items():
        dist = calculate_haversine(lat, lon, coords[0], coords[1])
        if dist < min_dist:
            min_dist = dist
            nearest_name = name

    return min_dist, nearest_name


def check_zone_safety(distance_km: float) -> Tuple[str, str]:
    """
    Classifies the airspace zone based on distance from an airport.

    Args:
        distance_km (float): The distance to the nearest airport.

    Returns:
        Tuple[str, str]: (Zone Status Text, Colorama Color Code).
    """
    if distance_km < 5.0:
        return "RED ZONE", Fore.RED
    elif 5.0 <= distance_km < 12.0:
        return "YELLOW ZONE", Fore.YELLOW
    else:
        return "GREEN ZONE", Fore.GREEN


if __name__ == "__main__":
    main()

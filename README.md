# DroneSafe India: Compliance & Safety System

#### Video Demo:https://youtu.be/gqGJ_NohSQQ?si=BQZLtyYMB3UZ7Mdx

## Description
**DroneSafe India** is a command-line interface (CLI) tool designed to help drone pilots in India strictly adhere to the safety regulations set by the **Directorate General of Civil Aviation (DGCA)**.

With the rapid rise of drone usage for both personal photography and commercial logistics, airspace safety has become critical. However, regulations regarding "Red Zones" (No-Fly Zones) and weight categories can be confusing for new pilots. This project acts as a "Pre-Flight Compliance Engine," allowing a pilot to input their flight details and receive an instant, mathematically accurate safety verdict.

The software addresses three critical safety pillars:
1.  **Geofencing (No-Fly Zones):** Prevents flights near sensitive locations (Airports) using mathematical distance calculations.
2.  **Hardware Classification:** Auto-categorizes drones (Nano, Micro, Small) based on weight inputs.
3.  **Regulatory Compliance:** Enforces dynamic rules (Licenses, Insurance, UIN) based on the specific flight context (e.g., Commercial vs. Personal).

## Project Structure
The project is organized into modular components to ensure maintainability and testability:

### 1. `project.py`
This is the main controller file containing the core logic.
* **`DroneSession` Class:** I utilized Object-Oriented Programming (OOP) to create a `DroneSession` class. This encapsulates the state of the pilot (Name, Weight, Purpose) and contains methods like `_determine_category()` to automatically classify the drone as NANO (<250g), MICRO, or SMALL.
* **`main()`:** Orchestrates the user flow—collecting input via `get_user_input()`, initializing the session, and printing the formatted report using the `tabulate` library.
* **`check_zone_safety()`:** Implements the core safety logic to classify zones:
    * **Red Zone (< 5km):** Strictly Prohibited.
    * **Yellow Zone (5-12km):** Restricted (Requires ATC Clearance).
    * **Green Zone (> 12km):** Permitted.
* **`get_nearest_airport_distance()`:** Uses the **Haversine Formula** to calculate the Great-Circle distance between the user's coordinates and the nearest airport from an internal database.
* **`save_flight_log()`:** A file I/O function that appends flight details to a persistent CSV file (`flight_logs.csv`), allowing for audit trails.

### 2. `test_project.py`
Contains unit tests written for `pytest` to ensure reliability:
* `test_calculate_haversine()`: Verifies the mathematical accuracy of distance calculations (e.g., ensuring distance from a point to itself is 0).
* `test_check_zone_safety()`: Ensures that distances < 5km correctly trigger a "Red Zone" alert and Yellow Zones trigger warnings.
* `test_validate_coordinates_format()`: Checks the Regex logic to prevent invalid inputs (e.g., ensuring Latitude cannot be > 90).

### 3. `flight_logs.csv`
A persistent database file generated automatically by the program. It records every flight attempt, including the Pilot Name, Drone Category, Location, and the Final Verdict (Granted/Denied). This demonstrates the program's ability to handle File I/O.

### 4. `requirements.txt`
Lists the external libraries used to enhance the user experience and testing:
* `colorama`: Used to render safety alerts in intuitive colors (Red for Danger, Yellow for Caution, Green for Safe).
* `tabulate`: Used to display flight data in a professional, readable table format.
* `pytest`: Required to run the unit tests (`test_project.py`) and verify the integrity of the code logic.

## Design Choices
### Why Object-Oriented Programming (OOP)?
I chose to use a class structure (`DroneSession`) because flight data is inherently stateful. By grouping `weight`, `purpose`, and `category` into an object, the code becomes more readable and extensible. If I want to add "Battery Level" checks in the future, I only need to update this one class rather than rewriting the entire `main` function.

### The Haversine Formula
Calculating distance on a sphere (Earth) is not as simple as drawing a straight line. I implemented the Haversine formula:
$$a = \sin^2(\Delta\phi/2) + \cos \phi_1 \cdot \cos \phi_2 \cdot \sin^2(\Delta\lambda/2)$$
$$c = 2 \cdot \text{atan2}(\sqrt{a}, \sqrt{1-a})$$
$$d = R \cdot c$$
This ensures that the distance calculation is accurate to within a few meters, which is critical for aviation safety.

### Regular Expressions (Regex)
User input is unpredictable. To preventing the program from crashing due to typos, I implemented strict Regex validation (`^-?([0-8]?[0-9]|90)(\.[0-9]+)?$`) for coordinates. This ensures that users can only enter valid Latitude (-90 to 90) and Longitude (-180 to 180) formats.

## Installation & Usage
1.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
2.  Run the tests:
    ```bash
    pytest
    ```
3.  Run the program:
    ```bash
    python project.py
    ```

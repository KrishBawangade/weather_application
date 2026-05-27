# AetherCast 🌤️

AetherCast is a premium, modern desktop weather application written in Python using **Tkinter**. It utilizes the Open-Meteo API to fetch real-time and forecast weather details with zero UI-freezing, dynamic thematic coloring, custom state overlays, and responsive metric toggles.

---

## Key Features

*   **Dynamic Theme Accents:** The app's visual style adapts instantly to the retrieved weather! The electric accent highlights, button highlights, and status markers change color based on the current weather condition:
    *   ☀️ **Sunny & Clear:** Golden Orange/Amber theme (`#F77F00`)
    *   ☁️ **Cloudy & Foggy:** Soft Slate Silver theme (`#8D99AE`)
    *   🌧️ **Rainy & Drizzly:** Bright Ocean Aqua theme (`#00B4D8`)
    *   ❄️ **Snowy & Freezing:** Crisp Ice Blue theme (`#A2D2FF`)
    *   ⛈️ **Thunderstorms:** Electric Indigo/Purple theme (`#8338EC`)
*   **Micro-Animated Loading Screen:** Smooth transitions with a cycling loading indicator (`🌎` -> `🌍` -> `🌏`) and contextual task status strings ("Searching sky charts...", "Reading satellite feeds...") while waiting for API responses.
*   **In-App Error Cards:** Standard operating system warning alert popups are replaced with integrated, beautiful dark-crimson card overlays that support one-click dismissal.
*   **Refined Emojis:** Custom weather condition descriptors mapping to specific, recognizable emojis for enhanced readability.
*   **Dual Mode Forecast:** Instantly toggle between a 5-day daily view and an hourly progression forecast.
*   **Metric Unit Conversion:** Easily switch between Celsius (°C) and Fahrenheit (°F) scales.

---

## Directory Structure

*   `weather_app.py`: The entry point containing the Tkinter UI framework, asynchronous threading, styling dictionaries, state managers, and the loading animations.
*   `weather_service.py`: Coordinates API communication with the Open-Meteo Geocoding API (for finding coordinates) and the Weather Forecast API.

---

## Installation & Setup

1.  **Clone the repository** (or copy the files into your project directory).
2.  **Install requirements:** The application requires the standard library `tkinter` package and the `requests` HTTP library.
    ```bash
    pip install requests
    ```
3.  **Run the application:**
    ```bash
    python weather_app.py
    ```

---

## Dependencies

*   Python 3.7+
*   `requests` library (for API retrieval)
*   `tkinter` / `ttk` (typically pre-installed with standard Python environments)

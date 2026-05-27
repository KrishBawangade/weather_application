import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
import threading
from datetime import datetime
from weather_service import WeatherService, WeatherServiceError

class WeatherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("AetherCast")
        self.root.geometry("480x720")
        self.root.configure(bg="#121214")
        self.root.resizable(False, False)

        # Application state
        self.current_unit = "C"  # "C" or "F"
        self.weather_data = None
        self.location_name = ""
        self.forecast_mode = "daily"  # "daily" or "hourly"

        # Theme color palette
        self.colors = {
            "bg": "#121214",         # Deep matte background
            "card": "#1E1E24",       # Slightly lighter dark grey for cards
            "accent": "#3A86FF",     # Electric Blue accent
            "accent_hover": "#2563EB", 
            "text_primary": "#FFFFFF", 
            "text_secondary": "#A0A0AB", 
            "text_muted": "#6E6E77",
            "divider": "#2D2D34"
        }

        # Use Segoe UI for a modern Windows look
        self.fonts = {
            "title": ("Segoe UI", 24, "bold"),
            "subtitle": ("Segoe UI", 12, "normal"),
            "temp": ("Segoe UI", 48, "bold"),
            "condition": ("Segoe UI", 16, "normal"),
            "section": ("Segoe UI", 12, "bold"),
            "body": ("Segoe UI", 10, "normal"),
            "body_bold": ("Segoe UI", 10, "bold"),
            "small": ("Segoe UI", 9, "normal")
        }

        # Build UI layout
        self._setup_style()
        self._create_header()
        self._create_search_bar()

        # Parent container for weather content states
        self.content_container = tk.Frame(self.root, bg=self.colors["bg"])
        self.content_container.pack(fill="both", expand=True)

        # 1. Weather Info Frame (Default visible state container)
        self.weather_info_frame = tk.Frame(self.content_container, bg=self.colors["bg"])
        self.weather_info_frame.pack(fill="both", expand=True)

        self._create_current_weather_card(self.weather_info_frame)
        self._create_forecast_section(self.weather_info_frame)

        # 2. Loading State Frame
        self._create_loading_frame(self.content_container)

        # 3. Error State Frame
        self._create_error_frame(self.content_container)

        self._create_footer()

        # Load a default location on startup
        self.root.after(100, lambda: self._trigger_default_search("New York"))

    def _setup_style(self):
        # Configure basic TTK styling to integrate with the dark theme
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(".", background=self.colors["bg"], foreground=self.colors["text_primary"])
        style.configure("TLabel", background=self.colors["bg"], foreground=self.colors["text_primary"])
        style.configure("TFrame", background=self.colors["bg"])

    def _create_header(self):
        header_frame = tk.Frame(self.root, bg=self.colors["bg"], pady=15)
        header_frame.pack(fill="x", padx=25)

        # App title & subtitle
        title_label = tk.Label(
            header_frame, 
            text="AETHERCAST", 
            font=self.fonts["title"], 
            fg=self.colors["text_primary"], 
            bg=self.colors["bg"]
        )
        title_label.pack(anchor="w")

        subtitle_label = tk.Label(
            header_frame, 
            text="Real-time weather insights", 
            font=self.fonts["subtitle"], 
            fg=self.colors["text_secondary"], 
            bg=self.colors["bg"]
        )
        subtitle_label.pack(anchor="w")

    def _create_search_bar(self):
        search_frame = tk.Frame(self.root, bg=self.colors["bg"], pady=10)
        search_frame.pack(fill="x", padx=25)

        # Modern flat text field with a subtle dark border
        self.entry_container = tk.Frame(search_frame, bg=self.colors["card"], bd=1, relief="flat", padx=10, pady=5)
        self.entry_container.pack(side="left", fill="x", expand=True, padx=(0, 10))

        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(
            self.entry_container, 
            textvariable=self.search_var, 
            font=self.fonts["body"], 
            fg=self.colors["text_muted"], 
            bg=self.colors["card"], 
            bd=0, 
            insertbackground=self.colors["text_primary"]
        )
        self.search_entry.insert(0, "Enter city name (e.g. New York)...")
        self.search_entry.bind("<FocusIn>", self._clear_placeholder)
        self.search_entry.bind("<FocusOut>", self._restore_placeholder)
        self.search_entry.bind("<Return>", lambda e: self.search_location())
        self.search_entry.pack(fill="x", expand=True)

        # Search button
        self.search_btn = tk.Button(
            search_frame, 
            text="Search", 
            command=self.search_location, 
            font=self.fonts["body_bold"], 
            fg=self.colors["text_primary"], 
            bg=self.colors["accent"], 
            activebackground=self.colors["accent_hover"], 
            activeforeground=self.colors["text_primary"], 
            bd=0, 
            padx=15, 
            pady=6, 
            cursor="hand2"
        )
        self.search_btn.pack(side="right")

        # Smooth hover effect for Search button
        self.search_btn.bind("<Enter>", lambda e: self.search_btn.config(bg=self.colors["accent_hover"]))
        self.search_btn.bind("<Leave>", lambda e: self.search_btn.config(bg=self.colors["accent"]))

    def _clear_placeholder(self, event):
        self.entry_container.config(bg=self.colors["divider"])
        self.search_entry.config(bg=self.colors["divider"])
        if self.search_var.get() == "Enter city name (e.g. New York)...":
            self.search_var.set("")
            self.search_entry.config(fg=self.colors["text_primary"])

    def _restore_placeholder(self, event):
        self.entry_container.config(bg=self.colors["card"])
        self.search_entry.config(bg=self.colors["card"])
        if not self.search_var.get().strip():
            self.search_var.set("Enter city name (e.g. New York)...")
            self.search_entry.config(fg=self.colors["text_muted"])

    def _create_current_weather_card(self, parent):
        # Current weather container card
        self.card = tk.Frame(parent, bg=self.colors["card"], padx=20, pady=20, bd=0)
        self.card.pack(fill="x", padx=25, pady=15)

        # Top row: City Name & Unit Toggle
        top_row = tk.Frame(self.card, bg=self.colors["card"])
        top_row.pack(fill="x")

        self.city_label = tk.Label(
            top_row, 
            text="San Francisco, US", 
            font=self.fonts["section"], 
            fg=self.colors["text_primary"], 
            bg=self.colors["card"]
        )
        self.city_label.pack(side="left")

        # Compact toggle button for C/F
        self.unit_btn = tk.Button(
            top_row, 
            text="°F", 
            command=self.toggle_unit, 
            font=self.fonts["small"], 
            fg=self.colors["accent"], 
            bg=self.colors["card"], 
            activebackground=self.colors["card"], 
            activeforeground=self.colors["accent"], 
            bd=1, 
            relief="solid", 
            highlightthickness=0,
            padx=8, 
            pady=2,
            cursor="hand2"
        )
        self.unit_btn.pack(side="right")

        # Temperature & Icon/Condition row
        temp_row = tk.Frame(self.card, bg=self.colors["card"], pady=10)
        temp_row.pack(fill="x")

        self.temp_label = tk.Label(
            temp_row, 
            text="18°C", 
            font=self.fonts["temp"], 
            fg=self.colors["text_primary"], 
            bg=self.colors["card"]
        )
        self.temp_label.pack(side="left")

        self.condition_label = tk.Label(
            temp_row, 
            text="Partly Cloudy", 
            font=self.fonts["condition"], 
            fg=self.colors["accent"], 
            bg=self.colors["card"]
        )
        self.condition_label.pack(side="right", padx=(0, 10))

        # Divider line
        divider = tk.Frame(self.card, height=1, bg=self.colors["divider"])
        divider.pack(fill="x", pady=15)

        # Bottom row: Stats grid (Humidity, Wind, Feels Like)
        stats_frame = tk.Frame(self.card, bg=self.colors["card"])
        stats_frame.pack(fill="x")

        self.humidity_val = tk.Label(
            stats_frame, text="Humidity: 65%", font=self.fonts["body"], fg=self.colors["text_secondary"], bg=self.colors["card"]
        )
        self.humidity_val.pack(side="left", expand=True)

        self.wind_val = tk.Label(
            stats_frame, text="Wind: 12 km/h", font=self.fonts["body"], fg=self.colors["text_secondary"], bg=self.colors["card"]
        )
        self.wind_val.pack(side="left", expand=True)

        self.feels_like_val = tk.Label(
            stats_frame, text="Feels like: 17°C", font=self.fonts["body"], fg=self.colors["text_secondary"], bg=self.colors["card"]
        )
        self.feels_like_val.pack(side="left", expand=True)

    def _create_forecast_section(self, parent):
        forecast_container = tk.Frame(parent, bg=self.colors["bg"])
        forecast_container.pack(fill="both", expand=True, padx=25, pady=(5, 15))

        # Header row for forecast section
        header_row = tk.Frame(forecast_container, bg=self.colors["bg"])
        header_row.pack(fill="x", pady=(0, 10))

        self.forecast_title = tk.Label(
            header_row, 
            text="5-DAY FORECAST", 
            font=self.fonts["section"], 
            fg=self.colors["text_secondary"], 
            bg=self.colors["bg"]
        )
        self.forecast_title.pack(side="left")

        # Mode toggle frame
        toggle_frame = tk.Frame(header_row, bg=self.colors["bg"])
        toggle_frame.pack(side="right")

        self.btn_daily = tk.Button(
            toggle_frame,
            text="Daily",
            command=lambda: self.set_forecast_mode("daily"),
            font=self.fonts["small"],
            fg=self.colors["accent"],
            bg=self.colors["bg"],
            activebackground=self.colors["bg"],
            activeforeground=self.colors["accent"],
            bd=0,
            cursor="hand2"
        )
        self.btn_daily.pack(side="left", padx=5)
        self.btn_daily.bind("<Enter>", lambda e: self._on_btn_hover(self.btn_daily, self.forecast_mode == "daily"))
        self.btn_daily.bind("<Leave>", lambda e: self._on_btn_leave(self.btn_daily, self.forecast_mode == "daily"))

        self.btn_hourly = tk.Button(
            toggle_frame,
            text="Hourly",
            command=lambda: self.set_forecast_mode("hourly"),
            font=self.fonts["small"],
            fg=self.colors["text_muted"],
            bg=self.colors["bg"],
            activebackground=self.colors["bg"],
            activeforeground=self.colors["accent"],
            bd=0,
            cursor="hand2"
        )
        self.btn_hourly.pack(side="left", padx=5)
        self.btn_hourly.bind("<Enter>", lambda e: self._on_btn_hover(self.btn_hourly, self.forecast_mode == "hourly"))
        self.btn_hourly.bind("<Leave>", lambda e: self._on_btn_leave(self.btn_hourly, self.forecast_mode == "hourly"))

        # Container for forecast cards
        self.forecast_grid = tk.Frame(forecast_container, bg=self.colors["bg"])
        self.forecast_grid.pack(fill="x")

        # 5 empty forecast columns
        self.forecast_days = []
        for i in range(5):
            col = tk.Frame(self.forecast_grid, bg=self.colors["card"], padx=10, pady=12, bd=0)
            col.pack(side="left", fill="both", expand=True, padx=(0 if i == 0 else 6, 0))

            day_lbl = tk.Label(col, text="MON", font=self.fonts["body_bold"], fg=self.colors["text_primary"], bg=self.colors["card"])
            day_lbl.pack()

            icon_lbl = tk.Label(col, text="🌤️", font=self.fonts["condition"], fg=self.colors["text_primary"], bg=self.colors["card"])
            icon_lbl.pack(pady=5)

            temp_lbl = tk.Label(col, text="20° / 12°", font=self.fonts["small"], fg=self.colors["text_secondary"], bg=self.colors["card"])
            temp_lbl.pack()

            self.forecast_days.append({
                "frame": col,
                "day": day_lbl,
                "icon": icon_lbl,
                "temp": temp_lbl
            })

    def _create_footer(self):
        footer = tk.Frame(self.root, bg=self.colors["bg"], pady=10)
        footer.pack(fill="x", side="bottom")

        self.status_label = tk.Label(
            footer, 
            text="Ready. Enter a location to search.", 
            font=self.fonts["small"], 
            fg=self.colors["text_muted"], 
            bg=self.colors["bg"]
        )
        self.status_label.pack()

    # WMO Weather interpretation codes mapping to (Description, Emoji Icon)
    WMO_CODES = {
        0: ("Clear sky", "☀️"),
        1: ("Mainly clear", "🌤️"),
        2: ("Partly cloudy", "⛅"),
        3: ("Overcast", "☁️"),
        45: ("Fog", "🌫️"),
        48: ("Depositing rime fog", "🌫️"),
        51: ("Light drizzle", "🌦️"),
        53: ("Moderate drizzle", "🌦️"),
        55: ("Dense drizzle", "🌧️"),
        56: ("Light freezing drizzle", "🌨️"),
        57: ("Dense freezing drizzle", "🌨️"),
        61: ("Slight rain", "🌧️"),
        63: ("Moderate rain", "🌧️"),
        65: ("Heavy rain", "🌧️"),
        66: ("Light freezing rain", "🌨️"),
        67: ("Heavy freezing rain", "🌨️"),
        71: ("Slight snow fall", "🌨️"),
        73: ("Moderate snow fall", "❄️"),
        75: ("Heavy snow fall", "❄️"),
        77: ("Snow grains", "❄️"),
        80: ("Slight rain showers", "🌦️"),
        81: ("Moderate rain showers", "🌧️"),
        82: ("Violent rain showers", "🌧️"),
        85: ("Slight snow showers", "🌨️"),
        86: ("Heavy snow showers", "❄️"),
        95: ("Thunderstorm", "🌩️"),
        96: ("Thunderstorm with slight hail", "⛈️"),
        99: ("Thunderstorm with heavy hail", "⛈️")
    }

    def get_wmo_info(self, code: int) -> tuple:
        return self.WMO_CODES.get(code, ("Unknown conditions", "❓"))

    def update_theme_accent(self, weather_code: int):
        """Dynamically updates the UI accent colors based on the weather condition."""
        if weather_code in (0, 1):
            accent = "#F77F00"        # Warm amber/orange for sunny/clear
            accent_hover = "#D66800"
        elif weather_code in (2, 3, 45, 48):
            accent = "#8D99AE"        # Soft silver/slate for cloudy/foggy
            accent_hover = "#6C7A89"
        elif weather_code in (51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82):
            accent = "#00B4D8"        # Bright aqua/blue for rain/drizzle
            accent_hover = "#0096C7"
        elif weather_code in (71, 73, 75, 77, 85, 86):
            accent = "#A2D2FF"        # Crisp ice blue for snow/freezing
            accent_hover = "#90E0EF"
        elif weather_code in (95, 96, 99):
            accent = "#8338EC"        # Electric purple for thunderstorms
            accent_hover = "#7209B7"
        else:
            accent = "#3A86FF"        # Default blue accent
            accent_hover = "#2563EB"

        self.colors["accent"] = accent
        self.colors["accent_hover"] = accent_hover

        # Dynamically apply new accent colors to active UI elements
        self.search_btn.config(bg=self.colors["accent"], activebackground=self.colors["accent_hover"])
        self.condition_label.config(fg=self.colors["accent"])
        self.unit_btn.config(fg=self.colors["accent"], activeforeground=self.colors["accent"])

        # Dynamically apply color to loading icon too if it exists
        if hasattr(self, "loading_icon"):
            self.loading_icon.config(fg=self.colors["accent"])

    def _create_loading_frame(self, parent):
        self.loading_frame = tk.Frame(parent, bg=self.colors["bg"])
        self.is_loading = False

        # Card container for loading
        loading_card = tk.Frame(self.loading_frame, bg=self.colors["card"], padx=30, pady=60)
        loading_card.pack(fill="both", expand=True, padx=25, pady=15)

        # Loading animated icon label
        self.loading_icon = tk.Label(
            loading_card,
            text="🌎",
            font=("Segoe UI", 48),
            fg=self.colors["accent"],
            bg=self.colors["card"]
        )
        self.loading_icon.pack(expand=True, pady=(40, 10))

        # Loading text label
        self.loading_lbl = tk.Label(
            loading_card,
            text="Locating city...",
            font=self.fonts["subtitle"],
            fg=self.colors["text_secondary"],
            bg=self.colors["card"]
        )
        self.loading_lbl.pack(expand=True, pady=(0, 40))

    def _create_error_frame(self, parent):
        self.error_frame = tk.Frame(parent, bg=self.colors["bg"])

        # Styled Error Card
        error_card = tk.Frame(self.error_frame, bg="#241E1E", bd=1, relief="solid", highlightthickness=0)
        error_card.pack(fill="both", expand=True, padx=25, pady=15)

        # Error Icon
        error_icon = tk.Label(
            error_card,
            text="⚠️",
            font=("Segoe UI", 48),
            fg="#FF5C5C",
            bg="#241E1E"
        )
        error_icon.pack(pady=(40, 10))

        # Error Title
        error_title = tk.Label(
            error_card,
            text="Location Not Found",
            font=self.fonts["section"],
            fg="#FF5C5C",
            bg="#241E1E"
        )
        error_title.pack(pady=5)

        # Error Details Description
        self.error_details_label = tk.Label(
            error_card,
            text="We couldn't locate that city. Please check the spelling.",
            font=self.fonts["body"],
            fg=self.colors["text_secondary"],
            bg="#241E1E",
            wraplength=320,
            justify="center"
        )
        self.error_details_label.pack(pady=10, padx=20)

        # Dismiss button
        self.retry_btn = tk.Button(
            error_card,
            text="Dismiss",
            command=self.show_weather_state,
            font=self.fonts["body_bold"],
            fg=self.colors["text_primary"],
            bg="#3E2727",
            activebackground="#5A3A3A",
            activeforeground=self.colors["text_primary"],
            bd=0,
            padx=20,
            pady=6,
            cursor="hand2"
        )
        self.retry_btn.pack(pady=(20, 40))
        
        self.retry_btn.bind("<Enter>", lambda e: self.retry_btn.config(bg="#5A3A3A"))
        self.retry_btn.bind("<Leave>", lambda e: self.retry_btn.config(bg="#3E2727"))

    def _animate_loading(self, step=0):
        if not self.is_loading:
            return
        
        # Cycle through loading phrases
        phrases = [
            "Searching sky charts",
            "Fetching current conditions",
            "Reading satellite feeds",
            "Compiling forecast data"
        ]
        dots = "." * (step % 4)
        phrase = phrases[(step // 4) % len(phrases)]
        self.loading_lbl.config(text=f"{phrase}{dots}")
        
        # Rotate emoji icon
        emojis = ["🌎", "🌍", "🌏"]
        self.loading_icon.config(text=emojis[step % len(emojis)])
        
        self.root.after(300, lambda: self._animate_loading(step + 1))

    def show_loading_state(self):
        self.is_loading = True
        self.weather_info_frame.pack_forget()
        self.error_frame.pack_forget()
        self.loading_frame.pack(fill="both", expand=True)
        self._animate_loading()

    def show_error_state(self, error_msg: str):
        self.is_loading = False
        self.loading_frame.pack_forget()
        self.weather_info_frame.pack_forget()

        friendly_msg = error_msg
        if "Could not find coordinates" in error_msg:
            friendly_msg = "We couldn't locate that city. Please verify the spelling and try again."
        elif "Failed to reach" in error_msg or "Failed to fetch" in error_msg:
            friendly_msg = "Network connectivity issue. Please check your internet connection and try again."
        
        self.error_details_label.config(text=friendly_msg)
        self.error_frame.pack(fill="both", expand=True)

    def show_weather_state(self):
        self.is_loading = False
        self.loading_frame.pack_forget()
        self.error_frame.pack_forget()
        self.weather_info_frame.pack(fill="both", expand=True)

    def to_fahrenheit(self, celsius: float) -> float:
        return (celsius * 9/5) + 32

    def format_temp(self, temp_c: float) -> str:
        if self.current_unit == "F":
            return f"{round(self.to_fahrenheit(temp_c))}°F"
        return f"{round(temp_c)}°C"

    def _trigger_default_search(self, city: str):
        self.search_var.set(city)
        self.search_entry.config(fg=self.colors["text_primary"])
        self.search_location()

    def _on_btn_hover(self, btn, is_active):
        if is_active:
            return
        btn.config(fg=self.colors["text_primary"])

    def _on_btn_leave(self, btn, is_active):
        if is_active:
            return
        btn.config(fg=self.colors["text_muted"])

    def search_location(self):
        query = self.search_var.get().strip()
        if not query or query == "Enter city name (e.g. New York)...":
            self.show_error_state("Please enter a valid city name.")
            return
        
        self.status_label.config(text=f"Searching for '{query}'...")
        self.search_btn.config(state="disabled")
        self.show_loading_state()
        
        # Run API retrieval in a background thread to prevent UI freezing
        threading.Thread(target=self._search_thread, args=(query,), daemon=True).start()

    def _search_thread(self, query: str):
        try:
            loc = WeatherService.geocode_city(query)
            weather = WeatherService.get_weather(loc["latitude"], loc["longitude"])
            self.root.after(0, self._on_search_success, loc, weather)
        except Exception as e:
            self.root.after(0, self._on_search_error, str(e))

    def _on_search_success(self, loc: dict, weather: dict):
        self.search_btn.config(state="normal")
        self.location_name = loc["name"]
        self.weather_data = weather
        self.status_label.config(text="Weather data updated.")
        self.show_weather_state()
        self.update_weather_display()

    def _on_search_error(self, error_msg: str):
        self.search_btn.config(state="normal")
        self.status_label.config(text="Search failed.")
        self.show_error_state(error_msg)

    def format_forecast_temp(self, temp_c: float) -> str:
        if self.current_unit == "F":
            val = round(self.to_fahrenheit(temp_c))
        else:
            val = round(temp_c)
        return f"{val}°"

    def update_weather_display(self):
        if not self.weather_data:
            return

        # Update Current Conditions Card
        current = self.weather_data.get("current", {})
        temp_c = current.get("temperature_2m", 0.0)
        feels_like_c = current.get("apparent_temperature", temp_c)
        humidity = current.get("relative_humidity_2m", 0)
        wind_speed = current.get("wind_speed_10m", 0.0)
        code = current.get("weather_code", 0)

        # Update dynamic colors before styling elements
        self.update_theme_accent(code)

        desc, emoji = self.get_wmo_info(code)

        self.city_label.config(text=self.location_name)
        self.temp_label.config(text=self.format_temp(temp_c))
        self.condition_label.config(text=f"{emoji} {desc}")
        self.humidity_val.config(text=f"Humidity: {humidity}%")
        self.wind_val.config(text=f"Wind: {wind_speed} km/h")
        self.feels_like_val.config(text=f"Feels like: {self.format_temp(feels_like_c)}")

        # Update Forecast UI
        if self.forecast_mode == "daily":
            self.forecast_title.config(text="5-DAY FORECAST")
            self.btn_daily.config(fg=self.colors["accent"], font=self.fonts["body_bold"])
            self.btn_hourly.config(fg=self.colors["text_muted"], font=self.fonts["small"])

            daily = self.weather_data.get("daily", {})
            times = daily.get("time", [])
            codes = daily.get("weather_code", [])
            temps_max = daily.get("temperature_2m_max", [])
            temps_min = daily.get("temperature_2m_min", [])

            for i in range(5):
                if i < len(times):
                    # Day name
                    try:
                        date_obj = datetime.strptime(times[i], "%Y-%m-%d")
                        day_str = date_obj.strftime("%a").upper()
                    except ValueError:
                        day_str = "---"

                    code_val = codes[i] if i < len(codes) else 0
                    _, day_emoji = self.get_wmo_info(code_val)

                    max_t = temps_max[i] if i < len(temps_max) else 0.0
                    min_t = temps_min[i] if i < len(temps_min) else 0.0
                    temp_range_str = f"{self.format_forecast_temp(max_t)} / {self.format_forecast_temp(min_t)}"

                    self.forecast_days[i]["day"].config(text=day_str)
                    self.forecast_days[i]["icon"].config(text=day_emoji)
                    self.forecast_days[i]["temp"].config(text=temp_range_str)
        else:
            self.forecast_title.config(text="HOURLY FORECAST")
            self.btn_daily.config(fg=self.colors["text_muted"], font=self.fonts["small"])
            self.btn_hourly.config(fg=self.colors["accent"], font=self.fonts["body_bold"])

            hourly = self.weather_data.get("hourly", {})
            times = hourly.get("time", [])
            codes = hourly.get("weather_code", [])
            temps = hourly.get("temperature_2m", [])

            # Find matching start index
            current_time_str = current.get("time", "")
            start_idx = 0
            if current_time_str in times:
                start_idx = times.index(current_time_str)
            else:
                for idx, t in enumerate(times):
                    if t >= current_time_str:
                        start_idx = idx
                        break
            
            # Show next 5 hours (start_idx + 1 to start_idx + 5)
            for i in range(5):
                idx = start_idx + i + 1
                if idx < len(times):
                    try:
                        time_obj = datetime.strptime(times[idx], "%Y-%m-%dT%H:%M")
                        hour_str = time_obj.strftime("%I %p").lstrip("0")
                    except ValueError:
                        hour_str = "---"

                    code_val = codes[idx] if idx < len(codes) else 0
                    _, hour_emoji = self.get_wmo_info(code_val)

                    temp_val = temps[idx] if idx < len(temps) else 0.0
                    temp_str = self.format_forecast_temp(temp_val)

                    self.forecast_days[i]["day"].config(text=hour_str)
                    self.forecast_days[i]["icon"].config(text=hour_emoji)
                    self.forecast_days[i]["temp"].config(text=temp_str)

    def set_forecast_mode(self, mode: str):
        self.forecast_mode = mode
        self.update_weather_display()

    def toggle_unit(self):
        if self.current_unit == "C":
            self.current_unit = "F"
            self.unit_btn.config(text="°C")  # Show the unit to toggle TO
            self.status_label.config(text="Unit switched to Fahrenheit.")
        else:
            self.current_unit = "C"
            self.unit_btn.config(text="°F")  # Show the unit to toggle TO
            self.status_label.config(text="Unit switched to Celsius.")
        
        self.update_weather_display()

if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherApp(root)
    root.mainloop()

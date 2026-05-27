import tkinter as tk
from tkinter import ttk
from tkinter import messagebox

class WeatherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Skyline Weather")
        self.root.geometry("480x720")
        self.root.configure(bg="#121214")
        self.root.resizable(False, False)

        # Application state
        self.current_unit = "C"  # "C" or "F"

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
        self._create_current_weather_card()
        self._create_forecast_section()
        self._create_footer()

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
            text="SKYLINE WEATHER", 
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
        entry_container = tk.Frame(search_frame, bg=self.colors["card"], bd=1, relief="flat", padx=10, pady=5)
        entry_container.pack(side="left", fill="x", expand=True, marginRight=10) # note: standard tkinter does not have marginRight, we'll pack with padx instead
        entry_container.pack_forget() # reset pack to do it properly with padx
        
        entry_container.pack(side="left", fill="x", expand=True, padx=(0, 10))

        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(
            entry_container, 
            textvariable=self.search_var, 
            font=self.fonts["body"], 
            fg=self.colors["text_primary"], 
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

    def _clear_placeholder(self, event):
        if self.search_var.get() == "Enter city name (e.g. New York)...":
            self.search_var.set("")
            self.search_entry.config(fg=self.colors["text_primary"])

    def _restore_placeholder(self, event):
        if not self.search_var.get().strip():
            self.search_var.set("Enter city name (e.g. New York)...")
            self.search_entry.config(fg=self.colors["text_muted"])

    def _create_current_weather_card(self):
        # Current weather container card
        self.card = tk.Frame(self.root, bg=self.colors["card"], padx=20, pady=20, bd=0)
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

    def _create_forecast_section(self):
        forecast_container = tk.Frame(self.root, bg=self.colors["bg"])
        forecast_container.pack(fill="both", expand=True, padx=25, pady=(5, 15))

        title = tk.Label(
            forecast_container, 
            text="5-DAY FORECAST", 
            font=self.fonts["section"], 
            fg=self.colors["text_secondary"], 
            bg=self.colors["bg"]
        )
        title.pack(anchor="w", pady=(0, 10))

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

    def search_location(self):
        query = self.search_var.get().strip()
        if not query or query == "Enter city name (e.g. New York)...":
            messagebox.showwarning("Input Error", "Please enter a valid city name.")
            return
        
        self.status_label.config(text=f"Searching for '{query}'...")
        # API logic will be integrated in future commits

    def toggle_unit(self):
        if self.current_unit == "C":
            self.current_unit = "F"
            self.unit_btn.config(text="°C")
            self.status_label.config(text="Unit changed to Fahrenheit.")
            # Data conversion logic will be integrated in future commits
        else:
            self.current_unit = "C"
            self.unit_btn.config(text="°F")
            self.status_label.config(text="Unit changed to Celsius.")
            # Data conversion logic will be integrated in future commits

if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherApp(root)
    root.mainloop()

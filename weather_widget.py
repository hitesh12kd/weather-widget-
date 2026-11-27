import tkinter as tk
from tkinter import font
import threading
import time
import requests
from datetime import datetime

# ─────────────────────────────────────────────
#  CONFIGURATION
# ─────────────────────────────────────────────
API_KEY = "181504fb4d139b1bd3b0c7782d87d758"    
REFRESH_INTERVAL = 1800                   # Auto-refresh every 30 minutes (in seconds)

# ─────────────────────────────────────────────
#  COLOR PALETTE — Dark Mode Aesthetic
# ─────────────────────────────────────────────
BG_DARK       = "#0d1117"
BG_CARD       = "#161b22"
BG_FORECAST   = "#1c2128"
ACCENT        = "#58a6ff"
TEXT_PRIMARY  = "#e6edf3"
TEXT_MUTED    = "#8b949e"
BORDER        = "#30363d"
DANGER        = "#ff7b72"
SUCCESS       = "#3fb950"

# ─────────────────────────────────────────────
#  WEATHER ICONS (Unicode emoji fallback)
# ─────────────────────────────────────────────
WEATHER_ICONS = {
    "Clear":        "☀️",
    "Clouds":       "☁️",
    "Rain":         "🌧️",
    "Drizzle":      "🌦️",
    "Thunderstorm": "⛈️",
    "Snow":         "❄️",
    "Mist":         "🌫️",
    "Fog":          "🌫️",
    "Haze":         "🌫️",
    "Smoke":        "🌫️",
    "Dust":         "🌪️",
    "Tornado":      "🌪️",
}

def get_icon(condition):
    return WEATHER_ICONS.get(condition, "🌡️")

# ─────────────────────────────────────────────
#  MODULE 1: LOCATION DETECTION (P2's module)
# ─────────────────────────────────────────────
def get_location():
    """Auto-detect city and country using IP geolocation."""
    try:
        response = requests.get("http://ip-api.com/json/", timeout=5)
        data = response.json()
        if data.get("status") == "success":
            return data.get("city", "Unknown"), data.get("country", "")
        return "London", "GB"   # fallback
    except Exception:
        return "London", "GB"

# ─────────────────────────────────────────────
#  MODULE 2: WEATHER API (P1's module)
# ─────────────────────────────────────────────
def get_current_weather(city):
    """Fetch current weather from OpenWeatherMap."""
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
    try:
        r = requests.get(url, timeout=5)
        data = r.json()
        if data.get("cod") != 200:
            return None
        return {
            "city":        data["name"],
            "country":     data["sys"]["country"],
            "temp":        round(data["main"]["temp"]),
            "feels_like":  round(data["main"]["feels_like"]),
            "humidity":    data["main"]["humidity"],
            "wind":        round(data["wind"]["speed"]),
            "condition":   data["weather"][0]["main"],
            "description": data["weather"][0]["description"].title(),
        }
    except Exception:
        return None

def get_forecast(city):
    """Fetch 7-day daily forecast (uses 5-day/3hr API, groups by day)."""
    url = f"https://api.openweathermap.org/data/2.5/forecast?q={city}&appid={API_KEY}&units=metric"
    try:
        r = requests.get(url, timeout=5)
        data = r.json()
        if data.get("cod") != "200":
            return []

        days = {}
        for item in data["list"]:
            date = item["dt_txt"].split(" ")[0]
            if date not in days:
                days[date] = {"temps": [], "condition": item["weather"][0]["main"]}
            days[date]["temps"].append(item["main"]["temp"])

        forecast = []
        for date, info in list(days.items())[:7]:
            dt = datetime.strptime(date, "%Y-%m-%d")
            forecast.append({
                "day":       dt.strftime("%a"),
                "high":      round(max(info["temps"])),
                "low":       round(min(info["temps"])),
                "condition": info["condition"],
            })
        return forecast
    except Exception:
        return []

# ─────────────────────────────────────────────
#  MODULE 3: UI — Dark Weather Widget (P3's module)
# ─────────────────────────────────────────────
class WeatherWidget:
    def __init__(self, root):
        self.root = root
        self.city = None
        self._drag_x = 0
        self._drag_y = 0
        self._setup_window()
        self._build_ui()
        self._start_refresh()

    # ── Window Setup ──────────────────────────
    def _setup_window(self):
        self.root.overrideredirect(True)          # Remove title bar
        self.root.attributes("-topmost", True)    # Always on top
        self.root.attributes("-alpha", 0.95)      # Slight transparency
        self.root.configure(bg=BG_DARK)
        self.root.geometry("320x520+40+40")       # Width x Height + X + Y position

        # Make it draggable
        self.root.bind("<ButtonPress-1>",   self._start_drag)
        self.root.bind("<B1-Motion>",       self._do_drag)

    def _start_drag(self, e):
        self._drag_x = e.x
        self._drag_y = e.y

    def _do_drag(self, e):
        x = self.root.winfo_x() + (e.x - self._drag_x)
        y = self.root.winfo_y() + (e.y - self._drag_y)
        self.root.geometry(f"+{x}+{y}")

    # ── Build UI Layout ───────────────────────
    def _build_ui(self):
        # ── Top bar: close + refresh buttons
        topbar = tk.Frame(self.root, bg=BG_DARK)
        topbar.pack(fill="x", padx=10, pady=(8, 0))

        tk.Button(
            topbar, text="✕", bg=BG_DARK, fg=TEXT_MUTED,
            bd=0, cursor="hand2", font=("Segoe UI", 10),
            activebackground=BG_DARK, activeforeground=DANGER,
            command=self.root.destroy
        ).pack(side="right")

        tk.Button(
            topbar, text="⟳", bg=BG_DARK, fg=TEXT_MUTED,
            bd=0, cursor="hand2", font=("Segoe UI", 12),
            activebackground=BG_DARK, activeforeground=ACCENT,
            command=self._refresh
        ).pack(side="right", padx=6)

        # ── City search bar
        search_frame = tk.Frame(self.root, bg=BG_CARD, bd=0)
        search_frame.pack(fill="x", padx=10, pady=(6, 0))

        self.city_entry = tk.Entry(
            search_frame, bg=BG_CARD, fg=TEXT_PRIMARY,
            insertbackground=ACCENT, bd=0, font=("Segoe UI", 10),
            highlightthickness=1, highlightcolor=ACCENT,
            highlightbackground=BORDER
        )
        self.city_entry.pack(side="left", fill="x", expand=True, padx=8, pady=6)
        self.city_entry.bind("<Return>", lambda e: self._search_city())

        tk.Button(
            search_frame, text="Search", bg=ACCENT, fg=BG_DARK,
            bd=0, cursor="hand2", font=("Segoe UI", 9, "bold"),
            activebackground="#79b8ff", padx=8,
            command=self._search_city
        ).pack(side="right", padx=4, pady=4)

        # ── Main card: current weather
        self.main_card = tk.Frame(self.root, bg=BG_CARD, bd=0)
        self.main_card.pack(fill="x", padx=10, pady=8)

        self.icon_label = tk.Label(self.main_card, text="", bg=BG_CARD,
                                    font=("Segoe UI Emoji", 42))
        self.icon_label.pack(pady=(16, 0))

        self.temp_label = tk.Label(self.main_card, text="--°C", bg=BG_CARD,
                                    fg=TEXT_PRIMARY, font=("Segoe UI Light", 48))
        self.temp_label.pack()

        self.desc_label = tk.Label(self.main_card, text="Loading...", bg=BG_CARD,
                                    fg=ACCENT, font=("Segoe UI", 11))
        self.desc_label.pack()

        self.city_label = tk.Label(self.main_card, text="", bg=BG_CARD,
                                    fg=TEXT_MUTED, font=("Segoe UI", 9))
        self.city_label.pack(pady=(2, 0))

        # ── Stats row: feels like / humidity / wind
        stats_frame = tk.Frame(self.main_card, bg=BG_CARD)
        stats_frame.pack(fill="x", padx=16, pady=12)

        self.feels_label   = self._stat_box(stats_frame, "Feels Like", "--°C")
        self.humid_label   = self._stat_box(stats_frame, "Humidity",   "--%")
        self.wind_label    = self._stat_box(stats_frame, "Wind",       "-- m/s")

        # ── Divider
        tk.Frame(self.root, bg=BORDER, height=1).pack(fill="x", padx=10)

        # ── Forecast strip
        forecast_header = tk.Label(self.root, text="7-DAY FORECAST", bg=BG_DARK,
                                    fg=TEXT_MUTED, font=("Segoe UI", 8, "bold"))
        forecast_header.pack(anchor="w", padx=14, pady=(8, 4))

        self.forecast_frame = tk.Frame(self.root, bg=BG_DARK)
        self.forecast_frame.pack(fill="x", padx=10, pady=(0, 10))

        # ── Last updated
        self.updated_label = tk.Label(self.root, text="", bg=BG_DARK,
                                       fg=TEXT_MUTED, font=("Segoe UI", 7))
        self.updated_label.pack(pady=(0, 8))

    def _stat_box(self, parent, label, value):
        frame = tk.Frame(parent, bg=BG_FORECAST, padx=8, pady=6)
        frame.pack(side="left", expand=True, fill="x", padx=3)
        tk.Label(frame, text=label, bg=BG_FORECAST, fg=TEXT_MUTED,
                 font=("Segoe UI", 7)).pack()
        val = tk.Label(frame, text=value, bg=BG_FORECAST, fg=TEXT_PRIMARY,
                       font=("Segoe UI", 10, "bold"))
        val.pack()
        return val

    # ── Update UI with data ───────────────────
    def _update_ui(self, weather, forecast):
        if not weather:
            self.desc_label.config(text="Failed to load", fg=DANGER)
            return

        self.icon_label.config(text=get_icon(weather["condition"]))
        self.temp_label.config(text=f"{weather['temp']}°C")
        self.desc_label.config(text=weather["description"], fg=ACCENT)
        self.city_label.config(text=f"{weather['city']}, {weather['country']}")
        self.feels_label.config(text=f"{weather['feels_like']}°C")
        self.humid_label.config(text=f"{weather['humidity']}%")
        self.wind_label.config(text=f"{weather['wind']} m/s")

        # Clear and rebuild forecast strip
        for w in self.forecast_frame.winfo_children():
            w.destroy()

        for day in forecast:
            col = tk.Frame(self.forecast_frame, bg=BG_FORECAST, padx=6, pady=6)
            col.pack(side="left", expand=True, fill="x", padx=2)
            tk.Label(col, text=day["day"],            bg=BG_FORECAST, fg=TEXT_MUTED,   font=("Segoe UI", 8)).pack()
            tk.Label(col, text=get_icon(day["condition"]), bg=BG_FORECAST,             font=("Segoe UI Emoji", 14)).pack()
            tk.Label(col, text=f"{day['high']}°",    bg=BG_FORECAST, fg=TEXT_PRIMARY,  font=("Segoe UI", 9, "bold")).pack()
            tk.Label(col, text=f"{day['low']}°",     bg=BG_FORECAST, fg=TEXT_MUTED,    font=("Segoe UI", 8)).pack()

        now = datetime.now().strftime("%H:%M")
        self.updated_label.config(text=f"Updated at {now}")

    # ── MODULE 4: Refresh Logic (P4's module) ─
    def _refresh(self):
        def fetch():
            city = self.city or get_location()[0]
            self.city = city
            weather  = get_current_weather(city)
            forecast = get_forecast(city)
            self.root.after(0, lambda: self._update_ui(weather, forecast))

        self.desc_label.config(text="Refreshing...", fg=TEXT_MUTED)
        threading.Thread(target=fetch, daemon=True).start()

    def _search_city(self):
        city = self.city_entry.get().strip()
        if city:
            self.city = city
            self._refresh()

    def _start_refresh(self):
        """Initial load + schedule auto-refresh every 30 min."""
        self._refresh()

        def auto_loop():
            while True:
                time.sleep(REFRESH_INTERVAL)
                self._refresh()

        threading.Thread(target=auto_loop, daemon=True).start()


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherWidget(root)
    root.mainloop()

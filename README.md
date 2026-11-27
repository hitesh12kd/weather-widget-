# 🌦️ Desktop Weather Widget
A dark-mode desktop weather widget built with Python + Tkinter.

---

## ⚙️ Setup (Do this first!)

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Get your FREE API Key
1. Go to https://openweathermap.org/api
2. Sign up for a free account
3. Go to "API Keys" tab and copy your key
4. Open `weather_widget.py` and replace:
   ```python
   API_KEY = "YOUR_OPENWEATHERMAP_API_KEY"
   ```
   with your actual key. Example:
   ```python
   API_KEY = "abc123def456abc123def456abc123de"
   ```
   > ⚠️ Note: New API keys take ~2 hours to activate after signup.

### 3. Run the widget
```bash
python weather_widget.py
```

---

## 🖥️ Features
- ✅ Auto-detects your location via IP
- ✅ Shows current temp, feels like, humidity, wind speed
- ✅ 7-day forecast strip
- ✅ Search any city manually
- ✅ Dark mode aesthetic
- ✅ Always-on-top, draggable, frameless window
- ✅ Auto-refreshes every 30 minutes

---

## 📦 Package as .exe (P5's job — PyInstaller)
```bash
pip install pyinstaller
pyinstaller --onefile --noconsole weather_widget.py
```
The `.exe` will appear in the `dist/` folder.

---

## 👥 Team Role Guide

| Person | File/Module | What to work on |
|--------|-------------|-----------------|
| P1 | `weather_widget.py` → `get_current_weather()` & `get_forecast()` | Improve API handling, add error messages |
| P2 | `weather_widget.py` → `get_location()` | Add manual location saving, fallback cities |
| P3 | `weather_widget.py` → `WeatherWidget._build_ui()` | Improve layout, colors, fonts, spacing |
| P4 | `weather_widget.py` → `_start_refresh()` | Add system tray icon, notifications on big temp changes |
| P5 | `requirements.txt` + PyInstaller | Package to .exe, write README, make slides |

---

## 💡 Ideas to Extend (if time allows)
- 🔔 Desktop notification when rain is coming
- 🌡️ Toggle Celsius / Fahrenheit
- 🕐 Show hourly forecast
- 🗂️ Save multiple cities and switch between them
- 🎨 Animated weather backgrounds (sunny = gradient, rainy = darker)

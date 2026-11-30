"""Single registry of supported landing pages; stable keys preserve stored history."""
LANDINGS = {
    "mikozacid": ("Микозацид", "zdrava.top/mikozacid/"),
    "hot_ice": ("Горячий лёд", "zdrava.top/hot-ice/"),
    "micolamisil": ("MicoLamisil", "zdrava.top/micolamisil/"),
    "rusvita_orto": ("РусВита Орто", "zdrava.top/rusvita-orto/"),
}
PRODUCTS = tuple(LANDINGS)
ICONS = {"mikozacid": "🧴", "hot_ice": "🔥", "micolamisil": "🧴", "rusvita_orto": "💊"}
LABELS = {key: f"{ICONS[key]} {name}" for key, (name, _) in LANDINGS.items()}
PATHS = frozenset("/" + url.split("/", 1)[1] for _, url in LANDINGS.values())

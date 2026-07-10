# ── Palette & constantes visuelles ────────────────────────────────────────────

BG        = "#0d0f14"
PANEL     = "#13161e"
BORDER    = "#1e2330"
GREEN     = "#00ff88"
GREEN_DIM = "#00b35e"
RED       = "#ff4466"
TEXT      = "#c8d0e0"
TEXT_DIM  = "#5a6070"

FONT_MONO = ("Courier New", 11)
FONT_UI   = ("Segoe UI", 11)

WINDOW_W  = 720
WINDOW_H  = 780

INTENSITY_LABELS = {
    1: "🌿 Léger",
    2: "🔋 Bas",
    3: "⚡ Moyen",
    4: "🔥 Élevé",
    5: "💀 Maximal",
}

# Délai en secondes entre chaque essai selon l'intensité
INTENSITY_DELAYS = {
    1: 0.005,
    2: 0.002,
    3: 0.0005,
    4: 0.0001,
    5: 0,
}

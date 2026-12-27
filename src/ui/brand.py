"""Brand, links and shared design tokens (keep in sync with .streamlit/config.toml)."""

BRAND_NAME = "Attendly"
TAGLINE = "Attendance that takes itself."
OWNER = "Md Moniruzzaman Monir"
PORTFOLIO_URL = "https://monir-ai-ml-engineer.vercel.app/"
GITHUB_URL = "https://github.com/iam-monir"
CREDIT = 'Presence is the first step to progress—effortlessly tracked.'

INK, PRIMARY, LIME, DARK = "#16151A", "#5B4EF0", "#C8F25C", "#15131F"


def logo_svg(size: int = 34) -> str:
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 32 32" role="img" aria-label="{BRAND_NAME} logo">'
            f'<rect width="32" height="32" rx="9" fill="{PRIMARY}"/>'
            f'<path d="M9 16.5l5 5 9-10.5" stroke="{LIME}" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def wordmark(dark_text: bool = False, size: int = 34) -> str:
    color = INK if dark_text else "#fff"
    return (f'<div style="display:flex;align-items:center;gap:10px;font:800 20px Manrope,sans-serif;color:{color}">'
            f'{logo_svg(size)}{BRAND_NAME}</div>')

"""Shared helpers for გეოგრაფიის დროა map posts (1080x1350, Europe + Caucasus).

Usage in a map script:
    import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
    from mapkit import *
Gives: W, H, proj(), P(), geo (features with properties.iso / .name), ringpath(),
feature_path(), font_face_css(), FONT_FAMILY, logo_image(), frame_border(), render_png().
"""
import json, math, os, base64, io, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, '..', 'assets')
FONT_FILE = os.path.join(ASSETS, 'DachiTheLynx-Regular.otf')
LOGO_FILE = os.path.join(ASSETS, 'logo.png')
GEO_FILE = os.path.join(ASSETS, 'europe.geojson')
FONT_FAMILY = 'Dachi The Lynx'

W, H = 1080, 1350

# ---- projection: Lambert azimuthal equal-area, centre 18E 53N ----
LAM0, PHI0 = math.radians(18), math.radians(53)
def proj(lon, lat):
    l, p = math.radians(lon), math.radians(lat)
    k = math.sqrt(2 / (1 + math.sin(PHI0)*math.sin(p) + math.cos(PHI0)*math.cos(p)*math.cos(l-LAM0)))
    return (k*math.cos(p)*math.sin(l-LAM0),
            k*(math.cos(PHI0)*math.sin(p) - math.sin(PHI0)*math.cos(p)*math.cos(l-LAM0)))

# Frame fitted so Lisbon (west) and Baku (east) fit with margins; Europe centre ~y=760.
_xl, _xr = proj(-10.2, 38.5)[0], proj(50.8, 40.3)[0]
_MX0, _MX1 = 22, W - 50
S = (_MX1 - _MX0) / (_xr - _xl)
CX = (_MX0 + _MX1) / 2 - S*(_xl + _xr) / 2
CY = 760 + S*proj(16, 53)[1]
def P(lon, lat):
    x, y = proj(lon, lat)
    return CX + S*x, CY - S*y

geo = json.load(open(GEO_FILE, encoding='utf-8'))

def ringpath(ring):
    return 'M' + 'L'.join('%.1f,%.1f' % P(lo, la) for lo, la in ring) + 'Z'

def feature_path(f):
    return ''.join(''.join(ringpath(r) for r in poly) for poly in f['geometry']['coordinates'])

def land_path():
    return ''.join(feature_path(f) for f in geo['features'])

def font_face_css():
    b = base64.b64encode(open(FONT_FILE, 'rb').read()).decode()
    return f"@font-face{{font-family:'{FONT_FAMILY}';src:url(data:font/otf;base64,{b})}} text{{font-family:'{FONT_FAMILY}'}}"

def logo_image(height=190, right=34, top=28):
    """Logo top-right as an <image> with embedded PNG (xlink:href for Inkscape)."""
    from PIL import Image
    im = Image.open(LOGO_FILE)
    w = im.width * height / im.height
    small = im.resize((round(im.width * 400 / im.height), 400), Image.LANCZOS)
    buf = io.BytesIO(); small.save(buf, 'PNG')
    b = base64.b64encode(buf.getvalue()).decode()
    return f'<image x="{W-right-w:.0f}" y="{top}" width="{w:.0f}" height="{height}" xlink:href="data:image/png;base64,{b}"/>'

def svg_open(extra_defs=''):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{W}" height="{H}" viewBox="0 0 {W} {H}">\n<defs><style>{font_face_css()}</style>{extra_defs}</defs>')

def frame_border(color='#bfe6ff', opacity=.55):
    return f'<rect x="9" y="9" width="{W-18}" height="{H-18}" fill="none" stroke="{color}" stroke-opacity="{opacity}" stroke-width="2"/>'

def title(line1, line2, c1='#ffffff', c2='#8fd6ff', size=50):
    """Two-line title, top-left, clear of the logo (keep each line <= ~760 px at 50px)."""
    return (f'<text x="60" y="108" font-size="{size}" fill="{c1}">{line1}</text>'
            f'<text x="60" y="174" font-size="{size}" fill="{c2}">{line2}</text>')

def render_png(svg_path, png_path, scale=2):
    """Render with the preinstalled Playwright Chromium. scale=2 -> 2160x2700 final."""
    js = os.path.join(HERE, 'render.js')
    subprocess.run(['node', js, os.path.abspath(svg_path), os.path.abspath(png_path), str(scale)], check=True)
    try:
        from PIL import Image
        Image.open(png_path).convert('RGB').save(png_path)
    except Exception:
        pass

def hm(hours):
    t = round(hours * 60); return f'{t//60}:{t%60:02d}'

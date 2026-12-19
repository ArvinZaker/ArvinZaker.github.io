"""Rebuilds the world-map shapes and the visited cities in index.html.
Usage: python3 -I apply_places.py countries-50m.json index.html
Needs make_worldmap.py in the same folder. Safe to run again: it replaces what it wrote before."""
import json, re, subprocess, sys, os, tempfile

topo, page = sys.argv[1], sys.argv[2]
here = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(tempfile.mkdtemp(), 'wm.json')
subprocess.run([sys.executable, '-I', os.path.join(here, 'make_worldmap.py'), topo, out], check=True)
wm = json.load(open(out))

X = lambda lon: round((lon + 180) * 1000 / 360, 1)
Y = lambda lat: round((84 - lat) * 1000 / 360, 1)

# name, lat, lon, zoom levels where it shows, label side (r or l)
PLACES = [
    ('Isfahan', 32.65, 51.67, 'iran', 'r'), ('Shiraz', 29.59, 52.58, 'iran', 'r'), ('Qom', 34.64, 50.88, 'iran', 'l'),
    ('Mashhad', 36.30, 59.61, 'iran', 'r'), ('Chalus', 36.66, 51.42, 'iran', 'r'), ('Ramsar', 36.90, 50.66, 'iran', 'l'),
    ('Kish', 26.54, 53.98, 'iran', 'r'), ('Chabahar', 25.29, 60.64, 'iran', 'r'),
    ('London', 51.51, -0.13, 'uk', 'r'), ('Manchester', 53.48, -2.24, 'uk', 'r'), ('Millport', 55.75, -4.93, 'uk', 'r'),
    ('Cardiff', 51.48, -3.18, 'uk', 'l'), ('Newtown', 52.51, -3.31, 'uk', 'l'), ('Welshpool', 52.66, -3.15, 'uk', 'r'),
    ('Los Angeles', 34.05, -118.24, 'usa', 'r'), ('San Diego', 32.72, -117.16, 'usa', 'r'), ('New York City', 40.71, -74.01, 'usa', 'r'),
    ('Detroit', 42.33, -83.05, 'usa', 'r'), ('Chicago', 41.88, -87.63, 'usa', 'r'),
    ('Victoria', 48.43, -123.37, 'canada canada-west', 'r'), ('Calgary', 51.05, -114.07, 'canada canada-west', 'r'),
    ('Montreal', 45.50, -73.57, 'canada canada-east', 'r'),
    ('Nanaimo', 49.17, -123.94, 'canada-west', 'l'), ('Whistler', 50.12, -122.95, 'canada-west', 'l'), ('Hope', 49.38, -121.44, 'canada-west', 'r'),
    ('Lillooet', 50.69, -121.94, 'canada-west', 'l'), ('Kamloops', 50.67, -120.33, 'canada-west', 'a'), ('Revelstoke', 51.00, -118.20, 'canada-west', 'b'),
    ('Banff', 51.18, -115.57, 'canada-west', 'a'), ('Canmore', 51.09, -115.36, 'canada-west', 'b'),
    ('Bracebridge', 45.04, -79.31, 'canada-east', 'r'), ('Barrie', 44.39, -79.69, 'canada-east', 'l'), ('Kingston', 44.23, -76.49, 'canada-east', 'r'),
    ('Rome', 41.90, 12.50, 'italy', 'r'), ('Florence', 43.77, 11.26, 'italy', 'l'), ('Venice', 45.44, 12.32, 'italy', 'r'), ('Milan', 45.46, 9.19, 'italy', 'l'),
    ('Vienna', 48.21, 16.37, 'austria', 'r'), ('Frankfurt', 50.11, 8.68, 'germany', 'r'),
    ('Damascus', 33.51, 36.29, 'syria', 'r'), ('Dubai', 25.20, 55.27, 'uae', 'r'),
]
cities = ''.join(
    f'<g class="wm-city" data-country="{z}"' + (f' data-side="{side}"' if side != 'r' else '') +
    f'><circle class="map-dot" cx="{X(lon)}" cy="{Y(lat)}" r="4"/><text class="wm-label" x="{X(lon)}" y="{Y(lat)}">{n}</text></g>'
    for n, lat, lon, z, side in PLACES)

s = open(page, encoding='utf-8').read()

# shapes
s = re.sub(r'(<path id="wm-other" d=")[^"]*"', lambda m: m.group(1) + wm['other'] + '"', s, count=1)
for k, d in wm['vis'].items():
    if f'<path id="c-{k}"' in s:
        s = re.sub(rf'(<path id="c-{k}" d=")[^"]*"', lambda m: m.group(1) + d + '"', s, count=1)
    else:
        s = re.sub(r'(<path id="c-austria" d="[^"]*"/>)', lambda m: m.group(1) + f'<path id="c-{k}" d="{d}"/>', s, count=1)

# shadow, hit areas
for k, label in (('lebanon', 'Lebanon'), ('syria', 'Syria')):
    if f'<use href="#c-{k}"/>' not in s:
        s = s.replace('<use href="#c-germany"/></g>', f'<use href="#c-germany"/><use href="#c-{k}"/></g>', 1) if k == 'lebanon' else s.replace('<use href="#c-lebanon"/></g>', '<use href="#c-lebanon"/><use href="#c-syria"/></g>', 1)
    if f'data-zoom="{k}"' not in s.split('wm-city')[0]:
        hit = f'<g class="wm-hit" data-zoom="{k}" tabindex="0" role="button" aria-label="Zoom to {label}"><use class="wm-c hl" href="#c-{k}"/></g>'
        s = s.replace('<g class="wm-city"', hit + '<g class="wm-city"', 1)

# cities: replace the whole run of city groups
a = s.index('<g class="wm-city"')
b = s.rindex('</g>', a, s.index('</svg>', a))
last = s.rfind('<g class="wm-city"', a, b + 4)
end = s.index('</g>', last) + 4
s = s[:a] + cities + s[end:]

# list of places
def li(zoom, name, small=''):
    return f'<li><button type="button" class="place" data-zoom="{zoom}"><strong>{name}</strong>' + (f' <small>{small}</small>' if small else '') + '</button></li>'
LIST = ''.join([
    li('iran', 'Iran', 'Isfahan, Shiraz, Qom, Mashhad, Chalus, Ramsar, Kish, Chabahar, and more cities under construction'),
    li('uk', 'United Kingdom', 'London, Manchester, Cardiff, Newtown, Welshpool, Millport (Scotland)'),
    li('usa', 'United States', 'Los Angeles, San Diego, New York City, Detroit, Chicago'),
    li('canada', 'Canada', 'Victoria, Calgary, Montreal and the towns in between'),
    li('canada-west', 'Canada: British Columbia and Alberta', 'Victoria, Nanaimo, Whistler, Hope, Lillooet, Kamloops, Revelstoke, Banff, Canmore, Calgary'),
    li('canada-east', 'Canada: Ontario and Quebec', 'Bracebridge, Barrie, Kingston, Montreal'),
    li('tanzania', 'Tanzania'),
    li('uae', 'United Arab Emirates', 'Dubai'),
    li('italy', 'Italy', 'Rome, Florence, Venice, Milan'),
    li('austria', 'Austria', 'Vienna'),
    li('germany', 'Germany', 'Frankfurt'),
    li('lebanon', 'Lebanon'),
    li('syria', 'Syria', 'Damascus'),
])
s = re.sub(r'(<ul class="list places">\s*)(?:<li>.*?</li>\s*)+(</ul>)', lambda m: m.group(1) + LIST.replace('</li>', '</li>\n            ') + m.group(2), s, count=1, flags=re.S)
open(page, 'w', encoding='utf-8').write(s)
print('places:', len(PLACES), 'size:', len(s) // 1024, 'KB')

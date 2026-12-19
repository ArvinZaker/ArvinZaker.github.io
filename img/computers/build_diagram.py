"""Builds the Computers diagram as one scalable SVG and writes it into index.html
between the diagram markers. Run from the site root: python3 img/computers/build_diagram.py"""
import re, html

W, H = 720, 890
IMG = 'img/computers/'
out = []
def add(x): out.append(x)

def tip_attr(name, tip):
    return f'tabindex="0" role="img" aria-label="{html.escape(name + (". " + tip if tip else ""))}"'

def node(cx, cy, img, name, tip='', size=64, label=True, extra=''):
    t = f'<title>{html.escape(name + (": " + tip if tip else ""))}</title>' if tip else ''
    g = f'<g class="dg-node"{" " + tip_attr(name, tip) if tip else ""}>{t}'
    g += f'<image href="{IMG}{img}" x="{cx - size/2}" y="{cy - size/2}" width="{size}" height="{size}"/>{extra}'
    if label:
        g += f'<text class="dg-name" x="{cx}" y="{cy + size/2 + 16}">{html.escape(name)}</text>'
    return g + '</g>'

def box(x, y, w, h, label, pos='tl'):
    add(f'<rect class="dg-box" x="{x}" y="{y}" width="{w}" height="{h}"/>')
    lx = {'tl': x + 8, 'bl': x + 8, 'br': x + w - 8, 'tr': x + w - 8}[pos]
    ly = y + 18 if pos[0] == 't' else y + h - 8
    anc = 'start' if pos[1] == 'l' else 'end'
    add(f'<text class="dg-label" x="{lx}" y="{ly}" text-anchor="{anc}">{html.escape(label)}</text>')

def line(d, cls='dg-wire'):
    add(f'<path class="{cls}" d="{d}"/>')

def pill(cx, cy, text):
    add(f'<rect class="dg-pill" x="{cx-17}" y="{cy-10}" width="34" height="20"/><text class="dg-pilltxt" x="{cx}" y="{cy+4}">{text}</text>')

# ---- boxes (drawn first)
box(10, 10, 240, 130, 'Borrowed · Alliance')
box(540, 10, 170, 130, 'Borrowed · UBC', 'tr')
box(10, 170, 280, 440, 'Toronto', 'bl')
box(470, 226, 240, 134, 'Vancouver', 'tr')
add('<rect class="dg-box dg-dash" x="250" y="730" width="220" height="146"/><text class="dg-label" x="462" y="868" text-anchor="end">with me</text>')

# ---- wires (drawn under icons)
line('M222 80H360V258')                      # Trillium - ssh - Internet
line('M360 80H438')                          # junction - UBC VPN
line('M502 80H593')                          # UBC VPN - Sockeye (box edge)
line('M222 290H328')                         # Toronto router - Internet
line('M392 290H508')                         # Internet - Vancouver router
line('M572 290H618')                         # Vancouver router - Modern PC
line('M102 230H190V258')                     # Old PC - router
line('M70 448V390H190V346')                  # Server - router
# server fans out to each service, each service connects out to Cloudflare
SY = [420, 460, 500, 540, 580]
line('M102 500H128'); line('M128 420V580')
for y in SY: line(f'M128 {y}H154')
line('M280 420V580', 'dg-tun'); line('M280 500H328', 'dg-tun')
for y in SY: line(f'M268 {y}H280', 'dg-tun')
line('M360 468V346', 'dg-tun')               # Cloudflare - Internet
# Tailscale: one line to every device
line('M328 670H24V230H48', 'dg-ts'); line('M24 500H48', 'dg-ts')   # Old PC, Server
line('M392 670H700V290H672', 'dg-ts')                              # Modern PC
line('M360 718V738H305V748', 'dg-ts'); line('M360 738H415V748', 'dg-ts')  # Phone, Laptop
pill(290, 80, 'ssh'); pill(399, 80, 'ssh')

# ---- nodes
add(node(70, 80, 'cluster.gif', 'Fir', 'A Compute Canada cluster.'))
add(node(190, 80, 'cluster.gif', 'Trillium', 'A Compute Canada cluster.'))
add(node(470, 80, 'lock.gif', 'UBC VPN'))
add(node(625, 80, 'cluster.gif', 'Sockeye', 'UBC Sockeye. Only reachable through the UBC VPN.'))
add(node(360, 290, 'internet.gif', 'Internet'))
add(node(360, 500, 'cloudflare.gif', 'Cloudflare', "The locked front door to what I host. My server's services connect to it, it connects to the internet, and only people I let in get through."))
add(node(70, 230, 'old-pc.gif', 'Old PC', 'The family computer. Compute power: ?'))
add(node(190, 290, 'router.gif', 'Router'))
add(node(70, 500, 'server-rack.gif', 'Server', 'Compute power: ?'))
add(node(540, 290, 'router.gif', 'Router'))
add(node(650, 290, 'modern-pc.gif', 'Modern PC', 'About 21.5 TFLOPS.'))
add(node(360, 670, 'tailscale.gif', 'Tailscale', 'One private network for all my devices.'))
wifi = lambda cx, cy: f'<image href="{IMG}wifi.gif" x="{cx+14}" y="{cy-40}" width="32" height="32"/>'
add(node(305, 780, 'phone.gif', 'Phone', 'Compute power: ?', extra=wifi(305, 780)))
add(node(415, 780, 'laptop.gif', 'Laptop', 'Compute power: ?', extra=wifi(415, 780)))

# ---- services off the server: one icon and name per service
apps = [('immich.gif', 'Immich', 'Keeps my photos safe and mine.'), ('jellyfin.gif', 'Jellyfin', 'My own movie night, no subscriptions.'),
        ('bitwarden.gif', 'Bitwarden', 'Remembers every password so I do not have to.'), ('picoshare.gif', 'PicoShare', 'Sends big files to friends with one link.'),
        ('vikunja.gif', 'Vikunja', 'Keeps my tasks in order.')]
for (img, n, t), y in zip(apps, SY):
    g = node(170, y, img, n, t, size=32, label=False)
    g = g.replace('</g>', f'<text class="dg-svcname" x="192" y="{y + 5}">{html.escape(n)}</text></g>')
    add(g)

svg = (f'<svg class="dg" viewBox="0 0 {W} {H}" role="group" aria-label="How my setup connects. In Toronto the old PC and the server are on a home router that reaches the internet. '
       'The server runs Immich, Jellyfin, Bitwarden, PicoShare and Vikunja, which connect to Cloudflare and then the internet. In Vancouver the modern PC is on another router. '
       'The phone and laptop travel with me. Tailscale joins Toronto, Vancouver and my devices. Fir and Trillium, the Compute Canada clusters, are reached over the internet, and UBC Sockeye only through the UBC VPN." focusable="false">'
       + ''.join(out) + '</svg>')

s = open('index.html').read()
a, b = '<!-- diagram:start -->', '<!-- diagram:end -->'
i, j = s.index(a) + len(a), s.index(b)
open('index.html', 'w').write(s[:i] + '\n          ' + svg + '\n          ' + s[j:])
print('diagram written', len(svg))

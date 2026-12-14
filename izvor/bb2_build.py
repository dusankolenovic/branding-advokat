import re, sys
B = '/home/claude/kit/'
def svg(path, label):
    s = open(path).read()
    s = re.sub(r'<\?xml[^>]*\?>\s*', '', s)
    s = re.sub(r'width="[^"]*" height="[^"]*" viewBox', 'viewBox', s, count=1)
    s = s.replace('fill="rgb(47.843137%, 16.470588%, 21.176471%)"', 'class="ldot" fill="rgb(47.843137%, 16.470588%, 21.176471%)"')
    s = s.replace('fill="rgb(70.980392%, 37.647059%, 42.745098%)"', 'class="ldot" fill="rgb(70.980392%, 37.647059%, 42.745098%)"')
    return s.replace('<svg ', f'<svg role="img" aria-label="{label}" ', 1).replace('\n', '')
h = open(B + 'bb2/src.html').read()
h = h.replace('{{LOGO_LIGHT}}', svg(B + 'out/Logo/Logo - osnovni.svg', 'Logo Sanja Brkić'))
h = h.replace('{{LOGO_DARK}}', svg(B + 'out/Logo/Logo - osnovni, za tamnu podlogu.svg', 'Logo Sanja Brkić na tamnoj podlozi'))
assert '{{' not in h
open(B + 'bb2/index.html', 'w').write(h); print(len(h))

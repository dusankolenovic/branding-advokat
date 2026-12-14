"""Embed TrueType fonts into a .docx (obfuscated .odttf, per ECMA-376)."""
import sys, uuid, zipfile, re, shutil, os

src, dst = sys.argv[1], sys.argv[2]
FD='/home/claude/fonts/'
FONTS = {
    'Geist': {'embedRegular': FD+'Geist-Regular.ttf', 'embedBold': FD+'Geist-Bold.ttf'},
    'Newsreader Display': {'embedRegular': FD+'NewsreaderDisplay.ttf', 'embedItalic': FD+'NewsreaderDisplay-Italic.ttf'},
    'Newsreader Text': {'embedRegular': FD+'NewsreaderText-Regular.ttf', 'embedBold': FD+'NewsreaderText-Bold.ttf', 'embedItalic': FD+'NewsreaderText-Italic.ttf'},
}

def obfuscate(data, guid):
    hexs = guid.replace('-', '').upper()
    key = bytes(int(hexs[i:i + 2], 16) for i in range(30, -1, -2))  # reversed byte order
    b = bytearray(data)
    for i in range(32):
        b[i] ^= key[i % 16]
    return bytes(b)

zin = zipfile.ZipFile(src)
files = {n: zin.read(n) for n in zin.namelist()}

rels, fonts_xml, n = [], [], 0
for fam, slots in FONTS.items():
    embeds = []
    for slot, path in slots.items():
        n += 1
        g = str(uuid.uuid4()).upper()
        files[f'word/fonts/font{n}.odttf'] = obfuscate(open(path, 'rb').read(), g)
        rels.append(f'<Relationship Id="rIdF{n}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/font" Target="fonts/font{n}.odttf"/>')
        embeds.append(f'<w:{slot} r:id="rIdF{n}" w:fontKey="{{{g}}}"/>')
    order = ['embedRegular', 'embedBold', 'embedItalic', 'embedBoldItalic']
    embeds.sort(key=lambda e: order.index(re.match(r'<w:(\w+)', e).group(1)))
    fonts_xml.append(f'<w:font w:name="{fam}"><w:charset w:val="00"/><w:family w:val="auto"/><w:pitch w:val="variable"/>{"".join(embeds)}</w:font>')

ft = files['word/fontTable.xml'].decode()
# drop any existing entries for these families, then append ours
for fam in FONTS:
    ft = re.sub(rf'<w:font w:name="{re.escape(fam)}"[^>]*?(/>|>.*?</w:font>)', '', ft, flags=re.S)
if 'xmlns:r=' not in ft:
    ft = ft.replace('<w:fonts ', '<w:fonts xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" ', 1)
ft = re.sub(r'<w:fonts([^>]*)/>', r'<w:fonts\1></w:fonts>', ft)
ft = ft.replace('</w:fonts>', ''.join(fonts_xml) + '</w:fonts>')
files['word/fontTable.xml'] = ft.encode()

files['word/_rels/fontTable.xml.rels'] = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' + ''.join(rels) + '</Relationships>').encode()

ct = files['[Content_Types].xml'].decode()
if 'Extension="odttf"' not in ct:
    ct = ct.replace('<Default ', '<Default Extension="odttf" ContentType="application/vnd.openxmlformats-officedocument.obfuscatedFont"/><Default ', 1)
files['[Content_Types].xml'] = ct.encode()

st = files['word/settings.xml'].decode()
if 'embedTrueTypeFonts' not in st:
    # schema order: after zoom/removePersonalInformation/... ; place right after <w:settings ...> opening or after zoom
    for anchor in ('<w:displayBackgroundShape/>', None):
        if anchor and anchor in st:
            st = st.replace(anchor, anchor + '<w:embedTrueTypeFonts/>', 1); break
        if anchor is None:
            st = re.sub(r'(<w:settings[^>]*>)', r'\1<w:embedTrueTypeFonts/>', st, count=1)
files['word/settings.xml'] = st.encode()

with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as z:
    order = ['[Content_Types].xml'] + [k for k in files if k != '[Content_Types].xml']
    for k in order:
        z.writestr(k, files[k])
print('embedded', n, 'font files')

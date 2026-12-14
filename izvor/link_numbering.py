"""Attach the numbering used by Heading 1 paragraphs to the Heading1/Heading2 styles, so new headings number themselves."""
import sys, zipfile, re
src, dst = sys.argv[1], sys.argv[2]
z = zipfile.ZipFile(src); files = {n: z.read(n) for n in z.namelist()}
doc = files['word/document.xml'].decode()
m = re.search(r'<w:pStyle w:val="Heading1"/>.*?<w:numId w:val="(\d+)"/>', doc, re.S)
if not m:
    import shutil; shutil.copy(src, dst); print('no numbered headings'); sys.exit(0)
num = m.group(1)
st = files['word/styles.xml'].decode()
def inject(style_id, ilvl):
    global st
    pat = re.compile(rf'(<w:style [^>]*w:styleId="{style_id}"[^>]*>.*?<w:pPr>)(.*?)(</w:pPr>)', re.S)
    mm = pat.search(st)
    numpr = f'<w:numPr><w:ilvl w:val="{ilvl}"/><w:numId w:val="{num}"/></w:numPr>'
    # numPr must come after keepNext/keepLines/pageBreakBefore/framePr/widowControl, before pBdr/shd/tabs/spacing/ind
    inner = mm.group(2)
    order_after = ['<w:keepNext', '<w:keepLines', '<w:pageBreakBefore', '<w:widowControl']
    pos = 0
    for tag in order_after:
        for x in re.finditer(re.escape(tag) + r'[^>]*/>', inner):
            pos = max(pos, x.end())
    inner = inner[:pos] + numpr + inner[pos:]
    st = st[:mm.start(2)] + inner + st[mm.end(2):]
inject('Heading1', 0)
inject('Heading2', 1)
files['word/styles.xml'] = st.encode()
with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as out:
    for k in ['[Content_Types].xml'] + [k for k in files if k != '[Content_Types].xml']:
        out.writestr(k, files[k])
print('numId', num)

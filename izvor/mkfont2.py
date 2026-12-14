import sys
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.merge import Merger
src="xv/package/files"
def inst(sub, style, wght, opsz):
    f = TTFont(f"{src}/newsreader-{sub}-opsz-{style}.woff2")
    i = instancer.instantiateVariableFont(f, {"opsz": opsz, "wght": wght}, updateFontNames=False)
    i.flavor=None; p=f"/tmp/n-{sub}-{style}-{wght}.ttf"; i.save(p); return p
def build(fam, sub, style, wght, opsz, bold, italic, out):
    m = Merger().merge([inst("latin",style,wght,opsz), inst("latin-ext",style,wght,opsz)])
    n=m['name']
    for nid in (1,2,4,6,16,17): n.removeNames(nameID=nid)
    full = fam if sub=="Regular" else f"{fam} {sub}"
    for nid,val in [(1,fam),(2,sub),(4,full),(6,(fam+"-"+sub).replace(" ",""))]:
        n.setName(val,nid,3,1,0x409); n.setName(val,nid,1,0,0)
    o=m['OS/2']; o.fsType=0; o.usWeightClass=700 if bold else 400
    o.fsSelection = (0x20 if bold else 0)|(0x01 if italic else 0)|(0x40 if not(bold or italic) else 0)
    m['head'].macStyle=(1 if bold else 0)|(2 if italic else 0)
    m.save(out)
build("Newsreader Text","Regular","normal",400,14,False,False,"NewsreaderText-Regular.ttf")
build("Newsreader Text","Italic","italic",400,14,False,True,"NewsreaderText-Italic.ttf")
build("Newsreader Text","Bold","normal",600,14,True,False,"NewsreaderText-Bold.ttf")
build("Newsreader Display","Italic","italic",400,72,False,True,"NewsreaderDisplay-Italic.ttf")

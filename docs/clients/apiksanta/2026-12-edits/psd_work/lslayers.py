import sys
from psd_tools import PSDImage
from psdedit import SRC
p = PSDImage.open(SRC + sys.argv[1])
def walk(g, d=0):
    for l in g:
        t = repr(l.text)[:150] if l.kind == 'type' else ''
        print('  ' * d, l.kind, repr(l.name)[:40], l.bbox, '' if l.visible else 'СКРЫТ', t)
        if l.is_group(): walk(l, d + 1)
walk(p)

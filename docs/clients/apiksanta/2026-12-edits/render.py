import fitz, json, sys
doc=fitz.open(sys.argv[1]); out=sys.argv[2]
n=0; idx={}
for pno,page in enumerate(doc,1):
    anns=list(page.annots() or [])
    marks=[]
    for a in anns:
        n+=1; marks.append((n,a.rect)); idx[a.xref]=n
    # delete annots so icons don't clutter, then draw markers
    for a in anns: page.delete_annot(a)
    for k,r in marks:
        c=fitz.Point(r.x0+8,r.y0+8); rad=page.rect.width*0.012
        page.draw_circle(c,rad,color=(1,0,0),fill=(1,0.9,0),width=2)
        page.insert_text(fitz.Point(c.x-rad*0.75,c.y+rad*0.45),str(k),fontsize=rad*1.2,color=(0.8,0,0))
    pix=page.get_pixmap(dpi=None,matrix=fitz.Matrix(1600/page.rect.width,1600/page.rect.width))
    pix.save(f"{out}/p{pno:02d}.png")
json.dump(idx,open(f"{out}/idx.json","w"))
print(doc.page_count, page.rect)

import fitz, json, sys
doc = fitz.open(sys.argv[1])
out=[]
for pno,page in enumerate(doc,1):
    W,H=page.rect.width,page.rect.height
    for a in page.annots() or []:
        info=a.info
        r=a.rect
        # text under annotation area (for highlights etc.)
        under=""
        if a.type[1] in ("Highlight","StrikeOut","Underline","Squiggly"):
            under=page.get_textbox(r)
        out.append(dict(page=pno,type=a.type[1],author=info.get("title"),content=info.get("content"),subject=info.get("subject"),
            date=info.get("modDate") or info.get("creationDate"),x=round(r.x0/W,3),y=round(r.y0/H,3),w=round(r.width/W,3),h=round(r.height/H,3),
            irt=a.irt_xref if hasattr(a,'irt_xref') else None,xref=a.xref,under=under))
print(json.dumps(out,ensure_ascii=False,indent=1))

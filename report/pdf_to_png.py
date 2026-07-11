import sys
import fitz

def main(pdf_path, out_prefix, dpi=110, max_pages=None):
    doc = fitz.open(pdf_path)
    n = len(doc) if max_pages is None else min(max_pages, len(doc))
    for i in range(n):
        page = doc[i]
        pix = page.get_pixmap(dpi=dpi)
        out = f"{out_prefix}-{i+1:02d}.png"
        pix.save(out)
        print("wrote", out)
    print("total pages:", len(doc))

if __name__ == "__main__":
    pdf_path = sys.argv[1]
    out_prefix = sys.argv[2]
    max_pages = int(sys.argv[3]) if len(sys.argv) > 3 else None
    main(pdf_path, out_prefix, max_pages=max_pages)

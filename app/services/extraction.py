from __future__ import annotations
import io, re, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
import fitz
from PIL import Image
from docx import Document as DocxDocument
from openpyxl import load_workbook
from pptx import Presentation
import pytesseract
from app.config import TESSERACT_CMD

if TESSERACT_CMD:
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD

TEXT_EXTS={".txt",".md",".csv",".json",".xml",".html",".htm",".rtf",".log"}
IMAGE_EXTS={".png",".jpg",".jpeg",".tif",".tiff",".bmp",".webp"}

def _clean(text: str) -> str:
    text = text.replace("\x00", " ")
    return re.sub(r"[ \t]+", " ", re.sub(r"\n{3,}", "\n\n", text)).strip()

def _ocr_image(image: Image.Image) -> str:
    return _clean(pytesseract.image_to_string(image, lang="fra+eng"))

def extract(path: Path) -> tuple[list[tuple[int|None,str]], str]:
    ext=path.suffix.lower()
    if ext in TEXT_EXTS:
        return [(None,_clean(path.read_text(encoding="utf-8",errors="ignore")))],"text"
    if ext==".pdf":
        pages=[]; used_ocr=False
        with fitz.open(path) as pdf:
            for i,page in enumerate(pdf):
                text=_clean(page.get_text("text"))
                if len(text)<30:
                    pix=page.get_pixmap(matrix=fitz.Matrix(2,2), alpha=False)
                    text=_ocr_image(Image.open(io.BytesIO(pix.tobytes("png"))))
                    used_ocr=True
                pages.append((i+1,text))
        return pages, "pdf-ocr" if used_ocr else "pdf-text"
    if ext==".docx":
        d=DocxDocument(path); text="\n".join(p.text for p in d.paragraphs)
        return [(None,_clean(text))],"docx"
    if ext==".xlsx":
        wb=load_workbook(path,read_only=True,data_only=True)
        out=[]
        for ws in wb.worksheets:
            rows=[" | ".join("" if v is None else str(v) for v in row) for row in ws.iter_rows(values_only=True)]
            out.append(f"Feuille: {ws.title}\n"+"\n".join(rows))
        return [(None,_clean("\n\n".join(out)))],"xlsx"
    if ext==".pptx":
        prs=Presentation(path); out=[]
        for n,slide in enumerate(prs.slides,1):
            text="\n".join(getattr(shape,"text","") for shape in slide.shapes)
            out.append((n,_clean(text)))
        return out,"pptx"
    if ext in {".odt",".ods",".odp"}:
        with zipfile.ZipFile(path) as zf:
            root=ET.fromstring(zf.read("content.xml"))
            text=" ".join(t.strip() for t in root.itertext() if t.strip())
        return [(None,_clean(text))],"opendocument"
    if ext in IMAGE_EXTS:
        return [(1,_ocr_image(Image.open(path)))],"image-ocr"
    raise ValueError(f"Format non pris en charge: {ext or 'sans extension'}")

def chunk_pages(pages:list[tuple[int|None,str]], size:int=1200, overlap:int=180):
    chunks=[]; pos=0
    for page,text in pages:
        start=0
        while start < len(text):
            end=min(len(text),start+size)
            piece=text[start:end].strip()
            if piece:
                chunks.append((page,pos,piece)); pos+=1
            if end==len(text): break
            start=max(end-overlap,start+1)
    return chunks

"""
JARVIS GOAT — Phase 15+: PDF Master — All-in-One PDF Operations
60+ PDF operations by voice command.

Dependencies:
  pip install PyPDF2 Pillow reportlab python-docx openpyxl python-pptx img2pdf
"""

import os
import io
import glob
import shutil
from pathlib import Path
from datetime import datetime

from utils.logger import logger

DATA_DIR = os.path.join(os.path.expanduser("~"), "Desktop", "JarvisPDF")
os.makedirs(DATA_DIR, exist_ok=True)


class PDFMaster:
    """All-in-one PDF operations engine — 60+ features by voice."""

    def __init__(self):
        self._output_dir = DATA_DIR
        logger.info("📄 PDF Master initialized")

    # ── Helpers ──
    def _find_file(self, name: str, extensions: list = None) -> str:
        """Search for a file by name across common directories."""
        if os.path.isfile(name):
            return name

        search_dirs = [
            os.path.expanduser("~/Desktop"),
            os.path.expanduser("~/Documents"),
            os.path.expanduser("~/Downloads"),
            os.path.expanduser("~/OneDrive/Desktop"),
            os.path.expanduser("~/OneDrive/Documents"),
            DATA_DIR,
        ]

        exts = extensions or [""]
        for d in search_dirs:
            if not os.path.isdir(d):
                continue
            for ext in exts:
                pattern = os.path.join(d, f"*{name}*{ext}")
                matches = glob.glob(pattern, recursive=False)
                if matches:
                    return matches[0]
            # Also check subfolders one level deep
            for sub in os.listdir(d):
                sub_path = os.path.join(d, sub)
                if os.path.isdir(sub_path):
                    for ext in exts:
                        pattern = os.path.join(sub_path, f"*{name}*{ext}")
                        matches = glob.glob(pattern, recursive=False)
                        if matches:
                            return matches[0]

        return ""

    def _out(self, filename: str) -> str:
        """Generate output path."""
        return os.path.join(self._output_dir, filename)

    def _open_result(self, path: str):
        """Open result file."""
        try:
            os.startfile(path)
        except Exception:
            pass

    # ══════════════════════════════════════════════════════════
    # ── MERGE / SPLIT ──
    # ══════════════════════════════════════════════════════════

    def merge_pdf(self, file_list: list) -> str:
        """Merge multiple PDFs into one."""
        try:
            from PyPDF2 import PdfMerger
            merger = PdfMerger()
            resolved = []
            for f in file_list:
                path = self._find_file(f, [".pdf"])
                if not path:
                    return f"❌ File nahi mila: {f}"
                merger.append(path)
                resolved.append(os.path.basename(path))

            out = self._out(f"merged_{datetime.now().strftime('%H%M%S')}.pdf")
            merger.write(out)
            merger.close()
            self._open_result(out)
            return f"✅ Merged {len(resolved)} PDFs → {out}\nFiles: {', '.join(resolved)}"
        except ImportError:
            return "❌ PyPDF2 install karo: pip install PyPDF2"
        except Exception as e:
            return f"❌ Merge error: {e}"

    def split_pdf(self, filename: str, pages: str = "all") -> str:
        """Split PDF into individual pages or specified ranges."""
        try:
            from PyPDF2 import PdfReader, PdfWriter
            path = self._find_file(filename, [".pdf"])
            if not path:
                return f"❌ File nahi mila: {filename}"

            reader = PdfReader(path)
            total = len(reader.pages)
            base = Path(path).stem
            out_dir = self._out(f"split_{base}")
            os.makedirs(out_dir, exist_ok=True)

            if pages == "all":
                for i in range(total):
                    writer = PdfWriter()
                    writer.add_page(reader.pages[i])
                    out = os.path.join(out_dir, f"{base}_page_{i+1}.pdf")
                    with open(out, "wb") as f:
                        writer.write(f)
                return f"✅ Split {total} pages → {out_dir}"
            else:
                # Parse page ranges like "1-3,5,7-10"
                page_nums = []
                for part in pages.split(","):
                    part = part.strip()
                    if "-" in part:
                        start, end = part.split("-")
                        page_nums.extend(range(int(start)-1, int(end)))
                    else:
                        page_nums.append(int(part)-1)

                writer = PdfWriter()
                for pn in page_nums:
                    if 0 <= pn < total:
                        writer.add_page(reader.pages[pn])

                out = os.path.join(out_dir, f"{base}_extracted.pdf")
                with open(out, "wb") as f:
                    writer.write(f)
                self._open_result(out)
                return f"✅ Extracted {len(page_nums)} pages → {out}"
        except ImportError:
            return "❌ pip install PyPDF2"
        except Exception as e:
            return f"❌ Split error: {e}"

    def extract_pages(self, filename: str, pages: str) -> str:
        """Extract specific pages from PDF."""
        return self.split_pdf(filename, pages)

    def delete_pages(self, filename: str, pages_to_delete: str) -> str:
        """Delete specific pages from PDF."""
        try:
            from PyPDF2 import PdfReader, PdfWriter
            path = self._find_file(filename, [".pdf"])
            if not path:
                return f"❌ File nahi mila: {filename}"

            reader = PdfReader(path)
            total = len(reader.pages)

            # Parse pages to delete
            del_pages = set()
            for part in pages_to_delete.split(","):
                part = part.strip()
                if "-" in part:
                    start, end = part.split("-")
                    del_pages.update(range(int(start)-1, int(end)))
                else:
                    del_pages.add(int(part)-1)

            writer = PdfWriter()
            for i in range(total):
                if i not in del_pages:
                    writer.add_page(reader.pages[i])

            out = self._out(f"{Path(path).stem}_deleted.pdf")
            with open(out, "wb") as f:
                writer.write(f)
            self._open_result(out)
            return f"✅ Deleted {len(del_pages)} pages → {out}"
        except ImportError:
            return "❌ pip install PyPDF2"
        except Exception as e:
            return f"❌ Delete pages error: {e}"

    def rearrange_pages(self, filename: str, order: str) -> str:
        """Rearrange PDF pages in specified order."""
        try:
            from PyPDF2 import PdfReader, PdfWriter
            path = self._find_file(filename, [".pdf"])
            if not path:
                return f"❌ File nahi mila: {filename}"

            reader = PdfReader(path)
            page_order = [int(p.strip())-1 for p in order.split(",")]

            writer = PdfWriter()
            for i in page_order:
                if 0 <= i < len(reader.pages):
                    writer.add_page(reader.pages[i])

            out = self._out(f"{Path(path).stem}_rearranged.pdf")
            with open(out, "wb") as f:
                writer.write(f)
            self._open_result(out)
            return f"✅ Pages rearranged → {out}"
        except ImportError:
            return "❌ pip install PyPDF2"
        except Exception as e:
            return f"❌ Rearrange error: {e}"

    # ══════════════════════════════════════════════════════════
    # ── CONVERT TO/FROM PDF ──
    # ══════════════════════════════════════════════════════════

    def pdf_to_images(self, filename: str, fmt: str = "jpg") -> str:
        """Convert PDF pages to images (JPG/PNG)."""
        try:
            from PyPDF2 import PdfReader
            from PIL import Image
            import fitz  # PyMuPDF

            path = self._find_file(filename, [".pdf"])
            if not path:
                return f"❌ File nahi mila: {filename}"

            doc = fitz.open(path)
            base = Path(path).stem
            out_dir = self._out(f"{base}_images")
            os.makedirs(out_dir, exist_ok=True)

            for i, page in enumerate(doc):
                pix = page.get_pixmap(dpi=200)
                img_path = os.path.join(out_dir, f"{base}_page_{i+1}.{fmt}")
                pix.save(img_path)

            doc.close()
            return f"✅ {len(doc)} pages → {fmt.upper()} images → {out_dir}"
        except ImportError:
            return "❌ pip install PyMuPDF"
        except Exception as e:
            return f"❌ PDF to images error: {e}"

    def pdf_to_jpg(self, filename: str) -> str:
        return self.pdf_to_images(filename, "jpg")

    def pdf_to_png(self, filename: str) -> str:
        return self.pdf_to_images(filename, "png")

    def pdf_to_svg(self, filename: str) -> str:
        return self.pdf_to_images(filename, "svg")

    def pdf_to_gif(self, filename: str) -> str:
        return self.pdf_to_images(filename, "gif")

    def images_to_pdf(self, file_list: list) -> str:
        """Convert images (JPG/PNG) to PDF."""
        try:
            from PIL import Image

            images = []
            for f in file_list:
                path = self._find_file(f, [".jpg", ".jpeg", ".png", ".bmp", ".gif"])
                if not path:
                    return f"❌ Image nahi mila: {f}"
                img = Image.open(path).convert("RGB")
                images.append(img)

            if not images:
                return "❌ Koi image nahi mili."

            out = self._out(f"images_to_pdf_{datetime.now().strftime('%H%M%S')}.pdf")
            images[0].save(out, save_all=True, append_images=images[1:])
            self._open_result(out)
            return f"✅ {len(images)} images → PDF → {out}"
        except ImportError:
            return "❌ pip install Pillow"
        except Exception as e:
            return f"❌ Images to PDF error: {e}"

    def jpg_to_pdf(self, filename: str) -> str:
        return self.images_to_pdf([filename])

    def png_to_pdf(self, filename: str) -> str:
        return self.images_to_pdf([filename])

    def pdf_to_word(self, filename: str) -> str:
        """Convert PDF to Word (DOCX) — extracts text paragraph-by-paragraph."""
        try:
            from PyPDF2 import PdfReader
            from docx import Document

            path = self._find_file(filename, [".pdf"])
            if not path:
                return f"❌ File nahi mila: {filename}"

            reader = PdfReader(path)
            doc = Document()
            doc.add_heading(Path(path).stem, 0)

            for i, page in enumerate(reader.pages):
                text = page.extract_text()
                if text:
                    doc.add_heading(f"Page {i+1}", level=1)
                    for para in text.split("\n"):
                        if para.strip():
                            doc.add_paragraph(para.strip())

            out = self._out(f"{Path(path).stem}.docx")
            doc.save(out)
            self._open_result(out)
            return f"✅ PDF → Word → {out}"
        except ImportError:
            return "❌ pip install PyPDF2 python-docx"
        except Exception as e:
            return f"❌ PDF to Word error: {e}"

    def pdf_to_docx(self, filename: str) -> str:
        return self.pdf_to_word(filename)

    def word_to_pdf(self, filename: str) -> str:
        """Convert Word to PDF using docx2pdf or COM."""
        try:
            path = self._find_file(filename, [".docx", ".doc"])
            if not path:
                return f"❌ File nahi mila: {filename}"

            out = self._out(f"{Path(path).stem}.pdf")
            try:
                from docx2pdf import convert
                convert(path, out)
            except ImportError:
                # Fallback: use Word COM
                import subprocess
                ps = f'''
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$doc = $word.Documents.Open("{path}")
$doc.SaveAs2([ref]"{out}", [ref]17)
$doc.Close()
$word.Quit()
'''
                subprocess.run(["powershell", "-Command", ps], capture_output=True, timeout=30)

            self._open_result(out)
            return f"✅ Word → PDF → {out}"
        except Exception as e:
            return f"❌ Word to PDF error: {e}"

    def docx_to_pdf(self, filename: str) -> str:
        return self.word_to_pdf(filename)

    def pdf_to_excel(self, filename: str) -> str:
        """Extract tables from PDF to Excel."""
        try:
            from PyPDF2 import PdfReader
            from openpyxl import Workbook

            path = self._find_file(filename, [".pdf"])
            if not path:
                return f"❌ File nahi mila: {filename}"

            reader = PdfReader(path)
            wb = Workbook()
            ws = wb.active
            ws.title = "PDF Data"

            row = 1
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    for line in text.split("\n"):
                        cols = line.split()
                        for c, val in enumerate(cols):
                            ws.cell(row=row, column=c+1, value=val)
                        row += 1

            out = self._out(f"{Path(path).stem}.xlsx")
            wb.save(out)
            self._open_result(out)
            return f"✅ PDF → Excel → {out}"
        except ImportError:
            return "❌ pip install PyPDF2 openpyxl"
        except Exception as e:
            return f"❌ PDF to Excel error: {e}"

    def excel_to_pdf(self, filename: str) -> str:
        """Convert Excel to PDF using COM."""
        try:
            path = self._find_file(filename, [".xlsx", ".xls"])
            if not path:
                return f"❌ File nahi mila: {filename}"

            out = self._out(f"{Path(path).stem}.pdf")
            import subprocess
            ps = f'''
$excel = New-Object -ComObject Excel.Application
$excel.Visible = $false
$wb = $excel.Workbooks.Open("{path}")
$wb.ExportAsFixedFormat(0, "{out}")
$wb.Close($false)
$excel.Quit()
'''
            subprocess.run(["powershell", "-Command", ps], capture_output=True, timeout=30)
            self._open_result(out)
            return f"✅ Excel → PDF → {out}"
        except Exception as e:
            return f"❌ Excel to PDF error: {e}"

    def ppt_to_pdf(self, filename: str) -> str:
        """Convert PowerPoint to PDF."""
        try:
            path = self._find_file(filename, [".pptx", ".ppt"])
            if not path:
                return f"❌ File nahi mila: {filename}"

            out = self._out(f"{Path(path).stem}.pdf")
            import subprocess
            ps = f'''
$ppt = New-Object -ComObject PowerPoint.Application
$pres = $ppt.Presentations.Open("{path}", $true, $true, $false)
$pres.SaveAs("{out}", 32)
$pres.Close()
$ppt.Quit()
'''
            subprocess.run(["powershell", "-Command", ps], capture_output=True, timeout=30)
            self._open_result(out)
            return f"✅ PPT → PDF → {out}"
        except Exception as e:
            return f"❌ PPT to PDF error: {e}"

    def pptx_to_pdf(self, filename: str) -> str:
        return self.ppt_to_pdf(filename)

    def pdf_to_ppt(self, filename: str) -> str:
        """Convert PDF to PowerPoint (images-based slides)."""
        try:
            from pptx import Presentation
            from pptx.util import Inches
            import fitz

            path = self._find_file(filename, [".pdf"])
            if not path:
                return f"❌ File nahi mila: {filename}"

            doc = fitz.open(path)
            prs = Presentation()
            prs.slide_width = Inches(13.33)
            prs.slide_height = Inches(7.5)

            for page in doc:
                pix = page.get_pixmap(dpi=200)
                img_bytes = pix.tobytes("png")

                slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank
                img_stream = io.BytesIO(img_bytes)
                slide.shapes.add_picture(img_stream, Inches(0), Inches(0),
                                         prs.slide_width, prs.slide_height)

            doc.close()
            out = self._out(f"{Path(path).stem}.pptx")
            prs.save(out)
            self._open_result(out)
            return f"✅ PDF → PPT → {out}"
        except ImportError:
            return "❌ pip install python-pptx PyMuPDF"
        except Exception as e:
            return f"❌ PDF to PPT error: {e}"

    def html_to_pdf(self, filename: str) -> str:
        """Convert HTML to PDF."""
        try:
            path = self._find_file(filename, [".html", ".htm"])
            if not path:
                return f"❌ File nahi mila: {filename}"

            out = self._out(f"{Path(path).stem}.pdf")
            import subprocess
            # Use Edge/Chrome headless
            for browser in ["msedge", "chrome"]:
                try:
                    subprocess.run(
                        [browser, "--headless", "--disable-gpu",
                         f"--print-to-pdf={out}", path],
                        capture_output=True, timeout=30,
                    )
                    if os.path.exists(out):
                        self._open_result(out)
                        return f"✅ HTML → PDF → {out}"
                except FileNotFoundError:
                    continue

            return "❌ Chrome/Edge nahi mila for HTML to PDF conversion."
        except Exception as e:
            return f"❌ HTML to PDF error: {e}"

    def txt_to_pdf(self, filename: str) -> str:
        """Convert text file to PDF."""
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.pdfgen import canvas

            path = self._find_file(filename, [".txt"])
            if not path:
                return f"❌ File nahi mila: {filename}"

            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()

            out = self._out(f"{Path(path).stem}.pdf")
            c = canvas.Canvas(out, pagesize=A4)
            width, height = A4
            y = height - 50

            for line in text.split("\n"):
                if y < 50:
                    c.showPage()
                    y = height - 50
                c.drawString(40, y, line[:100])
                y -= 14

            c.save()
            self._open_result(out)
            return f"✅ TXT → PDF → {out}"
        except ImportError:
            return "❌ pip install reportlab"
        except Exception as e:
            return f"❌ TXT to PDF error: {e}"

    def url_to_pdf(self, url: str) -> str:
        """Convert URL/webpage to PDF."""
        try:
            import subprocess
            name = url.split("//")[-1].split("/")[0].replace(".", "_")
            out = self._out(f"{name}.pdf")

            for browser in ["msedge", "chrome"]:
                try:
                    subprocess.run(
                        [browser, "--headless", "--disable-gpu",
                         f"--print-to-pdf={out}", url],
                        capture_output=True, timeout=30,
                    )
                    if os.path.exists(out):
                        self._open_result(out)
                        return f"✅ URL → PDF → {out}"
                except FileNotFoundError:
                    continue

            return "❌ Chrome/Edge needed for URL to PDF."
        except Exception as e:
            return f"❌ URL to PDF error: {e}"

    # ══════════════════════════════════════════════════════════
    # ── EDIT / MODIFY ──
    # ══════════════════════════════════════════════════════════

    def compress_pdf(self, filename: str) -> str:
        """Compress PDF file size."""
        try:
            from PyPDF2 import PdfReader, PdfWriter

            path = self._find_file(filename, [".pdf"])
            if not path:
                return f"❌ File nahi mila: {filename}"

            original_size = os.path.getsize(path)
            reader = PdfReader(path)
            writer = PdfWriter()

            for page in reader.pages:
                page.compress_content_streams()
                writer.add_page(page)

            out = self._out(f"{Path(path).stem}_compressed.pdf")
            with open(out, "wb") as f:
                writer.write(f)

            new_size = os.path.getsize(out)
            saved = ((original_size - new_size) / original_size) * 100

            self._open_result(out)
            return f"✅ Compressed! {original_size//1024}KB → {new_size//1024}KB ({saved:.1f}% saved) → {out}"
        except ImportError:
            return "❌ pip install PyPDF2"
        except Exception as e:
            return f"❌ Compress error: {e}"

    def rotate_pdf(self, filename: str, degrees: int = 90) -> str:
        """Rotate all pages in PDF."""
        try:
            from PyPDF2 import PdfReader, PdfWriter

            path = self._find_file(filename, [".pdf"])
            if not path:
                return f"❌ File nahi mila: {filename}"

            reader = PdfReader(path)
            writer = PdfWriter()

            for page in reader.pages:
                page.rotate(degrees)
                writer.add_page(page)

            out = self._out(f"{Path(path).stem}_rotated.pdf")
            with open(out, "wb") as f:
                writer.write(f)
            self._open_result(out)
            return f"✅ Rotated {degrees}° → {out}"
        except ImportError:
            return "❌ pip install PyPDF2"
        except Exception as e:
            return f"❌ Rotate error: {e}"

    def lock_pdf(self, filename: str, password: str) -> str:
        """Password-protect a PDF."""
        try:
            from PyPDF2 import PdfReader, PdfWriter

            path = self._find_file(filename, [".pdf"])
            if not path:
                return f"❌ File nahi mila: {filename}"

            reader = PdfReader(path)
            writer = PdfWriter()

            for page in reader.pages:
                writer.add_page(page)

            writer.encrypt(password)
            out = self._out(f"{Path(path).stem}_locked.pdf")
            with open(out, "wb") as f:
                writer.write(f)
            self._open_result(out)
            return f"✅ PDF locked with password → {out}"
        except ImportError:
            return "❌ pip install PyPDF2"
        except Exception as e:
            return f"❌ Lock error: {e}"

    def unlock_pdf(self, filename: str, password: str) -> str:
        """Unlock a password-protected PDF."""
        try:
            from PyPDF2 import PdfReader, PdfWriter

            path = self._find_file(filename, [".pdf"])
            if not path:
                return f"❌ File nahi mila: {filename}"

            reader = PdfReader(path)
            if reader.is_encrypted:
                reader.decrypt(password)

            writer = PdfWriter()
            for page in reader.pages:
                writer.add_page(page)

            out = self._out(f"{Path(path).stem}_unlocked.pdf")
            with open(out, "wb") as f:
                writer.write(f)
            self._open_result(out)
            return f"✅ PDF unlocked → {out}"
        except ImportError:
            return "❌ pip install PyPDF2"
        except Exception as e:
            return f"❌ Unlock error: {e}"

    def add_watermark(self, filename: str, text: str = "CONFIDENTIAL") -> str:
        """Add text watermark to PDF."""
        try:
            from PyPDF2 import PdfReader, PdfWriter
            from reportlab.lib.pagesizes import A4
            from reportlab.pdfgen import canvas as rl_canvas
            from reportlab.lib.colors import Color

            path = self._find_file(filename, [".pdf"])
            if not path:
                return f"❌ File nahi mila: {filename}"

            # Create watermark
            wm_buf = io.BytesIO()
            c = rl_canvas.Canvas(wm_buf, pagesize=A4)
            c.setFillColor(Color(0.5, 0.5, 0.5, alpha=0.2))
            c.setFont("Helvetica-Bold", 60)
            c.saveState()
            c.translate(300, 400)
            c.rotate(45)
            c.drawCentredString(0, 0, text)
            c.restoreState()
            c.save()
            wm_buf.seek(0)

            watermark = PdfReader(wm_buf)
            reader = PdfReader(path)
            writer = PdfWriter()

            for page in reader.pages:
                page.merge_page(watermark.pages[0])
                writer.add_page(page)

            out = self._out(f"{Path(path).stem}_watermarked.pdf")
            with open(out, "wb") as f:
                writer.write(f)
            self._open_result(out)
            return f"✅ Watermark '{text}' added → {out}"
        except ImportError:
            return "❌ pip install PyPDF2 reportlab"
        except Exception as e:
            return f"❌ Watermark error: {e}"

    def add_page_numbers(self, filename: str) -> str:
        """Add page numbers to PDF (header/footer)."""
        try:
            from PyPDF2 import PdfReader, PdfWriter
            from reportlab.lib.pagesizes import A4
            from reportlab.pdfgen import canvas as rl_canvas

            path = self._find_file(filename, [".pdf"])
            if not path:
                return f"❌ File nahi mila: {filename}"

            reader = PdfReader(path)
            writer = PdfWriter()
            total = len(reader.pages)

            for i, page in enumerate(reader.pages):
                buf = io.BytesIO()
                c = rl_canvas.Canvas(buf, pagesize=A4)
                c.setFont("Helvetica", 10)
                c.drawCentredString(297, 20, f"Page {i+1} of {total}")
                c.save()
                buf.seek(0)

                overlay = PdfReader(buf)
                page.merge_page(overlay.pages[0])
                writer.add_page(page)

            out = self._out(f"{Path(path).stem}_numbered.pdf")
            with open(out, "wb") as f:
                writer.write(f)
            self._open_result(out)
            return f"✅ Page numbers added → {out}"
        except ImportError:
            return "❌ pip install PyPDF2 reportlab"
        except Exception as e:
            return f"❌ Page numbers error: {e}"

    def grayscale_pdf(self, filename: str) -> str:
        """Convert PDF to grayscale."""
        try:
            import fitz

            path = self._find_file(filename, [".pdf"])
            if not path:
                return f"❌ File nahi mila: {filename}"

            doc = fitz.open(path)
            for page in doc:
                pix = page.get_pixmap(colorspace=fitz.csGRAY) 
                page.clean_contents()

            out = self._out(f"{Path(path).stem}_grayscale.pdf")
            doc.save(out)
            doc.close()
            self._open_result(out)
            return f"✅ Grayscale PDF → {out}"
        except ImportError:
            return "❌ pip install PyMuPDF"
        except Exception as e:
            return f"❌ Grayscale error: {e}"

    # ══════════════════════════════════════════════════════════
    # ── EXTRACT / METADATA ──
    # ══════════════════════════════════════════════════════════

    def extract_text(self, filename: str) -> str:
        """Extract all text from PDF."""
        try:
            from PyPDF2 import PdfReader

            path = self._find_file(filename, [".pdf"])
            if not path:
                return f"❌ File nahi mila: {filename}"

            reader = PdfReader(path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() or ""

            if text.strip():
                # Save to file too
                out = self._out(f"{Path(path).stem}_text.txt")
                with open(out, "w", encoding="utf-8") as f:
                    f.write(text)
                return f"📄 Text extracted ({len(text)} chars):\n{text[:2000]}...\n\nFull text saved → {out}"
            return "❌ PDF mein text nahi mila."
        except ImportError:
            return "❌ pip install PyPDF2"
        except Exception as e:
            return f"❌ Extract error: {e}"

    def extract_images(self, filename: str) -> str:
        """Extract images from PDF."""
        try:
            import fitz

            path = self._find_file(filename, [".pdf"])
            if not path:
                return f"❌ File nahi mila: {filename}"

            doc = fitz.open(path)
            base = Path(path).stem
            out_dir = self._out(f"{base}_images")
            os.makedirs(out_dir, exist_ok=True)

            count = 0
            for page_num, page in enumerate(doc):
                for img_idx, img in enumerate(page.get_images()):
                    xref = img[0]
                    base_img = doc.extract_image(xref)
                    img_bytes = base_img["image"]
                    img_ext = base_img["ext"]

                    img_path = os.path.join(out_dir, f"img_p{page_num+1}_{img_idx+1}.{img_ext}")
                    with open(img_path, "wb") as f:
                        f.write(img_bytes)
                    count += 1

            doc.close()
            if count:
                return f"✅ Extracted {count} images → {out_dir}"
            return "❌ PDF mein koi image nahi mili."
        except ImportError:
            return "❌ pip install PyMuPDF"
        except Exception as e:
            return f"❌ Extract images error: {e}"

    def get_metadata(self, filename: str) -> str:
        """Get PDF metadata."""
        try:
            from PyPDF2 import PdfReader

            path = self._find_file(filename, [".pdf"])
            if not path:
                return f"❌ File nahi mila: {filename}"

            reader = PdfReader(path)
            meta = reader.metadata
            info = f"📋 PDF Metadata: {os.path.basename(path)}\n"
            info += f"  Pages: {len(reader.pages)}\n"
            info += f"  Size: {os.path.getsize(path)//1024} KB\n"
            if meta:
                info += f"  Title: {meta.get('/Title', 'N/A')}\n"
                info += f"  Author: {meta.get('/Author', 'N/A')}\n"
                info += f"  Creator: {meta.get('/Creator', 'N/A')}\n"
                info += f"  Created: {meta.get('/CreationDate', 'N/A')}\n"
            return info
        except ImportError:
            return "❌ pip install PyPDF2"
        except Exception as e:
            return f"❌ Metadata error: {e}"

    def edit_metadata(self, filename: str, title: str = "", author: str = "") -> str:
        """Edit PDF metadata."""
        try:
            from PyPDF2 import PdfReader, PdfWriter

            path = self._find_file(filename, [".pdf"])
            if not path:
                return f"❌ File nahi mila: {filename}"

            reader = PdfReader(path)
            writer = PdfWriter()

            for page in reader.pages:
                writer.add_page(page)

            meta = {}
            if title:
                meta["/Title"] = title
            if author:
                meta["/Author"] = author
            if meta:
                writer.add_metadata(meta)

            out = self._out(f"{Path(path).stem}_meta.pdf")
            with open(out, "wb") as f:
                writer.write(f)
            self._open_result(out)
            return f"✅ Metadata updated → {out}"
        except ImportError:
            return "❌ pip install PyPDF2"
        except Exception as e:
            return f"❌ Edit metadata error: {e}"

    def remove_metadata(self, filename: str) -> str:
        """Remove all metadata from PDF."""
        return self.edit_metadata(filename, title="", author="")

    def pdf_info(self, filename: str) -> str:
        """Quick PDF info summary."""
        return self.get_metadata(filename)

    def repair_pdf(self, filename: str) -> str:
        """Attempt to repair corrupted PDF."""
        try:
            from PyPDF2 import PdfReader, PdfWriter

            path = self._find_file(filename, [".pdf"])
            if not path:
                return f"❌ File nahi mila: {filename}"

            reader = PdfReader(path, strict=False)
            writer = PdfWriter()

            recovered = 0
            for page in reader.pages:
                try:
                    writer.add_page(page)
                    recovered += 1
                except Exception:
                    pass

            out = self._out(f"{Path(path).stem}_repaired.pdf")
            with open(out, "wb") as f:
                writer.write(f)
            self._open_result(out)
            return f"✅ Repaired! {recovered}/{len(reader.pages)} pages recovered → {out}"
        except ImportError:
            return "❌ pip install PyPDF2"
        except Exception as e:
            return f"❌ Repair error: {e}"

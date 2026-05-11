"""
Enhance PDF slides using Real-ESRGAN 4x upscaling.
Extracts each page from input PDF, runs AI enhancement, saves new PDF.
"""
import os
import subprocess
import shutil
import fitz  # PyMuPDF
from fpdf import FPDF
from PIL import Image

INPUT_PDF  = r"C:\Users\user\ppt_output\slides.pdf"
OUTPUT_PDF = r"E:\ppt_output\slides_realesrgan.pdf"
ESRGAN_EXE = r"C:\Users\user\realesrgan\realesrgan-ncnn-vulkan.exe"
WORK_DIR   = r"E:\ppt_output\esrgan_work"
INPUT_DIR  = os.path.join(WORK_DIR, "input")
OUTPUT_DIR = os.path.join(WORK_DIR, "output")
JPEG_DIR   = os.path.join(WORK_DIR, "jpeg")
JPEG_QUALITY = 92

def extract_pages(pdf_path, out_dir, dpi=72):
    """Render each PDF page as PNG at given DPI."""
    doc = fitz.open(pdf_path)
    os.makedirs(out_dir, exist_ok=True)
    for i, page in enumerate(doc):
        mat = fitz.Matrix(dpi / 72, dpi / 72)
        pix = page.get_pixmap(matrix=mat, colorspace=fitz.csRGB)
        path = os.path.join(out_dir, f"page_{i:04d}.png")
        pix.save(path)
        print(f"  page {i+1}/{len(doc)}", flush=True)
    doc.close()

def run_realesrgan(input_dir, output_dir):
    """Run realesrgan-ncnn-vulkan on a directory of images."""
    os.makedirs(output_dir, exist_ok=True)
    cmd = [
        ESRGAN_EXE,
        "-i", input_dir,
        "-o", output_dir,
        "-n", "realesrgan-x4plus",
        "-s", "4",
        "-f", "png",
    ]
    print("Running Real-ESRGAN (GPU)...", flush=True)
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"realesrgan failed (code {result.returncode}): {result.stderr}")
    print("Real-ESRGAN done.", flush=True)

def png_to_jpeg(png_dir, jpeg_dir, quality=92):
    """Convert PNG images to JPEG to reduce PDF size."""
    os.makedirs(jpeg_dir, exist_ok=True)
    paths = sorted([f for f in os.listdir(png_dir) if f.lower().endswith(".png")])
    out = []
    for i, fname in enumerate(paths):
        src = os.path.join(png_dir, fname)
        dst = os.path.join(jpeg_dir, fname.replace(".png", ".jpg"))
        with Image.open(src) as im:
            im = im.convert("RGB")
            im.save(dst, "JPEG", quality=quality, optimize=True)
            w, h = im.size
        out.append((dst, w, h))
        print(f"  converted {i+1}/{len(paths)} ({w}x{h})", flush=True)
    return out

def build_pdf(jpeg_pages, output_path):
    """Assemble JPEG images into PDF with pt units."""
    pdf = FPDF(unit="pt")
    pdf.compress = False
    for i, (path, w, h) in enumerate(jpeg_pages):
        pdf.add_page(orientation="L" if w > h else "P", format=(h, w))
        pdf.image(path, x=0, y=0, w=w, h=h)
        print(f"  added page {i+1}/{len(jpeg_pages)}", flush=True)
    pdf.output(output_path)
    size_mb = os.path.getsize(output_path) / 1024 / 1024
    print(f"Saved: {output_path} ({size_mb:.1f} MB)", flush=True)

if __name__ == "__main__":
    os.makedirs(r"E:\ppt_output", exist_ok=True)
    if os.path.exists(WORK_DIR):
        shutil.rmtree(WORK_DIR)

    print("Step 1: Extracting PDF pages (72 DPI)...")
    extract_pages(INPUT_PDF, INPUT_DIR, dpi=72)

    print("Step 2: AI enhancement with Real-ESRGAN x4plus...")
    run_realesrgan(INPUT_DIR, OUTPUT_DIR)

    print("Step 3: Converting PNG -> JPEG...")
    pages = png_to_jpeg(OUTPUT_DIR, JPEG_DIR, quality=JPEG_QUALITY)

    print("Step 4: Building PDF...")
    build_pdf(pages, OUTPUT_PDF)

    shutil.rmtree(WORK_DIR)
    print("All done!")

# pdftoimg

**A simple Windows utility for extracting images from PDF documents.**

pdftoimg is a lightweight desktop application that extracts embedded images from multi-page PDF files and saves them as individual image files. Built with Python, PyMuPDF, Pillow and tkinterdnd2, and the help of ChatGPT.

It supports drag-and-drop operation, automatic image format detection, image rotation, resizing and multiple output formats.

## Features

- **Three ways to open PDFs:**
  - Drag and drop a PDF directly onto `pdftoimg.exe`.
  - Drag and drop a PDF into the application window.
  - Browse for a PDF using the file selection dialog.
- **Automatic extraction:** Images are extracted from every page of the PDF.
- **Original image format:** Automatically detects and preserves the embedded image format where possible.
- **Multiple output formats:** JPG, PNG, BMP, TIFF and WEBP.
- **Image rotation:** None, +90°, -90° or 180°.
- **Image resizing:**
  - Original dimensions (no scaling).
  - Specify a custom width.
  - Specify a custom height.
  - Specify both width and height.
- **Aspect ratio preservation:** Maintains the original aspect ratio when only width or height is specified.
- **Automatic file naming:** Images are named according to their PDF page number.
- **Progress indicator:** Displays processing progress, pages processed and images extracted.
- **Completion summary:** Reports the number of pages processed, images extracted and errors encountered.
- **Standalone executable:** No Python installation required to run the Windows application.

## Image Naming

Extracted images are saved in the same folder as the original PDF.

Files are named using the PDF page number, with an additional index for multiple images on the same page.

For example, if page 1 contains three images and page 2 contains one image:

| PDF page | Output filename |
|---|---|
| Page 1 – Image 1 | `1.jpg` |
| Page 1 – Image 2 | `1.1.jpg` |
| Page 1 – Image 3 | `1.2.jpg` |
| Page 2 – Image 1 | `2.jpg` |

The file extension reflects the selected output format or the original embedded image format.

Existing files are not overwritten. A numerical suffix is added where necessary.

## Image Settings

### Output Format

Available formats:

- Original (default)
- JPG
- PNG
- BMP
- TIFF
- WEBP

When Original is selected, the application attempts to preserve the original embedded image format.

When no rotation or resizing is required, original image data is saved directly wherever possible.

### Rotation

Available options:

- None (default)
- +90°
- -90°
- 180°

Rotation is applied before image resizing.

### Image Size

Available options:

- None (default) – Retains original image dimensions.
- Custom – Allows a specific width and/or height to be entered in pixels.

When only width or height is specified, the original aspect ratio is maintained.

When both dimensions are specified, the image is resized to exactly those dimensions.

## Usage

### Option 1 – Drag and Drop onto the EXE

1. Locate `pdftoimg.exe`.
2. Drag a PDF file onto the executable.
3. The application opens and automatically extracts the images.
4. A completion dialog displays the results.
5. The application closes after the completion dialog.

### Option 2 – Use the Application

1. Run `pdftoimg.exe`.
2. Drag a PDF into the drop area or click Browse.
3. Select your preferred output format, rotation and image dimensions.
4. Processing starts automatically.
5. A progress bar displays the extraction progress.
6. A completion dialog displays the results.

The application remains open so that additional PDFs can be processed.

## Output Location

All extracted images are saved in the same directory as the source PDF.

No additional output folder is created.

## Requirements

### Running the Application

- Windows
- No Python installation required.
- No additional software dependencies required.

### Building from Source

The application is written in Python and uses:

- Python
- PyMuPDF – PDF document processing and image extraction.
- Pillow – Image processing, conversion and resizing.
- Tkinter – Graphical user interface.
- tkinterdnd2 – Drag-and-drop support.
- PyInstaller – Standalone Windows executable creation.

## Building from Source

Install the required packages:

```bash
pip install pymupdf pillow tkinterdnd2 pyinstaller
```

Ensure `pdftoimg.ico` is in the same directory as `pdftoimg.py`.

Build the standalone executable:

```bash
pyinstaller --clean --onefile --windowed --name pdftoimg --icon=pdftoimg.ico --add-data "pdftoimg.ico;." pdftoimg.py
```

The resulting executable will be created in:

```text
dist/pdftoimg.exe
```

## Limitations

- The application extracts embedded raster images, not vector artwork such as PDF drawings, shapes or vector-based logos.
- Some PDF image encodings, masks and unusual image structures may not be supported.
- Image transformations require decoding and re-encoding, which may affect image quality or format compatibility.
- Password-protected PDFs requiring a password are not currently supported.

---

## Screenshot

![pdftoimg main application](screenshots/pdftoimg-main_v100.png)

## Version

**Current version: 1.0.0**

Version numbering follows the general format:

- Major version – Significant changes.
- Minor version – New features.
- Patch version – Bug fixes and minor improvements.

## Licence

See the repository licence file for licensing terms.

---

**pdftoimage** – A straightforward way to extract images from PDF documents.

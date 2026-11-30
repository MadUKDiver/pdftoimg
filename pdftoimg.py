
import os
import sys
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import pymupdf
from io import BytesIO

FORMATS = {
    "JPG": "JPEG",
    "PNG": "PNG",
    "BMP": "BMP",
    "TIFF": "TIFF",
    "WEBP": "WEBP"
}

APP_NAME = "pdftoimg"
APP_VERSION = "1.0.0"

class PDFToImg:

    def __init__(self, root):
        self.root = root
        self.root.title(f"{APP_NAME} v{APP_VERSION}")

        # Application icon
        try:
            if getattr(sys, 'frozen', False):
                icon_path = os.path.join(
                    sys._MEIPASS,
                    "pdftoimg.ico"
                )
            else:
                icon_path = os.path.join(
                    os.path.dirname(os.path.abspath(__file__)),
                    "pdftoimg.ico"
                )

            self.root.iconbitmap(icon_path)

        except Exception as error:
            print(f"Could not load application icon: {error}")
    
        self.root.geometry("540x420")
        self.root.minsize(480, 440)

        self.pdf_file = None
        self.processing = False
        self.close_after_processing = False
        self.document = None
        self.page_index = 0
        self.total_pages = 0
        self.image_count = 0
        self.error_count = 0
        self.format_var = tk.StringVar(value="Original")
        self.size_var = tk.StringVar(value="None")
        self.rotation_var = tk.StringVar(value="None")
        self.width_var = tk.StringVar()
        self.height_var = tk.StringVar()

        self.build_interface()

        # Accept a PDF passed as a command-line argument directly to the EXE
        if len(sys.argv) > 1:
            filename = sys.argv[1]

            if filename.lower().endswith(".pdf"):

                self.close_after_processing = True

                def open_and_process():
                    self.load_pdf(filename)

                    if self.pdf_file:
                        self.start_processing()
                    else:
                        self.root.destroy()

                self.root.after(500, open_and_process)

    def build_interface(self):
        main = ttk.Frame(self.root, padding=20)
        main.pack(fill="both", expand=True)

        ttk.Label(
            main,
            text=f"pdftoimg  |  v{APP_VERSION}",
            font=("Segoe UI", 17, "bold")
        ).pack(pady=(0, 0))

        ttk.Label(
            main,
            text="Extract images from PDF documents",
            foreground="gray",
            font=("Segoe UI", 9)
        ).pack(pady=(0, 8))

        # File selection area
        self.drop_area = tk.Label(
            main,
            text="DROP PDF FILE HERE\nor use Browse",
            font=("Segoe UI", 10, "bold"),
            relief="solid",
            bd=1,
            height=2,
            bg="#DCEEFF",
            fg="#174A75",
            highlightthickness=1,
            highlightbackground="#4A90D9",
            highlightcolor="#4A90D9",
            justify="center",
            pady=1
        )

        self.drop_area.pack(
            fill="x",
            pady=4,
            ipady=0
        )

        ttk.Button(
            main, text="Browse for PDF...",
            command=self.browse_pdf
        ).pack(pady=3)

        self.file_label = ttk.Label(
            main, text="No PDF selected",
            foreground="gray"
        )
        self.file_label.pack(pady=2)

        # Output settings
        settings = ttk.LabelFrame(
            main, text="Output settings", padding=7
        )
        settings.pack(fill="x", pady=5)

        # Image format
        row1 = ttk.Frame(settings)
        row1.pack(fill="x", pady=2)

        ttk.Label(row1, text="Image format:").pack(side="left")

        ttk.Combobox(
            row1,
            textvariable=self.format_var,
            values=["Original", "JPG", "PNG", "BMP", "TIFF", "WEBP"],
            state="readonly",
            width=12
        ).pack(side="right")

        # Rotation
        row_rotation = ttk.Frame(settings)
        row_rotation.pack(fill="x", pady=2)

        ttk.Label(row_rotation, text="Rotation:").pack(side="left")

        ttk.Combobox(
            row_rotation,
            textvariable=self.rotation_var,
            values=["None", "+90 deg", "-90 deg", "180 deg"],
            state="readonly",
            width=12
        ).pack(side="right")

        # Image dimensions
        row2 = ttk.Frame(settings)
        row2.pack(fill="x", pady=2)

        ttk.Label(row2, text="Image size:").pack(side="left")

        size_combo = ttk.Combobox(
            row2,
            textvariable=self.size_var,
            values=["None", "Custom"],
            state="readonly",
            width=12
        )
        size_combo.pack(side="right")
        size_combo.bind(
            "<<ComboboxSelected>>",
            self.toggle_dimensions
        )

        dimensions = ttk.Frame(settings)
        dimensions.pack(fill="x", pady=2)

        ttk.Label(dimensions, text="Width (px):").pack(side="left")

        self.width_entry = ttk.Entry(
            dimensions, textvariable=self.width_var, width=10
        )
        self.width_entry.pack(side="left", padx=5)

        ttk.Label(dimensions, text="Height (px):").pack(side="left")

        self.height_entry = ttk.Entry(
            dimensions, textvariable=self.height_var, width=10
        )
        self.height_entry.pack(side="left", padx=5)

        self.toggle_dimensions()

        # Progress
        progress_frame = ttk.LabelFrame(
            main, text="Processing", padding=7
        )
        progress_frame.pack(fill="x", pady=5)

        self.progress = ttk.Progressbar(
            progress_frame,
            mode="determinate",
            maximum=100
        )
        self.progress.pack(fill="x", pady=3)

        # Status and statistics on one line
        status_frame = ttk.Frame(progress_frame)
        status_frame.pack(fill="x", pady=2)

        self.status_label = ttk.Label(
            status_frame,
            text="Ready",
            foreground="gray"
        )
        self.status_label.pack(side="left")

        self.stats_label = ttk.Label(
            status_frame,
            text="Pages: 0 / 0    Images: 0"
        )
        self.stats_label.pack(side="right")

        # Optional drag and drop support
        self.enable_drag_drop()

    def enable_drag_drop(self):
        from tkinterdnd2 import DND_FILES

        self.drop_area.drop_target_register(DND_FILES)

        self.drop_area.dnd_bind(
            "<<Drop>>", self.handle_drop
        )

    def handle_drop(self, event):
        files = self.root.tk.splitlist(event.data)

        if files:
            filename = files[0]

            if filename.lower().endswith(".pdf"):
                self.load_pdf(filename)
                self.start_processing()
            else:
                messagebox.showerror(
                    "Invalid file",
                    "Please drop a PDF file."
                )

    def browse_pdf(self):
        filename = filedialog.askopenfilename(
            title="Select PDF file",
            filetypes=[("PDF files", "*.pdf")]
        )

        if filename:
            self.load_pdf(filename)
            self.start_processing()

    def load_pdf(self, filename):
        if not os.path.isfile(filename):
            messagebox.showerror(
                "Error", "The selected file does not exist."
            )
            return

        if not filename.lower().endswith(".pdf"):
            messagebox.showerror(
                "Error", "Please select a PDF file."
            )
            return

        self.pdf_file = os.path.abspath(filename)
        self.file_label.config(
            text=os.path.basename(filename),
            foreground="black"
        )
        self.status_label.config(text="PDF ready")
        self.progress["value"] = 0

    def toggle_dimensions(self, event=None):
        enabled = self.size_var.get() == "Custom"
        state = "normal" if enabled else "disabled"

        self.width_entry.config(state=state)
        self.height_entry.config(state=state)

    def get_dimensions(self):
        if self.size_var.get() == "None":
            return None, None

        width_text = self.width_var.get().strip()
        height_text = self.height_var.get().strip()

        if not width_text and not height_text:
            raise ValueError(
                "Enter a width or height for custom sizing."
            )

        try:
            width = int(width_text) if width_text else None
            height = int(height_text) if height_text else None
        except ValueError:
            raise ValueError(
                "Width and height must be whole numbers."
            )

        if any(v is not None and v <= 0
               for v in (width, height)):
            raise ValueError(
                "Width and height must be greater than zero."
            )

        if any(v is not None and v > 20000
               for v in (width, height)):
            raise ValueError(
                "Maximum dimension is 20000 pixels."
            )

        return width, height

    def start_processing(self):
        if self.processing:
            return

        if not self.pdf_file:
            messagebox.showwarning(
                "No PDF selected",
                "Please select a PDF file first."
            )
            return

        try:
            self.target_width, self.target_height = (
                self.get_dimensions()
            )
        except ValueError as error:
            messagebox.showerror("Invalid dimensions", str(error))
            return

        self.output_format = self.format_var.get()
        self.rotation = self.rotation_var.get()

        self.total_pages = 0
        self.page_index = 0
        self.image_count = 0
        self.error_count = 0

        try:
            self.document = pymupdf.open(self.pdf_file)

            if self.document.needs_pass:
                self.document.close()
                self.document = None
                messagebox.showerror(
                    "Password protected",
                    "This PDF requires a password."
                )
                return

        except Exception as error:
            messagebox.showerror(
                "PDF Error", f"Unable to open PDF:\n{error}"
            )
            return

        self.total_pages = len(self.document)
        self.processing = True

        self.progress["value"] = 0
        self.progress["maximum"] = max(1, self.total_pages)

        self.process_next_page()

    def process_next_page(self):
        if self.page_index >= self.total_pages:
            self.finish_processing()
            return

        page = self.document[self.page_index]
        page_number = self.page_index + 1
        page_images = 0

        try:
            blocks = page.get_text("dict")["blocks"]

            for block in blocks:
                if block.get("type") != 1:
                    continue

                image_data = block.get("image")

                if not image_data:
                    continue

                try:
                    page_images += 1

                    original_ext = block.get("ext", "png").lower()

                    if original_ext == "jpg":
                        original_ext = "jpeg"

                    extension_map = {
                        "jpeg": "jpg",
                        "jpe": "jpg",
                        "jfif": "jpg",
                        "tif": "tiff"
                    }

                    original_ext = extension_map.get(
                        original_ext, original_ext
                    )

                    if self.output_format == "Original":
                        output_ext = original_ext
                    else:
                        output_ext = self.output_format.lower()

                    filename = self.get_output_filename(
                        page_number,
                        page_images,
                        output_ext
                    )

                    # Original format: preserve original data
                    # whenever no image manipulation is required.
                    needs_transform = (
                        self.rotation != "None"
                        or self.target_width is not None
                        or self.target_height is not None
                    )

                    if (
                        self.output_format == "Original"
                        and not needs_transform
                    ):
                        with open(filename, "wb") as f:
                            f.write(image_data)

                    else:
                        image = Image.open(BytesIO(image_data))
                        image.load()

                        # Rotation is applied BEFORE scaling.
                        if self.rotation == "+90 deg":
                            image = image.transpose(
                                Image.Transpose.ROTATE_270
                            )

                        elif self.rotation == "-90 deg":
                            image = image.transpose(
                                Image.Transpose.ROTATE_90
                            )

                        elif self.rotation == "180 deg":
                            image = image.transpose(
                                Image.Transpose.ROTATE_180
                            )

                        image = self.resize_image(image)

                        if self.output_format == "Original":
                            save_formats = {
                                "jpg": "JPEG",
                                "png": "PNG",
                                "bmp": "BMP",
                                "tiff": "TIFF",
                                "webp": "WEBP",
                                "gif": "GIF",
                                "ppm": "PPM",
                                "pgm": "PPM",
                                "pbm": "PPM"
                            }

                            save_format = save_formats.get(output_ext)

                            if not save_format:
                                raise ValueError(
                                    "Cannot transform this original "
                                    "image format."
                                )
                        else:
                            save_format = FORMATS[self.output_format]

                        if save_format == "JPEG":
                            if image.mode in ("RGBA", "LA", "P"):
                                image = image.convert("RGBA")
                                background = Image.new(
                                    "RGB", image.size, "white"
                                )
                                background.paste(
                                    image, mask=image.getchannel("A")
                                )
                                image = background
                            else:
                                image = image.convert("RGB")

                        elif save_format == "BMP":
                            image = image.convert("RGB")

                        if save_format == "JPEG":
                            image.save(filename, format=save_format, quality=95)
                        else:
                            image.save(filename, format=save_format)

                    self.image_count += 1

                except Exception as error:
                    self.error_count += 1
                    print(
                        f"Image error on page {page_number}: {error}"
                    )

        except Exception as error:
            self.error_count += 1
            print(f"Page error on page {page_number}: {error}")

        self.page_index += 1

        self.progress["value"] = self.page_index

        percentage = (
            self.page_index / self.total_pages * 100
            if self.total_pages else 100
        )

        self.status_label.config(
            text=f"Processing page {page_number} "
                 f"of {self.total_pages} ({percentage:.0f}%)"
        )

        self.stats_label.config(
            text=f"Pages: {self.page_index} / "
                 f"{self.total_pages}    "
                 f"Images: {self.image_count}"
        )

        self.root.after(1, self.process_next_page)

    def get_output_filename(self, page, index, extension):
        if index == 1:
            name = str(page)
        else:
            name = f"{page}.{index - 1}"

        folder = os.path.dirname(self.pdf_file)

        filename = os.path.join(
            folder, f"{name}.{extension}"
        )

        counter = 1

        while os.path.exists(filename):
            filename = os.path.join(
                folder,
                f"{name}_{counter}.{extension}"
            )
            counter += 1

        return filename

    def resize_image(self, image):
        width = self.target_width
        height = self.target_height

        if width is None and height is None:
            return image

        original_width, original_height = image.size

        if width is None:
            width = round(
                original_width * height / original_height
            )

        elif height is None:
            height = round(
                original_height * width / original_width
            )

        return image.resize(
            (width, height),
            Image.Resampling.LANCZOS
        )

    def convert_image(self, image):
        if self.output_format == "JPG":
            if image.mode in ("RGBA", "LA") or (
                image.mode == "P" and "transparency" in image.info
            ):
                image = image.convert("RGBA")
                background = Image.new(
                    "RGB", image.size, (255, 255, 255)
                )
                background.paste(
                    image, mask=image.getchannel("A")
                )
                return background

            return image.convert("RGB")

        if self.output_format == "BMP":
            return image.convert("RGB")

        if self.output_format == "PNG":
            return image.convert("RGBA")

        if self.output_format == "WEBP":
            return image.convert("RGBA")

        if self.output_format == "TIFF":
            return image.copy()

        return image

    def finish_processing(self):
        self.processing = False

        if self.document:
            self.document.close()
            self.document = None

        self.status_label.config(
            text="Processing complete",
            foreground="green"
        )

        self.stats_label.config(
            text=f"Pages: {self.total_pages}    "
                 f"Images: {self.image_count}    "
                 f"Errors: {self.error_count}"
        )

        summary = (
            f"PDF processing complete!\n\n"
            f"Pages processed: {self.total_pages}\n"
            f"Images extracted: {self.image_count}\n"
            f"Errors: {self.error_count}\n\n"
            f"Output folder:\n{os.path.dirname(self.pdf_file)}"
        )

        messagebox.showinfo("pdftoimg - Complete", summary)

        # Close application if PDF was supplied through EXE
        if self.close_after_processing:
            self.root.after(500, self.root.destroy)


if __name__ == "__main__":
    from tkinterdnd2 import TkinterDnD

    root = TkinterDnD.Tk()
    app = PDFToImg(root)
    root.mainloop()

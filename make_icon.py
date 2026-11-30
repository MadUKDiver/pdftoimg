
from PIL import Image, ImageDraw

SIZE = 256

image = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
draw = ImageDraw.Draw(image)

# Main blue document.
draw.rounded_rectangle(
    (30, 20, 190, 232),
    radius=20,
    fill=(39, 127, 192, 255)
)

# White document page.
draw.rounded_rectangle(
    (45, 35, 175, 216),
    radius=10,
    fill=(255, 255, 255, 255)
)

# Folded corner.
draw.polygon(
    [(136, 35), (175, 74), (136, 74)],
    fill=(195, 220, 240, 255)
)

# Image frame on PDF.
draw.rounded_rectangle(
    (57, 83, 163, 153),
    radius=8,
    fill=(225, 239, 249, 255)
)

# Sun.
draw.ellipse(
    (128, 91, 145, 108),
    fill=(244, 181, 64, 255)
)

# Mountains.
draw.polygon(
    [(62, 143), (91, 111), (111, 133),
     (130, 117), (158, 143)],
    fill=(48, 145, 103, 255)
)

# PDF lettering.
draw.text(
    (80, 177),
    "PDF",
    fill=(39, 127, 192, 255),
    stroke_width=0
)

# Extracted image thumbnail.
draw.rounded_rectangle(
    (151, 151, 237, 217),
    radius=10,
    fill=(39, 127, 192, 255)
)

draw.rounded_rectangle(
    (158, 158, 230, 210),
    radius=6,
    fill=(255, 255, 255, 255)
)

# Thumbnail sun.
draw.ellipse(
    (207, 164, 220, 177),
    fill=(244, 181, 64, 255)
)

# Thumbnail mountains.
draw.polygon(
    [(162, 202), (183, 179), (198, 195),
     (210, 182), (226, 202)],
    fill=(48, 145, 103, 255)
)

# Save icon.
image.save(
    "pdftoimg.ico",
    format="ICO",
    sizes=[
        (16, 16),
        (24, 24),
        (32, 32),
        (48, 48),
        (64, 64),
        (128, 128),
        (256, 256)
    ]
)

print("pdftoimg.ico created successfully.")

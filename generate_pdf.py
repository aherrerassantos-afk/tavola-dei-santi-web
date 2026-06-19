from PIL import Image
import os

images_dir = "/Users/andresjulianherrerasantos/Desktop/tavola dei santi/assets/images"
image_files = [
    "campagna_campo.jpg",
    "campagna_tavola.jpg",
    "campagna_cucina.jpg",
    "campagna_bruschetta.jpg",
    "toscano_igp_gift_box.png"
]

images = []
for file in image_files:
    img_path = os.path.join(images_dir, file)
    if os.path.exists(img_path):
        img = Image.open(img_path).convert('RGB')
        images.append(img)

if images:
    pdf_path = "/Users/andresjulianherrerasantos/Desktop/tavola dei santi/Campagna_Tavola_Dei_Santi.pdf"
    images[0].save(
        pdf_path, "PDF", resolution=100.0, save_all=True, append_images=images[1:]
    )
    print(f"PDF successfully created at: {pdf_path}")
else:
    print("No images found.")

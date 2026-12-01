import numpy as np
from PIL import Image, ImageOps


def prepare_image(image: Image.Image, max_size=1024):

    image = ImageOps.exif_transpose(image)
    image = image.convert("RGB")

    image.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)

    return image


def enhance_image(image: Image.Image):
    import cv2

    image = prepare_image(image)

    array = np.array(image)

    lab = cv2.cvtColor(array, cv2.COLOR_RGB2LAB)

    l, a, b = cv2.split(lab)

    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))

    enhanced_l = clahe.apply(l)

    enhanced = cv2.merge((enhanced_l, a, b))

    rgb = cv2.cvtColor(enhanced, cv2.COLOR_LAB2RGB)

    return Image.fromarray(rgb)


def prepare_for_ocr(image: Image.Image):
    import cv2

    image = prepare_image(image)

    gray = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2GRAY)

    return gray

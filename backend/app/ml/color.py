import cv2
import numpy as np
from PIL import Image
from sklearn.cluster import KMeans

from app.ml.preprocessing import prepare_image

COLOR_PALETTE = {
    "black": (20, 20, 20),
    "white": (245, 245, 245),
    "gray": (128, 128, 128),
    "red": (220, 30, 30),
    "green": (30, 150, 50),
    "blue": (30, 100, 220),
    "navy blue": (20, 35, 90),
    "yellow": (240, 220, 30),
    "orange": (245, 140, 30),
    "purple": (128, 40, 160),
    "pink": (240, 130, 170),
    "brown": (120, 70, 35),
    "beige": (220, 205, 175),
}


def rgb_to_lab(colors):

    colors = np.asarray(colors, dtype=np.float32).reshape(-1, 1, 3) / 255.0

    return cv2.cvtColor(colors, cv2.COLOR_RGB2LAB).reshape(-1, 3)


def get_color_name(rgb):

    names = list(COLOR_PALETTE.keys())

    palette = rgb_to_lab(list(COLOR_PALETTE.values()))

    target = rgb_to_lab([rgb])[0]

    distances = np.linalg.norm(palette - target, axis=1)

    return names[int(np.argmin(distances))]


def extract_colors(image: Image.Image, n_colors=3):

    image = prepare_image(image, 128)

    pixels = np.array(image).reshape(-1, 3)

    unique_count = len(np.unique(pixels, axis=0))

    n_colors = min(max(1, n_colors), unique_count)

    model = KMeans(n_clusters=n_colors, random_state=42, n_init=10)

    labels = model.fit_predict(pixels)

    counts = np.bincount(labels, minlength=n_colors)

    centers = model.cluster_centers_

    results = []

    for center, count in zip(centers, counts):
        rgb = np.clip(center.round(), 0, 255).astype(int).tolist()

        results.append(
            {
                "name": get_color_name(rgb),
                "rgb": rgb,
                "hex": "#{:02x}{:02x}{:02x}".format(*rgb),
                "percentage": round(float(count / len(pixels) * 100), 2),
            }
        )

    results.sort(key=lambda x: x["percentage"], reverse=True)

    return results


def color_similarity(colors_a, colors_b):

    if not colors_a or not colors_b:
        return None

    a = rgb_to_lab([c["rgb"] for c in colors_a])

    b = rgb_to_lab([c["rgb"] for c in colors_b])

    wa = np.array([c["percentage"] for c in colors_a], dtype=float)

    wb = np.array([c["percentage"] for c in colors_b], dtype=float)

    wa /= wa.sum()
    wb /= wb.sum()

    distances = np.linalg.norm(a[:, None, :] - b[None, :, :], axis=2)

    similarities = np.exp(-distances / 35.0)

    forward = np.sum(wa * similarities.max(axis=1))

    backward = np.sum(wb * similarities.max(axis=0))

    return float((forward + backward) / 2)

from importlib.util import find_spec


def has_pillow() -> bool:
    return find_spec("PIL") is not None


def has_opencv() -> bool:
    return find_spec("cv2") is not None


def load_rgb_image(path: str):
    from PIL import Image

    with Image.open(path) as image:
        return image.convert("RGB")

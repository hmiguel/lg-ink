from PIL import Image


def push_to_display(image: Image.Image) -> None:
    from inky.auto import auto

    display = auto()
    resized = image.resize((display.width, display.height))
    display.set_image(resized)
    display.show()

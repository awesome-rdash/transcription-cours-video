"""Les bandes noires autour d'une image."""


def sans_bandes(image):
    """Retire les bandes noires. Une diapo à fond noir est laissée entière : ses bords ne sont pas nets."""
    clair = image.convert("L").point(lambda v: 255 if v > 24 else 0)
    boite = clair.getbbox()
    if not boite or boite == (0, 0, *image.size):
        return image
    net = clair.crop(boite)
    droite, bas = net.size
    contours = ((0, 0, 1, bas), (droite - 1, 0, droite, bas), (0, 0, droite, 1), (0, bas - 1, droite, bas))
    bords = [net.crop(b) for b in contours]
    nets = all(b.histogram()[255] > 0.5 * b.width * b.height for b in bords)
    return image.crop(boite) if nets else image

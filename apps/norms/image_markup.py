"""Syntaxe fermée des illustrations : aucune URL externe ni HTML arbitraire."""
import re

IMAGE_LINE = re.compile(
    r'^!\[((?:\\.|[^\]\\\n])*)\]'
    r'\(/api/v1/norms/([1-9][0-9]*)/images/([0-9a-f]{32})/\)'
    r'\{zoom=([0-9]+)\|x=(-?[0-9]+)\|y=(-?[0-9]+)\}$'
)


def parse_image(line):
    match = IMAGE_LINE.fullmatch(line)
    if not match:
        raise ValueError('Illustration invalide : utilisez le bouton Image ou le collage.')
    alt, norme, image_id, zoom, x, y = match.groups()
    zoom, x, y = int(zoom), int(x), int(y)
    if not 25 <= zoom <= 200 or abs(x) > 200 or abs(y) > 200:
        raise ValueError('Réglage image hors limites (zoom 25–200 %, X/Y −200 à 200 px).')
    return dict(alt=re.sub(r'\\(.)', r'\1', alt), norme=int(norme), id=image_id,
                zoom=zoom, x=x, y=y,
                url=f'/api/v1/norms/{norme}/images/{image_id}/')


def image_references(content):
    return [parse_image(line.strip()) for line in (content or '').splitlines()
            if line.strip().startswith('![')]

import json
from pathlib import Path

import pytest


def test_math_pdf_markup_keeps_links_and_escapes_unchanged():
    from api.v1.pdf_utils import _unicode_pdf_markup
    rendered = _unicode_pdf_markup('<a href="https://example.org/π">π ∈ ℝ</a> &lt; x')
    assert 'href="https://example.org/π"' in rendered
    assert '<font name="CnetpMath">π</font>' in rendered
    assert '&lt; x' in rendered


@pytest.mark.django_db
def test_math_characters_survive_version_and_pdf(norme_factory):
    import fitz
    from api.v1.pdf_utils import generate_norm_pdf
    from apps.norms.models import NormeVersion
    from apps.norms.rich_text import to_plain
    cases = json.loads((Path(__file__).parent / 'fixtures/rich_text_cases.json').read_text())
    case = next(item for item in cases if item['name'] == 'symboles_et_modeles_mathematiques')
    version = NormeVersion.objects.create(norme=norme_factory(), version_number=1,
        title='Symboles mathématiques', content=case['source'], content_format='md')
    assert to_plain(version.content) == case['plain']
    with fitz.open(stream=generate_norm_pdf(version.norme, version), filetype='pdf') as document:
        text = ''.join(page.get_text() for page in document)
    for glyph in '≠≈≡√≤≥≪≫∑∏∫∬∮∞′∂Δ∇∈∉⊂∪∩∅∀∃⇒⇔πθ⊥∥∠⃗ℕℝⁿ':
        assert glyph in text, repr(glyph)


def test_indices_and_exponents_are_validated_and_rendered():
    from apps.norms.rich_text import to_html, validate, RichTextValidationError
    text = '∫[a]{position=indice}[∞]{position=exposant} f(x) dx'
    assert '<sub>a</sub><sup>∞</sup>' in to_html(text)
    with pytest.raises(RichTextValidationError):
        validate('[x]{position=absolute}')

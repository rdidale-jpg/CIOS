"""Exact owner-approved P7.2 title reconciliation for the historical proof only.

The archived browser still has to emit the original FLORA title and the live
candidate must emit Groe. The checksum input reverses only that complete
expected title in the candidate; all other bytes remain subject to comparison.
This is not a runtime transformation or a general brand-text exemption.
"""


STREAMS = {'landscape': 'Landscape', 'inside': 'Inside', 'forces': 'Forces'}


def expected_title(stream, phase):
    assert stream in STREAMS and phase in ('before', 'after')
    brand = 'FLORA' if phase == 'before' else 'Groe'
    return f'Lloyds Banking Group · {STREAMS[stream]} · {brand}'


def checksum_html(html, stream, phase):
    expected = f'<title>{expected_title(stream, phase)}</title>'
    assert html.count('<title>') == html.count('</title>') == 1
    assert html.count(expected) == 1, (stream, phase, 'Unexpected Lloyds title')
    if phase == 'before':
        return html
    original = f'<title>{expected_title(stream, "before")}</title>'
    return html.replace(expected, original, 1)

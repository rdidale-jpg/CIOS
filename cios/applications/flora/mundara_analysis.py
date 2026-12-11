"""Native public analysis components over Mundara's existing evidence owners."""
from html import escape

from . import visual_v2


def force_review(sources):
    """Render the six existing UK forces together for contextual inspection."""
    factors = []
    unavailable = []
    for key, (label, *_) in visual_v2.FACTORS.items():
        try:
            item = visual_v2.insight(key)
        except (OSError, ValueError, StopIteration):
            unavailable.append(label)
            continue
        factors.append(
            f'<details id="force-{key}"><summary><strong>{label}</strong> · {escape(item["title"])}</summary>'
            f'<p>{escape(item["text"])}</p><p>{escape(item["details"])}</p>{sources(item["sources"])}</details>'
        )
    limits = '<p>Currently unavailable: ' + escape(', '.join(unavailable)) + '.</p>' if unavailable else ''
    return (
        '<article id="forces-review"><h2>Six forces to investigate</h2>'
        '<p>Start with the UK evidence, then check whether the timing and scope fit the selected industry or enterprise.</p>'
        + ''.join(factors) + limits + '</article>'
    )


def cost_comparison(start, selected, shocks):
    """Compare the same proportional cost assumption across a fixed forecast."""
    rows = []
    for shock in shocks:
        net_margin = start - shock
        current = ' <small>Selected</small>' if shock == selected else ''
        rows.append(
            f'<li><span>{shock} pp cost rise{current}</span>'
            f'<meter min="0" max="{start}" value="{net_margin}" aria-label="Illustrative net margin for '
            f'a {shock} percentage point cost rise"></meter><strong>{net_margin:.1f}%</strong></li>'
        )
    return (
        '<figure aria-labelledby="cost-comparison-title"><figcaption id="cost-comparison-title">'
        '<strong>Compare cost assumptions</strong></figcaption><ul class="bars">'
        + ''.join(rows) + '</ul></figure>'
    )

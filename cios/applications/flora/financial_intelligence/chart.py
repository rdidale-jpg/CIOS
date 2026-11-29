"""Accessible financial charts over explicitly scoped presentation values."""
from decimal import Decimal
from html import escape


def value_label(value):
    return format(value, ',')


def bars(title, basis, rows, *, target=None, waterfall=False, suffix=''):
    """Rows are (label, signed value). The chart has one native inspection link."""
    if not rows:
        return ''
    intervals = []
    running = Decimal(0)
    for _, value in rows:
        end = running + value if waterfall else value
        intervals.append((running, end))
        if waterfall:
            running = end
    low = min(0, *(min(pair) for pair in intervals))
    high = max(0, *(max(pair) for pair in intervals))
    span = high - low or 1

    def position(value):
        return 20 + float((value - low) / span) * 280

    height = 34 * len(rows)
    graphics = [f'<line x1="{position(0):.1f}" x2="{position(0):.1f}" y1="0" y2="{height}" stroke="#748477"/>']
    for index, ((_, value), (start, end)) in enumerate(zip(rows, intervals)):
        y = 7.5 + 34 * index
        left = position(min(start, end))
        width = abs(position(end) - position(start))
        colour = '#93442f' if value < 0 else '#226350'
        graphics.append(f'<rect x="{left:.1f}" y="{y}" width="{max(1, width):.1f}" height="19" rx="2" fill="{colour}"/>')
    label = escape(title)
    plot = (f'<div class="finance-plot"><svg viewBox="0 0 320 {height}" preserveAspectRatio="none" aria-hidden="true" focusable="false">'
            + ''.join(graphics) + '</svg></div>')
    labels = ''.join('<li><span>' + escape(name) + '</span><strong>' +
                     escape(value_label(value) + suffix) + '</strong></li>' for name, value in rows)
    content = f'<h3>{label}</h3><p>{escape(basis)}</p><div class="finance-bars">{plot}<ol>{labels}</ol></div>'
    if target:
        content = f'<a class="finance-chart-link" data-canvas-region="reported-financial-chart" href="{escape(target, quote=True)}">{content}</a>'
    return '<section class="finance-chart">' + content + '</section>'


def peer_positions(points, target):
    """Two zero-based reported axes, with an accessible reading of each point."""
    from decimal import ROUND_CEILING

    maximum_x = (max(x for _, x, _ in points) / 100).to_integral_value(rounding=ROUND_CEILING) * 100
    maximum_y = max(y for _, _, y in points).to_integral_value(rounding=ROUND_CEILING)
    if min(maximum_x, maximum_y) <= 0 or any(min(x, y) < 0 for _, x, y in points):
        return ''
    plot = ['<path d="M44 14V148H340" fill="none" stroke="#65786d"/>']
    legend = []
    for (label, x, y), shade in zip(points, ('#255c47', '#826432'), strict=True):
        px = 44 + 290 * x / maximum_x
        py = 148 - 127 * y / maximum_y
        plot.append(f'<circle cx="{px:.2f}" cy="{py:.2f}" r="5.5" fill="{shade}"/>')
        legend.append(f'<li style="--point:{shade}"><strong>{escape(label)}</strong> · £{x}bn deposits · £{y}bn profit</li>')
    return (
        '<section class="finance-chart ll-peer-position"><h3>Deposits and statutory earnings</h3>'
        '<p>Customer deposits at 30 June 2026 and statutory pretax profit for the six months to that date.</p>'
        f'<a class="finance-chart-link" data-canvas-region="reported-financial-chart" href="{escape(target,quote=True)}">'
        '<svg viewBox="0 0 366 176" aria-hidden="true" focusable="false">'
        + ''.join(plot) + f'<g fill="#3c5448" font-size="10"><text x="3" y="18">£{maximum_y}bn</text>'
        f'<text x="300" y="166">£{maximum_x}bn</text><text x="30" y="163">0</text>'
        '<text x="110" y="170">Customer deposits</text><text x="50" y="25">Pretax profit</text></g></svg>'
        '<ul>' + ''.join(legend) + '</ul></a>'
        '<p>Separately consolidated groups. The axes describe financial scale and dated earnings. Market share, market scope and return require other measures.</p></section>'
    )

def measured_positions(points, target):
    """Zero-based axes with fixed percentage bounds for two verified groups."""
    x_max, y_max = 20, 70
    if any(not (0 <= x <= x_max and 0 <= y <= y_max) for _, x, y in points):
        return ''
    inks = ('#155744', '#9a5929')
    marks, captions = [], []
    for (name, x, y), ink in zip(points, inks, strict=True):
        px = 62 + 268 * x / x_max
        py = 180 - 155 * y / y_max
        marks.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="6" fill="{ink}"/>')
        captions.append(f'<li style="--point:{ink}"><strong>{escape(name)}</strong> · {x}% CET1 · {y}% expense share</li>')
    return (
        '<figure class="finance-chart ll-measured-position"><h3>Capital and operating expense share</h3>'
        '<p>H1 2026 expense share against CET1 at 30 June · consolidated Groups</p>'
        f'<a class="finance-chart-link" data-canvas-region="reported-financial-chart" href="{escape(target, quote=True)}">'
        '<svg viewBox="0 0 367 213" aria-hidden="true" focusable="false">'
        '<path d="M62 25V180H330 M62 102.5H330 M196 25V180" fill="none" stroke="#80998a"/>'
        '<g fill="#244d3c" font-size="11"><text x="37" y="28">70%</text><text x="37" y="106">35%</text>'
        '<text x="50" y="196">0%</text><text x="186" y="196">10%</text><text x="307" y="196">20%</text>'
        '<text x="182" y="211">CET1</text><text x="66" y="17">Operating expense share</text></g>'
        + ''.join(marks) + '</svg><ul>' + ''.join(captions) + '</ul></a></figure>'
    )

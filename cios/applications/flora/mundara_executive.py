"""Shared composition for scoped executive intelligence already selected by its owners."""
from html import escape


STYLE = """
<style>
.executive-intelligence{border:1px solid #c4d1c0;border-radius:12px;background:#fffdf7;overflow:hidden;margin:1rem 0}
.executive-intelligence>header{padding:clamp(1rem,3vw,1.65rem);background:#e9efe5;border-bottom:1px solid #c4d1c0}
.executive-intelligence>header h2{margin:.25rem 0;font:clamp(1.45rem,3vw,2.2rem)/1.15 Georgia,serif}
.executive-intelligence>header p:last-child{margin-bottom:0}
.executive-intelligence>.executive-content{padding:clamp(1rem,3vw,1.65rem);min-width:0}
.executive-intelligence .executive-action{display:inline-flex;align-items:center;min-height:44px;padding:.4rem .9rem;border-radius:6px;background:#174d3f;color:white;text-decoration:none}
.executive-intelligence dl{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr));gap:.7rem}
.executive-intelligence dl div{border-left:3px solid #8fac92;padding:.4rem .65rem;min-width:0;overflow-wrap:anywhere}
.executive-intelligence dt{font-weight:700}.executive-intelligence dd{margin:.2rem 0}
.executive-intelligence details{margin:.7rem 0}
.executive-intelligence summary{cursor:pointer;font-weight:650;padding:.4rem 0}
</style>
"""


def measures(items):
    return '<dl class="twin-measures">' + ''.join(
        f'<div><dt>{escape(label)}</dt><dd>{escape(value)}</dd></div>' for label, value in items
    ) + '</dl>'


def brief(kicker, title, summary, content, *, action=None):
    cta = (f'<p><a class="executive-action" href="{escape(action[0], quote=True)}">'
           f'{escape(action[1])}</a></p>') if action else ''
    return (STYLE + f'<article class="executive-intelligence"><header><p class="kicker">{escape(kicker)}</p>'
            f'<h2>{escape(title)}</h2><p>{escape(summary)}</p></header>'
            f'<div class="executive-content">{content}{cta}</div></article>')

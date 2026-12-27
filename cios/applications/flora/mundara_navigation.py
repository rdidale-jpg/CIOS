"""Public contextual link presentation for native and retained Flora views."""

from urllib.parse import parse_qs, urlsplit


def visitor_link(href):
    """Filter contextual entry points. Existing service guards own access."""
    target = urlsplit(href)
    if target.netloc:
        return True
    path = target.path
    if path in {'/opportunities', '/mundara/profile', '/mundara/scenarios', '/mundara/growth',
                '/mundara/opportunities', '/mundara/my-atlas', '/mundara/my-atlas/update', '/mundara/my-atlas/feedback', '/mundara/twins', '/industries/technology/experience/pipeline',
                '/industries/technology/experience/opportunity', '/digital-twins', '/financial-intelligence'}:
        return False
    if path.startswith(('/mundara/workspace/', '/mundara/pursuits/', '/flora/offers', '/flora/sales/',
                        '/blueprint-import', '/settings', '/operations/', '/digital-twins/')):
        return False
    query = parse_qs(target.query)
    return (not set(query.get('view', ())) & {'tools', 'opportunities'}
            and not set(query.get('lens', ())) & {'commercial', 'opportunities'})

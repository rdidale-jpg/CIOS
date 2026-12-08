"""Run the native Mundara journey on an isolated Flora review server."""
import argparse
from http.server import ThreadingHTTPServer
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import parse_qsl, urlsplit

from .. import mundara_views
from ..mundara_investment import revision_snapshot
from ..public_routes import PublicRoute, _request_target
from ..research_intelligence.source_lifecycle import lifecycle_path
from ..storage import atomic_write_json, startup_storage_status
from .app import FloraWebHandler

ART_DIR = Path(mundara_views.__file__).with_name('mundara_art')
CATALOGUE_LINK = (
    '<aside class="ux-card" aria-label="Mundara owner review">'
    '<h2>United Kingdom</h2><p>Follow electricity investment from the UK to National Grid.</p>'
    '<a href="/mundara/uk">Explore UK energy investment →</a></aside>'
)
ROUTES = {
    **{path: PublicRoute('mundara_review', 'Bounded public factual review', frozenset({'view'}))
       for path in mundara_views.LEVELS},
    **{path: PublicRoute('mundara_art', 'Fixed artwork only') for path in mundara_views.ART_ROUTES},
}


def review_target(target):
    if not _request_target(target, ROUTES):
        return False
    query = dict(parse_qsl(urlsplit(target).query, keep_blank_values=True))
    return not query or query['view'] in mundara_views.VIEWS


def serve_journey(handler, *, public=False):
    """Render a valid journey target after the caller has checked access."""
    parsed = urlsplit(handler.path)
    if parsed.path in mundara_views.ART_ROUTES:
        art = ART_DIR / mundara_views.ART_ROUTES[parsed.path]
        handler._body(art.read_bytes(), 'image/webp', 200)
        return
    view = dict(parse_qsl(parsed.query)).get('view', 'landscape')
    if public:
        html = mundara_views.render(parsed.path, view, {}, public=True)
        handler._body(html.encode('utf-8'), 'text/html; charset=utf-8', 200)
    else:
        handler._html(mundara_views.render(parsed.path, view, handler.headers))


class MundaraReviewHandler(FloraWebHandler):
    """Serve review-only public facts. All standard routes use the existing handler."""

    def do_GET(self):  # noqa: N802
        words = self.requestline.split()
        if len(words) != 3 or words[1] != self.path or not review_target(self.path):
            return super().do_GET()
        serve_journey(self)

    def _html(self, html, status=200, set_cookie=''):
        # This entry is appended only to the existing catalogue in this listener.
        if status == 200 and self.path in {'/industries', '/flora/industries'}:
            html = html.replace('</main>', CATALOGUE_LINK + '</main>', 1)
        return super()._html(html, status, set_cookie)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8765)
    args = parser.parse_args()
    with TemporaryDirectory(prefix='flora-mundara-') as workspace:
        os.environ['FLORA_DATA_DIR'] = workspace
        MundaraReviewHandler.storage_status = startup_storage_status()
        if not MundaraReviewHandler.storage_status.get('ready'):
            raise SystemExit('Isolated Flora storage unavailable')
        atomic_write_json(lifecycle_path(), revision_snapshot())
        with ThreadingHTTPServer(('127.0.0.1', args.port), MundaraReviewHandler) as server:
            print(f'Review the journey at http://127.0.0.1:{server.server_port}/mundara/uk', flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass


if __name__ == '__main__':
    main()

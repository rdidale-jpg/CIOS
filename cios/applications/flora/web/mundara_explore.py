"""Flora Current with the finite public, read-only Mundara journey."""
from http.server import ThreadingHTTPServer

from ..security_web import clean_target
from . import app
from .mundara_review import review_target, serve_journey


CATALOGUE_LINK = (
    '<aside class="ux-card" aria-label="Mundara Explore">'
    '<h2>Mundara Explore</h2><p>Follow electricity investment from the UK to National Grid.</p>'
    '<a href="/mundara/uk">Explore UK energy investment →</a></aside>'
)


class MundaraExploreHandler(app.FloraWebHandler):
    """Dispatch exact public journey routes. All other routes retain their guards."""

    def do_GET(self):  # noqa: N802
        if not clean_target(self) or not review_target(self.path):
            return super().do_GET()
        if not self.storage_status.get('ready') or app.pilot_import_mode().conflict:
            self.send_error(503, 'Mundara Explore unavailable')
            return
        serve_journey(self, public=True)

    def _html(self, html, status=200, set_cookie=''):
        if status == 200 and self.path in {'/industries', '/flora/industries'} and clean_target(self):
            html = html.replace('</main>', CATALOGUE_LINK + '</main>', 1)
        return super()._html(html, status, set_cookie)


def main():
    app.configure_financial_intelligence_logging()
    MundaraExploreHandler.storage_status = app.startup_storage_status()
    with ThreadingHTTPServer((app.env_host(), app.env_port()), MundaraExploreHandler) as server:
        print(f'Flora listening on port {server.server_port} with public Mundara Explore', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()

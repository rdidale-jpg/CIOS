"""Opt-in owner evaluation on the existing Flora service."""
import os
from http.server import ThreadingHTTPServer

from ..access import CANONICAL_OWNER_ROLES
from ..security import ACCESS_UNAVAILABLE, verified_context
from ..security_web import clean_target
from . import app
from .mundara_review import review_target, serve_journey


class MundaraOwnerHandler(app.FloraWebHandler):
    """Gate all review pages and artwork to one verified workspace owner."""

    def do_GET(self):  # noqa: N802
        if not clean_target(self) or not review_target(self.path):
            return super().do_GET()

        if not self.owner_authorised():
            self.send_error(403, ACCESS_UNAVAILABLE)
            return
        if not self.storage_status.get('ready') or app.pilot_import_mode().conflict:
            self.send_error(503, 'Owner review unavailable')
            return
        serve_journey(self)

    def owner_authorised(self):
        if (os.environ.get('FLORA_MUNDARA_OWNER_REVIEW') != '1'
                or app.pilot_auto_sign_in_status().requested):
            return False
        user = os.environ.get('FLORA_MUNDARA_OWNER_USER')
        workspace = os.environ.get('FLORA_MUNDARA_OWNER_WORKSPACE')
        if not user or not workspace:
            return False
        context = verified_context(self.headers)
        return bool(context and context.user_id == user and context.workspace == workspace
                    and CANONICAL_OWNER_ROLES.intersection(context.roles))


def main():
    if os.environ.get('FLORA_MUNDARA_OWNER_REVIEW') != '1':
        return app.run()
    app.configure_financial_intelligence_logging()
    MundaraOwnerHandler.storage_status = app.startup_storage_status()
    with ThreadingHTTPServer((app.env_host(), app.env_port()), MundaraOwnerHandler) as server:
        print(f'Flora listening on port {server.server_port} with owner review support', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()

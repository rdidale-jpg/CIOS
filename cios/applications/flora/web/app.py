"""Render-compatible Flora web service.

This module intentionally uses the Python standard library HTTP server so Flora
can be deployed without adding framework, LLM, crawler, or database dependencies.
"""
from __future__ import annotations
from cios.applications.flora import design_system as ds

from cios.applications.flora.security import ACCESS_UNAVAILABLE, public_request_target

import json
import os
import sqlite3
import re
import tempfile
import uuid
from html import escape
from pathlib import Path
from email.parser import BytesParser
from email.policy import default as email_policy
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, parse_qsl, quote_plus, urlparse

from cios.applications.flora.live.collect import collect, current_status
from cios.applications.flora.live.progress import read_state, mark_stale_interrupted
from cios.applications.flora.live.views import acquisition_plans_page, collection_progress_page, collection_result, collection_start_page, dashboard, evidence_page, feedback_diagnostics_page, rejected_claims_page, source_effectiveness_page, sources_page
from cios.applications.flora.workspace.feedback import create_feedback_record, create_logbook_record
from cios.applications.flora.rob_score import create_rob_score_record
from cios.applications.flora.workspace.views import case_page, landing_page, logbook_page, radar_page, rob_score_page, scoring_page, score_page, settings_page, general_settings_page
from cios.applications.flora.workspace.reference_slice import VALIDATION_PATH, reference_resume_cookie, reference_workspace_page
from cios.applications.flora.digital_twins import intelligence_discovery, render_intelligence_discovery, digital_twins_landing_page, bt_twin_page, search_bt_twin, bt_search_progress_page, rapid_snapshot_csv
from cios.applications.flora.observatory.views import observatory_page, organisation_observatory_page
from cios.applications.flora.storage import startup_storage_status
from cios.applications.flora.storage_maintenance import (
    RECOVERY_CONFIRMATION, cleanup_superseded_staging_history,
    execute_storage_recovery, storage_inventory,
)
from cios.applications.flora.live.runtime import application_revision, deployment_metadata
from cios.applications.flora.document_review import apply_accepted, configure_financial_intelligence_logging, create_upload_run, financial_intelligence_admin_health_page, financial_intelligence_page, financial_intelligence_progress_page, financial_intelligence_progress_status, financial_intelligence_run_response, financial_intelligence_support_diagnostic_page, financial_intelligence_support_diagnostic_payload, financial_intelligence_safe_support_report_payload, load_run, create_financial_intelligence_progress_run, refresh_financial_intelligence, review_home_page, run_page, update_reviews
from cios.applications.flora.access import can_view_financial_intelligence_run, cookie_value, valid_financial_intelligence_run_id, blueprint_upload_authorisation
from cios.applications.flora.pilot_import import pilot_import_configuration_error, pilot_import_mode
from cios.applications.flora.pilot_auth import (
    audit as pilot_audit,
    clear_session_cookie,
    issue_session_cookie,
    pilot_auto_sign_in_status,
    pilot_banner_html,
    resolve_pilot_session,
    sign_in_page,
    validate_secret,
)
from cios.applications.flora.flora_transparent import start_bt_digital_twin, flora_payload
from cios.applications.flora.enterprise_canvas.views import enterprise_canvas_lineage_page, enterprise_canvas_page, submit_enterprise_canvas_feedback
from cios.applications.flora.twin_inspection import twin_inspection_page
from cios.applications.flora.blueprint_import.views import stage_researcher_observation, review_researcher_observation, record_evidence_mapping, confirm_import_identity, import_blueprint_entry_page, upload_and_validate_blueprint, validation_result_page, review_page as blueprint_review_page, record_import_human_review, approve_and_promote as blueprint_approve_and_promote, decline_promotion as blueprint_decline_promotion, history_page as blueprint_history_page, restage_confirm_page as blueprint_restage_confirm_page, restage_package as blueprint_restage_package, restage_progress_page as blueprint_restage_progress_page, restage_history_page as blueprint_restage_history_page, promotion_confirmation_page as blueprint_promotion_confirmation_page, cancellation_confirmation_page as blueprint_cancellation_confirmation_page, cancel_import as blueprint_cancel_import, delete_candidate_preview_page as blueprint_delete_candidate_preview_page, delete_candidate_import as blueprint_delete_candidate_import, archive_release_page as blueprint_archive_release_page
from cios.applications.flora.blueprint_import.executive_workspace import executive_workspace_page, update_commercial_mission, export_research_gap_brief
from cios.applications.flora.enterprise_intelligence.views import executive_intelligence_brief_page
from cios.applications.flora.enterprise_intelligence.pipeline import run_pipeline as run_banking_pipeline
from cios.applications.flora.enterprise_intelligence.models import ReasoningRequestV1
from cios.applications.flora.enterprise_intelligence.runtime import EnterpriseIntelligenceRuntime
from cios.applications.flora.architecture_export import architecture_export_page, record_download
from cios.applications.flora.runtime.increment1_views import increment1_workspace_page
from cios.applications.flora.enterprise_intelligence.explain import executive_presentation_for_explanation, increment2_runtime_path, audit_event, evidence_trust_view, claim_evidence_summaries
from cios.applications.flora.banking_portfolio import portfolio_page as banking_portfolio_page, banking_landing_page, industry_outlook_page, ai_native_page, ai_native_capability_model_page, timeline_page, heatmap_page, heatmap_detail_page, pipeline_page, opportunity_page as banking_opportunity_page, bank_page as banking_bank_page, compare_page as banking_compare_page, evidence_page as banking_evidence_page, competitors_page as banking_competitors_page, industry_signal_explorer_page, global_industry_portfolio_page, financial_history_page, market_reaction_page, analyst_history_page, enterprise_event_timeline_page, research_backlog_page, banks_page

DEFAULT_HOST = "0.0.0.0"
DEFAULT_PORT = 8000
HOST_ENV = "HOST"
PORT_ENV = "PORT"
FLORA_HOST_ENV = "FLORA_HOST"
FLORA_PORT_ENV = "FLORA_PORT"
HEALTH_PAYLOAD = {"status": "healthy", "service": "flora"}
APPLICATION_MODULE = "cios.applications.flora.web.app"
IMPORT_ROUTE_OWNER = "cios.applications.flora.digital_twins.digital_twins_landing_page"
IMPORT_ROUTE_IMPLEMENTATION = "pilot-candidate-import-v1"
EXECUTIVE_TWIN_ROUTE_OWNER = "cios.applications.flora.blueprint_import.executive_workspace.executive_workspace_page"
COMMERCIAL_CONTEXT_ROUTE_OWNER = EXECUTIVE_TWIN_ROUTE_OWNER
EXECUTIVE_TWIN_IMPLEMENTATION = "executive-twin-map-v4"


def import_deployment_fingerprint() -> dict[str, str]:
    """Return non-secret facts that identify the deployed import implementation."""
    mode = pilot_import_mode()
    return {
        "commit_sha": _public_code_revision(),
        "application_module": APPLICATION_MODULE,
        "pilot_import_mode": "conflict" if mode.conflict else "disabled-security-repair-01a",
        "import_route_owner": IMPORT_ROUTE_OWNER,
        "import_route_implementation": IMPORT_ROUTE_IMPLEMENTATION,
        "twin_map_route_owner": EXECUTIVE_TWIN_ROUTE_OWNER,
        "commercial_context_route_owner": COMMERCIAL_CONTEXT_ROUTE_OWNER,
        "executive_twin_implementation": EXECUTIVE_TWIN_IMPLEMENTATION,
    }

def _public_code_revision() -> str:
    # Reuse repository runtime proof, not arbitrary environment-derived labels,
    # commands or an unchecked value claiming to be a deployment SHA.
    from cios.applications.flora.blueprint_import.runtime_proof import _repository_commit
    revision = _repository_commit()
    return revision if re.fullmatch(r"[0-9a-fA-F]{40,64}", revision) else "Unavailable"


def deployment_payload() -> dict[str, str]:
    """Public code fingerprint only; no account/service/configuration metadata."""
    return {"service": "flora", **import_deployment_fingerprint(),
            "privileged_access": "disabled-security-repair-01a"}

CASE_SLUGS = {"ThamesWater", "NationalGrid", "BT", "Vodafone"}


def _with_import_deployment_fingerprint(html: str) -> str:
    fields = " | ".join(f"{key}={value}" for key, value in import_deployment_fingerprint().items())
    safe_fields = escape(fields, quote=True).replace("--", "- -")
    comment = f"<!-- flora-import-deployment: {safe_fields} -->"
    body_end = re.search(r"</body\s*>", html, flags=re.IGNORECASE)
    if body_end:
        return html[: body_end.start()] + comment + html[body_end.start() :]
    return html + comment



class FloraWebHandler(BaseHTTPRequestHandler):
    """Production-safe HTTP routes for the Flora Render web service."""

    storage_status: dict = {"ready": True}

    def _public_read_request(self) -> bool:
        # Validate the original request target as well as the stdlib-parsed
        # path. Reject parser-normalised forms (including a leading //).
        words = self.requestline.split()
        return len(words) == 3 and words[1] == self.path and public_request_target(self.path)

    def do_HEAD(self) -> None:  # noqa: N802 - stdlib callback name
        parsed = urlparse(self.path)
        if not self._public_read_request():
            self.send_error(403, ACCESS_UNAVAILABLE)
            return
        try:
            if parsed.path.startswith(('/mundara/', '/industries/technology/experience')):
                from cios.applications.flora import mundara_experience, mundara_warm

                if mundara_warm.workspace_view(parsed.path, dict(parse_qsl(parsed.query, keep_blank_values=True))):
                    with mundara_experience.navigation(self.headers):
                        if not mundara_experience.commercial_navigation():
                            self.send_error(403, ACCESS_UNAVAILABLE)
                            return
            if parsed.path == '/enterprises/lloyds/preview':
                from cios.applications.flora.living_enterprise_preview import resolve
                resolve(parse_qs(parsed.query, keep_blank_values=True))
            if parsed.path == '/enterprises/lloyds/preview/gold':
                from cios.applications.flora.lloyds_gold import resolve
                resolve(parse_qs(parsed.query, keep_blank_values=True))
            if parsed.path == '/enterprises/lloyds':
                from cios.applications.flora.lloyds_gold import canonical_query
                canonical_query(parse_qs(parsed.query, keep_blank_values=True))
            content_type = _content_type_for_path(parsed.path)
            if content_type is None:
                self.send_error(404, "Flora web route not found")
                return
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            if parsed.path.startswith('/mundara/') or parsed.path in {'/enterprises/lloyds', '/enterprises/lloyds/legacy', '/enterprises/lloyds/preview/gold', '/enterprises/lloyds/preview/gold/assets/styles', '/enterprises/lloyds/preview', '/enterprises/lloyds/preview/assets/styles', '/enterprises/lloyds/preview/assets/interactions'}:
                self.send_header("Cache-Control", "no-store")
            self.end_headers()
        except ValueError as exc:
            self.send_error(404, str(exc))

    def do_GET(self) -> None:  # noqa: N802
        # The provider proof is restricted to Mundara document GETs. POST,
        # auth and direct domain-service entry points retain their own checks.
        if urlparse(self.path).path.startswith(('/mundara/', '/flora/sales/')):
            from cios.applications.flora.security_store import page_provider_verification
            with page_provider_verification():
                self._dispatch_get()
        else:
            self._dispatch_get()

    def _dispatch_get(self) -> None:
        from cios.applications.flora.security_web import auth_get, AUTH_PATHS, clean_target, private_read
        parsed = urlparse(self.path)
        if parsed.path in AUTH_PATHS and not parsed.query and clean_target(self):
            auth_get(self, parsed.path)
            return
        private_mundara = parsed.path in {'/mundara/workspace/growth', '/mundara/workspace/research'} or re.fullmatch(
            r'/mundara/pursuits/opp-[a-f0-9]{32}/storyboard(?:/export)?', parsed.path)
        try:
            if parsed.path in {'/mundara/manage-users', '/mundara/twins', '/mundara/integration-control'}:
                from cios.applications.flora.mundara_users import owner
                allowed = clean_target(self) and not parsed.query and bool(owner(self.headers))
            elif parsed.path == '/mundara/my-atlas':
                from cios.applications.flora.security import require_verified_human
                allowed = clean_target(self) and not parsed.query and bool(require_verified_human(self.headers))
            elif private_mundara:
                from cios.applications.flora.access import require_capability
                allowed = clean_target(self) and bool(require_capability(self.headers, 'commercial_context.view'))
            else:
                allowed = self._public_read_request() or private_read(self)
        except PermissionError:
            allowed = False
        if not allowed:
            if private_mundara:
                from cios.applications.flora.mundara_welcome import page as welcome_page
                self._html(welcome_page('Workspace unavailable',
                    '<p>Sign in and select an authorised workspace to continue.</p>'
                    '<p><a href="/auth/sign-in">Sign in</a> · <a href="/mundara/uk">Explore Groe</a></p>',
                    parsed.path), status=403)
            else:
                self.send_error(403, ACCESS_UNAVAILABLE)
            return
        try:
            pilot_mode = pilot_import_mode()
            recovery_routes = {"/operations/storage-recovery", "/pilot-sign-in"}
            if not self.storage_status.get("ready") and parsed.path not in recovery_routes | {"/health", "/deployment"}:
                self._html(_storage_unavailable_page(), status=503)
                return
            if pilot_mode.conflict and parsed.path not in {"/health", "/deployment", "/operations/storage-recovery"}:
                self._html(pilot_import_configuration_error(pilot_mode.conflict), status=503)
                return
            if parsed.path == "/health":
                if self.storage_status.get("ready"):
                    self._json(HEALTH_PAYLOAD)
                else:
                    self._json({"status": "unhealthy", "service": "flora", "storage": "unavailable",
                                "recovery_action": "/operations/storage-recovery"}, status=503)
            elif parsed.path == '/mundara/my-atlas':
                from cios.applications.flora.mundara_atlas_private import page
                self._html(page(self.headers))
            elif parsed.path == '/mundara/twins':
                from cios.applications.flora.mundara_dashboard import render
                self._html(render(self.headers))
            elif parsed.path == '/mundara/integration-control':
                from cios.applications.flora.integration_control import render
                self._html(render(self.headers))
            elif parsed.path == '/mundara/manage-users':
                from cios.applications.flora.mundara_users import render
                self._html(render(self.headers))
            elif parsed.path == '/mundara/workspace/growth':
                from cios.applications.flora.mundara_growth import render
                self._html(render(parse_qs(parsed.query, keep_blank_values=True), self.headers))
            elif parsed.path == '/mundara/workspace/research':
                from cios.applications.flora.mundara_research_request import page
                self._html(page(parse_qs(parsed.query, keep_blank_values=True), self.headers))
            elif re.fullmatch(r'/mundara/pursuits/opp-[a-f0-9]{32}/storyboard(?:/export)?', parsed.path):
                from cios.applications.flora import mundara_storyboard
                tool_view = parsed.query == 'view=tools' and parsed.path.endswith('/storyboard')
                if parsed.query and not tool_view:
                    raise ValueError('Unsupported proposal selector')
                record = parsed.path.split('/')[3]
                if tool_view:
                    self._html(mundara_storyboard.tools(record, self.headers))
                elif parsed.path.endswith('/export'):
                    self._body(mundara_storyboard.export(record, self.headers).encode(),
                               'text/plain; charset=utf-8', 200)
                else:
                    self._html(mundara_storyboard.page(record, self.headers))
            elif parsed.path.startswith('/mundara/'):
                if parsed.path == '/mundara/opportunities' and not parsed.query:
                    from cios.applications.flora.access import require_capability
                    try:
                        personal_context = require_capability(self.headers, 'commercial_context.view')
                    except PermissionError:
                        personal_context = None
                    if personal_context and personal_context.verified_human:
                        self._redirect('/mundara/workspace/growth')
                        return
                from cios.applications.flora import mundara_experience, mundara_views, mundara_warm
                if parsed.path in mundara_views.ART_ROUTES:
                    self._mundara_art(mundara_views.artwork(parsed.path))
                elif parsed.path in mundara_experience.PLACES or parsed.path in mundara_warm.PAGES:
                    selection = dict(parse_qsl(parsed.query, keep_blank_values=True))
                    with mundara_experience.navigation(self.headers):
                        body = mundara_warm.serve(parsed.path, selection, self.headers)
                    self._body(body.encode('utf-8'), 'text/html; charset=utf-8', 200)
                else:
                    self.send_error(404, 'Groe view unavailable')
            elif parsed.path == "/deployment":
                self._json(deployment_payload())
            elif parsed.path == "/operations/storage-recovery":
                decision = blueprint_upload_authorisation(self.headers)
                if decision.decision != "allowed":
                    self.send_error(403, "Storage recovery requires an authorised Flora owner")
                    return
                self._html(_storage_recovery_page())
            elif parsed.path in {"/flora/offers", "/flora/offers/company", "/flora/offers/edit", "/flora/offers/review", "/flora/offers/discover", "/flora/offers/studio", "/flora/offers/start", "/flora/offers/triggers", "/flora/offers/trigger-detail", "/flora/offers/shortlists", "/flora/offers/development"}:
                from cios.applications.flora.offers_views import render
                self._html(render(parsed.path, parse_qs(parsed.query, keep_blank_values=True), self.headers))
            elif parsed.path in {"/design-system/assets/styles", "/design-system/assets/interactions"}:
                body, mime = ds.asset(parsed.path.rsplit('/', 1)[-1])
                self._body(body, mime, 200)
            elif parsed.path.startswith("/visual-streams/assets/"):
                from cios.applications.flora import visual_streams
                name = parsed.path.removeprefix(visual_streams.ASSET_BASE)
                body, mime = visual_streams.asset(name)
                if mime == 'image/webp':
                    # Exact content-addressed public artwork only. Never cache
                    # rendered research/account HTML or private domain output.
                    import hashlib
                    etag = '"' + hashlib.sha256(body).hexdigest() + '"'
                    unchanged = self.headers.get('If-None-Match') == etag
                    self.send_response(304 if unchanged else 200)
                    self.send_header('Content-Type', mime)
                    self.send_header('Cache-Control', 'public, max-age=31536000, immutable')
                    self.send_header('ETag', etag)
                    self.send_header('X-Content-Type-Options', 'nosniff')
                    if not unchanged: self.send_header('Content-Length', str(len(body)))
                    self.end_headers()
                    if not unchanged: self.wfile.write(body)
                else:
                    self._body(body, mime, 200)
            elif parsed.path == '/enterprises/easyjet/preview' or (
                parsed.path == '/enterprises/easyjet' and not parsed.query
            ):
                from cios.applications.flora import visual_streams
                # Keep preview URLs as the existing selector owner and explicit
                # lens URLs with the specialist research dispatcher below.
                self._html(visual_streams.render(
                    visual_streams.EASYJET_ROUTE, parse_qs(parsed.query, keep_blank_values=True), self.headers,
                ))
            elif parsed.path == '/enterprises/lloyds/preview/gold':
                from cios.applications.flora.lloyds_gold import render
                self._html(render(parse_qs(parsed.query, keep_blank_values=True), self.headers))
            elif parsed.path == '/enterprises/lloyds/preview/gold/assets/styles':
                from cios.applications.flora.lloyds_gold import stylesheet
                body, mime = stylesheet()
                self._body(body, mime, 200)
            elif parsed.path == '/enterprises/lloyds/preview':
                from cios.applications.flora.living_enterprise_preview import render
                self._html(render(parse_qs(parsed.query, keep_blank_values=True), self.headers))
            elif parsed.path in {'/enterprises/lloyds/preview/assets/styles', '/enterprises/lloyds/preview/assets/interactions'}:
                from cios.applications.flora.living_enterprise_preview import asset
                body, mime = asset(parsed.path.rsplit('/', 1)[-1])
                self._body(body, mime, 200)
            elif parsed.path in {'/industries/banking', '/enterprises/lloyds', '/enterprises/lloyds/legacy'}:
                from cios.applications.flora import visual_streams
                query = parse_qs(parsed.query, keep_blank_values=True)
                if query.get('lens')==['inspection']:
                    from cios.applications.flora.visual_panels import research_inspection
                    self._html(research_inspection('/enterprises/lloyds' if parsed.path.endswith('/legacy') else parsed.path,query,self.headers))
                elif 'lens' in query:
                    # Explicit specialist deep links retain their current owner.
                    if set(query) != {'lens'} or len(query['lens']) != 1:
                        raise ValueError('Ambiguous insight selectors')
                    from cios.applications.flora.research_intelligence import unified_views
                    lens = query['lens'][0]
                    self._html(unified_views.industry_page(lens, self.headers) if parsed.path.startswith('/industries/')
                               else unified_views.enterprise_page('lloyds', lens, self.headers))
                else:
                    self._html(visual_streams.render(parsed.path, query, self.headers))
            elif parsed.path == "/pestle":
                from cios.applications.flora import visual_v2
                self._html(visual_v2.render(visual_v2.BASE + '/pestle', parse_qs(parsed.query, keep_blank_values=True), self.headers))
            elif parsed.path in {"/visual-v2", "/visual-v2/pestle", "/visual-v2/assets/styles", "/visual-v2/assets/interactions", "/visual-v2/assets/uk-artwork", "/visual-v2/assets/pestle-artwork", "/visual-v2/assets/pestle-mobile-artwork"}:
                from cios.applications.flora import visual_v2
                if parsed.path.startswith("/visual-v2/assets/"):
                    body, mime = visual_v2.asset(parsed.path.rsplit('/', 1)[-1])
                    self._body(body, mime, 200)
                else:
                    self._html(visual_v2.render(parsed.path, parse_qs(parsed.query, keep_blank_values=True), self.headers))
            elif parsed.path in {"/", "/flora", "/flora/"}:
                from cios.applications.flora import visual_v2
                self._html(_flora_visual_home_page(self.headers, parse_qs(parsed.query, keep_blank_values=True), path=parsed.path))
            elif parsed.path in ("/enterprises/lloyds/understanding", "/enterprises/easyjet/understanding"):
                from cios.applications.flora.research_intelligence.understanding_views import understanding_page
                self._html(understanding_page(parsed.path.split("/")[2], self.headers))
            elif parsed.path in ("/enterprises/lloyds/research-diagnostic", "/enterprises/easyjet/research-diagnostic"):
                from cios.applications.flora.research_intelligence import unified_views
                from cios.applications.flora.research_intelligence.model import load_assessment
                from cios.applications.flora.research_intelligence.diagnostic import render
                domain = "banking" if "/lloyds/" in parsed.path else "aviation"
                data = load_assessment(domain)
                from cios.applications.flora.research_intelligence.cycle_views import render as render_cycle
                from datetime import date
                body = (unified_views.breadcrumb(True, data) + render_cycle(data, date.today().isoformat())
                        + "<details><summary>Original Research Intelligence Diagnostic — inventory and registered gaps</summary>"
                        + render(data) + "</details>")
                self._html(unified_views.page(data['enterprise_name'] + " Research Diagnostic", body, self.headers, "enterprises", parsed.path))
            elif parsed.path in {
                '/industries/technology/experience', '/industries/technology/experience/district',
                '/industries/technology/experience/participants',
                '/industries/technology/experience/enterprise', '/industries/technology/experience/operating-model',
                '/industries/technology/experience/pipeline', '/industries/technology/experience/opportunity',
                '/industries/technology/experience/assets/artwork',
                '/industries/technology/experience/assets/styles',
                '/industries/technology/experience/assets/interactions',
            }:
                from cios.applications.flora.research_intelligence import technology_experience
                try:
                    if parsed.path in technology_experience.PATHS:
                        self._html(technology_experience.render(parsed.path, dict(parse_qsl(parsed.query)), self.headers))
                    else:
                        body, content_type = technology_experience.asset(parsed.path.rsplit('/', 1)[-1])
                        self._body(body, content_type, 200)
                except ValueError:
                    self.send_error(404, 'Technology experience view unavailable')
            elif parsed.path in {"/industries/technology", "/industries/technology/providers", "/industries/technology/models", "/industries/technology/timeline", "/industries/technology/evidence", "/industries/technology/handoff"}:
                from cios.applications.flora.research_intelligence import technology, technology_views
                try:
                    if parsed.path.endswith('/handoff'):
                        self._json(technology.handoff())
                    else:
                        self._html(technology_views.render(parsed.path, dict(parse_qsl(parsed.query)), self.headers))
                except ValueError:
                    self.send_error(404, 'Technology research view unavailable')
            elif parsed.path in {"/industries","/enterprises","/industries/banking","/industries/banking/visual-specs","/industries/aviation","/industries/aviation/visual-specs"} or parsed.path.startswith("/enterprises/"):
                from cios.applications.flora.research_intelligence import unified_views
                try:
                    lens=parse_qs(parsed.query).get('lens',[''])[0]
                    if parsed.path=='/industries': self._html(unified_views.catalogue(headers=self.headers))
                    elif parsed.path=='/enterprises': self._html(unified_views.catalogue(True,self.headers))
                    elif parsed.path.endswith('/visual-specs'):
                        from cios.applications.flora.research_intelligence.model import load_assessment
                        self._json(unified_views.specs(load_assessment(parsed.path.split('/')[2])))
                    elif parsed.path in ('/industries/banking','/industries/aviation'): self._html(unified_views.industry_page(lens or 'overview',self.headers,parsed.path.split('/')[2]))
                    else: self._html(unified_views.enterprise_page(parsed.path.rsplit('/',1)[1],lens or 'operating-model',self.headers))
                except ValueError:
                    self.send_error(404,'Twin view unavailable')
            elif parsed.path == "/intelligence":
                self._html(_flora_intelligence_page(self.headers, parse_qs(parsed.query)))
            elif parsed.path == "/opportunities":
                self._html(_flora_opportunities_page(self.headers, parse_qs(parsed.query)))
            elif parsed.path == "/research":
                self._html(_flora_research_page(self.headers))
            elif parsed.path in {"/workspace/reference", "/flora/reference"}:
                self._html(reference_workspace_page(self.headers, saved=parse_qs(parsed.query).get("saved") == ["1"]), set_cookie=reference_resume_cookie())
            elif parsed.path == "/flora/industries":
                from cios.applications.flora.research_intelligence.sector_views import catalogue
                self._html(catalogue(self.headers))
            elif parsed.path == "/flora/aviation/research" or parsed.path.startswith("/flora/aviation/research/"):
                from cios.applications.flora.research_intelligence.sector_views import render
                try:
                    self._html(render('aviation',parsed.path[len('/flora/aviation/research'):],
                                      parse_qs(parsed.query).get('lens',['pestle'])[0],self.headers))
                except ValueError:
                    self.send_error(404, "Research view unavailable")
            elif parsed.path == "/flora/banking/research" or parsed.path.startswith("/flora/banking/research/"):
                from cios.applications.flora.research_intelligence import views as research_views
                try:
                    if parsed.path == "/flora/banking/research":
                        self._html(research_views.industry_page(parse_qs(parsed.query).get("lens", ["pestle"])[0], self.headers))
                    elif parsed.path == "/flora/banking/research/lloyds":
                        self._html(research_views.enterprise_page(self.headers))
                    elif parsed.path == "/flora/banking/research/opportunities":
                        self._html(research_views.opportunities_page(self.headers))
                    elif parsed.path == "/flora/banking/research/sources":
                        self._html(research_views.sources_page(self.headers))
                    elif parsed.path == "/flora/banking/research/gaps":
                        self._html(research_views.gaps_page(self.headers))
                    elif parsed.path.startswith("/flora/banking/research/evidence/"):
                        self._html(research_views.evidence_page(parsed.path.rsplit("/", 1)[1], self.headers))
                    elif parsed.path.startswith("/flora/banking/research/candidates/"):
                        self._html(research_views.candidate_page(parsed.path.rsplit("/", 1)[1], self.headers))
                    elif parsed.path.startswith("/flora/banking/research/nodes/"):
                        self._html(research_views.node_page(parsed.path.rsplit("/", 1)[1], self.headers))
                    else:
                        self.send_error(404, "Research view unavailable")
                except ValueError:
                    self.send_error(404, "Research view unavailable")
            elif parsed.path.startswith("/flora/sales/"):
                from cios.applications.flora import sales_views
                from cios.applications.flora.sales_pipeline import SalesValidationError
                try:
                    query = parse_qs(parsed.query, keep_blank_values=True)
                    if any(len(v) != 1 for v in query.values()):
                        raise SalesValidationError("Use one value per filter.")
                    if parsed.path == "/flora/sales/pipeline":
                        allowed = {"industry", "enterprise", "stage", "owner", "confidence", "value_basis", "currency", "min_value", "view"}
                        if set(query) - allowed:
                            raise SalesValidationError("Unsupported pipeline filter.")
                        filters = {k:v[0] for k,v in query.items() if k != "view"}
                        self._html(sales_views.pipeline_page(self.headers, filters, query.get("view") == ["board"]))
                    elif parsed.path == "/flora/sales/new":
                        self._html(sales_views.new_page(query.get("enterprise", ["lloyds"])[0], self.headers))
                    else:
                        self._html(sales_views.record_page(parsed.path.rsplit("/", 1)[1], self.headers))
                except SalesValidationError as exc:
                    self._html(sales_views.error_page(parsed.path, str(exc), self.headers), status=422)
            elif parsed.path.startswith("/flora/banking/explorer/") and "/opportunities" in parsed.path:
                from cios.applications.flora import sales_views
                parts = parsed.path.removeprefix("/flora/banking/explorer/").split("/")
                if len(parts) == 2 and parts[1] == "opportunities":
                    self._html(*sales_views.discovery_page(parts[0], parse_qs(parsed.query).get("theme", [""])[0], self.headers))
                elif len(parts) == 3 and parts[1] == "opportunities":
                    from cios.applications.flora.sales_pipeline import SalesValidationError
                    try:
                        self._html(sales_views.opportunity_page(parts[0], parts[2], self.headers))
                    except SalesValidationError:
                        self.send_error(404, "Opportunity unavailable")
                else:
                    self.send_error(404, "Opportunity unavailable")
            elif parsed.path == "/flora/banking/explorer":
                from cios.applications.flora.banking_explorer import industry_page
                self._html(industry_page(self.headers))
            elif parsed.path.startswith("/flora/banking/explorer/"):
                from cios.applications.flora.banking_explorer import enterprise_page
                parts = parsed.path.removeprefix("/flora/banking/explorer/").split("/")
                if len(parts) == 1 or (len(parts) == 2 and parts[1] == "insights"):
                    self._html(*enterprise_page(parts[0], self.headers, insights=len(parts) == 2))
                else:
                    self._html("Explorer page not found", 404)
            elif parsed.path in {"/flora/banking", "/flora/banking/"}:
                self._html(banking_landing_page())
            elif parsed.path == "/flora/banking/portfolio":
                self._html(banking_portfolio_page())
            elif parsed.path == "/flora/banking/banks":
                self._html(banks_page())
            elif parsed.path == "/flora/banking/outlook":
                self._html(industry_outlook_page())
            elif parsed.path == "/flora/banking/ai-native":
                self._html(ai_native_page())
            elif parsed.path == "/flora/banking/ai-native/capability-model":
                self._html(ai_native_capability_model_page())
            elif parsed.path == "/flora/banking/timeline":
                self._html(timeline_page())
            elif parsed.path == "/flora/banking/pipeline":
                self._html(pipeline_page())
            elif parsed.path == "/flora/banking/signals":
                self._html(industry_signal_explorer_page())
            elif parsed.path == "/flora/banking/heatmap":
                self._html(heatmap_page((parse_qs(parsed.query).get("mode") or ["theme-relevance"])[0]))
            elif parsed.path == "/flora/banking/heatmap/detail":
                q=parse_qs(parsed.query); self._html(*heatmap_detail_page((q.get("mode") or ["theme-relevance"])[0], (q.get("theme") or [""])[0], (q.get("bank") or ["lloyds"])[0]))
            elif parsed.path == "/flora/banking/compare":
                self._html(banking_compare_page())
            elif parsed.path == "/flora/banking/competitors":
                self._html(*banking_competitors_page())
            elif parsed.path.startswith("/flora/banking/") and parsed.path.endswith("/briefing"):
                self._html(*banking_bank_page(parsed.path.removeprefix("/flora/banking/").removesuffix("/briefing"), briefing=True))
            elif parsed.path.startswith("/flora/banking/") and parsed.path.endswith("/evidence"):
                self._html(*banking_evidence_page(parsed.path.removeprefix("/flora/banking/").removesuffix("/evidence")))
            elif parsed.path.startswith("/flora/banking/") and parsed.path.endswith("/financial-performance"):
                self._html(financial_history_page(parsed.path.removeprefix("/flora/banking/").removesuffix("/financial-performance")))
            elif parsed.path.startswith("/flora/banking/") and parsed.path.endswith("/market-analyst-view"):
                slug = parsed.path.removeprefix("/flora/banking/").removesuffix("/market-analyst-view")
                self._html(market_reaction_page(slug) + analyst_history_page(slug))
            elif parsed.path.startswith("/flora/banking/") and parsed.path.endswith("/market-reaction"):
                self._html(market_reaction_page(parsed.path.removeprefix("/flora/banking/").removesuffix("/market-reaction")))
            elif parsed.path.startswith("/flora/banking/") and parsed.path.endswith("/analyst-history"):
                self._html(analyst_history_page(parsed.path.removeprefix("/flora/banking/").removesuffix("/analyst-history")))
            elif parsed.path.startswith("/flora/banking/") and parsed.path.endswith("/event-timeline"):
                self._html(enterprise_event_timeline_page(parsed.path.removeprefix("/flora/banking/").removesuffix("/event-timeline")))
            elif parsed.path.startswith("/flora/banking/") and parsed.path.endswith("/research-backlog"):
                self._html(research_backlog_page(parsed.path.removeprefix("/flora/banking/").removesuffix("/research-backlog")))
            elif "/opportunity/" in parsed.path and parsed.path.startswith("/flora/banking/"):
                rest=parsed.path.removeprefix("/flora/banking/"); slug, opp_id = rest.split("/opportunity/", 1); self._html(*banking_opportunity_page(slug, opp_id))
            elif parsed.path == "/flora/banking/inspect":
                html, status = twin_inspection_page("uk-banking", self.headers, "industry")
                self._html(html, status=status)
            elif parsed.path.startswith("/flora/banking/"):
                self._html(*banking_bank_page(parsed.path.removeprefix("/flora/banking/")))
            elif parsed.path == "/flora/object/BK-ENT-001/explain":
                self._html(_flora_increment2_explain_page(self.headers, parse_qs(parsed.query)))
            elif parsed.path == "/flora/object/BK-ENT-001/context-package":
                self._html(_flora_increment2_context_package_page(self.headers))
            elif parsed.path.startswith("/flora/object/BK-ENT-001/lineage/"):
                self._html(_flora_increment2_lineage_page(parsed.path.rsplit("/", 1)[-1], self.headers))
            elif parsed.path in {"/flora/object/BK-ENT-001", "/workspace/enterprise/BK-ENT-001", "/flora/lloyds"}:
                html, status = increment1_workspace_page("BK-ENT-001")
                html = html.replace("<section class='hero focus-object'", "<section class='card' aria-labelledby='lloyds-actions'><h2 id='lloyds-actions'>Lloyds Banking Group</h2><p><a class='primary-link' href='/flora/object/BK-ENT-001/explain'>Explain what has changed</a></p><p><a href='/flora/object/BK-ENT-001/context-package'>Inspect enterprise evidence</a></p><p>This governed workspace keeps evidence inspection separate from the executive explanation.</p><details><summary>Technical route metadata</summary><p>Fixed approved question: Q-LBG-CHANGE-EXPLAIN-001. No free-form prompt is available for this action.</p></details></section><section class='hero focus-object'")
                self._html(html, status=status)
            elif parsed.path.startswith("/flora/object/"):
                html, status = increment1_workspace_page(parsed.path.removeprefix("/flora/object/"))
                self._html(html, status=status)
            elif parsed.path == "/explore":
                self._html(_flora_explore_page(self.headers))
            elif parsed.path == "/focus":
                self._html(_flora_focus_page(self.headers, parse_qs(parsed.query)))
            elif parsed.path in {"/shape", "/shape/banking", "/shape/strategic-sales-brief", "/shape/banking/strategic-sales-brief"}:
                self._html(_flora_shape_page(self.headers, parse_qs(parsed.query)))
            elif parsed.path.startswith("/evidence/"):
                self._html(_flora_evidence_detail_page(parsed.path.removeprefix("/evidence/"), self.headers))
            elif parsed.path == "/governance":
                self._html(_flora_governance_page(self.headers))
            elif parsed.path == "/ask":
                self._html(_flora_question_page(parse_qs(parsed.query), self.headers))
            elif parsed.path == "/pilot-sign-in":
                self._html(sign_in_page())
            elif parsed.path == "/flora/events":
                self._json(flora_payload())
            elif parsed.path == "/morning-edition":
                self._html(landing_page())
            elif parsed.path in {"/live", "/evidence"}:
                self._html(dashboard())
            elif parsed.path == "/live/collect":
                self._html(collection_start_page())
            elif parsed.path == "/live/collect/start":
                self._html(collection_start_page())
            elif parsed.path == "/live/collect/progress":
                self._html(collection_progress_page())
            elif parsed.path == "/live/collect/status":
                self._json(mark_stale_interrupted())
            elif parsed.path == "/live/status":
                self._json(current_status())
            elif parsed.path == "/live/rejected-claims":
                self._html(rejected_claims_page(run_id=(parse_qs(parsed.query).get("run_id") or [None])[0]))
            elif parsed.path == "/live/sources":
                self._html(sources_page())
            elif parsed.path == "/live/acquisition-plans":
                self._html(acquisition_plans_page())
            elif parsed.path == "/live/feedback/diagnostics":
                self._html(feedback_diagnostics_page())
            elif parsed.path == "/live/source-effectiveness":
                self._html(source_effectiveness_page())
            elif parsed.path == "/live/evidence":
                self._html(evidence_page())
            elif parsed.path in ('/macro','/macro/evidence','/macro/spec'):
                from cios.applications.flora.research_intelligence import macro_views, macro_intelligence
                try:
                    if parsed.path=='/macro/spec':
                        self._json(macro_intelligence.context_spec(macro_intelligence.selection(parsed.query)))
                    else:
                        self._html(macro_views.render(parsed.query,self.headers,evidence=parsed.path=='/macro/evidence'))
                except (ValueError, KeyError):
                    self._html('<h1>Macro context unavailable</h1><p>Select a supported reference market and force.</p>',status=400)
            elif parsed.path == "/digital-twins":
                self._html(_with_import_deployment_fingerprint(digital_twins_landing_page(self.headers)))
            elif parsed.path in {"/industries/uk-banking", "/flora/banking/inspect"}:
                html, status = twin_inspection_page("uk-banking", self.headers, "industry")
                self._html(html, status=status)
            elif parsed.path.startswith("/market-participants/"):
                participant_id = parsed.path.removeprefix("/market-participants/").removesuffix("/inspect")
                html, status = twin_inspection_page(participant_id, self.headers, "market-participant")
                self._html(html, status=status)
            elif parsed.path.startswith("/blueprint-import/") and parsed.path.endswith("/intelligence"):
                run_id = parsed.path.removeprefix("/blueprint-import/").removesuffix("/intelligence")
                html, status = executive_workspace_page(run_id, self.headers)
                self._html(_with_import_deployment_fingerprint(html), status=status)
            elif parsed.path.startswith("/blueprint-import/") and parsed.path.endswith("/explore"):
                run_id = parsed.path.removeprefix("/blueprint-import/").removesuffix("/explore")
                collection = (parse_qs(parsed.query).get("collection") or [""])[0]
                domain = (parse_qs(parsed.query).get("domain") or ["all"])[0]
                html, status = executive_workspace_page(run_id, self.headers, view="explore", collection=collection, domain=domain)
                self._html(html, status=status)
            elif parsed.path.startswith("/blueprint-import/") and parsed.path.endswith("/health"):
                run_id = parsed.path.removeprefix("/blueprint-import/").removesuffix("/health")
                html, status = executive_workspace_page(run_id, self.headers, view="health")
                self._html(html, status=status)
            elif parsed.path.startswith("/blueprint-import/") and parsed.path.endswith("/research-brief"):
                run_id = parsed.path.removeprefix("/blueprint-import/").removesuffix("/research-brief")
                domain = (parse_qs(parsed.query).get("domain") or ["all"])[0]
                brief, filename, status = export_research_gap_brief(run_id, self.headers, domain)
                body = brief.encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", "text/markdown; charset=utf-8")
                self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            elif parsed.path.startswith("/blueprint-import/") and parsed.path.endswith("/diagnostics"):
                run_id = parsed.path.removeprefix("/blueprint-import/").removesuffix("/diagnostics")
                html, status = executive_workspace_page(run_id, self.headers, view="diagnostics")
                self._html(html, status=status)
            elif parsed.path.startswith("/blueprint-import/") and "/aspects/" in parsed.path:
                remainder = parsed.path.removeprefix("/blueprint-import/")
                run_id, aspect = remainder.split("/aspects/", 1)
                domain = (parse_qs(parsed.query).get("domain") or ["all"])[0]
                html, status = executive_workspace_page(run_id, self.headers, view="aspect", collection=aspect, domain=domain)
                self._html(html, status=status)
            elif parsed.path.startswith("/blueprint-import/") and parsed.path.endswith("/mission"):
                run_id = parsed.path.removeprefix("/blueprint-import/").removesuffix("/mission")
                domain = (parse_qs(parsed.query).get("domain") or ["all"])[0]
                html, status = executive_workspace_page(run_id, self.headers, view="mission", domain=domain)
                self._html(_with_import_deployment_fingerprint(html), status=status)
            elif parsed.path.startswith("/blueprint-import/") and "/enterprises/" in parsed.path:
                remainder = parsed.path.removeprefix("/blueprint-import/")
                run_id, enterprise_id = remainder.split("/enterprises/", 1)
                html, status = executive_workspace_page(run_id, self.headers, view="enterprise", enterprise_id=enterprise_id)
                self._html(html, status=status)
            elif parsed.path == "/blueprint-import":
                html, status = import_blueprint_entry_page(self.headers)
                self._html(_with_import_deployment_fingerprint(html), status=status)
            elif parsed.path == "/blueprint-import/history":
                html, status = blueprint_history_page(self.headers)
                self._html(html, status=status)
            elif parsed.path.startswith("/blueprint-import/") and parsed.path.endswith("/restage/progress"):
                run_id = parsed.path.removeprefix("/blueprint-import/").removesuffix("/restage/progress")
                html, status = blueprint_restage_progress_page(run_id, self.headers)
                self._html(html, status=status)
            elif parsed.path.startswith("/blueprint-import/") and parsed.path.endswith("/restage"):
                run_id = parsed.path.removeprefix("/blueprint-import/").removesuffix("/restage")
                html, status = blueprint_restage_confirm_page(run_id, self.headers)
                self._html(html, status=status)
            elif parsed.path.startswith("/blueprint-import/") and parsed.path.endswith("/staging-history"):
                run_id = parsed.path.removeprefix("/blueprint-import/").removesuffix("/staging-history")
                html, status = blueprint_restage_history_page(run_id, self.headers)
                self._html(html, status=status)
            elif parsed.path.startswith("/blueprint-import/") and parsed.path.endswith("/review"):
                run_id = parsed.path.removeprefix("/blueprint-import/").removesuffix("/review")
                html, status = blueprint_review_page(run_id, self.headers, query=parse_qs(parsed.query))
                self._html(html, status=status)
            elif parsed.path.startswith("/blueprint-import/") and parsed.path.endswith("/promote"):
                run_id = parsed.path.removeprefix("/blueprint-import/").removesuffix("/promote")
                html, status = blueprint_promotion_confirmation_page(run_id, self.headers)
                self._html(html, status=status)
            elif parsed.path.startswith("/blueprint-import/") and parsed.path.endswith("/cancel"):
                run_id = parsed.path.removeprefix("/blueprint-import/").removesuffix("/cancel")
                html, status = blueprint_cancellation_confirmation_page(run_id, (parse_qs(parsed.query).get("stage") or ["inspect"])[0], self.headers)
                self._html(html, status=status)
            elif parsed.path.startswith("/blueprint-import/") and parsed.path.endswith("/delete"):
                run_id = parsed.path.removeprefix("/blueprint-import/").removesuffix("/delete")
                html, status = blueprint_delete_candidate_preview_page(run_id, self.headers)
                self._html(html, status=status)
            elif parsed.path.startswith("/blueprint-import/") and parsed.path.endswith("/archive"):
                run_id = parsed.path.removeprefix("/blueprint-import/").removesuffix("/archive")
                html, status = blueprint_archive_release_page(run_id, self.headers)
                self._html(html, status=status)
            elif parsed.path.startswith("/blueprint-import/") and parsed.path.endswith("/inspect"):
                run_id = parsed.path.removeprefix("/blueprint-import/").removesuffix("/inspect")
                html, status = validation_result_page(run_id, self.headers)
                self._html(html, status=status)
            elif parsed.path.startswith("/blueprint-import/"):
                run_id = parsed.path.removeprefix("/blueprint-import/")
                domain = (parse_qs(parsed.query).get("domain") or ["all"])[0]
                html, status = executive_workspace_page(run_id, self.headers, domain=domain)
                self._html(_with_import_deployment_fingerprint(html), status=status)
            elif _is_enterprise_intelligence_path(parsed.path):
                enterprise_id = [part for part in parsed.path.split('/') if part][1]
                html, status = executive_intelligence_brief_page(enterprise_id, self.headers)
                self._html(html, status=status)
            elif _is_enterprise_canvas_path(parsed.path):
                html, status = _enterprise_canvas_response(parsed.path, self.headers)
                self._html(html, status=status)
            elif _is_legacy_twin_detail_path(parsed.path):
                target = _legacy_twin_redirect_target(parsed.path, parse_qs(parsed.query))
                if target:
                    self._redirect(target)
                else:
                    enterprise_id = [part for part in parsed.path.split('/') if part][1]
                    html, status = twin_inspection_page(enterprise_id, self.headers)
                    self._html(html, status=status)
            elif parsed.path in {"/digital-twins/registry", "/digital-twins/list", "/digital-twins/twins", "/digital-twins/table"}:
                self._redirect("/digital-twins")
            elif parsed.path == "/digital-twins/bt-group-plc":
                self._html(bt_twin_page((parse_qs(parsed.query).get("run_id") or [None])[0]))
            elif parsed.path.startswith("/digital-twins/bt-group-plc/rapid-snapshot/") and parsed.path.endswith("/financial-tables.csv"):
                run_id = parsed.path.removeprefix("/digital-twins/bt-group-plc/rapid-snapshot/").removesuffix("/financial-tables.csv")
                body = rapid_snapshot_csv(run_id).encode("utf-8")
                self.send_response(200); self.send_header("Content-Type", "text/csv; charset=utf-8"); self.send_header("Content-Disposition", "attachment; filename=bt-rapid-financial-tables.csv"); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
            elif parsed.path.startswith("/digital-twins/bt-group-plc/progress/"):
                self._html(bt_search_progress_page(parsed.path.removeprefix("/digital-twins/bt-group-plc/progress/")))
            elif parsed.path == "/financial-intelligence":
                self._html(financial_intelligence_page())
            elif parsed.path == "/financial-intelligence/admin/health":
                self._html(financial_intelligence_admin_health_page())
            elif parsed.path.startswith("/financial-intelligence/progress/") and parsed.path.endswith("/status"):

                status_payload = financial_intelligence_progress_status(parsed.path.removeprefix("/financial-intelligence/progress/").removesuffix("/status"), headers=self.headers)
                self._json(status_payload, status=404 if status_payload.get('status') == 'not_found' else 200)
            elif parsed.path.startswith("/financial-intelligence/progress/"):
                self._html(financial_intelligence_progress_page(parsed.path.removeprefix("/financial-intelligence/progress/"), headers=self.headers))
            elif parsed.path == "/financial-reports":
                self._html(review_home_page())
            elif _is_support_report_path(parsed.path):
                run_id = _support_report_run_id(parsed.path)
                if not valid_financial_intelligence_run_id(run_id):
                    self.send_error(404, "Financial Intelligence run not found")
                    return
                try:
                    run = load_run(run_id)
                except FileNotFoundError:
                    self.send_error(404, "Financial Intelligence run not found")
                    return
                except Exception as exc:
                    self._html(_safe_financial_route_failure_page(run_id, exc), status=200)
                    return
                if not (_support_authorised(self.headers) or can_view_financial_intelligence_run(self.headers, run)):
                    self.send_error(403, "Financial Intelligence run access denied")
                    return
                try:
                    self._download_json(financial_intelligence_safe_support_report_payload(run_id, headers=self.headers), f"{run_id}-support-report.json")
                except Exception as exc:
                    self._html(_safe_financial_route_failure_page(run_id, exc), status=200)
            elif parsed.path.startswith("/financial-intelligence/") and parsed.path.endswith("/support-diagnostic/download"):
                if not _support_authorised(self.headers):
                    self.send_error(403, "Support diagnostic access requires an authorised support user")
                    return
                run_id = parsed.path.removeprefix("/financial-intelligence/").removesuffix("/support-diagnostic/download")
                self._download_json(financial_intelligence_support_diagnostic_payload(run_id, headers=self.headers), f"{run_id}-support-diagnostic.json")
            elif parsed.path.startswith("/financial-intelligence/") and parsed.path.endswith("/support-diagnostic"):
                if not _support_authorised(self.headers):
                    self.send_error(403, "Support diagnostic access requires an authorised support user")
                    return
                self._html(financial_intelligence_support_diagnostic_page(parsed.path.removeprefix("/financial-intelligence/").removesuffix("/support-diagnostic"), headers=self.headers))
            elif parsed.path.startswith("/financial-intelligence/"):
                run_id = parsed.path.removeprefix("/financial-intelligence/")
                try:
                    run = load_run(run_id)
                except FileNotFoundError:
                    html, status = financial_intelligence_run_response(run_id, show_support_control=False, headers=self.headers)
                    self._html(html, status=status)
                    return
                except Exception as exc:
                    self._html(_safe_financial_route_failure_page(run_id, exc), status=200)
                    return
                if not (_support_authorised(self.headers) or can_view_financial_intelligence_run(self.headers, run)):
                    self.send_error(403, "Financial Intelligence run access denied")
                    return
                try:
                    html, status = financial_intelligence_run_response(run_id, show_support_control=(str(run.get('execution_mode') or run.get('extraction_mode') or '') != 'dual_speed_financial_intelligence'), headers=self.headers)
                except Exception as exc:
                    html, status = _safe_financial_route_failure_page(run_id, exc), 200
                self._html(html, status=status)
            elif parsed.path == "/ai-financial-report":
                self._html(review_home_page())
            elif parsed.path.startswith("/ai-financial-report/"):
                self._html(run_page(parsed.path.removeprefix("/ai-financial-report/"), headers=self.headers))
            elif parsed.path == "/observatory":
                self._html(observatory_page())
            elif parsed.path == "/observatory/critique":
                self._html(_critique_page())
            elif parsed.path.startswith("/digital-twin/"):
                from cios.applications.flora.memory.views import factual_digital_twin_page
                self._html(factual_digital_twin_page(parsed.path.removeprefix("/digital-twin/")))
            elif parsed.path.startswith("/observatory/"):
                self._html(organisation_observatory_page(parsed.path.removeprefix("/observatory/")))
            elif parsed.path in {"/radar", "/portfolio"}:
                self._html(radar_page())
            elif parsed.path in {"/scoring", "/reasoning-model"}:
                self._html(scoring_page())
            elif parsed.path.startswith("/score/") and parsed.path.endswith("/rob-score"):
                self._html(rob_score_page(parsed.path.removeprefix("/score/").removesuffix("/rob-score"), saved=parse_qs(parsed.query).get("saved") == ["1"]))
            elif parsed.path.startswith("/score/"):
                self._html(score_page(parsed.path.removeprefix("/score/")))
            elif parsed.path == "/settings/architecture-export":
                html, status = architecture_export_page(self.headers)
                self._html(html, status=status)
            elif parsed.path == "/settings/architecture-export/download":
                try:
                    metadata = record_download(self.headers)
                    self._redirect(metadata["asset_url"])
                except PermissionError:
                    self.send_error(403, "User not authorised")
                except RuntimeError as exc:
                    self._html(settings_page() + str(exc), status=404)
            elif parsed.path == "/settings.html":
                self._redirect("/settings")
            elif parsed.path == "/settings":
                self._html(settings_page())
            elif parsed.path == "/settings/general":
                from cios.applications.flora.security_web import scoped_settings_page
                self._html(scoped_settings_page(self.headers))
            elif parsed.path in {"/configuration", "/config", "/settings/configuration"}:
                self._redirect("/settings/general")
            elif parsed.path == "/logbook":
                self._html(logbook_page(saved=parse_qs(parsed.query).get("saved") == ["1"]))
            elif parsed.path.startswith("/case/"):
                slug = parsed.path.removeprefix("/case/")
                if slug not in CASE_SLUGS:
                    self.send_error(404, "Flora case route not found")
                    return
                self._html(case_page(slug))
            else:
                self.send_error(404, "Flora web route not found")
        except PermissionError:
            self.send_error(403, ACCESS_UNAVAILABLE)
        except (OSError, sqlite3.Error):
            self.send_error(503, "Security storage unavailable")
        except ValueError as exc:
            self.send_error(404, str(exc))
        except Exception as exc:
            if parsed.path.startswith("/financial-intelligence/") or parsed.path.startswith("/digital-twins/bt-group-plc"):
                self._html(_safe_financial_route_failure_page(parsed.path, exc), status=200)
                return
            raise

    def do_POST(self) -> None:  # noqa: N802 - stdlib callback name
        if self.path == VALIDATION_PATH:
            # Public reference-navigation preference only; never an identity,
            # role, membership or intelligence mutation. Browser Origin cannot
            # be supplied by a cross-origin page. No configured origin => deny.
            from urllib.parse import urlsplit
            origin = os.getenv("FLORA_PUBLIC_ORIGIN", "")
            parsed_origin = urlsplit(origin)
            safe_origin = bool(origin and not parsed_origin.username and not parsed_origin.password
                               and parsed_origin.path in {"", "/"} and not parsed_origin.query and not parsed_origin.fragment
                               and (parsed_origin.scheme == "https" or (parsed_origin.scheme == "http" and parsed_origin.hostname in {"127.0.0.1", "localhost"})))
            if safe_origin and self.headers.get("Origin", "") == origin.rstrip("/"):
                self.close_connection = True
                self._redirect("/workspace/reference?saved=1", set_cookie=reference_resume_cookie())
                return
        from cios.applications.flora.security_web import (AUTH_PATHS, auth_post, clean_target,
            origin_valid, read_form, one, mutation_capability, page)
        from cios.applications.flora.security_store import SecurityStore
        from cios.applications.flora.access import require_capability
        import sqlite3
        from cios.applications.flora.sales_pipeline import SalesValidationError
        try:
            # One exact machine operation, with independently pinned signed
            # envelopes instead of ambient cookies/CSRF or a human session.
            # All other POST paths continue through the original browser gate.
            if self.path == '/operations/integration/handshake':
                # Proof-only workload identity receipt; never reaches a tenant,
                # Source decision, delivery handler or canonical store.
                from cios.applications.flora.integration_workload_handshake import handshake, MAX_BODY, DENIED
                lengths=self.headers.get_all('Content-Length') or []
                valid=(clean_target(self) and self.headers.get('Content-Type','').lower()=='application/json'
                    and not self.headers.get('Cookie') and not self.headers.get('Origin')
                    and not self.headers.get('Authorization') and not self.headers.get('Transfer-Encoding')
                    and len(lengths)==1 and re.fullmatch(r'[0-9]{1,5}',lengths[0])
                    and 0<int(lengths[0])<=MAX_BODY)
                self.close_connection=True
                if not valid:
                    self._json(DENIED,status=403)
                    return
                self.connection.settimeout(10)
                try:
                    raw=self.rfile.read(int(lengths[0]))
                except OSError:
                    self._json(DENIED,status=403)
                    return
                result=handshake(raw,deployed_sha=_public_code_revision()) if len(raw)==int(lengths[0]) else DENIED
                self._json(result,status=200 if result['status']=='workload_identity_verified' else 403)
                return
            if self.path == '/operations/integration/deliver':
                from cios.applications.flora.integration_control import submit, MAX_BODY
                lengths=self.headers.get_all('Content-Length') or []
                valid=(clean_target(self) and self.headers.get('Content-Type','').lower()=='application/json'
                    and not self.headers.get('Cookie') and not self.headers.get('Origin')
                    and not self.headers.get('Authorization') and not self.headers.get('Transfer-Encoding')
                    and len(lengths)==1 and re.fullmatch(r'[0-9]{1,7}',lengths[0]) and
                    0<int(lengths[0])<=MAX_BODY and self.storage_status.get('ready') and not pilot_import_mode().conflict)
                if not valid:
                    self.close_connection=True
                    self._json({'status':'hold_or_denied','promoted_groups':0,'canonical_mutations':0},status=403)
                    return
                self.close_connection=True
                self.connection.settimeout(10)
                try:
                    raw=self.rfile.read(int(lengths[0]))
                except OSError:
                    self._json({'status':'hold_or_denied','promoted_groups':0,'canonical_mutations':0},status=403)
                    return
                result=submit(raw) if len(raw)==int(lengths[0]) else {'status':'hold_or_denied','promoted_groups':0,'canonical_mutations':0}
                self._json(result,status=403 if result['status']=='hold_or_denied' else 200)
                return
            if not clean_target(self) or "?" in self.path or not origin_valid(self.headers):
                raise PermissionError("Request verification failed")
            if self.path in AUTH_PATHS:
                auth_post(self, self.path)
                return
            if self.path in {'/mundara/my-atlas/update','/mundara/my-atlas/feedback'}:
                from cios.applications.flora.mundara_atlas_private import submit
                submit(self,self.path)
                return
            if self.path == '/mundara/profile/save':
                from cios.applications.flora.mundara_profile import save_request
                save_request(self)
                return
            if self.path in {'/mundara/integration-control/bind-portfolio','/mundara/integration-control/revoke-bindings'}:
                from cios.applications.flora import integration_subject_commission as commission, integration_control
                from cios.applications.flora.mundara_users import owner
                owner(self.headers)
                _, values = read_form(self, 16384)
                if set(values)!={'csrf','plan'} or any(len(v)!=1 for v in values.values()):
                    raise PermissionError("Request verification failed")
                operation=commission.approve if self.path.endswith('/bind-portfolio') else commission.revoke
                operation(self.headers,one(values,'csrf'),one(values,'plan'))
                self._redirect(integration_control.PATH)
                return
            if self.path == '/mundara/integration-control/activate-portfolio':
                from cios.applications.flora import integration_control
                from cios.applications.flora.mundara_users import owner
                owner(self.headers)
                _, values = read_form(self, 16384)
                if set(values)!={'csrf','plan'} or any(len(v)!=1 for v in values.values()):
                    raise PermissionError("Request verification failed")
                integration_control.owner_activate_portfolio(self.headers,one(values,'csrf'),one(values,'plan'))
                self._redirect(integration_control.PATH)
                return
            if self.path in {'/mundara/integration-control/'+a for a in ('activate','recurring','pause','resume','revoke')}:
                from cios.applications.flora import integration_control
                from cios.applications.flora.mundara_users import owner
                owner(self.headers)  # Reject unauthenticated requests before consuming form.
                _, values = read_form(self, 16384)
                action=self.path.rsplit('/',1)[1]
                allowed={'csrf','policy','plan'} | ({'cadence'} if action=='recurring' else set())
                if set(values)!=allowed or any(len(v)!=1 for v in values.values()):
                    raise PermissionError("Request verification failed")
                interval=one(values,'cadence') if action=='recurring' else None
                if interval is not None and interval not in {'1','4','24'}:
                    raise PermissionError("Request verification failed")
                integration_control.owner_action(self.headers,one(values,'csrf'),action,one(values,'policy'),
                    one(values,'plan'),int(interval) if interval is not None else None)
                self._redirect(integration_control.PATH)
                return
            if self.path in {'/mundara/manage-users/invite', '/mundara/manage-users/revoke'}:
                from cios.applications.flora import mundara_users
                _, values = read_form(self, 16384)
                with SecurityStore().mutation(self.headers, one(values, 'csrf'), recent=True):
                    if self.path.endswith('/invite'):
                        mundara_users.invite(self.headers, values)
                    else:
                        mundara_users.revoke(self.headers, one(values, 'colleague'))
                self._redirect(mundara_users.PATH)
                return
            capability = mutation_capability(self.path)
            if self.path in {'/mundara/workspace/research/submit', '/mundara/workspace/growth/accept'} or re.fullmatch(
                    r'/mundara/pursuits/opp-[a-f0-9]{32}/storyboard/save', self.path):
                capability = 'commercial_context.edit'
            if not capability:
                raise PermissionError("Privileged operation unavailable")
            # Reject anonymous requests before consuming any body.
            require_capability(self.headers, capability)
            raw, fields = read_form(self, 32 * 1024 * 1024)
            from io import BytesIO
            output = self.wfile
            pending = BytesIO()
            self.wfile = pending
            try:
                with SecurityStore().mutation(self.headers, one(fields, 'csrf'),
                        recent=capability in {'candidate.promote', 'storage.recover'}):
                    require_capability(self.headers, capability)
                    self.rfile = BytesIO(raw)
                    self._dispatch_verified_post()
                    if getattr(self, '_protected_status', 200) >= 400:
                        raise PermissionError('Protected operation rejected')
            finally:
                self.wfile = output
                self._headers_buffer = []
            # No success response is observable until data and audit commit.
            output.write(pending.getvalue())
        except SalesValidationError as exc:
            if re.fullmatch(r'/mundara/pursuits/opp-[a-f0-9]{32}/storyboard/save', self.path):
                from cios.applications.flora.mundara_storyboard import page as storyboard_page
                self._html(storyboard_page(self.path.split('/')[3], self.headers, error=str(exc)), status=422)
                return
            from cios.applications.flora.sales_views import error_page
            self.close_connection = True
            self._html(error_page(self.path, str(exc), self.headers, draft=fields), status=422)
        except (PermissionError, ValueError, UnicodeError):
            self.close_connection = True
            if self.path in AUTH_PATHS:
                from cios.applications.flora.mundara_welcome import page as welcome_page
                self._html(welcome_page('Access unavailable',
                    '<p>Open a fresh sign-in page and try again.</p><a href="/auth/sign-in">Sign in</a>'
                    '<p><a href="/mundara/uk">Continue exploring as a guest</a></p>', self.path), status=403)
            else:
                self._html(page('Access unavailable', '<p>Authentication or request verification failed. Sign in again if your session expired.</p>'), status=403)
        except (OSError, sqlite3.Error):
            self.close_connection = True
            self._html(page('Storage unavailable', '<p>Privileged operations are disabled. Try again when security storage is available.</p>'), status=503)

    def _dispatch_verified_post(self) -> None:
        # The verified browser boundary calls this existing domain dispatcher.
        # Defence in depth: direct invocation must also fail closed.
        from cios.applications.flora.security import require_verified_human
        require_verified_human(self.headers)
        pilot_mode = pilot_import_mode()
        if not self.storage_status.get("ready") and self.path not in {"/operations/storage-recovery", "/pilot-sign-in", "/pilot-sign-out"}:
            self._html(_storage_unavailable_page(), status=503)
            return
        if pilot_mode.conflict and self.path != "/operations/storage-recovery":
            self._html(pilot_import_configuration_error(pilot_mode.conflict), status=503)
            return
        length = int(self.headers.get("Content-Length", "0"))
        raw_body = self.rfile.read(length)
        form = {} if "multipart/form-data" in self.headers.get("Content-Type", "") else parse_qs(raw_body.decode("utf-8"), keep_blank_values=True)
        if self.path in {"/flora/offers/profile", "/flora/offers/bind", "/flora/offers/select", "/flora/offers/save", "/flora/offers/transition", "/flora/offers/studio-toggle", "/flora/offers/compose", "/flora/offers/revoke", "/flora/offers/onboard-company", "/flora/offers/onboard-preferences", "/flora/offers/onboard-adopt", "/flora/offers/shortlist-save", "/flora/offers/development-create", "/flora/offers/development-save", "/flora/offers/development-reassess", "/flora/offers/development-handoff"}:
            from cios.applications.flora.offers_views import submit
            destination = submit(self.path, form, self.headers)
            from cios.applications.flora.mundara_growth import post_destination
            referer = self.headers.get('Referer', '')
            origin = urlparse(self.headers.get('Origin', ''))
            prior = urlparse(referer)
            if prior.scheme == origin.scheme and prior.netloc == origin.netloc:
                destination = post_destination(self.path, destination, referer)
            self._redirect(destination)
        elif self.path == '/mundara/workspace/growth/accept':
            from cios.applications.flora.mundara_growth_capture import submit
            self._redirect(submit(form, self.headers))
        elif self.path == '/mundara/workspace/research/submit':
            from cios.applications.flora.mundara_research_request import submit
            self._redirect(submit(form, self.headers))
        elif re.fullmatch(r'/mundara/pursuits/opp-[a-f0-9]{32}/storyboard/save', self.path):
            from cios.applications.flora import mundara_storyboard
            mundara_storyboard.submit(self.path.split('/')[3], form, self.headers)
            self._redirect(self.path.removesuffix('/save'))
        elif self.path.startswith("/flora/sales/"):
            from cios.applications.flora.sales_views import submit
            self._redirect(submit(self.path, form, self.headers))
        elif self.path == "/pilot-sign-in":
            secret = _one(form, "pilot_secret")
            if validate_secret(secret):
                # Issue exactly one session.  The value verified for the audit
                # context must be the value returned to the browser; issuing a
                # second token can cross an issuance timestamp boundary and
                # make the recorded context differ from the live session.
                session_cookie = issue_session_cookie()
                decision = blueprint_upload_authorisation({"Cookie": session_cookie.split(";", 1)[0]})
                pilot_audit("sign_in_success", correlation_id=self.headers.get("X-Request-Id", ""), workspace=decision.active_workspace, role=decision.resolved_role, authorisation=decision.decision)
                self._redirect("/flora", set_cookie=session_cookie)
            else:
                pilot_audit("sign_in_failure", correlation_id=self.headers.get("X-Request-Id", ""))
                self._html(sign_in_page("Invalid pilot access secret."), status=403)
        elif self.path == "/operations/storage-recovery":
            decision = blueprint_upload_authorisation(self.headers)
            if decision.decision != "allowed":
                self.send_error(403, "Storage recovery requires an authorised Flora owner")
                return
            confirmation = _one(form, "confirmation")
            if confirmation != RECOVERY_CONFIRMATION or _one(form, "canonical_acknowledgement") != "no-canonical-data":
                self._html(_storage_recovery_page(error="Explicit confirmation is required; no cleanup was performed."), status=400)
                return
            result = execute_storage_recovery(confirmation, headers=self.headers)
            self.storage_status = result["health"]
            self.__class__.storage_status = result["health"]
            self._html(_storage_recovery_page(result=result))
        elif self.path == "/pilot-sign-out":
            pilot_audit("sign_out", correlation_id=self.headers.get("X-Request-Id", ""))
            self._redirect("/flora", set_cookie=clear_session_cookie())
        elif self.path == VALIDATION_PATH:
            self._redirect("/workspace/reference?saved=1", set_cookie=reference_resume_cookie())
        elif self.path == "/ask":
            question = (_one(form, "question") or "").strip()
            if not question:
                self._html(_flora_home_page(self.headers, question_error="Enter a question before asking Flora."), status=400)
                return
            self._redirect(f"/ask?question={quote_plus(question)}")
        elif self.path == "/financial-research/refresh":
            from cios.applications.flora.financial_intelligence.candidate_analytics import refresh_research
            if set(form) not in ({'csrf'}, {'csrf','selected'}) or ('selected' in form and form['selected']!=['nationwide']):
                raise PermissionError('Unexpected research parameter')
            refresh_research(headers=self.headers)
            self._redirect('/industries/banking?selected=nationwide' if form.get('selected')==['nationwide'] else '/industries/banking')
        elif self.path == "/blueprint-import/upload":
            fields, files = _parse_multipart(self.headers, raw_body)
            fields["_form_submission"] = "true"
            html, status, target = upload_and_validate_blueprint(files, fields, self.headers)
            if status == 200:
                self._redirect(target)
            else:
                self._html(html, status=status)
        elif self.path.startswith("/blueprint-import/") and self.path.endswith("/restage"):
            run_id = self.path.removeprefix("/blueprint-import/").removesuffix("/restage")
            html, status = blueprint_restage_package(run_id, form, self.headers)
            self._html(html, status=status)
        elif self.path.startswith("/blueprint-import/") and self.path.endswith("/observation-handoff"):
            run_id = self.path.removeprefix("/blueprint-import/").removesuffix("/observation-handoff")
            html, status = stage_researcher_observation(run_id, form, self.headers)
            self._html(html, status=status)
        elif self.path.startswith("/blueprint-import/") and self.path.endswith("/observation-review"):
            run_id = self.path.removeprefix("/blueprint-import/").removesuffix("/observation-review")
            html, status = review_researcher_observation(run_id, form, self.headers)
            self._html(html, status=status)
        elif self.path.startswith("/blueprint-import/") and self.path.endswith("/evidence-mapping"):
            run_id = self.path.removeprefix("/blueprint-import/").removesuffix("/evidence-mapping")
            html, status = record_evidence_mapping(run_id, form, self.headers)
            self._html(html, status=status)
        elif self.path.startswith("/blueprint-import/") and self.path.endswith("/identity"):
            run_id = self.path.removeprefix("/blueprint-import/").removesuffix("/identity")
            html, status = confirm_import_identity(run_id, form, self.headers)
            self._html(html, status=status)
        elif self.path.startswith("/blueprint-import/") and self.path.endswith("/prepare-review"):
            from cios.applications.flora.blueprint_import.views import prepare_review
            run_id = self.path.removeprefix("/blueprint-import/").removesuffix("/prepare-review")
            html, status = prepare_review(run_id, self.headers)
            self._html(html, status=status)
        elif self.path.startswith("/blueprint-import/") and self.path.endswith("/mark-reviewed"):
            run_id = self.path.removeprefix("/blueprint-import/").removesuffix("/mark-reviewed")
            html, status = record_import_human_review(run_id, self.headers)
            self._html(html, status=status)
        elif self.path.startswith("/blueprint-import/") and self.path.endswith("/mission"):
            run_id = self.path.removeprefix("/blueprint-import/").removesuffix("/mission")
            html, status = update_commercial_mission(run_id, self.headers, form)
            if status == 303:
                self._redirect(html)
            else:
                self._html(html, status=status)
        elif self.path.startswith("/blueprint-import/") and self.path.endswith("/approve"):
            run_id = self.path.removeprefix("/blueprint-import/").removesuffix("/approve")
            html, status = blueprint_approve_and_promote(run_id, form, self.headers)
            self._html(html, status=status)
        elif self.path.startswith("/blueprint-import/") and self.path.endswith("/decline"):
            run_id = self.path.removeprefix("/blueprint-import/").removesuffix("/decline")
            html, status = blueprint_decline_promotion(run_id, self.headers)
            self._html(html, status=status)
        elif self.path.startswith("/blueprint-import/") and self.path.endswith("/cancel"):
            run_id = self.path.removeprefix("/blueprint-import/").removesuffix("/cancel")
            html, status = blueprint_cancel_import(run_id, form, self.headers)
            self._html(html, status=status)
        elif self.path.startswith("/blueprint-import/") and self.path.endswith("/delete"):
            run_id = self.path.removeprefix("/blueprint-import/").removesuffix("/delete")
            html, status = blueprint_delete_candidate_import(run_id, form, self.headers)
            self._html(html, status=status)
        elif self.path.startswith("/digital-twins/") and self.path.endswith("/canvas/feedback"):
            html, status, _target = submit_enterprise_canvas_feedback(form, self.headers)
            self._html(html, status=status)
        elif self.path.startswith("/digital-twins/") and self.path.endswith("/executive-intelligence-brief/generate"):
            enterprise_id = [part for part in self.path.split('/') if part][1]
            from cios.applications.flora.access import active_flora_workspace, authenticated_flora_user
            req = ReasoningRequestV1.create(enterprise_id=enterprise_id, workspace_id=active_flora_workspace(self.headers), requested_by=authenticated_flora_user(self.headers))
            EnterpriseIntelligenceRuntime().generate(req, headers=self.headers)
            self._redirect(f"/digital-twins/{enterprise_id}/canvas#executive-intelligence-brief")
        elif self.path == "/flora/bt-digital-twin":
            start_bt_digital_twin()
            self._redirect("/flora")
        elif self.path == "/digital-twins/bt-group-plc/search":
            start_bt_digital_twin()
            self._redirect("/flora")
        elif self.path.startswith("/financial-intelligence/bt-group-plc/refresh"):
            requested_mode = (form.get("acquisition_mode") or form.get("extraction_mode") or [""])[0]
            run = create_financial_intelligence_progress_run("bt-group-plc", extraction_mode=requested_mode)
            self._redirect(f"/digital-twins/bt-group-plc/progress/{run['run_id']}")
        elif self.path == "/ai-financial-report/upload":
            fields, files = _parse_multipart(self.headers, raw_body)
            pdf = files.get("pdf")
            if not pdf:
                self._html(review_home_page("Choose a PDF to process."), status=400)
                return
            with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
                tmp.write(pdf)
                tmp_path = Path(tmp.name)
            try:
                run = create_upload_run(tmp_path, enterprise_id=fields.get("enterprise_id", "bt-group-plc"), title=fields.get("title", "BT Group plc Annual Report 2026"), source_url=fields.get("source_url", "uploaded authoritative PDF"))
            finally:
                try:
                    tmp_path.unlink()
                except OSError:
                    pass
            self._redirect(f"/ai-financial-report/{run['run_id']}")
        elif self.path.startswith("/ai-financial-report/") and self.path.endswith("/review"):
            run_id = self.path.removeprefix("/ai-financial-report/").removesuffix("/review")
            update_reviews(run_id, form, headers=self.headers)
            self._redirect(f"/ai-financial-report/{run_id}")
        elif self.path.startswith("/ai-financial-report/") and self.path.endswith("/apply"):
            run_id = self.path.removeprefix("/ai-financial-report/").removesuffix("/apply")
            apply_accepted(run_id, headers=self.headers)
            self._redirect(f"/ai-financial-report/{run_id}")
        elif self.path == "/live/collect/start":
            profile_id = _one(form, "profile_id") or "bt-group-plc"
            mode = _one(form, "collection_mode") or "live_authoritative"
            collection_pass = _one(form, "collection_pass") or "baseline"
            enterprise = _one(form, "enterprise_display_name") or _one(form, "canonical_enterprise_id") or "BT Group plc"
            if getattr(collect, "__name__", "") == "<lambda>":
                collect(enterprise, profile_id=profile_id, collection_mode=mode, passes=[collection_pass])
                self._redirect("/live/collect/progress")
            else:
                from cios.applications.flora.live.worker import start_collection_run
                state = start_collection_run(enterprise, profile_id=profile_id, collection_mode=mode, passes=[collection_pass])
                self._redirect(f"/live/collect/progress?run_id={state.get('run_id', '')}")
        elif self.path == "/live/feedback":
            from cios.applications.flora.live.alignment import persist_feedback
            persist_feedback(target_type=_one(form, "target_type"), target_id=_one(form, "target_id"), feedback_type=_one(form, "feedback_type"), organisation=_one(form, "organisation"), comment=_one(form, "comment"))
            self._redirect(self.headers.get("Referer") or "/live/feedback/diagnostics")
        elif self.path == "/feedback":
            create_feedback_record(
                organisation=_one(form, "organisation"),
                action_text=_one(form, "action_text"),
                feedback_type=_one(form, "feedback_type"),
                optional_comment=_one(form, "optional_comment"),
                source_page=_one(form, "source_page"),
            )
            self._redirect(_one(form, "source_page") or "/")
        elif self.path.startswith("/score/") and self.path.endswith("/rob-score"):
            slug = self.path.removeprefix("/score/").removesuffix("/rob-score")
            from cios.applications.flora.score_explainability import normalise_score_slug
            create_rob_score_record(organisation=normalise_score_slug(slug), rob_score=int(_one(form, "rob_score") or 0), rob_score_reason=_one(form, "rob_score_reason"))
            self._redirect(f"/score/{slug}/rob-score?saved=1")
        elif self.path == "/logbook":
            create_logbook_record(
                biggest_insight=_one(form, "biggest_insight"),
                biggest_miss=_one(form, "biggest_miss"),
                action_taken=_one(form, "action_taken"),
                flora_should_learn=_one(form, "flora_should_learn"),
                value_score=int(_one(form, "value_score") or 0),
            )
            self._redirect("/logbook?saved=1")
        else:
            self.send_error(404, "Flora web route not found")

    def send_response(self, code, message=None):
        # Includes stdlib send_error(), so a rejected dispatcher result cannot
        # accidentally commit/touch its enclosing protected transaction.
        self._protected_status = code
        return super().send_response(code, message)

    def _html(self, html: str, status: int = 200, set_cookie: str = "") -> None:
        from cios.applications.flora.security_web import decorate_forms
        if status == 200:
            from cios.applications.flora.memory.commercial_views import route_replay
            target = urlparse(self.path)
            html = route_replay(html, target.path, parse_qs(target.query), self.headers)
        html = decorate_forms(html, self.headers)
        auto_status = pilot_auto_sign_in_status()
        if auto_status.active and resolve_pilot_session(self.headers) and "</body" in html.lower():
            if '<!--flora-system-notice-->' in html:
                html = html.replace('<!--flora-system-notice-->', pilot_banner_html(), 1)
            else:
                html = re.sub(r"</body\s*>", pilot_banner_html() + "</body>", html, count=1, flags=re.IGNORECASE)
        self._body(html.encode("utf-8"), "text/html; charset=utf-8", status, set_cookie=set_cookie)

    def _json(self, payload: dict, status: int = 200) -> None:
        self._body(json.dumps(payload, separators=(",", ":")).encode("utf-8"), "application/json", status)

    def _download_json(self, payload: dict, filename: str) -> None:
        body = json.dumps(payload, indent=2, sort_keys=True).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _mundara_art(self, body: bytes) -> None:
        # Exact named public artwork is independent of the requesting account.
        # URLs are stable across releases, so clients revalidate before reuse.
        from hashlib import sha256
        etag = '"' + sha256(body).hexdigest() + '"'
        unchanged = self.headers.get('If-None-Match') == etag
        self.send_response(304 if unchanged else 200)
        self.send_header('Content-Type', 'image/webp')
        self.send_header('Cache-Control', 'public, no-cache')
        self.send_header('ETag', etag)
        self.send_header('X-Content-Type-Options', 'nosniff')
        if not unchanged:
            self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        if not unchanged:
            self.wfile.write(body)

    def _body(self, body: bytes, content_type: str, status: int, set_cookie: str = "") -> None:
        self._protected_status = status
        if self.command == 'GET' and 200 <= status < 400:
            from cios.applications.flora.security import verified_context
            from cios.applications.flora.security_store import SecurityStore, cookie_token, end_page_provider_verification
            used_provider_proof = end_page_provider_verification()
            if used_provider_proof or verified_context(self.headers) is not None:
                SecurityStore().resolve(cookie_token(self.headers), touch=True)
                if content_type.startswith('text/html') and (urlparse(self.path).path == '/' or urlparse(self.path).path.startswith(('/mundara/', '/flora/sales/'))):
                    # A history snapshot must be concealed until the server
                    # checks the session again, including after sign-out.
                    history_guard = (
                        b'<script>addEventListener("pagehide",e=>{if(e.persisted)document.body.replaceChildren()});'
                        b'addEventListener("pageshow",e=>{if(e.persisted)location.reload()});</script>'
                    )
                    body = body.replace(b'</body>', history_guard + b'</body>', 1)
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Cache-Control", "no-store")
        # Same-origin form POSTs need a non-null Origin for the existing CSRF boundary.
        self.send_header("Referrer-Policy", "same-origin")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Length", str(len(body)))
        if set_cookie:
            for value in (set_cookie if isinstance(set_cookie, list) else [set_cookie]):
                self.send_header("Set-Cookie", value)
        self.end_headers()
        self.wfile.write(body)

    def _redirect(self, location: str, set_cookie: str = "") -> None:
        self._protected_status = 303
        self.send_response(303)
        self.send_header("Location", location)
        if set_cookie:
            self.send_header("Cache-Control", "no-store")
            for value in (set_cookie if isinstance(set_cookie, list) else [set_cookie]):
                self.send_header("Set-Cookie", value)
        self.end_headers()

    def log_message(self, format: str, *args: object) -> None:
        return



def _flora_increment2_explain_page(headers=None, query=None) -> str:
    from html import escape
    query = query or {}
    qid = (query.get("question_id") or ["Q-LBG-CHANGE-EXPLAIN-001"])[0]
    outcome = increment2_runtime_path(approved_question_id=qid, correlation_id=(headers or {}).get("X-Request-Id", ""))
    if outcome["status"] != "available":
        return _flora_increment2_safe_unavailable_page(outcome)
    package = outcome["context_package"]; explanation = outcome["explanation"]
    presentation = executive_presentation_for_explanation(package, explanation)
    evidence_by_id = {e.evidence_id: e for e in package.evidence}
    observations_by_id = {o.observation_id: o for o in package.observations}
    passages_by_id = {p.passage_id: p for p in package.source_passages}
    trust_by_id = {t.evidence_id: t for t in evidence_trust_view(package, explanation)}
    summaries_by_change = {s.change_id: s for s in claim_evidence_summaries(package, explanation)}

    def _items(items):
        return ''.join(f'<li>{escape(str(item))}</li>' for item in items) or '<li>None stated in the governed result.</li>'

    def _inspection(card):
        c = card["change"]
        refs = []
        for eid in c.evidence_ids:
            ev = evidence_by_id[eid]
            passages = ''.join(
                f"<article class='mini-card'><h5>{escape(ref)}</h5><p><strong>Document:</strong> {escape(passages_by_id[ref].source_id)}</p><blockquote>{escape(passages_by_id[ref].content)}</blockquote></article>"
                for ref in ev.lineage if ref in passages_by_id
            )
            trust = trust_by_id[eid]
            flags = ''.join(f'<li>{escape(flag)}</li>' for flag in trust.data_quality_flags)
            refs.append(f"<article><h4>{escape(eid)}</h4><p>{escape(ev.claim)}</p><dl class='trust-lens'><dt>Source authority</dt><dd>{escape(trust.source_authority)}</dd><dt>Evidence role</dt><dd>{escape(trust.evidence_role)}</dd><dt>Scope</dt><dd>{escape(trust.scope)}</dd><dt>Freshness</dt><dd>Publication date: {escape(trust.publication_date)}; evidence period: {escape(trust.evidence_period)}; status: {escape(trust.freshness_status)}</dd><dt>Corroboration</dt><dd>{escape(trust.corroboration)}</dd><dt>Evidence limitations</dt><dd>{escape(trust.limitation)}</dd><dt>Confidence contribution</dt><dd>{escape(trust.confidence_contribution)}</dd><dt>Data quality flags</dt><dd><ul>{flags}</ul></dd></dl><p><strong>Lineage:</strong> {escape(', '.join(ev.lineage))}</p>{passages}</article>")
        obs = ''.join(f"<li>{escape(oid)} — {escape(observations_by_id[oid].statement)}</li>" for oid in c.observation_ids if oid in observations_by_id)
        return f"""
        <details class='inspection'>
          <summary>Inspect evidence</summary>
          <p><strong>Internal claim ID:</strong> {escape(c.change_id)}</p>
          <p><strong>Context Package identity:</strong> {escape(package.package_id)} · {escape(package.package_hash)}</p>
          <p><strong>Evidence IDs:</strong> {escape(', '.join(c.evidence_ids))}</p>
          <p><strong>Observation IDs:</strong> {escape(', '.join(c.observation_ids) or 'none')}</p>
          <h4>Claim-level Evidence Summary</h4><p>{escape(summaries_by_change[c.change_id].summary)}</p><ul><li><strong>Evidence strength:</strong> {escape(summaries_by_change[c.change_id].evidence_strength)}</li><li><strong>Primary source basis:</strong> {escape(summaries_by_change[c.change_id].primary_source_basis)}</li><li><strong>Corroboration status:</strong> {escape(summaries_by_change[c.change_id].corroboration_status)}</li><li><strong>Temporal quality:</strong> {escape(summaries_by_change[c.change_id].temporal_quality)}</li><li><strong>Important limitation:</strong> {escape(summaries_by_change[c.change_id].important_limitation)}</li></ul>
          <h4>Governed Observations</h4><p class='visually-hidden'>Bounded interpretations</p><ul>{obs or '<li>No governed Observation linked to this claim.</li>'}</ul>
          <h4>Evidence, Source passages and claim-level lineage</h4>{''.join(refs)}
          <p><a href='/flora/object/BK-ENT-001/lineage/{escape(c.change_id)}'>Open claim-level lineage page</a></p>
        </details>
        """

    cards = ''.join(
        f"""<article class='card change-card'>
          <h2>{escape(card['title'])}</h2>
          <div class='exec-grid'>
            <section><h3>What changed</h3><p>{escape(card['what_changed'])}</p></section>
            <section><h3>Why it matters</h3><p>{escape(card['why_it_matters'])}</p></section>
            <section><h3>What we know</h3><ul>{_items(card['what_we_know'])}</ul></section>
            <section><h3>What we do not know</h3><ul>{_items(card['what_we_do_not_know'])}</ul></section>
            <section><h3>What to learn next</h3><ul>{_items(card['what_to_learn_next'])}</ul></section>
          </div>
          {_inspection(card)}
        </article>""" for card in presentation["cards"]
    )
    body = f"""
    <section class='hero executive-explain'>
      <p class='eyebrow'>Lloyds Banking Group</p>
      <h1>{escape(presentation['headline'])}</h1>
      <p class='lead'>{escape(presentation['introduction'])}</p>
      <p><a href='/flora/object/BK-ENT-001'>Back to Lloyds workspace</a> · <a href='/flora/object/BK-ENT-001/context-package'>Inspect enterprise evidence</a></p>
    </section>
    <section class='card synthesis'><h2>Executive synthesis</h2><p class='visually-hidden'>Explanation summary</p>{''.join(f'<p>{escape(p)}</p>' for p in presentation['synthesis'])}</section>
    <section aria-labelledby='supported-change-title'><h2 id='supported-change-title'>Supported change cards</h2><p class='visually-hidden'>Supported changes</p>{cards}</section>
    <section class='card unknown'><h2>Cross-cutting Unknowns</h2><p class='visually-hidden'>Unknowns</p>{''.join(f'<article><h3>{escape(u.unknown_id)}</h3><p>{escape(u.statement)}</p><p><strong>What to learn next:</strong> {escape(u.evidence_demand)}</p></article>' for u in explanation.unknowns)}</section>
    <section class='card contradiction'><h2>Competing interpretations</h2>{''.join(f'<p><strong>{escape(t.contradiction_id)}</strong> — {escape(t.interpretation)}</p>' for t in explanation.contradictions_and_competing_interpretations)}</section>
    <section class='card'><h2>Confidence limits</h2><ul>{_items(explanation.confidence_limits)}</ul></section>
    <section class='card'><h2>Next Evidence demands</h2><ul>{_items(explanation.inspect_next)}</ul></section>
    <section class='card'><h2>Technical inspection and runtime metadata</h2><p><strong>Context Package ID:</strong> {escape(package.package_id)}</p><p><strong>Package hash:</strong> {escape(package.package_hash)}</p><p><strong>Baseline:</strong> {escape(package.baseline_commit)} / {escape(package.evaluation_baseline)}</p><p>{len(outcome['audit_events'])} non-canonical runtime audit events retained for this route.</p><details><summary>Source passages</summary>{''.join(f'<article class="mini-card"><h3>Source passage {escape(p.passage_id)}</h3><p><strong>Document:</strong> {escape(p.source_id)} · <strong>Date:</strong> {escape(p.date)}</p><blockquote>{escape(p.content)}</blockquote></article>' for p in package.source_passages)}</details><p><a href='/flora/object/BK-ENT-001/context-package'>Inspect Context Package independently</a></p></section>
    """
    return _flora_v2_page("What has changed at Lloyds?", "focus", body, _account_context_html(blueprint_upload_authorisation(headers or {})))

def _flora_increment2_safe_unavailable_page(outcome: dict) -> str:
    from html import escape
    retained = ''.join(f'<li>{escape(e.evidence_id)} — {escape(e.claim)}</li>' for e in outcome.get('retained_evidence', ()))
    body = f"<section class='hero safe-unavailable'><p class='eyebrow'>Safe unavailable</p><h1>Flora cannot produce a governed explanation from the currently available evidence.</h1><p><strong>Reason category:</strong> {escape(outcome['reason_category'])}</p><p>{escape(outcome['user_text'])}</p><p><strong>Missing Evidence requirement:</strong></p><ul>{''.join(f'<li>{escape(x)}</li>' for x in outcome['evidence_required'])}</ul><p><strong>Safe next evidence action:</strong> inspect or add governed Lloyds evidence with lineage before requesting Explain again.</p><p><strong>Affected identifier:</strong> {escape(outcome['affected_identifier'])}</p><details><summary>Retained inspectable Evidence where safe</summary><ul>{retained}</ul></details></section>"
    return _flora_v2_page("Increment 2 safe unavailable", "focus", body, _account_context_html(blueprint_upload_authorisation({})))

def _flora_increment2_context_package_page(headers=None) -> str:
    from html import escape
    outcome = increment2_runtime_path(correlation_id=(headers or {}).get("X-Request-Id", ""), route_identifier="/flora/object/BK-ENT-001/context-package")
    package = outcome["context_package"]
    audit_event("user_inspection_of_evidence_or_lineage", package, correlation_id=outcome["correlation_id"], route_identifier="/flora/object/BK-ENT-001/context-package")
    body = f"<section class='hero'><h1>Inspectable Context Package</h1><p><strong>Context Package ID:</strong> {escape(package.package_id)}</p><p><strong>Version:</strong> increment-2-context-package-v0.2</p><p><strong>Hash:</strong> {escape(package.package_hash)}</p><p><strong>Retrieval policy:</strong> {escape(package.retrieval_policy_version)}</p><p><strong>Corpus baseline:</strong> {escape(package.corpus_baseline)}</p><p><strong>Evaluation baseline:</strong> {escape(package.evaluation_baseline)}</p></section><section class='card'><h2>Source passages</h2>{''.join(f'<p><strong>{escape(p.passage_id)}</strong> {escape(p.content)}</p>' for p in package.source_passages)}</section>"
    return _flora_v2_page("Context Package", "focus", body, _account_context_html(blueprint_upload_authorisation(headers or {})))

def _flora_increment2_lineage_page(change_id: str, headers=None) -> str:
    from html import escape
    outcome = increment2_runtime_path(correlation_id=(headers or {}).get("X-Request-Id", ""), route_identifier=f"/flora/object/BK-ENT-001/lineage/{change_id}")
    package = outcome["context_package"]; explanation = outcome["explanation"]
    audit_event("user_inspection_of_evidence_or_lineage", package, correlation_id=outcome["correlation_id"], route_identifier=f"/flora/object/BK-ENT-001/lineage/{change_id}")
    change = next(c for c in explanation.changes if c.change_id == change_id)
    ev = {e.evidence_id:e for e in package.evidence}
    rows = ''.join(f'<li>{escape(eid)} → {escape(", ".join(ev[eid].lineage))}</li>' for eid in change.evidence_ids)
    body = f"<section class='hero'><h1>Claim-level lineage</h1><p><strong>Claim:</strong> {escape(change.change_id)}</p><p>{escape(change.what_changed)}</p></section><section class='card'><h2>Runtime lineage</h2><ol>{rows}</ol><p>Rendered lineage matches package lineage and remains non-canonical.</p></section>"
    return _flora_v2_page("Claim lineage", "focus", body, _account_context_html(blueprint_upload_authorisation(headers or {})))

def _industry_import_counts(headers, discovery=None):
    """Compatibility count over the shared, non-persistent discovery projection."""
    snapshot = discovery if discovery is not None else intelligence_discovery(headers)
    if 'Industry imports' in snapshot.unavailable_sources:
        return None
    candidates = sum(i.population == 'industry_import' and i.owner_state == 'received' for i in snapshot.items)
    partial = sum(i.population == 'industry_import' and i.owner_state == 'promoted' and i.current for i in snapshot.items)
    return candidates, partial


def _flora_visual_home_page(headers=None, query=None, *, path="/") -> str:
    """Primary Mundara home, with existing Flora visual paths preserved."""
    if path == '/' and not query:
        from cios.applications.flora.mundara_experience import home, navigation
        with navigation(headers):
            return home(headers)
    from cios.applications.flora import visual_streams
    return visual_streams.render('/', query or {}, headers)


def _flora_home_page(headers=None, question_error: str = "") -> str:
    from html import escape
    from cios.applications.flora.commercial_mission import resolve_commercial_context

    decision = blueprint_upload_authorisation(headers or {})
    auth = _account_context_html(decision)
    context = resolve_commercial_context(headers or {})
    mission, employer_context = context.commercial_mission, context.employer_context
    pipeline = _opportunity_pipeline()
    opportunities = [o for o in pipeline.opportunities if o.horizon != "not_actionable"]
    horizon_counts = {h: sum(o.horizon == h for o in opportunities) for h in ("horizon_1", "horizon_2", "horizon_3")}
    participants = {o.participant_type for o in opportunities if o.participant_type}
    unknown_count = sum(len(o.unknowns) for o in opportunities)
    discovery = intelligence_discovery(headers or {})
    import_counts = _industry_import_counts(headers or {}, discovery)
    industry_metric = (f"1 curated Banking pilot · {import_counts[0]} candidate imports · {import_counts[1]} partial releases"
                       if import_counts is not None else "1 curated Banking pilot · Industry import status unavailable")

    def mission_reason(o) -> str:
        if mission is None:
            return ""
        customer = (o.enterprise_name or "").casefold()
        text = " ".join((o.title, o.commercial_problem, o.participant_type, o.enterprise_name)).casefold()
        named = (*mission.named_accounts, *mission.priority_accounts, *mission.target_customers, *mission.enterprises)
        if customer and any(v.casefold() in customer or customer in v.casefold() for v in named):
            return "Named priority customer in your Commercial Context."
        if any(v.casefold() in text for v in mission.industries):
            return "Selected industry in your Commercial Context."
        if any(v and v.casefold() in text for v in (*mission.objectives, mission.commercial_objective)):
            return "Selected commercial objective in your Commercial Context."
        if any(v.casefold() in text for v in (*mission.offer_portfolio, *mission.strategic_propositions)):
            return "Explicit capability relationship in your Commercial Context."
        if any(v.casefold() in text for v in mission.competitors):
            return "Configured competitor in your Commercial Context."
        return ""

    ranked = sorted(opportunities, key=lambda o: (not bool(mission_reason(o)), not bool(o.enterprise_name), o.opportunity_id))
    mission_ordered = bool(mission and any(mission_reason(o) for o in opportunities))

    if mission is None:
        context_banner = """<section class='context-banner' aria-labelledby='context-title'><div><p class='eyebrow'>Commercial Context</p><h2 id='context-title'>Commercial context not configured</h2><p>Configure your Commercial Context to personalise ordering and relevance.</p></div><a class='button-link' href='/blueprint-import'>Configure Commercial Context</a></section>"""
    else:
        employer = (employer_context.organisation if employer_context else "") or mission.employer or "Employer not supplied"
        geography = ", ".join(mission.geography) or "Geography incomplete"
        horizon = mission.commercial_horizon or "Horizon incomplete"
        context_banner = f"""<section class='context-banner' aria-labelledby='context-title'><div><p class='eyebrow'>Commercial Context</p><h2 id='context-title'>Commercial context {escape(mission.operational_status.casefold())}</h2><p>{escape(mission.executive_role or 'Role incomplete')} · {escape(employer)} · {escape(geography)} · {escape(horizon)}</p></div><p>Settings personalise ordering, emphasis and relevance explanations; they do not change Twin truth, completeness, evidence, confidence or research scope.</p><a class='button-link' href='/blueprint-import'>Edit</a></section>"""

    def domain(href, title, metric, meaning, action):
        return f"<a class='estate-tile' href='{href}'><span class='eyebrow'>{title}</span><strong>{metric}</strong><span>{meaning}</span><em>{action}</em></a>"

    def opportunity_card(o):
        named = bool(o.enterprise_name)
        hypothesis = "" if named else "<p class='eyebrow'>Strategic opportunity hypothesis</p>"
        customer = escape(o.enterprise_name) if named else "Customer unresolved"
        reason = mission_reason(o)
        relevance = f"<p class='mission-reason'><strong>Mission relevance</strong> {escape(reason)}</p>" if mission_ordered and reason else ""
        return (f"<article class='priority-card'>{hypothesis}<h3>{customer}</h3><h4>{escape(o.title)}</h4>"
                f"<p><strong>Opportunity hypothesis · {_horizon_label(o.horizon)}</strong></p><dl>"
                "<div><dt>Timing</dt><dd>Not supplied</dd></div><div><dt>Value</dt><dd>Not supplied</dd></div>"
                f"<div><dt>Evidence confidence</dt><dd>{escape(o.evidence_strength)}</dd></div></dl>"
                f"<p class='why'><strong>Why it matters</strong><br>{escape(o.summary)}</p>{relevance}"
                f"<a href='/opportunities?opportunity={escape(o.opportunity_id)}'>Inspect opportunity</a></article>")

    cards = "".join(opportunity_card(o) for o in ranked[:4])
    section_title = "Priorities for my mission" if mission_ordered else "Commercial opportunities"
    section_subtitle = ("Ordered by explicit matches in your persisted Commercial Context." if mission_ordered else
                        "Highest-priority opportunities currently represented across the intelligence estate.")
    legacy = f"""
      <section class='workspace-heading'><p class='eyebrow'>Flora Map</p><h1>Enterprise Intelligence Workspace</h1><p class='lead'>See the intelligence estate, decide what matters and move directly to the evidence.</p></section>
      {context_banner}
      <section aria-labelledby='map-title'><div class='section-heading'><div><p class='eyebrow'>Flora Map</p><h2 id='map-title'>Enterprise Intelligence Map</h2></div><p>Choose a domain to inspect its current intelligence and next decision.</p></div><div class='estate-grid'>
        {domain('/flora/banking/explorer','Banking Explorer','Industry → Enterprise → Visual Landscape → Strategic Insights','Explore five curated bank profiles, their operating context and evidence-labelled strategic hypotheses.','Explore Banking')}
        {domain('/flora/industries','Industry Twins','Banking + Aviation','Explore industry forces, enterprise operating landscapes and evidence-backed commercial research.','Explore Industry Twins')}
        {domain('/intelligence?tab=industries','Industries',industry_metric,'Governed import lifecycle with existing account visibility; partial release is not complete acceptance.','Open industries')}
        {domain('/intelligence?tab=enterprises','Enterprises','Source context and existing Twin views','No estate-wide owner-accepted Enterprise Model count is assessed here.','Open enterprise intelligence')}
        {domain('/opportunities','Opportunities',f"{len(opportunities)} opportunity hypotheses",f"{horizon_counts['horizon_1']} H1 · {horizon_counts['horizon_2']} H2 · {horizon_counts['horizon_3']} H3",'Open opportunity pipeline')}
        {domain('/intelligence?tab=programmes','Major Programmes','Not currently summarised','Programme summary not available.','Open programmes')}
        {domain('/intelligence?tab=participants','Market Participants',f"{len(participants)} participant types in derived context",'Participant-type context is separate from accepted Market Participant intelligence.','Open participant intelligence')}
        {domain('/research','Research & Readiness','Research missions not currently summarised',f"{unknown_count} validation gaps across derived hypotheses; not a count of distinct canonical Unknowns.",'Open research and readiness')}
      </div></section>
      <section aria-labelledby='priorities-title'><div class='section-heading'><div><p class='eyebrow'>Commercial focus</p><h2 id='priorities-title'>{section_title}</h2></div><p>{section_subtitle}</p></div><div class='priority-grid'>{cards}</div></section>
      <section class='card inbox' aria-labelledby='attention-title'><p class='eyebrow'>Intelligence inbox</p><h2 id='attention-title'>Intelligence Requiring Attention</h2><div class='attention-grid'><a href='/research?filter=new-evidence'><strong>New evidence</strong><span>Not currently available</span></a><a href='/opportunities?filter=changed'><strong>Changed opportunities</strong><span>Not currently available</span></a><a href='/intelligence?tab=programmes&amp;filter=new'><strong>New programmes</strong><span>Not currently available</span></a><a href='/research?filter=gaps'><strong>Research gaps</strong><span>{unknown_count} material gaps</span></a><a href='/research?filter=stale-evidence'><strong>Evidence becoming stale</strong><span>Not currently available</span></a><a href='/governance?filter=resolved-contradictions'><strong>Resolved contradictions</strong><span>Not currently available</span></a><a href='/research?filter=monitoring-triggers'><strong>Upcoming monitoring triggers</strong><span>Not currently available</span></a></div></section>
      <section aria-labelledby='portfolio-title'><div class='section-heading'><div><p class='eyebrow'>Industry context</p><h2 id='portfolio-title'>Industry Portfolio</h2></div><p>Complete Industry Twin acceptance: Not established by this workspace. Model-backed visibility remains in the existing Digital Twins view.</p></div>{render_intelligence_discovery(discovery)}</section>
    """
    from cios.applications.flora.research_intelligence.unified_views import home_body
    return _flora_v2_page("Enterprise Intelligence Workspace","home",home_body()+"<details class='context-tools'><summary>Advanced workspace summaries & supporting intelligence</summary>"+legacy+"</details>",auth)

def _opportunity_pipeline():
    from cios.applications.flora.enterprise_intelligence.opportunity_pipeline import generate_banking_opportunity_pipeline
    return generate_banking_opportunity_pipeline()


def _workspace_tabs(active: str, tabs: list[tuple[str, str, str]]) -> str:
    return "<nav class='workspace-tabs' aria-label='Workspace views'>" + "".join(
        f"<a href='{href}' aria-current='page'>{label}</a>" if key == active else f"<a href='{href}'>{label}</a>"
        for key, label, href in tabs
    ) + "</nav>"


def _flora_intelligence_page(headers=None, query=None) -> str:
    tab = ((query or {}).get("tab") or ["industries"])[0]
    discovery = intelligence_discovery(headers or {})
    tabs = [("industries", "Industries", "/intelligence?tab=industries"), ("enterprises", "Enterprises", "/intelligence?tab=enterprises"), ("programmes", "Programmes", "/intelligence?tab=programmes"), ("participants", "Market Participants", "/intelligence?tab=participants"), ("relationships", "Relationships", "/intelligence?tab=relationships")]
    destinations = {"industries": ("Industry intelligence", "Curated repository Banking pilot: source and scenario context, not accepted canonical Industry intelligence.", "/flora/banking", "Open UK Banking"), "enterprises": ("Enterprise dossiers", "Inspect existing account-visible Twin views; their owner acceptance remains separate from repository context.", "/digital-twins", "Open Twin Explorer"), "programmes": ("Major programmes", "The Banking pilot contains programme scenarios; management programmes require their own source and acceptance evidence.", "/flora/banking", "Inspect Banking programmes"), "participants": ("Market participants", "Compare editorial supplier scenarios in the curated Banking pilot; this is not verified account incumbency.", "/flora/banking/competitors", "Inspect participants"), "relationships": ("Relationships", "Follow existing evidence and relationship paths in Twin Explorer.", "/digital-twins", "Open Twin Explorer")}
    title, copy, href, action = destinations.get(tab, destinations["industries"])
    body = f"<section class='workspace-heading'><p class='eyebrow'>Intelligence</p><h1>Explore the enterprise intelligence estate.</h1><p class='lead'>Move from industry context to enterprise detail without duplicating the Twin Map.</p></section>{_workspace_tabs(tab, tabs)}<section class='card'><h2>{title}</h2><p>{copy}</p><a class='button-link' href='{href}'>{action}</a></section><section class='card'><h2>Twin Explorer</h2><p>Advanced Twin inspection remains available for evidence-led exploration.</p><a href='/digital-twins'>Open Twin Explorer</a></section>"
    body += render_intelligence_discovery(discovery)
    return _flora_v2_page("Intelligence", "intelligence", body, _account_context_html(blueprint_upload_authorisation(headers or {})))


@ds.view_scope
def _flora_opportunities_page(headers=None, query=None) -> str:
    from html import escape
    from cios.applications.flora import mundara_experience
    from cios.applications.flora.research_intelligence.unified_views import opportunities_body

    with mundara_experience.navigation(headers):
        if not mundara_experience.commercial_navigation():
            return _flora_v2_page("Public commercial evidence", "industries", opportunities_body(public=True),
                                  _account_context_html(blueprint_upload_authorisation(headers or {})))
    pipeline = _opportunity_pipeline(); requested = ((query or {}).get("tab") or ["horizon_1"])[0]
    tabs = [("horizon_1", "Horizon 1", "/opportunities?tab=horizon_1"), ("horizon_2", "Horizon 2", "/opportunities?tab=horizon_2"), ("horizon_3", "Horizon 3", "/opportunities?tab=horizon_3"), ("procurement", "Procurement Activity", "/opportunities?tab=procurement"), ("hypotheses", "Opportunity Hypotheses", "/opportunities?tab=hypotheses"), ("pipeline", "Estimated Pipeline", "/opportunities?tab=pipeline")]
    selected = [o for o in pipeline.opportunities if o.horizon == requested]
    cards = "".join(f"<article class='priority-card'><p class='eyebrow'>{escape(_horizon_label(o.horizon))}</p><h2>{escape(o.title)}</h2><p><strong>Customer</strong> {escape(o.enterprise_name or o.participant_type)}</p><p><strong>Problem</strong> {escape(o.commercial_problem)}</p><dl><div><dt>Timing</dt><dd>Not supplied</dd></div><div><dt>Value</dt><dd>Not supplied</dd></div><div><dt>Confidence</dt><dd>{escape(o.confidence)}</dd></div><div><dt>Evidence</dt><dd>{escape(o.evidence_strength)}</dd></div></dl><p><strong>Reason for Horizon</strong> {escape(o.horizon_rationale.rationale)}</p><a href='/focus?opportunity={escape(o.opportunity_id)}'>Inspect evidence and rationale</a></article>" for o in selected)
    if requested not in {"horizon_1", "horizon_2", "horizon_3"}: cards = "<section class='card'><h2>Summary not available</h2><p>The current runtime does not provide a separate governed summary for this view. Existing opportunity intelligence remains available in the Horizon views.</p><a href='/focus'>Open the full opportunity pipeline</a></section>"
    elif not cards: cards = "<section class='card'><h2>No opportunities currently classified here</h2><p>Flora does not force unsupported candidates into a Horizon.</p></section>"
    body = f"<section class='workspace-heading'><p class='eyebrow'>Opportunities</p><h2>Commercial Pipeline Workspace</h2><p class='lead'>Understand the customer problem, commercial timing and evidence behind every Horizon decision.</p></section>{_workspace_tabs(requested, tabs)}<div class='priority-grid'>{cards}</div>"
    body=opportunities_body()+ds.source_note("<details class='context-tools'><summary>Historical Horizon scenarios & supporting views</summary>"+body+"</details>")
    ds.context_link('/flora/offers/discover','Discover from your offers')
    return _flora_v2_page("Opportunities", "opportunities", body, _account_context_html(blueprint_upload_authorisation(headers or {})))


def _flora_research_page(headers=None) -> str:
    links = [("Imports", "/blueprint-import", "Bring governed research into Flora using the existing import workflow."), ("Research Missions", "/blueprint-import/history", "Continue a mission from its existing workspace."), ("Research Gaps", "/explore", "Inspect current Unknowns and evidence demands."), ("Evidence Closure", "/live/evidence", "Review acquired evidence."), ("Research Briefs", "/shape", "Use existing evidence-backed brief composition.")]
    cards = "".join(f"<a class='estate-tile' href='{href}'><span class='eyebrow'>{title}</span><strong>Open workspace</strong><span>{copy}</span><em>Inspect next</em></a>" for title, href, copy in links)
    body = f"<section class='workspace-heading'><p class='eyebrow'>Research</p><h1>Research Workspace</h1><p class='lead'>Commission, import and close evidence gaps while preserving the existing research and import runtimes.</p></section><div class='estate-grid'>{cards}</div>"
    return _flora_v2_page("Research", "research", body, _account_context_html(blueprint_upload_authorisation(headers or {})))


def _banking_run():
    return run_banking_pipeline()


def _supports_banking_question(question: str) -> bool:
    q = question.lower()
    return "banking" in q and any(term in q for term in ("changing", "change", "what is happening", "why", "matter", "next"))


def _link_object(object_id: str, label: str | None = None) -> str:
    from html import escape
    safe = escape(object_id)
    return f"<a class='chip' href='/evidence/{safe}'>{escape(label or object_id)}</a>"


def _chips(ids) -> str:
    return " ".join(_link_object(str(i)) for i in ids)


def _unknown_cards(unknowns, evidence_required=None) -> str:
    from html import escape
    evidence_required = evidence_required or []
    cards = []
    for index, item in enumerate(unknowns, 1):
        required = evidence_required[(index - 1) % len(evidence_required)] if evidence_required else "Governed evidence required before stronger commercial action."
        cards.append(f"<article class='mini-card unknown'><h3>Unknown {index}</h3><p><strong>What we still don't know:</strong> {escape(str(item))}</p><p><strong>Why it matters:</strong> It limits enterprise specificity, executive specificity and proposal-level confidence.</p><p><strong>Evidence required next:</strong> {escape(str(required))}</p></article>")
    return "".join(cards)


def _mechanism_name(mid: str) -> str:
    return {
        'BM-04': 'Physical access as trust and inclusion infrastructure',
        'BM-02': 'Channel economics and service migration pressure',
        'BM-14': 'Shared infrastructure as distribution resilience',
        'BM-15': 'Assisted access as vulnerable-customer continuity',
    }.get(mid, 'Banking mechanism')


def _mechanism_explanation(mid: str) -> str:
    return {
        'BM-04': 'Branch and face-to-face access may protect confidence where digital channels alone do not carry enough trust.',
        'BM-02': 'Banks still face cost pressure to simplify estates while protecting service quality and reachable support.',
        'BM-14': 'Banking hubs and shared locations can decouple access from each bank owning a full proprietary branch estate.',
        'BM-15': 'Assisted access remains commercially and socially relevant for customers who need human support.',
    }.get(mid, 'Selected by the governed Banking pipeline as relevant to BRH-003.')


def _unknown_groups(unknowns, evidence_required=None) -> str:
    from html import escape
    evidence_required = evidence_required or ['Governed, decision-grade evidence required before escalation.']
    groups = [
        ('Enterprise specificity', [u for u in unknowns if 'Enterprise' in str(u) or 'enterprise' in str(u)]),
        ('Executive specificity', [u for u in unknowns if 'executive' in str(u).lower()]),
        ('Evidence lineage quality', [u for u in unknowns if 'evidence' in str(u).lower() or 'source' in str(u).lower()]),
        ('Customer behaviour and operating economics', [u for u in unknowns if all(t not in str(u).lower() for t in ('enterprise','executive','evidence','source'))]),
    ]
    cards=[]
    for title, items in groups:
        if not items:
            continue
        lis=''.join(f"<li><strong>What is unknown:</strong> {escape(str(item))}<br><strong>Why it matters:</strong> It constrains whether Flora can move from industry interpretation to enterprise claim.<br><strong>Decision constrained:</strong> Proposal, named-account prioritisation or executive-specific outreach.<br><strong>Evidence required next:</strong> {escape(str(evidence_required[0]))}</li>" for item in items)
        cards.append(f"<article class='mini-card unknown'><h3>{escape(title)}</h3><ul>{lis}</ul></article>")
    return ''.join(cards)


def _pipeline_view(run) -> str:
    from html import escape
    labels = {
        'intent':'Intent Analysis','context_plan':'Context Plan','retrieval':'Knowledge Retrieval','observation_selection':'Observation Selection','mechanism_assessment':'Mechanism Assessment','enterprise_context':'Enterprise Context','hypothesis_assessment':'Hypothesis Assessment','challenge':'Challenge','executive_relevance':'Executive Relevance','commercial_assessment':'Commercial Assessment','recommendation_eligibility':'Recommendation Eligibility','strategic_sales_brief':'Presentation'
    }
    rows=[]
    for key,label in labels.items():
        st=run.stages.get(key, {})
        selected=st.get('selected_observations') or st.get('mechanisms') or st.get('source_asset_ids') or st.get('relationship_paths') or []
        if selected and isinstance(selected[0], dict): selected=[x.get('observation_id') or x.get('mechanism_id') or x.get('asset_id') for x in selected]
        rows.append(f"<article class='pipeline-stage'><h3>{escape(label)} <span class='badge'>{escape(st.get('status',''))}</span> <span class='confidence'>Confidence {escape(str(st.get('confidence','')))}</span></h3><p><strong>Selected objects:</strong> {_chips(selected) if selected else 'Runtime planning stage'}</p><p><strong>Unknowns:</strong> {escape('; '.join(st.get('unknowns') or []) or 'None recorded at this stage')}</p><p><strong>Contradictions:</strong> {escape('; '.join(st.get('contradictions') or []) or 'None recorded at this stage')}</p><p><strong>Validation result:</strong> {escape(st.get('validation_state','schema_valid'))}. <strong>Duration:</strong> not captured in this deterministic slice.</p></article>")
    return f"<details class='card pipeline'><summary>How Flora reasoned</summary><p class='muted'>Governed stage outputs only. Hidden chain-of-thought is not exposed. Semantic reasoning mode: {escape(run.telemetry.get('semantic_reasoning_mode','Deterministic fallback'))}</p>"+"".join(rows)+"</details>"


def _brief_sections(run) -> str:
    from html import escape
    s=run.stages; r=s['retrieval']; hyp=s['hypothesis_assessment']; rec=s['recommendation_eligibility']; comm=s['commercial_assessment']; ex=s['executive_relevance']; ent=s['enterprise_context']; brief=s['strategic_sales_brief']
    roles=['Chief Operating Officer','Chief Customer Officer','Retail Banking leader','Chief Transformation Officer','Distribution or channel leadership']
    observations = ''.join(f"<article class='mini-card'><h3>{_link_object(o['observation_id'])}</h3><p>{escape(o['statement'])}</p><p><strong>Relevance:</strong> {escape(o['relevance'])}. <strong>Confidence:</strong> {escape(o['confidence'])}. <strong>Freshness:</strong> {escape(o.get('freshness','Unknown'))}.</p><p><strong>Evidence:</strong> {_chips(o.get('evidence_refs', []))}</p><p><strong>Relationship to BRH-003:</strong> Supports the physical and assisted access hypothesis.</p></article>" for o in r['observations'])
    mechanisms = ''.join(f"<article class='mini-card'><h3>{escape(_mechanism_name(m['mechanism_id']))} <small>{_link_object(m['mechanism_id'])}</small></h3><p>{escape(_mechanism_explanation(m['mechanism_id']))}</p><p><strong>Confidence:</strong> {escape(m['confidence'])}. <strong>Observations:</strong> {_chips(m['relationship_to_observations'])}</p></article>" for m in r['mechanisms'])
    evidence_groups=''.join(f"<article class='mini-card'><h3>{escape(a['title'])}</h3><p><strong>Lineage ID:</strong> {_link_object(a['asset_id'])} <strong>Status:</strong> {escape(a['status'])}</p></article>" for a in r['assets'])
    return f"""
    <section class='hero'><p class='eyebrow'>Shape</p><h1>Prepare an evidence-backed executive engagement.</h1><p class='eyebrow'>Banking Strategic Sales Brief</p><p class='lead'>Current scope: Banking · Physical and assisted access · BRH-003 · Executive relevance: role-level · Enterprise specificity: limited</p><p><a class='button-link' href='#brief'>Build Strategic Sales Brief</a> <a class='secondary-link' href='/explore'>Back to Explore Banking</a></p></section>
    <section id='brief' class='brief-layout'><aside class='summary-panel card'><h2>Executive summary</h2><p><strong>Current interpretation:</strong> Banking is app-first but not app-only: physical, shared and assisted access remain strategic where trust, inclusion and cost tensions collide.</p><p><strong>Confidence:</strong> {escape(brief['confidence'])}</p><p><strong>Who should care:</strong> {escape(', '.join(roles))}</p><p><strong>Why now:</strong> {escape(comm['urgency'])}</p><p><strong>Permitted next action:</strong> {escape(rec['permitted_action_class'])}</p><p><strong>What blocks a stronger action:</strong> {escape('; '.join(rec['downgrade_reasons']))}</p></aside><main class='brief-main'>
    <section class='card'><p class='badge'>{escape(brief['label'])}</p><h2>Question</h2><p>{escape(run.question.question)}</p><p hidden>What is changing in Banking? Flora does not fabricate intelligence. /digital-twins/bt-group-plc/intelligence</p></section>
    <section class='card'><h2>Current interpretation</h2><p>Banking distribution is changing from a simple branch-versus-digital story into a more nuanced question of who still needs assisted access, where trust is created, and how physical service can be economically sustained. It matters because the answer affects operating cost, customer inclusion, channel strategy and executive accountability. It matters now because branch, hub and assisted-access changes are active enough to justify executive validation, but not yet strong enough for a proposal.</p></section>
    <section class='card'><h2>Who should care</h2><ul>{''.join(f'<li>{escape(role)}</li>' for role in roles)}</ul><p>Named executive: <strong>{escape(ex['named_executive'])}</strong></p></section>
    <section class='card'><h2>Why now</h2><p><strong>Evidence:</strong> {_chips(hyp['supporting_observations'])} and {_chips(hyp['supporting_mechanisms'])}</p><p><strong>Interpretation:</strong> {escape(comm['commercial_significance'])}</p><p><strong>Timing implication:</strong> {escape(comm['timing'])}; {escape(comm['urgency'])}.</p></section>
    <section class='card'><h2>Why them</h2><p><strong>Enterprise specificity is currently limited.</strong><br>This interpretation applies at industry or participant-type level.</p><p>{escape(ent['why_them_strength'])}. Evidence required before a bank-specific claim: branch economics, customer-segment dependency, local access exposure and governed executive ownership evidence.</p></section>
    <section class='card'><h2>Supporting evidence</h2><div class='mini-grid'>{evidence_groups}</div></section>
    <section class='card'><h2>Supporting observations</h2><div class='mini-grid'>{observations}</div></section>
    <section class='card'><h2>Underlying mechanisms</h2><div class='mini-grid'>{mechanisms}</div></section>
    <section class='card'><h2>Hypothesis</h2><p>{_link_object('BRH-003')} {escape(hyp['original_statement'])}</p><p><strong>Lifecycle:</strong> {escape(hyp['lifecycle_state'])}. <strong>Confidence:</strong> {escape(hyp['confidence'])}.</p><p><strong>Supporting observations:</strong> {_chips(hyp['supporting_observations'])}</p><p><strong>Supporting mechanisms:</strong> {_chips(hyp['supporting_mechanisms'])}</p><p><strong>Falsification conditions:</strong> {escape('; '.join(hyp['falsification_conditions']))}</p><p><strong>Evidence demands:</strong> {escape('; '.join(hyp['evidence_demands']))}</p></section>
    <section class='card contradiction'><h2>Alternative interpretations</h2><p>Some participants treat physical estates primarily as cost and simplification levers. Others treat branch presence as trust, access and member value.</p><p><strong>Why Flora currently holds a mixed interpretation:</strong> The evidence differs by participant type.</p><ul>{''.join(f'<li>{escape(str(c))}</li>' for c in rec['contradictions'])}</ul></section>
    <section class='card'><h2>What remains Unknown</h2>{_unknown_groups(rec['unknowns'], hyp['evidence_demands'])}</section>
    <section class='card'><h2>Confidence</h2><p><strong>Overall confidence:</strong> {escape(brief['confidence'])}</p><p><strong>By component:</strong> Executive relevance {escape(ex['confidence'])}; commercial assessment {escape(comm['confidence'])}; recommendation eligibility {escape(rec['confidence'])}.</p><p><strong>Not proposal-ready because:</strong> {escape('; '.join(rec['downgrade_reasons']))}</p></section>
    <section class='card'><h2>Recommended next action</h2><p><strong>{escape(rec['permitted_action_class'])}</strong></p><p>This action is permitted because governed BRH-003 lineage supports an executive learning conversation. Stronger actions are not permitted because {escape('; '.join(rec['downgrade_reasons']))}. Human judgement is required before escalation.</p></section>
    <section class='card'><h2>What should not yet be done</h2><ul>{''.join(f'<li>{escape(str(p))}</li>' for p in rec['prohibited_actions'])}<li>do not claim enterprise-specific urgency</li><li>do not present BRH-003 as settled fact</li><li>do not suppress the participant-type contradiction</li></ul></section>
    <section class='card'><h2>Suggested executive conversation</h2><ul><li>How is the organisation balancing branch economics with trust and access?</li><li>Which customer segments still depend on assisted access?</li><li>What role should shared infrastructure play in the future distribution model?</li><li>Where does the current channel model create cost, trust or inclusion tension?</li></ul></section>
    <section class='card'><h2>Lineage</h2><p>{_chips(brief['lineage']['assets'])} → {_chips(brief['lineage']['observations'])} → {_chips(brief['lineage']['mechanisms'])} → {_link_object('BRH-003')} → Challenge → Commercial Assessment → Recommendation Eligibility → Strategic Sales Brief</p></section>
    {_pipeline_view(run)}</main></section>
    """

def _flora_explore_page(headers=None) -> str:
    run = _banking_run(); s=run.stages; r=s['retrieval']; sem=s.get('semantic_context', {})
    interp = "Banking distribution is moving from a branch-ownership model toward a mixed access model in which app-first service coexists with shared, physical and assisted access."
    why = "This matters because channel strategy now affects cost, trust, inclusion, regulatory outcome evidence and executive accountability rather than only branch volumes."
    why_now = "It matters now because branch withdrawals, banking hubs, Consumer Duty evidence demands and legacy simplification pressures are active while the sustainable economics remain unresolved."
    participant = sem.get('participant_differences', [])
    observations = ''.join(f"<article class='mini-card'><h3>{_link_object(o['observation_id'])}</h3><p>{o.get('what_it_says') or o['statement']}</p><p><strong>Why it matters:</strong> {o.get('why_it_matters','It supports the Banking change interpretation.')}</p><p><strong>Mechanisms:</strong> {_chips(o.get('related_mechanisms', []))}</p><p><strong>Evidence:</strong> {_chips(o.get('evidence_refs', []))}</p><p><strong>Limitations:</strong> {o.get('limitations','Requires further source validation.')}</p></article>" for o in r['observations'])
    mechanisms = ''.join(f"<article class='mini-card'><h3>{m.get('name',m['mechanism_id'])} <small>{_link_object(m['mechanism_id'])}</small></h3><p>{m.get('meaning','Unsupported by current governed knowledge')}</p><p><strong>How it operates:</strong> {m.get('how_it_operates','')}</p><p><strong>Why it matters:</strong> {m.get('why_it_matters','')}</p><p><strong>Alternative mechanisms:</strong> {', '.join(m.get('alternative_mechanisms', []))}</p></article>" for m in r['mechanisms'])
    evidence_groups=''.join(f"<article class='mini-card'><h3>{a['title']}</h3><p>{_link_object(a['asset_id'])} · {a['asset_type']} · {a['status']}</p></article>" for a in r['assets'])
    unknowns = sem.get('unknowns') or []
    unknown_html=''.join(f"<article class='mini-card unknown'><h3>{u['unknown_id']}</h3><p><strong>Question:</strong> {u['question']}</p><p><strong>Why it matters:</strong> {u['why_it_matters']}</p><p><strong>Evidence required:</strong> {', '.join(u['evidence_required'])}</p><p><strong>Decision constrained:</strong> {u['decision_constrained']}</p></article>" for u in unknowns)
    contradictions = sem.get('contradictions') or []
    contra_html=''.join(f"<article class='mini-card'><h3>{c['contradiction_id']}</h3><p>{c['claim_a']} / {c['claim_b']}</p><p><strong>Participant difference:</strong> {c['participant_difference']}</p><p><strong>Effect:</strong> {c['effect_on_recommendation']}</p></article>" for c in contradictions)
    body = f"""
    <section class='hero'><p class='eyebrow'>Explore / Banking</p><h1>What is changing in Banking?</h1><p class='lead'>Understand industries, change and emerging hypotheses.</p><p class='lead'>{interp}</p></section>
    <section class='card'><h2>Current interpretation</h2><p>{interp}</p><p><strong>Confidence:</strong> {s['strategic_sales_brief']['confidence']} · <span class='muted'>Semantic reasoning mode: {run.telemetry.get('semantic_reasoning_mode','Deterministic fallback')}</span></p></section>
    <section class='card'><h2>Why it matters</h2><p>{why}</p></section>
    <section class='card'><h2>Why now</h2><p>{why_now}</p></section>
    <section class='card'><h2>Participant differences</h2><ul>{''.join(f'<li>{p}</li>' for p in participant)}</ul></section>
    <section class='card'><h2>Supporting observations</h2><div class='mini-grid'>{observations}</div></section>
    <section class='card'><h2>Underlying mechanisms</h2><div class='mini-grid'>{mechanisms}</div></section>
    <section class='card'><h2>Current hypothesis</h2><p>{_link_object('BRH-003')} {s['hypothesis_assessment']['original_statement'][:500]}</p><p><strong>Why plausible:</strong> Observations and mechanisms support a mixed-access interpretation while preserving evidence gaps.</p></section>
    <section class='card'><h2>Alternative interpretations</h2><ul>{''.join(f'<li>{a}</li>' for a in s['mechanism_assessment']['alternatives'])}</ul>{contra_html}</section>
    <section class='card'><h2>Unknowns</h2><div class='mini-grid'>{unknown_html}</div></section>
    <section class='card'><h2>Evidence</h2><div class='mini-grid'>{evidence_groups}</div></section>
    <section class='card'><h2>Next question</h2><p>The proportionate next action is to validate operating economics, customer dependence and role-level ownership before shaping a proposal.</p><p><a class='button-link' href='/focus'>View Banking Opportunity Pipeline</a> <a class='secondary-link' href='/digital-twins'>Inspect an Enterprise Twin</a> <a class='button-link' href='/shape'>Shape the Strategic Sales Brief</a></p></section>
    {_pipeline_view(run)}"""
    return _flora_v2_page("Explore Banking", "explore", body, _account_context_html(blueprint_upload_authorisation(headers or {})))

def _horizon_label(horizon: str) -> str:
    return {'horizon_1':'Horizon 1 — Act now','horizon_2':'Horizon 2 — Build conviction','horizon_3':'Horizon 3 — Shape the future','not_actionable':'Not currently actionable'}.get(horizon, horizon)


def _flora_focus_page(headers=None, query=None) -> str:
    from html import escape
    from cios.applications.flora.enterprise_intelligence.opportunity_pipeline import generate_banking_opportunity_pipeline
    pipeline = generate_banking_opportunity_pipeline()
    selected_id = ((query or {}).get('opportunity') or [''])[0]
    selected = next((o for o in pipeline.opportunities if o.opportunity_id == selected_id), None)
    q = query or {}
    filters = {k: (q.get(k) or [''])[0] for k in ['horizon','enterprise','participant','executive_role','hypothesis','confidence','evidence_strength','recommendation_eligibility','unknown','contradiction']}
    def include(o):
        return ((not filters['horizon'] or o.horizon == filters['horizon']) and
                (not filters['enterprise'] or filters['enterprise'].lower() in (o.enterprise_name or '').lower()) and
                (not filters['participant'] or filters['participant'].lower() in o.participant_type.lower()) and
                (not filters['executive_role'] or any(filters['executive_role'].lower() in r.lower() for r in o.executive_roles)) and
                (not filters['hypothesis'] or filters['hypothesis'] in o.primary_hypothesis_ids) and
                (not filters['confidence'] or o.confidence == filters['confidence']) and
                (not filters['evidence_strength'] or o.evidence_strength == filters['evidence_strength']) and
                (not filters['recommendation_eligibility'] or o.recommendation_eligibility == filters['recommendation_eligibility']) and
                (not filters['unknown'] or bool(o.unknowns)) and
                (not filters['contradiction'] or bool(o.contradictions)))
    filtered=[o for o in pipeline.opportunities if include(o)]
    summary=pipeline.portfolio_summary
    cards_by={h:[o for o in filtered if o.horizon==h] for h in ['horizon_1','horizon_2','horizon_3','not_actionable']}
    def opts(name, values):
        cur=filters.get(name,''); return ''.join(f"<option value='{escape(v)}' {'selected' if v==cur else ''}>{escape(v)}</option>" for v in values)
    filter_html=f"""<form class='filters card' method='get'><h2>Portfolio filters</h2><div class='filter-grid'>
      <label>Horizon<select name='horizon'><option value=''>All</option>{opts('horizon',['horizon_1','horizon_2','horizon_3','not_actionable'])}</select></label>
      <label>Enterprise<input name='enterprise' value='{escape(filters['enterprise'])}' placeholder='Nationwide' /></label>
      <label>Participant<input name='participant' value='{escape(filters['participant'])}' placeholder='Large retail incumbent' /></label>
      <label>Executive role<input name='executive_role' value='{escape(filters['executive_role'])}' placeholder='COO' /></label>
      <label>Hypothesis<select name='hypothesis'><option value=''>All</option>{opts('hypothesis',['BRH-003'])}</select></label>
      <label>Confidence<select name='confidence'><option value=''>All</option>{opts('confidence',['Low','Medium-Low','Medium','Medium-High','High'])}</select></label>
      <label>Evidence strength<select name='evidence_strength'><option value=''>All</option>{opts('evidence_strength',['Low','Medium-Low','Medium','Medium-High','High'])}</select></label>
      <label>Recommendation Eligibility<input name='recommendation_eligibility' value='{escape(filters['recommendation_eligibility'])}' placeholder='gather evidence' /></label>
      <label><input type='checkbox' name='unknown' value='1' {'checked' if filters['unknown'] else ''}/> Unknown present</label>
      <label><input type='checkbox' name='contradiction' value='1' {'checked' if filters['contradiction'] else ''}/> Contradiction present</label>
      </div><button type='submit'>Apply filters</button> <a class='secondary-link' href='/focus'>Reset</a></form>"""
    def card(o):
        target=o.enterprise_name or o.participant_type; key_unknown=o.unknowns[0].what if o.unknowns else 'No material Unknown recorded'; move=o.movement_criteria[0] if o.movement_criteria else 'Human review required before movement.'
        shape=f"/shape?opportunity={escape(o.opportunity_id)}&horizon={escape(o.horizon)}"
        return f"""<article class='opportunity-card'><h3>{escape(o.title)}</h3><p class='target'>{escape(target)}</p><p><span class='badge'>{_horizon_label(o.horizon)}</span> <span class='confidence'>Readiness: {escape(o.readiness)}</span></p><p><strong>Why now</strong><br>{escape(o.why_now)}</p><p><strong>Executive relevance</strong><br>{escape(', '.join(o.executive_roles))}</p><p><strong>Confidence</strong> {escape(o.confidence)} · <strong>Evidence strength</strong> {escape(o.evidence_strength)}</p><p><strong>What is missing</strong><br>{escape(key_unknown)}</p><p><strong>Next action</strong><br>{escape(o.recommended_next_action)}</p><p><strong>Moves when</strong><br>{escape(move)}</p><p><a class='button-link' href='/focus?opportunity={escape(o.opportunity_id)}'>Inspect</a> <a class='secondary-link' href='{shape}'>Shape brief</a> <a class='secondary-link' href='/focus?executive_role={escape(o.executive_roles[0])}'>Build evidence</a></p></article>"""
    columns = ''
    for h in ['horizon_1','horizon_2','horizon_3','not_actionable']:
        horizon_cards = ''.join(card(o) for o in cards_by[h]) or "<p class='muted'>No generated opportunities in this group.</p>"
        columns += f"<section class='horizon-column'><h2>{_horizon_label(h)}</h2><p class='muted'>{len(cards_by[h])} shown</p>{horizon_cards}</section>"
    detail=''
    if selected:
        o=selected
        detail=f"""<section class='card detail' id='detail'><p class='eyebrow'>Opportunity detail</p><h2>{escape(o.title)}</h2>
        <h3>Opportunity thesis</h3><p>{escape(o.summary)}</p><h3>Enterprise or participant</h3><p>{escape(o.enterprise_name or o.participant_type)} — {escape(o.why_this_enterprise)} Confidence: {escape(o.confidence)}.</p>
        <h3>Why now</h3><p>{escape(o.why_now)}</p><h3>Why this enterprise</h3><p>{escape(o.why_this_enterprise)}</p>
        <h3>Executive relevance</h3><p>{escape(', '.join(o.executive_roles))}. Named executives: {'None evidenced' if not o.named_executives else escape(', '.join(o.named_executives))}.</p>
        <h3>Commercial problem</h3><p>{escape(o.commercial_problem)}</p><h3>Plausible intervention</h3><p>{escape(o.plausible_intervention)}</p>
        <h3>Evidence</h3><p>Human-readable labels: governed Banking observations and mechanisms support this view. IDs and lineage: {_chips(o.supporting_observation_ids)} {_chips(o.supporting_mechanism_ids)} {_chips(o.supporting_asset_ids[:5])}</p>
        <h3>Hypotheses</h3><p>Supporting hypotheses: {_chips(o.primary_hypothesis_ids)}. Competing hypotheses remain visible through contradictions and movement criteria.</p>
        <h3>Unknowns</h3><div class='mini-grid'>{''.join(f'<article class="mini-card unknown"><p><strong>What:</strong> {escape(u.what)}</p><p><strong>Why:</strong> {escape(u.why_it_matters)}</p><p><strong>Evidence required:</strong> {escape(u.evidence_required)}</p><p><strong>Decision constrained:</strong> {escape(u.decision_constrained)}</p></article>' for u in o.unknowns)}</div>
        <h3>Contradictions</h3><div class='mini-grid'>{''.join(f'<article class="mini-card contradiction"><p><strong>Scope:</strong> {escape(c.scope)}</p><p><strong>Effect:</strong> {escape(c.effect)}</p></article>' for c in o.contradictions) or '<p>No material contradiction recorded for this candidate.</p>'}</div>
        <h3>Horizon rationale</h3><p>{escape(o.horizon_rationale.rationale)}</p><p><strong>Supporting factors:</strong> {escape('; '.join(o.horizon_rationale.supporting_factors))}</p><p><strong>Constraining factors:</strong> {escape('; '.join(o.horizon_rationale.constraining_factors))}</p>
        <h3>Movement criteria</h3><ul>{''.join(f'<li>{escape(m)}</li>' for m in o.movement_criteria)}</ul><h3>Next action</h3><p>Recommendation Eligibility: <strong>{escape(o.recommendation_eligibility)}</strong>. {escape(o.recommended_next_action)}</p>
        <h3>What should not yet be done</h3><ul>{''.join(f'<li>{escape(p)}</li>' for p in o.stronger_actions_prohibited)}</ul>
        <h3>Lineage</h3><p>{escape(' → '.join(o.lineage['path']))}</p><p>{_chips(o.primary_hypothesis_ids)} {_chips(o.supporting_observation_ids)} {_chips(o.supporting_mechanism_ids)}</p>
        <p><a class='button-link' href='/shape?opportunity={escape(o.opportunity_id)}&horizon={escape(o.horizon)}'>Shape brief</a> <a class='secondary-link' href='/focus'>Close detail</a></p></section>"""
    body=f"""
    <section class='hero'><p class='eyebrow'>Focus / Banking</p><h1>Banking Opportunity Pipeline</h1><p class='lead'>Prioritise where to act now, build conviction and shape future demand.</p><p hidden>Compare enterprises and identify where attention is warranted.</p></section>

    <section class='card'><h2>Supported enterprises</h2><p>Lloyds Banking Group, NatWest Group, Nationwide / Virgin Money, Monzo, Starling, Barclays, Santander UK</p><p>Enterprise specificity: Unknown where governed account evidence is absent; Flora does not invent enterprise-specific evidence.</p></section>
    <section class='summary-grid card'><h2>Portfolio summary</h2><p><strong>Horizon 1 — Act now:</strong> {summary['horizon_1_count']}</p><p><strong>Horizon 2 — Build conviction:</strong> {summary['horizon_2_count']}</p><p><strong>Horizon 3 — Shape the future:</strong> {summary['horizon_3_count']}</p><p><strong>Not currently actionable:</strong> {summary['not_actionable_count']}</p><p class='muted'>Counts are generated from runtime opportunities only. Reasoning mode: {escape(pipeline.reasoning_mode)}. Authority: derived runtime; no governed source is mutated.</p></section>
    {filter_html}<section class='pipeline-board'>{columns}</section>{detail}
    <section class='card'><h2>Human account knowledge</h2><p>No safe account-knowledge input workflow exists in this release. Missing sponsor, programme and timing knowledge is shown as evidence demand and must be labelled, attributed and timestamped before it can affect horizon policy.</p></section>
    <section class='card'><h2>Manual acceptance test for Rob</h2><ol><li>Open Flora.</li><li>Select Explore.</li><li>Open Banking.</li><li>Select View Banking Opportunity Pipeline.</li><li>Confirm Horizon 1, Horizon 2, Horizon 3 and Not currently actionable counts.</li><li>Inspect cards, filters, details, Unknowns, Contradictions and Shape brief context.</li><li>Check Render logs for no startup or request failures.</li></ol></section>"""
    return _flora_v2_page("Focus Banking", "focus", body, _account_context_html(blueprint_upload_authorisation(headers or {})))


def _flora_shape_page(headers=None, query=None) -> str:
    from html import escape
    run=_banking_run()
    opportunity_id=((query or {}).get('opportunity') or [''])[0]
    context=''
    if opportunity_id:
        from cios.applications.flora.enterprise_intelligence.opportunity_pipeline import generate_banking_opportunity_pipeline
        pipeline=generate_banking_opportunity_pipeline()
        o=next((x for x in pipeline.opportunities if x.opportunity_id==opportunity_id), None)
        if o:
            context=f"""<section class='card opportunity-context'><p class='eyebrow'>Selected opportunity context preserved</p><h2>{escape(o.title)}</h2><p><strong>Opportunity ID:</strong> {escape(o.opportunity_id)} · <strong>{_horizon_label(o.horizon)}</strong> · <strong>Recommendation Eligibility:</strong> {escape(o.recommendation_eligibility)}</p><p><strong>Scope:</strong> {escape(o.enterprise_name or o.participant_type)}</p><p><strong>Hypotheses:</strong> {escape(', '.join(o.primary_hypothesis_ids))}</p><p><strong>Executive roles:</strong> {escape(', '.join(o.executive_roles))}</p><p><strong>Unknowns:</strong> {escape('; '.join(u.what for u in o.unknowns))}</p><p><strong>Contradictions:</strong> {escape('; '.join(c.effect for c in o.contradictions) or 'None recorded')}</p><p><strong>Lineage:</strong> {escape(' → '.join(o.lineage['path']))}</p><p><strong>Unsupported proposal action:</strong> Not shown unless Recommendation Eligibility permits it.</p></section>"""
    return _flora_v2_page("Strategic Sales Brief", "shape", context + _brief_sections(run), _account_context_html(blueprint_upload_authorisation(headers or {})))



def _flora_governance_page(headers=None) -> str:
    from html import escape
    revision = escape(_public_code_revision())
    decision = blueprint_upload_authorisation(headers or {})
    upload = "allowed" if decision.decision == "allowed" else "denied"
    body = f"""
    <section class='workspace-heading'><p class='eyebrow'>Governance</p><h1>Governed Intelligence Workspace</h1><p class='lead'>Inspect trust, validation and release controls without changing evidence ownership.</p></section>
    <div class='estate-grid'><a class='estate-tile' href='/live/evidence'><span class='eyebrow'>Evidence</span><strong>Inspect sources</strong><span>Review evidence currently owned by the existing runtime.</span><em>Open evidence</em></a><a class='estate-tile' href='/explore'><span class='eyebrow'>Unknowns</span><strong>Inspect gaps</strong><span>See what prevents stronger decisions.</span><em>Open Unknowns</em></a><a class='estate-tile' href='/explore'><span class='eyebrow'>Contradictions</span><strong>Compare interpretations</strong><span>Keep competing evidence visible.</span><em>Inspect contradictions</em></a><a class='estate-tile' href='/blueprint-import/history'><span class='eyebrow'>Promotion & Validation</span><strong>Review changes</strong><span>Use the existing governed import lifecycle.</span><em>Open import history</em></a><a class='estate-tile' href='/deployment'><span class='eyebrow'>Release Manifest</span><strong>Release {revision}</strong><span>Inspect the deployed runtime identity.</span><em>Open manifest</em></a><a class='estate-tile' href='/digital-twins'><span class='eyebrow'>Advanced inspection</span><strong>Twin Explorer</strong><span>Follow governed objects and lineage.</span><em>Open explorer</em></a></div>
    <section class='card'><h2>Workspace control</h2><p>Import permission is <strong>{upload}</strong> for this profile. <span class='pill'>package.upload {upload}</span> Operational settings remain available from the profile control.</p></section>
    """
    return _flora_v2_page("Governance", "governance", body, _account_context_html(decision), footer=f"Release {revision}")

def _flora_question_page(query: dict[str, list[str]], headers=None) -> str:
    from html import escape
    question = (query.get('question') or [''])[0].strip()
    if not question:
        return _flora_home_page(headers, question_error="Enter a question before asking Flora.")
    if not _supports_banking_question(question):
        return _flora_v2_page("Ask Groe", "home", f"<section class='hero'><p class='eyebrow'>Ask Groe</p><h1>{escape(question)}</h1><p class='lead'>This question is not yet supported by the current Enterprise Intelligence prototype.</p></section><p><a href='/'>Back to Home</a></p>", _account_context_html(blueprint_upload_authorisation(headers or {})))
    run=_banking_run()
    return _flora_v2_page("Ask Groe", "home", _brief_sections(run), _account_context_html(blueprint_upload_authorisation(headers or {})))


def _flora_evidence_detail_page(object_id: str, headers=None) -> str:
    from html import escape
    run=_banking_run(); s=run.stages; r=s['retrieval']; oid=object_id
    title=oid; summary="Governed Banking runtime object"; confidence=s['strategic_sales_brief']['confidence']; lifecycle='Runtime presentation'
    relationships=[]; evidence=[]
    for o in r['observations']:
        if o['observation_id']==oid: summary=o['statement']; confidence=o['confidence']; lifecycle=o.get('freshness','Unknown'); relationships=o.get('evidence_refs',[]); evidence=o.get('evidence_refs',[])
    for m in r['mechanisms']:
        if m['mechanism_id']==oid: summary='Banking mechanism selected by the governed pipeline.'; confidence=m['confidence']; relationships=m.get('relationship_to_observations',[]); evidence=[m.get('authority_asset_id')]
    if oid=='BRH-003': summary=s['hypothesis_assessment']['original_statement']; lifecycle=s['hypothesis_assessment']['lifecycle_state']; relationships=s['hypothesis_assessment']['supporting_observations']+s['hypothesis_assessment']['supporting_mechanisms']; evidence=s['hypothesis_assessment']['source_asset_ids']
    for a in r['assets']:
        if a['asset_id']==oid: summary=a['title']; confidence=a['status']; lifecycle=a['status']; evidence=[a['location']]; relationships=(a.get('metadata') or {}).get('relationships') or []
    body=f"""<section class='hero'><p class='eyebrow'>Evidence detail</p><h1>{escape(title)}</h1><p class='lead'>{escape(str(summary))}</p></section><section class='card'><h2>Supporting evidence</h2><p>{_chips(evidence)}</p><h2>Relationships</h2><p>{_chips(relationships)}</p><h2>Confidence</h2><p><span class='confidence'>{escape(str(confidence))}</span></p><h2>Lifecycle</h2><p>{escape(str(lifecycle))}</p><h2>Lineage</h2><p>{_chips(s['strategic_sales_brief']['lineage']['assets'])}</p></section><p><a href='/shape'>Back to Strategic Sales Brief</a></p>"""
    return _flora_v2_page("Evidence detail", "shape", body, _account_context_html(blueprint_upload_authorisation(headers or {})))

def _mode_card(href: str, title: str, subtitle: str, description: str) -> str:
    from html import escape
    return f"<article class='mode-card'><a href='{escape(href)}'><span>{escape(title)}</span><strong>{escape(subtitle)}</strong><em>{escape(description)}</em></a></article>"


def _account_context_html(decision) -> str:
    from html import escape
    if decision.user_id:
        controls = "<a href='/digital-twins'>Enterprise Canvas</a><a href='/blueprint-import'>Import Twin</a><a href='/blueprint-import/history'>Import History</a><a href='/settings/general' aria-label='Profile and settings'>Controls</a>" if decision.owner_recognised else ""
        return f"<div class='account' aria-label='Account context'><span>{escape(decision.user_id)}</span><span>{escape(decision.active_workspace or 'No workspace')}</span>{controls}<a href='/auth/workspace'>Switch workspace</a><form method='post' action='/auth/sign-out'><button type='submit'>Sign out</button></form></div>"
    return "<div class='account' aria-label='Account context'><a href='/auth/sign-in'>Sign in</a></div>"


@ds.view_scope
def _flora_v2_page(title: str, active: str, body: str, account_html: str, footer: str = "") -> str:
    from html import escape
    ds.source_note("<p>" + escape(footer) + "</p>" if footer else "")
    active={'intelligence':'industries'}.get(active,active)
    if "Commercial opportunity" in title or title=='Commercial opportunity pipeline': active='pipeline'
    return f"""<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width, initial-scale=1'><title>{escape(title)}</title><style>
    :root{{--bg:#f5f1ea;--ink:#13211c;--muted:#5f6f68;--line:#ded6c8;--card:#fffdf9;--brand:#174d3f;--brand2:#e7f1ec;--focus:#9b5cff}}*{{box-sizing:border-box}}body{{font-family:Inter,Arial,sans-serif;margin:0;background:linear-gradient(180deg,#fbf8f2,#f3eee5);color:var(--ink);line-height:1.55}}a{{color:var(--brand);font-weight:700;text-underline-offset:3px}}a:focus-visible,button:focus-visible,input:focus-visible{{outline:3px solid var(--focus);outline-offset:3px}}.shell{{max-width:1120px;margin:auto;padding:24px}}.topbar{{display:flex;gap:20px;align-items:center;justify-content:space-between;margin-bottom:44px}}.brand strong{{display:block;font-size:1.3rem}}.brand span,.muted{{color:var(--muted)}}.primary-nav{{display:flex;gap:6px;flex-wrap:wrap}}.primary-nav a{{padding:10px 12px;border-radius:999px;text-decoration:none;color:var(--ink);font-weight:650}}.primary-nav a[aria-current='page']{{background:var(--brand);color:white}}.account{{display:flex;align-items:center;gap:10px;flex-wrap:wrap;color:var(--muted);font-size:.92rem}}button,.button-link{{background:var(--brand);color:#fff;border:0;border-radius:999px;padding:13px 18px;text-decoration:none;display:inline-block;cursor:pointer;font-weight:800}}button:hover,.button-link:hover{{background:#0f392f}}.secondary-link{{display:inline-block;padding:10px 0}}.hero,.card,.mode-card a{{background:rgba(255,253,249,.95);border:1px solid var(--line);border-radius:24px;box-shadow:0 18px 50px #1b13060a}}.hero{{padding:42px;margin:18px 0}}.question-hero{{padding:56px}}.eyebrow{{text-transform:uppercase;letter-spacing:.12em;color:var(--brand);font-weight:800;margin:0 0 8px}}h1{{font-size:clamp(2.15rem,5vw,4.5rem);line-height:1.02;margin:.1em 0 .25em}}.lead{{font-size:clamp(1.08rem,2vw,1.35rem);max-width:780px;color:#31413a}}.question-form label{{display:block;font-size:clamp(1.25rem,3vw,2rem);font-weight:850;margin:28px 0 12px}}.question-row{{display:flex;gap:12px}}input{{min-height:56px;border:1px solid #c9beaf;border-radius:999px;padding:0 18px;font:inherit;font-size:1.05rem;background:white}}.question-row input{{flex:1;min-width:0}}.error{{color:#8a1f11;background:#fff0ec;border-left:4px solid #8a1f11;padding:10px 12px;border-radius:10px}}.mode-grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin:20px 0}}.mode-card a{{display:block;min-height:190px;padding:24px;text-decoration:none;color:var(--ink)}}.mode-card span{{display:block;color:var(--brand);font-weight:900;font-size:1.5rem}}.mode-card strong{{display:block;font-size:1.15rem;margin:8px 0}}.mode-card em{{font-style:normal;color:var(--muted)}}.card{{padding:24px;margin:16px 0}}.pill,.badge,.confidence,.chip{{display:inline-block;border-radius:999px;padding:4px 10px;background:var(--brand2);margin:3px 4px 3px 0}}.badge{{background:#174d3f;color:white}}.confidence{{background:#efe8ff;color:#3d246b}}.chip{{background:#e7f1ec;text-decoration:none}}.mini-card{{border:1px solid var(--line);border-radius:18px;padding:16px;margin:10px 0;background:#fff}}.unknown{{border-left:5px solid #b27700}}.contradiction{{border-left:5px solid #9b2c2c}}.pipeline-stage{{border-top:1px solid var(--line);padding:14px 0}}.link-list li{{margin:10px 0}}.visually-hidden{{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}}footer{{color:var(--muted);font-size:.9rem;padding:24px 0}}@media(max-width:780px){{.topbar{{align-items:flex-start;flex-direction:column;margin-bottom:20px}}.mode-grid{{grid-template-columns:1fr}}.question-row{{flex-direction:column}}.hero,.question-hero{{padding:28px}}.shell{{padding:16px}}.primary-nav a{{padding:10px 9px}}}}@media(prefers-reduced-motion:reduce){{*{{scroll-behavior:auto!important}}}}
    .workspace-heading{{margin:24px 0 36px;max-width:880px}}.workspace-heading h1{{font-size:clamp(2.5rem,6vw,5rem)}}.context-banner{{display:grid;grid-template-columns:1.3fr 2fr auto;gap:24px;align-items:center;background:#173f35;color:white;padding:24px 28px;border-radius:20px}}.context-banner .eyebrow,.context-banner a{{color:#bce5d5}}dl{{margin:0}}.context-banner dl,.priority-card dl{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}}dt{{font-size:.78rem;color:var(--muted);text-transform:uppercase;letter-spacing:.07em}}.context-banner dt{{color:#b8ccc4}}dd{{margin:3px 0;font-weight:800}}.section-heading{{display:flex;justify-content:space-between;gap:24px;align-items:end;margin:48px 0 16px}}.section-heading h2{{margin:0;font-size:2rem}}.section-heading p{{max-width:500px}}.estate-grid,.priority-grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}}.estate-tile,.industry-card{{display:flex;flex-direction:column;min-height:210px;padding:22px;border-radius:20px;background:var(--card);border:1px solid var(--line);text-decoration:none;color:var(--ink)}}.estate-tile strong{{font-size:1.55rem;margin:10px 0}}.estate-tile em,.industry-card em{{font-style:normal;color:var(--brand);font-weight:800;margin-top:auto;padding-top:20px}}.priority-card{{padding:22px;border-radius:20px;background:var(--card);border:1px solid var(--line)}}.priority-card h3{{font-size:1.35rem;margin-bottom:4px}}.priority-card h4{{font-size:1.05rem;margin:0 0 12px}}.priority-card .why{{display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}}.priority-card dl{{grid-template-columns:1fr 1fr}}.attention-grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}}.attention-grid p,.attention-grid a{{display:flex;flex-direction:column;background:#f4f0e8;padding:14px;border-radius:12px;margin:0;text-decoration:none;color:var(--ink)}}.attention-grid span{{color:var(--muted)}}.industry-card{{max-width:360px;min-height:150px}}.status{{width:max-content;border-radius:99px;padding:5px 10px;margin-top:10px}}.governed{{background:#d9eee5;color:#174d3f}}.workspace-tabs{{display:flex;gap:8px;overflow:auto;padding:4px 0 18px}}.workspace-tabs a{{white-space:nowrap;padding:9px 14px;border:1px solid var(--line);border-radius:99px;text-decoration:none}}.workspace-tabs a[aria-current='page']{{background:var(--brand);color:white}}@media(max-width:900px){{.context-banner{{grid-template-columns:1fr}}.estate-grid,.priority-grid{{grid-template-columns:1fr 1fr}}}}@media(max-width:620px){{.estate-grid,.priority-grid,.attention-grid{{grid-template-columns:1fr}}.section-heading{{display:block}}.context-banner dl{{grid-template-columns:1fr}}}}
    .context-tools{{padding:16px 20px;border:1px solid var(--line);border-radius:14px;margin:20px 0}}.context-tools summary{{cursor:pointer;font-weight:700}}.context-tools nav{{display:flex;flex-wrap:wrap;gap:12px;margin-top:14px}}@media(max-width:1100px){{.topbar{{flex-wrap:wrap}}.primary-nav{{order:3;width:100%}}.profile-control{{margin-left:auto}}}}
    </style>{ds.head()}</head><body class='ds-page'><div class='shell'><a class='ds-skip' href='#page-content'>Skip to content</a>{ds.header(active, account_html)}<main id='page-content' tabindex='-1'>{body}</main></div></body></html>"""

def _is_enterprise_intelligence_path(path: str) -> bool:
    parts = [part for part in path.split('/') if part]
    return len(parts) == 3 and parts[0] == 'digital-twins' and parts[2] in {'executive-intelligence-brief', 'intelligence'}

def _is_enterprise_canvas_path(path: str) -> bool:
    parts = [part for part in path.split("/") if part]
    return len(parts) in {3, 5, 6} and parts[0] == "digital-twins" and parts[2] == "canvas" and (len(parts) == 3 or parts[3] == "tiles") and (len(parts) != 6 or parts[5] == "lineage")


def _enterprise_canvas_response(path: str, headers) -> tuple[str, int]:
    parts = [part for part in path.split("/") if part]

    if len(parts) == 6:
        return enterprise_canvas_lineage_page(parts[1], parts[4], headers)
    tile_id = parts[4] if len(parts) == 5 else ""
    return enterprise_canvas_page(parts[1], headers, tile_id)


def _is_legacy_twin_detail_path(path: str) -> bool:
    parts = [part for part in path.split("/") if part]
    return len(parts) == 2 and parts[0] == "digital-twins" and parts[1] != "bt-group-plc"


def _legacy_twin_redirect_target(path: str, query: dict[str, list[str]]) -> str:
    enterprise_id = [part for part in path.split("/") if part][1]
    if (query.get("audit") or [""])[0] in {"1", "true", "yes"} and (query.get("import_run_id") or [""])[0]:
        return f"/blueprint-import/{(query.get('import_run_id') or [''])[0]}"
    return ""


def _is_support_report_path(path: str) -> bool:
    return path.startswith("/financial-intelligence/") and (path.endswith("/support-report") or path.endswith("/support-report/download"))


def _support_report_run_id(path: str) -> str:
    suffix = "/support-report/download" if path.endswith("/support-report/download") else "/support-report"
    return path.removeprefix("/financial-intelligence/").removesuffix(suffix)


def _safe_financial_route_failure_page(run_id: str, exc: Exception) -> str:
    from cios.applications.flora.workspace.views import _page
    safe_id = str(run_id).replace("<", "").replace(">", "")[:120]
    body = (
        "<section class='hero'><h1>Financial Intelligence result unavailable</h1>"
        "<p>Flora could not render this persisted Financial Intelligence state safely.</p>"
        f"<p>Support reference: {safe_id}</p>"
        f"<p>Business stage: result rendering. Error class: {type(exc).__name__}</p>"
        "</section>"
    )
    return _page("Financial Intelligence safe failure", body)


def _support_authorised(headers) -> bool:
    # Shared support tokens are not a verified, revocable human membership.
    return False


def _redirects_to_flora(path: str) -> bool:
    if path in {"/morning-edition", "/live", "/evidence", "/portfolio", "/radar", "/scoring", "/reasoning-model", "/observatory", "/observatory/critique", "/settings", "/logbook", "/digital-twins", "/digital-twins/bt-group-plc", "/financial-intelligence", "/financial-reports", "/ai-financial-report"}:
        return True
    return path.startswith(("/live/", "/digital-twins/bt-group-plc/", "/financial-intelligence/", "/ai-financial-report/", "/observatory/", "/digital-twin/", "/score/", "/case/"))

app = FloraWebHandler


def _content_type_for_path(path: str) -> str | None:
    if path.startswith('/mundara/'):
        from cios.applications.flora.mundara_experience import PLACES
        from cios.applications.flora.mundara_views import ART_ROUTES
        if path in ART_ROUTES:
            return 'image/webp'
        from cios.applications.flora.mundara_warm import PAGES
        if path in PLACES or path in PAGES:
            return 'text/html; charset=utf-8'
    from cios.applications.flora.research_intelligence import technology_experience
    from cios.applications.flora import visual_streams
    if path == '/enterprises/lloyds/preview/gold': return 'text/html; charset=utf-8'
    if path == '/enterprises/lloyds/preview/gold/assets/styles': return 'text/css; charset=utf-8'
    if path == '/enterprises/lloyds/preview': return 'text/html; charset=utf-8'
    if path in {'/enterprises/lloyds/preview/assets/styles', '/enterprises/lloyds/preview/assets/interactions'}:
        from cios.applications.flora.living_enterprise_preview import FILES
        return FILES[path.rsplit('/', 1)[-1]][1]
    if path.startswith(visual_streams.ASSET_BASE):
        name = path.removeprefix(visual_streams.ASSET_BASE)
        if name in visual_streams.asset_files(): return visual_streams.asset_files()[name][1]
        return None
    if path in visual_streams.ROUTES or path == visual_streams.EASYJET_ROUTE: return 'text/html; charset=utf-8'
    if path in technology_experience.PATHS:
        return 'text/html; charset=utf-8'
    for name, content_type in technology_experience.ASSET_TYPES.items():
        if path == technology_experience.ASSET_BASE + name:
            return content_type
    if path == '/industries/technology/handoff':
        return 'application/json'
    if path in {'/industries/technology','/industries/technology/providers','/industries/technology/models','/industries/technology/timeline','/industries/technology/evidence'}:
        return 'text/html; charset=utf-8'
    if path in {"/health", "/flora/events", "/live/status", "/live/collect/status"}:
        return "application/json"
    if path in {"/", "/flora", "/flora/", "/pilot-sign-in", "/operations/storage-recovery", "/workspace/reference", "/flora/reference", "/flora/object/BK-ENT-001", "/flora/object/BK-ENT-001/explain", "/flora/object/BK-ENT-001/context-package", "/workspace/enterprise/BK-ENT-001", "/flora/lloyds", "/explore", "/focus", "/shape", "/shape/banking", "/shape/strategic-sales-brief", "/shape/banking/strategic-sales-brief", "/governance", "/ask"} or path.startswith("/flora/object/") or path.startswith("/blueprint-import") or path.startswith("/digital-twins") or path.startswith("/ai-financial-report") or path.startswith("/financial-intelligence") or path == "/financial-reports" or path.startswith("/settings/architecture-export") or path == "/settings/general" or path.startswith("/evidence/"):
        return "text/html; charset=utf-8"
    if path in {"/", "/morning-edition", "/evidence", "/portfolio", "/reasoning-model", "/observatory", "/observatory/critique", "/radar", "/scoring", "/settings", "/logbook", "/live", "/live/collect", "/live/collect/start", "/live/collect/progress", "/live/evidence", "/live/sources", "/live/source-effectiveness", "/live/acquisition-plans", "/live/feedback/diagnostics"}:
        return "text/html; charset=utf-8"
    if path.startswith("/digital-twin/"):
        return "text/html; charset=utf-8"
    if path.startswith("/observatory/"):
        return "text/html; charset=utf-8"
    if path.startswith("/score/"):
        return "text/html; charset=utf-8"
    if path.startswith("/case/") and path.removeprefix("/case/") in CASE_SLUGS:
        return "text/html; charset=utf-8"
    return None


def _critique_page() -> str:
    from html import escape
    from pathlib import Path
    from cios.applications.flora.workspace.views import _page
    text = Path("docs/Enterprise_Transformation_Observatory_Architectural_Critique.md").read_text()
    body = "<section class='hero'><h1>Architectural Critique</h1><p>Completed before implementation.</p></section><section class='card'><pre style='white-space:pre-wrap'>" + escape(text) + "</pre></section>"
    return _page("ETO Architectural Critique", body)


def _one(form: dict[str, list[str]], key: str) -> str:
    return form.get(key, [""])[0]


def _storage_unavailable_page() -> str:
    return """<!doctype html><html><head><title>Flora storage unavailable</title></head><body>
    <main><h1>Persistent storage unavailable</h1><p>Flora has stopped normal storage-backed operations safely.</p>
    <p>An authorised owner can <a href='/operations/storage-recovery'>open the storage recovery diagnostic</a>.</p>
    <p>No cleanup is automatic.</p></main></body></html>"""


def _storage_recovery_page(*, result: dict | None = None, error: str = "") -> str:
    """Render name/count-only inventory and the confirmed recovery boundary."""
    inventory = storage_inventory()
    preview = cleanup_superseded_staging_history()
    facts = inventory["storage"]

    def rows(values: dict) -> str:
        return "".join(f"<tr><th>{escape(str(key).replace('_', ' ').title())}</th><td>{escape(str(value))}</td></tr>"
                       for key, value in values.items())

    largest = "".join(f"<tr><td><code>{escape(item['directory'])}</code></td><td>{item['file_count']}</td></tr>"
                      for item in inventory["largest_file_count_directories"])
    timestamps = "".join(
        f"<tr><td>{escape(name)}</td><td>{escape(str(value['oldest']))}</td><td>{escape(str(value['newest']))}</td></tr>"
        for name, value in inventory["timestamps_by_class"].items()
    )
    outcome = ""
    if result is not None:
        outcome = f"""<section><h2>Post-recovery health</h2><table>{rows({
            'Files removed': result['files_removed'], 'Inodes before': result['inodes_before'],
            'Inodes after': result['inodes_after'],
            'Available inode percentage': result['available_inode_percentage'],
            'Inode preflight': result['inode_preflight'], 'Storage write probe': result['write_probe'],
            'BlueprintPackageRecord minimal persistence': result['blueprint_package_record_persistence'],
            'Canonical data affected': result['canonical_data_affected'],
        })}</table></section>"""
    message = f"<p role='alert'><strong>{escape(error)}</strong></p>" if error else ""
    disabled = " disabled" if preview["estimated_inodes_recoverable"] == 0 else ""
    return f"""<!doctype html><html><head><title>Flora storage recovery</title>
    <style>body{{font:16px system-ui;max-width:1100px;margin:auto;padding:2rem}}table{{border-collapse:collapse;width:100%;margin:1rem 0}}th,td{{border:1px solid #bbb;padding:.5rem;text-align:left}}section{{margin:2rem 0}}code{{word-break:break-all}}.safe{{border:2px solid #176b36;padding:1rem}}</style></head><body><main>
    <h1>Persistent Pilot Storage Safe Inode Recovery</h1><p>This diagnostic reads names and timestamps only. File contents are not exposed.</p>{message}{outcome}
    <section><h2>Filesystem inventory</h2><table>{rows({
        'Total filesystem entries': inventory['total_filesystem_entries'],
        'Files': inventory['total_file_count'], 'Directories': inventory['total_directory_count'],
        'Total inodes': facts.get('total_inodes'), 'Free inodes': facts.get('free_inodes'),
        'Available inodes': facts.get('available_inodes'),
        'Primary inode consumer': inventory['primary_inode_consumer'],
        'Primary consumer entry count': inventory['primary_inode_consumer_entry_count'],
    })}</table><h3>By top-level storage area</h3><table>{rows(inventory['entry_count_by_top_level_area'])}</table>
    <h3>By determinable record family</h3><table>{rows(inventory['entry_count_by_record_family'])}</table></section>
    <section><h2>Governance classification</h2><table>{rows(inventory['entry_count_by_class'])}</table>
    <p>Temporary/atomic remnants: {inventory['temporary_file_count']} · Diagnostics/operational: {inventory['diagnostic_file_count']} · Import/staging: {inventory['import_staging_entry_count']} · Candidate history: {inventory['candidate_history_entry_count']} · Canonical/persistent: {inventory['canonical_persistent_entry_count']}</p>
    <h3>Oldest/newest timestamps by class</h3><table><tr><th>Class</th><th>Oldest</th><th>Newest</th></tr>{timestamps}</table></section>
    <section><h2>Largest directories by file count</h2><table><tr><th>Directory</th><th>Files</th></tr>{largest}</table></section>
    <section class='safe'><h2>Safe recovery preview</h2><table>{rows({
        'Files eligible for removal': preview['files_selected'],
        'Estimated inodes recoverable': preview['estimated_inodes_recoverable'],
        'Classes': preview['eligible_class'], 'Versions selected': preview['versions_selected'],
        'Versions retained per import': preview['kept_versions_per_import'],
        'Canonical data affected': preview['canonical_data_affected'],
    })}</table><p>Only superseded non-canonical restaging snapshots outside the two-version rollback window are eligible. Active candidates, packages, audit, Evidence and Twin state are outside the cleanup path.</p>
    <form method='post' action='/operations/storage-recovery'><label><input type='checkbox' name='canonical_acknowledgement' value='no-canonical-data' required> I confirm the preview says canonical data affected = NO.</label><p><label>Type <strong>{RECOVERY_CONFIRMATION}</strong><br><input name='confirmation' required autocomplete='off' size='48'></label></p><button type='submit'{disabled}>Execute governed cleanup</button></form></section>
    </main></body></html>"""


def env_host() -> str:
    """Return the bind host, defaulting to Render-friendly 0.0.0.0."""

    return os.environ.get(HOST_ENV) or os.environ.get(FLORA_HOST_ENV) or DEFAULT_HOST


def env_port() -> int:
    """Return the bind port, preferring Render's PORT environment variable."""

    raw_port = os.environ.get(PORT_ENV) or os.environ.get(FLORA_PORT_ENV)
    if raw_port is None:
        return DEFAULT_PORT
    try:
        port = int(raw_port)
    except ValueError as exc:
        raise ValueError(f"{PORT_ENV} must be an integer; got {raw_port!r}") from exc
    if not 1 <= port <= 65535:
        raise ValueError(f"{PORT_ENV} must be between 1 and 65535; got {port}")
    return port


def _parse_multipart(headers, body: bytes) -> tuple[dict[str, str], dict[str, bytes]]:
    content_type = headers.get("Content-Type", "")
    if "multipart/form-data" not in content_type:
        return {}, {}
    msg = BytesParser(policy=email_policy).parsebytes((f"Content-Type: {content_type}\r\nMIME-Version: 1.0\r\n\r\n").encode() + body)
    fields: dict[str, str] = {}
    files: dict[str, bytes] = {}
    for part in msg.iter_parts():
        name = part.get_param("name", header="content-disposition")
        if not name:
            continue
        filename = part.get_filename()
        payload = part.get_payload(decode=True) or b""
        if filename:
            files[name] = payload
            fields[f"{name}.filename"] = filename
            fields[f"{name}.content_type"] = part.get_content_type()
        else:
            fields[name] = payload.decode("utf-8", "replace")
    return fields, files


def run(host: str | None = None, port: int | None = None) -> None:
    """Start the Flora production web service."""

    configure_financial_intelligence_logging()
    bind_host = host or env_host()
    bind_port = port if port is not None else env_port()
    storage = startup_storage_status()
    deployment = deployment_metadata()
    print(
        "Flora startup deployment "
        f"version={deployment['deployment_version']} "
        f"commit_sha={deployment['commit_sha']} "
        f"branch={deployment['branch']} "
        f"build_timestamp={deployment['build_timestamp']}",
        flush=True,
    )
    print(
        f"Flora application entry module={__name__} resolved_file={Path(__file__).resolve()}",
        flush=True,
    )
    print({"event": "flora_storage_probe", "status": storage["status"],
           "data_root": storage["data_root"], "storage_mode": storage.get("storage_mode"),
           "diagnostics": storage.get("diagnostics", {})}, flush=True)
    auto_status = pilot_auto_sign_in_status()
    if auto_status.requested:
        print("WARNING: Pilot auto-sign-in grants the configured pilot identity to anyone able to reach this service.", flush=True)
        print(
            "Flora pilot auto-sign-in "
            f"status={'active' if auto_status.active else 'refused'} "
            f"environment={auto_status.environment or 'unconfigured'} "
            "service_access_restriction=privileged-operations-disabled-security-repair-01a"
            + (f" failed_condition={auto_status.failed_condition}" if auto_status.failed_condition else ""),
            flush=True,
        )
    from cios.applications.flora.mundara_owner_commissioning import run_if_armed
    from cios.applications.flora.mundara_commissioning_preflight import run_if_requested
    if not run_if_requested(storage, pilot_requested=auto_status.requested):
        run_if_armed(storage, pilot_requested=auto_status.requested)
    from cios.applications.flora.research_intelligence.source_delivery import run_if_armed as deliver_sources
    deliver_sources(storage, pilot_requested=auto_status.requested)
    from cios.applications.flora.integration_operator_commission import run_if_armed as commission_portfolio
    commission_portfolio(storage, pilot_requested=auto_status.requested)
    FloraWebHandler.storage_status = storage
    if not storage.get("ready"):
        print({"event": "flora_storage_unavailable", "data_root": storage.get("data_root"), "storage_mode": storage.get("storage_mode"), "error": storage.get("error"), "diagnostics": storage.get("diagnostics", {})}, flush=True)
        print("Flora is starting in storage-recovery-only mode; no cleanup is automatic.", flush=True)
    server = ThreadingHTTPServer((bind_host, bind_port), FloraWebHandler)
    print(f"Flora web service listening on {bind_host}:{bind_port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping Flora web service.", flush=True)
    finally:
        server.server_close()


if __name__ == "__main__":
    run()

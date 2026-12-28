"""Read-only assembly service for the Flora Enterprise Canvas."""
from __future__ import annotations

from collections import defaultdict
from typing import Any

from cios.applications.flora.access import authenticated_flora_user, can_access_enterprise
from cios.applications.flora.blueprint_import.archive import sha256_bytes
from cios.applications.flora.blueprint_import.candidates import PROJECTION_ONLY_CLASSES, SUPPORTED_CANONICAL_CLASSES, CandidateStagingRepository
from cios.applications.flora.blueprint_import.registry import BlueprintPackageRegistry
from cios.applications.flora.live.source_registry import canonical_enterprise_id
from cios.applications.flora.memory.models import EnterpriseModelAttribute, EnterpriseUnknown
from cios.applications.flora.memory.repository import EnterpriseModelRepository, EvidenceRepository, ObservationRepository

from .access import EnterpriseCanvasAccessRepository, can_access_canvas_record, repair_enterprise_canvas_access
from .models import CANVAS_SCHEMA_VERSION, CanvasAnalyticalProjection, CanvasLineageReference, CanvasLineageInspection, EnterpriseCanvas, EnterpriseCanvasHeader, EnterpriseCanvasTile


class EnterpriseCanvasAccessError(PermissionError):
    """Raised when a product session cannot view an Enterprise Canvas."""


class EnterpriseCanvasNotFoundError(LookupError):
    """Raised when no governed Canvas/read model exists for an enterprise."""


def can_view_enterprise_canvas(headers: Any, enterprise_id: str) -> bool:
    if not authenticated_flora_user(headers):
        return False
    record = EnterpriseCanvasAccessRepository().get(enterprise_id)
    workspace_id = record.workspace_id if record else ""
    return can_access_canvas_record(headers, enterprise_id, workspace_id)


class EnterpriseCanvasService:
    """Assemble governed Canvas DTOs without writing canonical state."""

    def __init__(self, models=None, observations=None, evidence=None, staging=None, registry=None):
        self.models = models or EnterpriseModelRepository()
        self.observations = observations or ObservationRepository()
        self.evidence = evidence or EvidenceRepository()
        self.staging = staging or CandidateStagingRepository()
        self.registry = registry or BlueprintPackageRegistry()

    def get_canvas(self, enterprise_id: str, headers: Any, lens: str = "organisation") -> EnterpriseCanvas:
        enterprise_id = canonical_enterprise_id(enterprise_id) or enterprise_id
        if lens != "organisation":
            raise ValueError("Only the organisation lens is supported in this bounded read model")
        if not can_view_enterprise_canvas(headers, enterprise_id):
            raise EnterpriseCanvasAccessError("Actor is not authorised to view this Enterprise Canvas")
        evidence_items = self.evidence.list()
        model = self.models.get_effective(enterprise_id, observations=self.observations.list(),
                                          evidence=evidence_items)
        attributes = {key:attr for key,attr in sorted(model.attributes.items())
                      if attr.trust_state.casefold() not in {'retired','superseded','expired','support_unavailable'}
                      and not any(word in attr.freshness.casefold() for word in ('retired','superseded','expired'))}
        unknowns = tuple(model.unknowns.values())
        accepted_candidates = self._accepted_candidates(enterprise_id)
        projections = self._accepted_projections(enterprise_id, accepted_candidates)
        access_record = EnterpriseCanvasAccessRepository().get(enterprise_id)
        if not access_record and not attributes and not unknowns and not projections:
            raise EnterpriseCanvasNotFoundError(f"Enterprise Canvas not found for {enterprise_id}; diagnostic reference: canvas-missing:{enterprise_id}")
        evidence_rows = {str(e.get("evidence_id")): e for e in evidence_items}
        header = self._header(enterprise_id, attributes, unknowns, projections, accepted_candidates)
        tiles = tuple(self._tiles(enterprise_id, attributes, unknowns, evidence_rows, projections, accepted_candidates))
        return EnterpriseCanvas(CANVAS_SCHEMA_VERSION, enterprise_id, lens, header, tiles, True)


    def get_lineage_inspection(self, enterprise_id: str, tile_id: str, headers: Any) -> CanvasLineageInspection:
        canvas = self.get_canvas(enterprise_id, headers)
        tile = next((t for t in canvas.tiles if t.tile_view_id == tile_id), None)
        if tile is None:
            raise ValueError("The requested Canvas tile is not available in this read model")
        observations_by_id = {str(o.observation_id): o for o in self.observations.list()}
        evidence_by_id = {str(e.get("evidence_id")): e for e in self.evidence.list()}
        observation_ids = tuple(dict.fromkeys(oid for ref in tile.lineage_references for oid in ref.observation_ids))
        evidence_ids = tuple(dict.fromkeys(eid for ref in tile.lineage_references for eid in ref.evidence_ids))
        broken: list[str] = []
        observations = []
        human = []
        contradictions = []
        for oid in observation_ids:
            obs = observations_by_id.get(oid)
            if not obs:
                broken.append(f"Observation reference {oid} could not be resolved.")
                continue
            row = obs.to_dict()
            row["plain_english_summary"] = obs.atomic_statement
            observations.append(row)
            if obs.provenance_type == "human-supplied":
                human.append({"observation_id": oid, "statement": obs.atomic_statement, **(obs.human_provenance or {})})
            if obs.contradiction_state != "none" or obs.contradicted_by_observation_ids:
                contradictions.append({"observation_id": oid, "statement": obs.atomic_statement, "conflicting_positions": list(obs.contradicted_by_observation_ids), "why_retained": "Flora preserves conflicting governed observations until resolved."})
        evidence = []
        sources = []
        packages = []
        package_refs = {ref.package_ref for ref in tile.lineage_references if ref.package_ref}
        for eid in evidence_ids:
            ev = evidence_by_id.get(eid)
            if not ev:
                broken.append(f"Evidence reference {eid} could not be resolved.")
                continue
            relation = str(ev.get("relationship_to_judgement") or ev.get("stance") or ev.get("support_type") or "supports")
            evidence.append({
                "evidence_id": eid,
                "source_title": ev.get("source_title") or ev.get("source_name") or ev.get("title") or "Source title not supplied",
                "source_type": ev.get("source_type") or ev.get("type") or "Unknown source type",
                "publication_or_effective_date": ev.get("publication_date") or ev.get("effective_date") or ev.get("observed_at") or "Unknown date",
                "supporting_summary": ev.get("summary") or ev.get("snippet") or ev.get("claim") or "No short supporting summary supplied.",
                "source_location": ev.get("source_locator") or ev.get("source_location") or ev.get("page_range") or "Source location not supplied",
                "freshness": ev.get("freshness") or "Unknown freshness",
                "confidence_or_qualification": ev.get("confidence") or ev.get("qualification") or "Not supplied",
                "relationship_to_judgement": relation,
                "package_ref": ev.get("package_ref") or ev.get("source_package_ref") or "",
                "import_run_id": ev.get("import_run_id") or "",
            })
            sid = ev.get("source_id") or ev.get("source")
            if sid:
                sources.append({"source_id": sid, "title": ev.get("source_title") or ev.get("source_name") or "Source title not supplied", "type": ev.get("source_type") or "Unknown", "url_or_reference": ev.get("source_url") or ev.get("url") or "Not supplied"})
            if ev.get("package_ref") or ev.get("source_package_ref"):
                package_refs.add(ev.get("package_ref") or ev.get("source_package_ref"))
        for ref in sorted(package_refs):
            pkg = self.registry.get(ref)
            if pkg:
                packages.append({"package_ref": pkg.package_ref, "package_id": pkg.identity.package_id, "package_version": pkg.identity.package_version, "import_run_id": pkg.import_run_id, "archive_path": pkg.archive_path, "source_files": [i.path for i in pkg.inventory]})
            else:
                broken.append(f"Package reference {ref} could not be resolved.")
        unknowns = [{"unknown_id": u.unknown_id, "question": u.question, "why_it_matters": f"It affects {u.affected_domain}.", "what_could_resolve_it": "; ".join(u.evidence_required) or "Additional governed evidence or authorised human validation."} for u in self.models.get(canvas.enterprise_id).unknowns.values() if u.status == "open"]
        missing = []
        if not observations: missing.append("No Observation could be resolved for this displayed statement.")
        if not evidence: missing.append("No Evidence could be resolved for this displayed statement.")
        if not sources: missing.append("No Source details could be resolved for this displayed statement.")
        if not packages: missing.append("No imported package location could be resolved for this displayed statement.")
        statement = tile.principal_pain_or_pressure if tile.principal_pain_or_pressure != "Unknown" else tile.display_name
        return CanvasLineageInspection(canvas.enterprise_id, tile.tile_view_id, statement, tile.underlying_reference, tuple(observations), tuple(evidence), tuple(sources), tuple(packages), tuple(human), tuple(unknowns), tuple(contradictions), tuple(missing), tuple(broken), True)

    def _header(self, enterprise_id, attrs, unknowns, projections, accepted_candidates=()):
        def attr(name, default="Unknown"):
            return (attrs.get(name) or attrs.get(f"enterprise.{name}") or EnterpriseModelAttribute("", "", default, 0, "", "unknown", (), (), "unknown")).current_value or default
        latest_dates = [a.last_observed_date for a in attrs.values() if a.last_observed_date]
        package = self._latest_package(enterprise_id)
        payload_dates = [str((c.get("payload") or {}).get(k) or "") for c in accepted_candidates for k in ("effective_date", "publication_date", "observed_at", "source_cut_off", "collection_date") if (c.get("payload") or {}).get(k)]
        latest_dates.extend(payload_dates)
        package_version = package.identity.package_version if package else ""
        received_at = package.received_at if package else ""
        stale = [a.attribute for a in attrs.values() if a.freshness == "stale"]
        pressures = [p.display_label for p in projections if p.projection_type in {"pain_point", "burning_platform", "transformation_pressure_view"}]
        return EnterpriseCanvasHeader(
            enterprise_name=attr("name", self._display_enterprise_name(enterprise_id, accepted_candidates, package) or enterprise_id),
            enterprise_purpose=attr("purpose"),
            twin_version=attr("twin_version", package_version or "Not established"),
            effective_date=max(latest_dates) if latest_dates else "Unknown",
            source_cut_off=attr("source_cut_off", max(latest_dates) if latest_dates else "Unknown"),
            maturity_or_acceptance_state=attr("acceptance_state", "Accepted Evidence-backed state" if attrs else ("Candidate-only import context — durable model intelligence unavailable" if package or accepted_candidates else "Incomplete")),
            latest_material_change=attr("latest_material_change", "Unknown"),
            governing_thesis=attr("governing_thesis", "Unknown"),
            current_material_pressures=tuple(pressures[:5]),
            freshness_warning=("Some evidence is stale" if stale else ""),
            last_refreshed_date=attr("last_refreshed_date", received_at or (max(latest_dates) if latest_dates else "Unknown")),
        )

    def _tiles(self, enterprise_id, attrs, unknowns, evidence_rows, projections, accepted_candidates=()):
        groups: dict[str, list[EnterpriseModelAttribute]] = defaultdict(list)
        for attr in attrs.values():
            if attr.domain.startswith("organisation") or attr.domain in {"unit", "domain", "programme"}:
                key = attr.attribute.split(".")[0]
                groups[key].append(attr)
        if not groups and attrs:
            groups["enterprise"].extend(attrs.values())
        if not groups:
            yield from self._lens_tiles_from_candidates(enterprise_id, accepted_candidates, projections)
            return
        for order, (key, facts) in enumerate(sorted(groups.items()), start=1):
            ref = f"{enterprise_id}:{key}"
            projections_for_tile = tuple(p for p in projections if key.casefold() in " ".join([p.display_label, *p.supporting_record_refs]).casefold() or p.projection_type in {"pain_point", "burning_platform", "transformation_pressure_view"})[:8]
            lineage = tuple(self._lineage_for_attribute(f, evidence_rows) for f in facts)
            unknown = any(u.affected_domain in {key, "organisation", "enterprise"} and u.status == "open" for u in unknowns) or any(f.current_value in (None, "") for f in facts)
            contradiction = any(f.contradiction_state != "none" or f.trust_state == "contradicted" for f in facts)
            stale = any(f.freshness == "stale" for f in facts)
            yield EnterpriseCanvasTile(
                tile_view_id="canvas-tile-" + sha256_bytes(f"{enterprise_id}\norganisation\n{ref}".encode())[:20],
                lens="organisation",
                sort_order=order,
                underlying_reference=ref,
                display_name=self._executive_label(self._first(facts, ["display_name", "name"], key.replace("_", " ").title())),
                plain_english_role=self._first(facts, ["role", "purpose", "what_it_does"], "This part of the enterprise has an accepted role, but details are incomplete."),
                accountable_role=self._first(facts, ["accountable_role", "owner"], "Unknown"),
                current_state=self._first(facts, ["current_state", "state"], "Unknown"),
                principal_pain_or_pressure=(projections_for_tile[0].display_label if projections_for_tile else "No governed pressure linked yet"),
                material_change=self._first(facts, ["material_change", "latest_material_change"], "Unknown"),
                what_has_been_done_so_far=self._projection_label(projections, {"current_response", "response_effectiveness"}),
                what_remains_unresolved=self._projection_label(projections, {"residual_pain"}),
                unknown_indicator=unknown,
                contradiction_indicator=contradiction,
                stale_evidence_indicator=stale,
                nested_twin_available=self._first(facts, ["nested_twin_available"], "false").lower() == "true",
                effective_date=max((f.last_observed_date for f in facts if f.last_observed_date), default="Unknown"),
                source_cut_off=max((f.last_observed_date for f in facts if f.last_observed_date), default="Unknown"),
                last_refreshed_date=max((f.updated_at for f in facts if f.updated_at), default="Unknown"),
                core_facts=tuple(f"{f.attribute.replace('_',' ')}: {f.current_value or 'Unknown'}" for f in facts),
                analytical_projections=projections_for_tile,
                lineage_references=lineage + tuple(l for p in projections_for_tile for l in p.lineage),
                inspection={"underlying_attributes": [f.attribute for f in facts]},
            )

    def _first(self, facts, names, default):
        for name in names:
            for f in facts:
                leaf = f.attribute.rsplit(".", 1)[-1]
                if leaf == name and f.current_value:
                    return str(f.current_value)
        return default

    def _projection_label(self, projections, types):
        return next((p.display_label for p in projections if p.projection_type in types), "No governed response linked yet")

    def _lineage_for_attribute(self, attr, evidence_rows):
        sources = tuple(str(evidence_rows.get(eid, {}).get("source_id") or evidence_rows.get(eid, {}).get("source") or "") for eid in attr.evidence_ids)
        return CanvasLineageReference(attr.current_value or attr.attribute, "canonical_attribute", attr.attribute, attr.observation_ids, attr.evidence_ids, tuple(s for s in sources if s))

    def _accepted_candidates(self, enterprise_id):
        out = []
        for package in self.registry.list():
            if canonical_enterprise_id(package.identity.enterprise_id) != canonical_enterprise_id(enterprise_id):
                continue
            for c in self.staging.list_candidates(package.import_run_id):
                if c.get("validation_status") in {"accepted", "quarantined"} and c.get("candidate_object_class") in (SUPPORTED_CANONICAL_CLASSES | PROJECTION_ONLY_CLASSES):
                    out.append(c)
        return tuple(out)

    def _latest_package(self, enterprise_id):
        packages = [p for p in self.registry.list() if canonical_enterprise_id(p.identity.enterprise_id) == canonical_enterprise_id(enterprise_id)]
        return sorted(packages, key=lambda p: p.received_at)[-1] if packages else None

    def _display_enterprise_name(self, enterprise_id, candidates, package):
        if canonical_enterprise_id(enterprise_id) == "MOD":
            return "MOD"
        for c in candidates:
            payload = c.get("payload") or {}
            if c.get("candidate_object_class") in {"enterprise", "twin"}:
                for key in ("display_name", "enterprise_name", "legal_name", "name", "title"):
                    if payload.get(key):
                        return self._executive_label(payload[key])
        return self._executive_label(package.identity.enterprise_id if package else enterprise_id)

    def _executive_label(self, value):
        text = str(value or "").strip()
        if not text:
            return "Unknown"
        if text.casefold() == "mod":
            return "MOD"
        return text.replace("_", " ").replace("-", " ").strip().title() if text == text.casefold() else text

    def _projection_display_label(self, candidate):
        payload = candidate.get("payload") or {}
        for key in ("display_title", "title", "display_label", "statement", "summary", "description", "name", "claim"):
            value = str(payload.get(key) or "").strip()
            if value:
                return self._executive_label(value)
        klass = str(candidate.get("candidate_object_class") or "pressure").replace("_", " ")
        sheet = str(candidate.get("source_sheet") or "").replace("_", " ")
        return self._executive_label(f"{klass} from {sheet}" if sheet else klass)

    def _candidate_label(self, candidate):
        payload = candidate.get("payload") or {}
        for key in ("display_name", "entity_name", "name", "title", "label", "statement", "summary", "question"):
            if payload.get(key):
                return self._executive_label(payload[key])
        return self._executive_label(candidate.get("candidate_object_class", "Governed record"))

    def _lens_tiles_from_candidates(self, enterprise_id, candidates, projections):
        lens_defs = (
            ("Enterprise", {"enterprise", "twin", "publication_reference", "human_knowledge"}),
            ("Programmes", {"programme", "program", "portfolio"}),
            ("Capabilities", {"capability", "function", "service"}),
            ("Systems and Data", {"system", "data", "technology", "application"}),
            ("Suppliers and Contracts", {"supplier", "contract", "commercial"}),
            ("Leadership and Decision Rights", {"executive", "leadership", "decision", "rights", "organisation"}),
        )
        projection_lineage = tuple(l for p in projections[:10] for l in p.lineage)
        for order, (label, tokens) in enumerate(lens_defs, start=1):
            matched = []
            for c in candidates:
                payload = c.get("payload") or {}
                haystack = " ".join(str(payload.get(k) or "") for k in ("entity_type", "entity_class", "domain", "category", "name", "entity_name", "source_sheet", "statement"))
                haystack += " " + str(c.get("source_sheet") or "") + " " + str(c.get("candidate_object_class") or "")
                if label == "Enterprise" and c.get("candidate_object_class") in tokens:
                    matched.append(c)
                elif any(token in haystack.casefold() for token in tokens):
                    matched.append(c)
            if not matched and label != "Enterprise":
                continue
            facts = tuple(f"{self._candidate_label(c)} ({self._executive_label(c.get('candidate_object_class'))})" for c in matched[:8])
            tile_projections = tuple(p for p in projections if any(t in " ".join([p.display_label, *p.supporting_record_refs]).casefold() for t in tokens))[:8] or tuple(projections[:3])
            yield EnterpriseCanvasTile(
                tile_view_id="canvas-tile-" + sha256_bytes(f"{enterprise_id}\norganisation\n{label}".encode())[:20],
                lens="organisation",
                sort_order=order,
                underlying_reference=f"{enterprise_id}:{label}",
                display_name=label,
                plain_english_role=f"{label} lens built from imported {'MOD' if enterprise_id.upper()=='MOD' else self._executive_label(enterprise_id)} records; candidate context is separate from durable model truth.",
                accountable_role="Governed Twin owner",
                current_state=f"{len(matched)} governed records in this lens" if matched else "Governed structure not yet explicit",
                principal_pain_or_pressure=tile_projections[0].display_label if tile_projections else "No governed pressure linked yet",
                material_change="Unknown",
                what_has_been_done_so_far=self._projection_label(projections, {"current_response", "response_effectiveness"}),
                what_remains_unresolved=self._projection_label(projections, {"residual_pain"}),
                unknown_indicator=any(c.get("candidate_object_class") == "unknown" for c in matched),
                contradiction_indicator=any(c.get("candidate_object_class") == "contradiction" for c in matched),
                effective_date=max((str((c.get("payload") or {}).get("effective_date") or "") for c in matched), default="Unknown") or "Unknown",
                source_cut_off=max((str((c.get("payload") or {}).get("source_cut_off") or (c.get("payload") or {}).get("publication_date") or "") for c in matched), default="Unknown") or "Unknown",
                last_refreshed_date=self._latest_package(enterprise_id).received_at if self._latest_package(enterprise_id) else "Unknown",
                core_facts=facts or ("Governed Twin imported successfully. The Canvas projection is still being built from accepted records.",),
                analytical_projections=tile_projections,
                lineage_references=tuple(l for p in tile_projections for l in p.lineage) or projection_lineage,
                inspection={"source": "governed_candidate_lens", "record_count": len(matched)},
            )

    def _accepted_projections(self, enterprise_id, candidates=None):
        out = []
        package_by_run = {p.import_run_id: p for p in self.registry.list()}
        for c in (candidates if candidates is not None else self._accepted_candidates(enterprise_id)):
                package = package_by_run.get(c.get("import_run_id")) or self._latest_package(enterprise_id)
                if not package:
                    continue
                if c.get("candidate_object_class") not in PROJECTION_ONLY_CLASSES or c.get("validation_status") == "rejected":
                    continue
                payload = c.get("payload") or {}
                label = self._projection_display_label(c)
                lineage = CanvasLineageReference(label, "analytical_projection", c["candidate_record_id"], tuple(payload.get("observation_ids") or ()), tuple(payload.get("evidence_ids") or ()), tuple(payload.get("source_ids") or ()), package.package_ref, package.import_run_id, str(c.get("source_location") or c.get("source_file") or ""))
                out.append(CanvasAnalyticalProjection(label, c["candidate_object_class"], str(payload.get("twin_version") or package.identity.package_version), tuple(payload.get("supporting_record_refs") or (c["candidate_record_id"],)), str(payload.get("effective_date") or ""), str(payload.get("confidence") or payload.get("qualification") or ""), str(payload.get("status") or "accepted projection"), (lineage,)))
        return tuple(sorted(out, key=lambda p: (p.projection_type, p.display_label)))


    def _repair_known_blueprint_canvas(self, enterprise_id: str, headers: Any) -> None:
        user = authenticated_flora_user(headers)
        if not user:
            return
        for package in self.registry.list():
            if canonical_enterprise_id(package.identity.enterprise_id) == canonical_enterprise_id(enterprise_id) and can_access_enterprise(headers, package.identity.enterprise_id, getattr(package, "workspace_id", "")):
                repair_enterprise_canvas_access(package.identity.enterprise_id, getattr(package, "workspace_id", ""), user, package.import_run_id)
                return

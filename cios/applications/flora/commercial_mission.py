"""Declared Commercial Mission projection for the authenticated Flora user.

Mission data is operational user context, never Enterprise Intelligence.  The
file-backed configuration is intentionally separate from Twin and evidence
stores and may be replaced by an IAM/profile adapter later.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import json
import os
from pathlib import Path
from typing import Any

from cios.applications.flora.access import commercial_context_actor, require_capability
from cios.applications.flora.security import verified_service_write, verified_service_read
from cios.applications.flora.storage import atomic_write_json, data_path


def _normalised_list(value: Any) -> tuple[str, ...]:
    """Normalise form and stored lists without changing their display spelling."""
    source = value if isinstance(value, (list, tuple, set)) else str(value or "").split(",")
    result: list[str] = []
    seen: set[str] = set()
    for raw in source:
        item = str(raw).strip()
        key = item.casefold()
        if item and key not in seen:
            result.append(item)
            seen.add(key)
    return tuple(result)

def _mission_path() -> Path:
    """Return the canonical profile path on Flora's configured persistent disk."""
    override = os.getenv("FLORA_COMMERCIAL_MISSIONS_FILE")
    return Path(override) if override else data_path("commercial_context", "commercial_missions.json")


def _employer_path() -> Path:
    override = os.getenv("FLORA_EMPLOYER_CONTEXTS_FILE")
    return Path(override) if override else data_path("commercial_context", "employer_contexts.json")


def _profile_visible(headers, value):
    try:
        context = require_capability(headers, 'commercial_context.view')
        return bool(context.workspace and value.get('workspace_id') == context.workspace)
    except PermissionError:
        return False


def _profile_authority(headers, path, value, existing=None):
    """Actor-owned profiles use their persisted workspace, not an Enterprise ACL."""
    context = require_capability(headers, 'commercial_context.edit')
    if not context.workspace or context.workspace == '*':
        raise PermissionError('Commercial profile workspace unavailable')
    if 'workspace_id' in value and value['workspace_id'] != context.workspace:
        raise PermissionError('Commercial profile workspace mismatch')
    if existing is not None and (not isinstance(existing, dict) or existing.get('workspace_id') != context.workspace):
        raise PermissionError('Commercial profile has unresolved or conflicting workspace')
    from .security_store import Context
    if isinstance(context, Context):
        from .storage import data_root
        if path.absolute() not in {data_root().absolute()/'commercial_context'/'commercial_missions.json',
                                 data_root().absolute()/'commercial_context'/'employer_contexts.json'}:
            raise PermissionError('Commercial profile storage scope unavailable')
    return context


def _profile_audit(headers, path, context, record):
    from .security_store import Context, SecurityStore
    # Recheck immediately before persistence, inside the service transaction.
    from .security import require_active_service_write
    require_active_service_write(headers, 'commercial_context.edit')
    current = _profile_authority(headers, path, {}, {'workspace_id': context.workspace})
    if isinstance(current, Context):
        with SecurityStore().transaction() as db:
            from .security_store import canonical, digest
            SecurityStore().audit(db, 'commercial_profile_mutation', resource_id=path.name+':'+current.user_id,
                record_digest=digest(canonical(record)),
                user_id=current.user_id,workspace_id=current.workspace,
                membership_id=current.membership.membership_id,membership_version=current.membership.version,
                session_ref=current.session.session_ref)


@dataclass(frozen=True)
class CommercialMission:
    user_id: str
    executive_role: str
    employer: str
    commercial_objective: str
    industries: tuple[str, ...] = ()
    enterprises: tuple[str, ...] = ()
    offer_portfolio: tuple[str, ...] = ()
    competitors: tuple[str, ...] = ()
    partners: tuple[str, ...] = ()
    geography: tuple[str, ...] = ()
    interests: tuple[str, ...] = ()
    named_accounts: tuple[str, ...] = ()
    campaigns: tuple[str, ...] = ()
    mission_name: str = ""
    target_customers: tuple[str, ...] = ()
    priority_accounts: tuple[str, ...] = ()
    excluded_accounts: tuple[str, ...] = ()
    relevant_business_units: tuple[str, ...] = ()
    account_focus: str = ""
    commercial_horizon: str = ""
    objectives: tuple[str, ...] = ()
    strategic_propositions: tuple[str, ...] = ()
    delivery_constraints: tuple[str, ...] = ()
    opportunity_horizon: str = ""
    required_opportunity_maturity: str = ""
    minimum_evidence_state: str = ""
    speculative_treatment: str = ""
    show_unvalued_opportunities: bool = False
    inspection_depth: str = "executive-to-evidence"
    authority_status: str = "human-supplied operational context"
    supplied_by: str = "configured user profile"
    context_id: str = ""
    version: int = 1
    technology_subindustries: tuple[str, ...] = ()
    technology_delivery_specialisms: tuple[str, ...] = ()
    offer_library_employer_id: str = ""
    preferred_landing: str = ""
    display_name_preference: str = ""
    primary_country: str = ""
    job_title: str = ""
    work_profile: str = ""
    organisation_reference: str = ""
    target_opportunity_value: str = ""
    editorial_preferences: tuple[str, ...] = ()
    selected_offer_ids: tuple[str, ...] = ()
    profile_sections: tuple[str, ...] = ()
    profile_resume_section: str = ""

    @property
    def operational_status(self) -> str:
        required = (self.executive_role, self.commercial_objective, self.geography, self.commercial_horizon)
        return "Configured" if all(required) else "Partially configured" if any(required) else "Not configured"

    @property
    def display_name(self) -> str:
        return self.mission_name or " · ".join(x for x in (
            self.executive_role, ", ".join(self.geography), self.commercial_horizon) if x)

    def employer_context(self) -> "EmployerContext":
        """Project employer data as a separate authority (never Twin intelligence)."""
        return EmployerContext(
            organisation=self.employer,
            offer_portfolio=self.offer_portfolio,
            capabilities=(),
            propositions=self.strategic_propositions,
            partners=self.partners,
            competitors=self.competitors,
            constraints=self.delivery_constraints,
        )

    @classmethod
    def from_dict(cls, user_id: str, value: dict[str, Any]) -> "CommercialMission":
        scalar = {k: str(value.get(k) or "") for k in ("executive_role", "employer", "commercial_objective")}
        lists = {k: _normalised_list(value.get(k, ())) for k in
                 ("industries", "enterprises", "offer_portfolio", "competitors", "partners", "geography",
                  "interests", "named_accounts", "campaigns", "target_customers", "priority_accounts",
                  "excluded_accounts", "relevant_business_units", "objectives", "strategic_propositions",
                  "delivery_constraints", "technology_subindustries", "technology_delivery_specialisms",
                  "editorial_preferences", "selected_offer_ids", "profile_sections")}
        return cls(user_id=user_id, **scalar, **lists,
                   **{k: str(value.get(k) or "") for k in ("mission_name", "account_focus", "commercial_horizon",
                      "opportunity_horizon", "required_opportunity_maturity", "minimum_evidence_state", "speculative_treatment", "preferred_landing", "display_name_preference",
                      "primary_country", "job_title", "work_profile", "organisation_reference", "target_opportunity_value", "profile_resume_section")},
                   show_unvalued_opportunities=bool(value.get("show_unvalued_opportunities", False)),
                   inspection_depth=str(value.get("inspection_depth") or "executive-to-evidence"),
                   authority_status=str(value.get("authority_status") or "human-supplied operational context"),
                   supplied_by=str(value.get("supplied_by") or "configured user profile"),
                   context_id=str(value.get("context_id") or f"commercial-mission:{user_id}"),
                   version=int(value.get("version") or 1),
                   offer_library_employer_id=str(value.get("offer_library_employer_id") or ""))


def resolve_commercial_mission(headers: Any) -> CommercialMission | None:
    try:
        return _resolve_commercial_mission(headers)
    except PermissionError:
        return None


@verified_service_read('commercial_context.view')
def _resolve_commercial_mission(headers: Any) -> CommercialMission | None:
    """Resolve declared context for the authenticated principal; never infer it."""
    user_id = commercial_context_actor(headers)
    if not user_id:
        return None
    path = _mission_path()
    try:
        profiles = json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return None
    value = profiles.get(user_id)
    if not isinstance(value, dict) or not _profile_visible(headers, value):
        return None
    return CommercialMission.from_dict(user_id, value)


@verified_service_write('commercial_context.edit')
def save_commercial_mission(headers: Any, value: dict[str, Any]) -> CommercialMission:
    """Atomically persist declared mission context against the existing user ID."""
    user_id = commercial_context_actor(headers)
    if not user_id:
        raise PermissionError("An authenticated Flora user is required")
    path = _mission_path()
    try:
        profiles = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        profiles = {}
    if not isinstance(profiles, dict):
        raise ValueError("Commercial Mission profile store must be an object")
    context = _profile_authority(headers, path, value, profiles.get(user_id))
    # Older profile forms do not submit Sprint A supplier preferences. Preserve
    # those additive fields unless a caller explicitly replaces them.
    previous = profiles.get(user_id) or {}
    value = {**{k: previous[k] for k in ('technology_subindustries', 'technology_delivery_specialisms', 'offer_library_employer_id', 'preferred_landing', 'display_name_preference', 'primary_country',
                                              'job_title', 'work_profile', 'organisation_reference', 'target_opportunity_value',
                                              'editorial_preferences', 'selected_offer_ids', 'profile_sections', 'profile_resume_section')
                if k in previous}, **value}
    mission = CommercialMission.from_dict(user_id, value)
    if not all((mission.executive_role, mission.commercial_objective)):
        raise ValueError("Role and objective are required")
    profiles[user_id] = {name: list(getattr(mission, name)) for name in (
        "industries", "enterprises", "geography", "technology_subindustries", "technology_delivery_specialisms",
        "offer_portfolio", "competitors", "partners", "strategic_propositions", "delivery_constraints",
        "interests", "named_accounts", "campaigns", "target_customers", "priority_accounts",
        "excluded_accounts", "relevant_business_units", "objectives",
        "editorial_preferences", "selected_offer_ids", "profile_sections")}
    profiles[user_id].update({name: getattr(mission, name) for name in (
        "executive_role", "commercial_objective", "mission_name", "account_focus", "commercial_horizon",
        "opportunity_horizon", "required_opportunity_maturity", "minimum_evidence_state", "speculative_treatment",
        "show_unvalued_opportunities", "inspection_depth", "authority_status", "supplied_by",
        "context_id", "version", "employer", "offer_library_employer_id", "preferred_landing",
        "display_name_preference", "primary_country", "job_title", "work_profile",
        "organisation_reference", "target_opportunity_value", "profile_resume_section")})
    profiles[user_id]['workspace_id'] = context.workspace
    _profile_audit(headers, path, context, profiles[user_id])
    atomic_write_json(path, profiles)
    persisted = json.loads(path.read_text()).get(user_id, {})
    _profile_authority(headers, path, {}, persisted)
    if persisted != profiles[user_id]:
        raise OSError('Commercial profile write verification failed')
    return mission


@dataclass(frozen=True)
class EmployerContext:
    """Declared supplier-side context, deliberately separate from the mission and Twin."""
    organisation: str = ""
    description: str = ""
    offer_portfolio: tuple[str, ...] = ()
    capabilities: tuple[str, ...] = ()
    propositions: tuple[str, ...] = ()
    partners: tuple[str, ...] = ()
    competitors: tuple[str, ...] = ()
    credentials: tuple[str, ...] = ()
    constraints: tuple[str, ...] = ()
    target_sectors: tuple[str, ...] = ()
    excluded_offerings: tuple[str, ...] = ()
    authority_status: str = "human-supplied"
    field_statuses: dict[str, str] = field(default_factory=dict)
    context_id: str = ""
    version: int = 1

    @property
    def complete(self) -> bool:
        # Organisation is the only operationally required employer field in the
        # guided save journey; capabilities, offers and relationships are optional.
        return bool(self.organisation)

    @property
    def operational_status(self) -> str:
        return "Configured" if self.organisation else "Partially configured" if any((
            self.description, self.offer_portfolio, self.capabilities, self.propositions,
            self.partners, self.competitors)) else "Not configured"

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "EmployerContext":
        list_fields = ("offer_portfolio", "capabilities", "propositions", "partners", "competitors",
                       "credentials", "constraints", "target_sectors", "excluded_offerings")
        data = {name: _normalised_list(value.get(name, ())) for name in list_fields}
        data.update(organisation=str(value.get("organisation") or ""), description=str(value.get("description") or ""),
                    authority_status=str(value.get("authority_status") or "human-supplied"))
        statuses = value.get("field_statuses") if isinstance(value.get("field_statuses"), dict) else {}
        data["field_statuses"] = {name: str(statuses.get(name) or ("human-supplied" if data.get(name) else "unresolved"))
                                  for name in ("organisation", "description", *list_fields)}
        data["context_id"] = str(value.get("context_id") or "")
        data["version"] = int(value.get("version") or 1)
        return cls(**data)


def resolve_employer_context(headers: Any) -> EmployerContext | None:
    try:
        return _resolve_employer_context(headers)
    except PermissionError:
        return None


@verified_service_read('commercial_context.view')
def _resolve_employer_context(headers: Any) -> EmployerContext | None:
    """Resolve supplier-side configuration independently of mission and Twin stores."""
    user_id = commercial_context_actor(headers)
    if not user_id:
        return None
    path = _employer_path()
    try:
        profiles = json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return None
    value = profiles.get(user_id)
    if not isinstance(value, dict) or not _profile_visible(headers, value):
        return None
    return EmployerContext.from_dict({"context_id": f"employer-context:{user_id}", **value})


@verified_service_write('commercial_context.edit')
def save_employer_context(headers: Any, value: dict[str, Any]) -> EmployerContext:
    """Atomically save explicitly supplied employer context in its own profile store."""
    user_id = commercial_context_actor(headers)
    if not user_id:
        raise PermissionError("An authenticated Flora user is required")
    context = EmployerContext.from_dict(value)
    if not context.organisation:
        raise ValueError("Employer organisation is required")
    path = _employer_path()
    try:
        profiles = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        profiles = {}
    if not isinstance(profiles, dict):
        raise ValueError("Employer Context profile store must be an object")
    authority = _profile_authority(headers, path, value, profiles.get(user_id))
    profiles[user_id] = {name: list(getattr(context, name)) for name in (
        "offer_portfolio", "capabilities", "propositions", "partners", "competitors", "credentials",
        "constraints", "target_sectors", "excluded_offerings")}
    profiles[user_id].update(organisation=context.organisation, description=context.description,
                             authority_status=context.authority_status, field_statuses=context.field_statuses,
                             context_id=context.context_id or f"employer-context:{user_id}", version=context.version)
    profiles[user_id]['workspace_id'] = authority.workspace
    _profile_audit(headers, path, authority, profiles[user_id])
    atomic_write_json(path, profiles)
    persisted = json.loads(path.read_text()).get(user_id, {})
    _profile_authority(headers, path, {}, persisted)
    if persisted != profiles[user_id]:
        raise OSError('Commercial profile write verification failed')
    return EmployerContext.from_dict(profiles[user_id])


@dataclass(frozen=True)
class ResolvedCommercialContext:
    """The single read contract consumed by all commercial-context projections."""
    commercial_mission: CommercialMission | None
    employer_context: EmployerContext | None


def resolve_commercial_context(headers: Any) -> ResolvedCommercialContext:
    try:
        return _resolve_commercial_context(headers)
    except PermissionError:
        return ResolvedCommercialContext(None, None)


@verified_service_read('commercial_context.view')
def _resolve_commercial_context(headers: Any) -> ResolvedCommercialContext:
    """Resolve both existing authorities without creating another persisted model."""
    return ResolvedCommercialContext(resolve_commercial_mission(headers), resolve_employer_context(headers))


@verified_service_write('commercial_context.edit')
def save_commercial_context(headers: Any, mission_value: dict[str, Any],
                            employer_value: dict[str, Any]) -> tuple[CommercialMission, EmployerContext]:
    """Commit both independently owned profiles as one user save journey.

    The stores remain separate authorities. If the second durable write fails,
    the first is restored and the caller receives the failing section rather
    than a false success.
    """
    user_id = commercial_context_actor(headers)
    if not user_id:
        raise PermissionError("An authenticated Flora user is required")
    versions = []
    for path, value in [(_mission_path(), mission_value), (_employer_path(), employer_value)]:
        try:
            stored = json.loads(path.read_text()).get(user_id)
        except FileNotFoundError:
            stored = None
        _profile_authority(headers, path, value, stored)
        versions.append(int(stored.get('version', 0)) if stored else 0)
    version = max(versions) + 1
    mission_payload = {**mission_value, "context_id": f"commercial-mission:{user_id}", "version": version}
    employer_payload = {**employer_value, "context_id": f"employer-context:{user_id}", "version": version}
    mission_path = _mission_path()
    before = mission_path.read_bytes() if mission_path.exists() else None
    try:
        mission = save_commercial_mission(headers, mission_payload)
    except PermissionError:
        raise
    except (ValueError, OSError) as exc:
        raise ValueError(f"Commercial Mission failed: {exc}") from exc
    try:
        employer = save_employer_context(headers, employer_payload)
    except PermissionError:
        raise
    except (ValueError, OSError) as exc:
        try:
            if before is None:
                mission_path.unlink(missing_ok=True)
            else:
                mission_path.write_bytes(before)
        except OSError as rollback_exc:
            raise ValueError(f"Employer Context failed: {exc}; Commercial Mission rollback failed: {rollback_exc}") from exc
        raise ValueError(f"Employer Context failed: {exc}; Commercial Mission was not committed") from exc
    return mission, employer

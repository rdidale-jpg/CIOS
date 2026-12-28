"""Finite public source-route catalogue; never an intelligence identity store.

Records are presentation routes derived only from repository-owned public data.
No prefix, path normalisation or private-record lookup establishes publicity.
"""
from __future__ import annotations
from dataclasses import dataclass
from functools import lru_cache
import re
from types import MappingProxyType
from urllib.parse import parse_qsl, urlsplit


@dataclass(frozen=True)
class PublicRoute:
    handler: str
    source_boundary: str
    query_keys: frozenset[str] = frozenset()


@lru_cache(maxsize=2)
def public_route_catalog(include_owner_inspection=False):
    routes = {}
    def add(paths, handler, source, keys=()):
        for path in paths:
            if path in routes:
                raise ValueError('Ambiguous public route catalogue')
            routes[path] = PublicRoute(handler, source, frozenset(keys))
    add(('/health',), 'health_response', 'Fixed service availability; no owner records')
    add(('/deployment',), 'deployment_payload', 'Allowlisted public code fingerprint only')
    add(('/', '/flora', '/flora/'), '_flora_visual_home_page', 'Finite UK public statistical presentation; authenticated account controls retain existing authority', ('market','stream','layer','selected','detail','agenda','reading'))
    add(('/design-system/assets/styles','/design-system/assets/interactions'), 'design_system_asset', 'Exact local presentation assets only; no data or authority')
    add(('/visual-v2',), 'visual_v2_economy', 'Finite UK public statistical presentation only; no private owners or canonical promotion', ('market',))
    add(('/pestle','/visual-v2/pestle'), 'visual_v2_pestle', 'UK-only existing macro source adapter; no enterprise applicability or mutation', ('market','factor'))
    add(tuple('/visual-v2/assets/'+name for name in ('styles','interactions','uk-artwork','pestle-artwork','pestle-mobile-artwork')), 'visual_v2_asset', 'Exact conceptual local assets only')
    from .visual_streams import asset_files, ASSET_BASE, EASYJET_ROUTE
    add(tuple(ASSET_BASE+n for n in asset_files()), 'visual_stream_asset', 'Exact content-addressed public artwork or presentation code only')
    add((EASYJET_ROUTE,), 'visual_enterprise', 'Finite Aviation research presentation', ('stream','detail','reading'))
    add(('/intelligence',), '_flora_intelligence_page', 'Public source discovery shell; protected owners remain filtered', ('tab',))
    add(('/digital-twins',), 'digital_twins_landing_page', 'Public source discovery shell; protected owners remain filtered')
    add(('/blueprint-import',), 'import_blueprint_entry_page', 'Public closed setup; no protected registry enumeration')
    add(('/pilot-sign-in',), 'sign_in_page', 'Fixed closed-access notice; no credential issuer')
    add(('/opportunities',), '_flora_opportunities_page', 'Repository Banking scenario pipeline', ('tab',))
    add(('/macro','/macro/evidence','/macro/spec'), 'macro_intelligence',
        'Finite repository macro research; no private stores or authority; bounded market view only',
        ('market','category','force','industry','offering','view','factor','capability','mode'))
    add(('/research',), '_flora_research_page', 'Fixed navigation; no research/import records')
    add(('/workspace/reference', '/flora/reference'), 'reference_workspace_page', 'Repository source pipeline and non-authority preference cookie', ('saved',))
    add(('/explore',), '_flora_explore_page', 'Repository Banking pipeline')
    add(('/focus',), '_flora_focus_page', 'Public scenario filtering only', ('opportunity','horizon','enterprise','participant','executive_role','hypothesis','confidence','evidence_strength','recommendation_eligibility','unknown','contradiction'))
    add(('/shape','/shape/banking','/shape/strategic-sales-brief','/shape/banking/strategic-sales-brief'), '_flora_shape_page', 'Repository Banking brief/scenario pipeline', ('opportunity','horizon'))
    add(('/governance',), '_flora_governance_page', 'Repository-source governance summary; fixed protected navigation links')
    add(('/ask',), '_flora_question_page', 'Bounded public Banking question or escaped unavailable response', ('question',))
    add(('/flora/object/BK-ENT-001','/workspace/enterprise/BK-ENT-001','/flora/lloyds'), 'increment1_workspace_page', 'Frozen repository Increment 1 fixture; no Enterprise Model store')
    add(('/flora/object/BK-ENT-001/explain',), '_flora_increment2_explain_page', 'Fixed repository semantic evaluation dataset', ('question_id',))
    add(('/flora/object/BK-ENT-001/context-package',), '_flora_increment2_context_package_page', 'Fixed repository semantic evaluation dataset')
    add(('/industries/uk-banking','/flora/banking/inspect'), 'twin_inspection_page', 'Curated repository industry inspection, not imported package inspection')
    static = {
        '':'banking_landing_page', '/':'banking_landing_page', '/portfolio':'banking_portfolio_page',
        '/banks':'banks_page', '/outlook':'industry_outlook_page', '/ai-native':'ai_native_page',
        '/ai-native/capability-model':'ai_native_capability_model_page', '/timeline':'timeline_page',
        '/pipeline':'pipeline_page', '/signals':'industry_signal_explorer_page',
        '/compare':'banking_compare_page', '/competitors':'banking_competitors_page',
    }
    for suffix, handler in static.items():
        add(('/flora/banking'+suffix,), handler, 'Repository banking_portfolio constants and public source scenarios')
    add(('/flora/banking/heatmap',), 'heatmap_page', 'Public source scenario view labels only', ('mode',))
    add(('/flora/banking/heatmap/detail',), 'heatmap_detail_page', 'Public bank/theme scenario lookup only', ('mode','theme','bank'))
    add(('/flora/banking/explorer',), 'industry_page', 'Repository BANKS public-source fixtures; conceptual ecosystem only')
    from .mundara_experience import PLACES
    from .mundara_views import ART_ROUTES
    from .mundara_commercial import GROWTH, OPPORTUNITIES
    from .mundara_warm import EDITION, PROFILE
    add((path for path in PLACES if path != '/mundara/uk'), 'mundara_journey', 'Approved public Source-backed intelligence', ('view','topic','back'))
    add(('/mundara/uk',), 'mundara_journey', 'Public UK perspectives and industry coverage', ('view','topic','back','find','domain','coverage'))
    add(('/mundara/scenarios',), 'mundara_workbench', 'Public evidence-backed sensitivity with fixed assumptions', ('cost','context','back'))
    add((OPPORTUNITIES, GROWTH), 'mundara_commercial', 'Public research and protected workspace links only', ('tab', 'industry', 'record'))
    add((EDITION,), 'mundara_editorial', 'Dated, eligible public Source records only', ('period','story','industry'))
    add((PROFILE,), 'mundara_workbench', 'Profile presentation with separate commercial authority', ('section',))
    add(('/mundara/how-mundara-knows',), 'mundara_atlas_method', 'Public explanation of existing evidence and analysis owners')
    add(('/mundara/membership',), 'mundara_membership', 'Fixed public membership proposal only; no identity, billing, entitlement or records')
    add(('/mundara/compare',), 'mundara_atlas_compare', 'Public eligible reading comparison only', ('left','right'))
    add(ART_ROUTES, 'mundara_artwork', 'Exact repository-owned artwork')
    add(('/industries','/enterprises'), 'unified_catalogue', 'Repository-owned public research navigation only')
    technology_reading_paths = ('','/district','/participants','/enterprise','/operating-model')
    for suffix in (*technology_reading_paths, '/pipeline', '/opportunity'):
        keys = ('selected','district','scope','record','detail','area','macro','enterprise','sort','direction','search')
        if suffix in technology_reading_paths:
            keys += ('reading',)
        add(('/industries/technology/experience'+suffix,), 'technology_owner_experience',
            'Public presentation research and browser-tab-only synthetic sales examples; no live stores', keys)
    add(tuple('/industries/technology/experience/assets/'+name for name in ('artwork','styles','interactions')),
        'technology_experience_asset', 'Exact repository-owned artwork, styles and interaction code')
    add(('/industries/technology',), 'technology_research', 'Hash-pinned recovered Page research only; no canonical or private stores', ('lens','segment','relationship','theme'))
    add(('/industries/technology/providers',), 'technology_directory', 'Unbound provider research views; no Enterprise Model creation', ('provider','segment'))
    add(('/industries/technology/models',), 'technology_reference_models', 'Hypothetical reference archetypes with attributed draft overlays', ('model',))
    add(('/industries/technology/timeline','/industries/technology/evidence','/industries/technology/handoff'), 'technology_handoff', 'Finite Page research and pure candidate mapping; no import execution or promotion')
    add(('/enterprises/lloyds/understanding','/enterprises/easyjet/understanding'), 'enterprise_understanding', 'Finite read-only public candidate evidence/review files; no canonical/private stores')
    add(('/enterprises/lloyds/research-diagnostic','/enterprises/easyjet/research-diagnostic'), 'research_diagnostic', 'Read-only finite public research assessment overlay; no protected stores')
    add(('/industries/banking',), 'unified_industry', 'Existing public research overlay; no owner records', ('lens','stream','market','layer','selected','detail','agenda','reading'))
    add(('/industries/aviation',), 'unified_industry', 'Existing public research overlay; no owner records', ('lens',))
    add(('/industries/banking/visual-specs','/industries/aviation/visual-specs'), 'visual_specs', 'Deterministic visual output of existing public research only')
    from .banking_portfolio import BANKS as public_banks
    add(tuple('/enterprises/'+slug for slug in (*public_banks,'easyjet') if slug!='lloyds'), 'unified_enterprise', 'Finite public bank references; not Enterprise Model lookup', ('lens',))
    add(('/enterprises/lloyds',), 'visual_enterprise', 'Existing public Lloyds research reference, never a private Enterprise Model lookup', ('lens','stream','market','layer','selected','detail','agenda','reading','focus','subject'))
    add(('/enterprises/lloyds/legacy',), 'lloyds_legacy', 'Historical public presentation, same Source guards; no private lookup', ('lens','stream','market','layer','selected','detail','agenda','reading'))
    add(('/enterprises/lloyds/preview',), 'living_enterprise_preview',
        'Experimental read-only view of the same eligible public Lloyds research; no private model or financial-run lookup', ('stream','focus','subject'))
    add(('/enterprises/lloyds/preview/assets/styles','/enterprises/lloyds/preview/assets/interactions'),
        'living_enterprise_preview_asset', 'Exact local presentation assets; no intelligence snapshot or authority')
    add(('/enterprises/lloyds/preview/gold',), 'lloyds_gold',
        'Optional public Lloyds composition over existing live Source guards; no private lookup', ('stream','focus','subject','detail'))
    add(('/enterprises/lloyds/preview/gold/assets/styles',), 'lloyds_gold_asset',
        'Exact local stylesheet; no intelligence data or export')
    from .research_intelligence.model import load_assessment
    research=load_assessment()
    add(('/flora/banking/research',), 'research_industry_page', 'Existing public repository research with explicit primary-verification gaps', ('lens',))
    add(('/flora/banking/research/lloyds','/flora/banking/research/opportunities',
         '/flora/banking/research/sources','/flora/banking/research/gaps'),
        'research_page', 'Public research overlay only; no private model, Evidence or sales-record lookup')
    for item in research['claims']:
        add(('/flora/banking/research/evidence/'+item['id'],), 'research_evidence_page', 'Exact repository quote and cited public-source metadata; not canonical Evidence')
    for item in research['candidates']:
        add(('/flora/banking/research/candidates/'+item['id'],), 'research_candidate_page', 'Exact curated research candidate; saving requires existing verified pipeline authority')
    for identifier in [*research['assets'],*(item['id'] for key in ('frameworks','capabilities','programmes','suppliers') for item in research[key])]:
        add(('/flora/banking/research/nodes/'+identifier,), 'research_node_page', 'Exact public research relationship node; no imported/package/Canvas record selection')
    add(('/flora/industries',), 'industry_twin_catalogue', 'Finite repository research catalogue; no protected records')
    from .research_intelligence.registry import DOMAINS
    for domain, (_, slug, root) in DOMAINS.items():
        if domain == 'banking':
            continue  # Existing Banking presentation and finite routes stay compatible.
        overlay=load_assessment(domain)
        add((root,), 'industry_twin', 'Registered public candidate intelligence only', ('lens',))
        add(tuple(root+suffix for suffix in ('/'+slug,'/opportunities','/sources','/gaps')),
            'research_twin', 'Repository research; never private Canvas, Evidence or pipeline stores')
        for key, prefix in (('claims','evidence'),('candidates','candidates')):
            add(tuple(root+'/'+prefix+'/'+r['id'] for r in overlay[key]), 'research_detail', 'Exact public repository identity')
        identifiers=[*overlay['assets'],*(r['id'] for k in ('frameworks','capabilities','programmes','suppliers') for r in overlay[k])]
        add(tuple(root+'/nodes/'+i for i in identifiers), 'research_node', 'Exact public graph node only')
    from .banking_portfolio import BANKS
    suffixes = {'':'banking_bank_page','/briefing':'banking_bank_page','/evidence':'banking_evidence_page',
                '/financial-performance':'financial_history_page','/market-analyst-view':'market_reaction_page',
                '/market-reaction':'market_reaction_page','/analyst-history':'analyst_history_page',
                '/event-timeline':'enterprise_event_timeline_page','/research-backlog':'research_backlog_page'}
    for slug, bank in BANKS.items():
        add((f'/flora/banking/explorer/{slug}/opportunities',), 'discovery_page',
            'Existing public bank scenario hypotheses; no private pipeline records', ('theme',))
        for source in bank.opportunities:
            add((f'/flora/banking/explorer/{slug}/opportunities/{source.id}',), 'opportunity_page',
                'Exact public hypothesis belonging to this bank; private capture requires verified authority')
        add((f'/flora/banking/explorer/{slug}', f'/flora/banking/explorer/{slug}/insights'),
            'enterprise_page', 'Exact public BANKS fixture; no private Canvas or canonical Evidence resolution')
        for suffix, handler in suffixes.items():
            add((f'/flora/banking/{slug}{suffix}',), handler, 'Exact public bank slug in repository BANKS; no private Enterprise lookup')
        for opportunity in bank.opportunities:
            add((f'/flora/banking/{slug}/opportunity/{opportunity.id}',), 'banking_opportunity_page', 'Exact opportunity belonging to this public bank scenario')
    from .enterprise_intelligence.pipeline import OBS, MECH, ASSETS
    for identifier in frozenset((*OBS,*MECH,*ASSETS,'BRH-003')):
        add(('/evidence/'+identifier,), '_flora_evidence_detail_page', 'Exact repository retrieval ID; never canonical Evidence repository')
    from .enterprise_intelligence.explain import explain_lloyds_changes
    for change in explain_lloyds_changes().changes:
        add(('/flora/object/BK-ENT-001/lineage/'+change.change_id,), '_flora_increment2_lineage_page', 'Exact fixed-dataset claim; no arbitrary lineage lookup')
    if include_owner_inspection:
        for path in ('/industries/banking','/enterprises/lloyds'):
            row=routes[path]
            routes[path]=PublicRoute(row.handler,row.source_boundary,row.query_keys|{'analysis'})
    if not include_owner_inspection:
        routes={path:row for path,row in routes.items() if not owner_inspection_path(path)}
        for path in ('/industries/banking','/enterprises/lloyds'):
            row=routes[path]
            routes[path]=PublicRoute(row.handler,row.source_boundary,row.query_keys-{'lens','analysis'})
    return MappingProxyType(routes)


def public_read_path(path: str) -> bool:
    if type(path) is not str or not re.fullmatch(r'/[A-Za-z0-9/_-]*',path):
        return False
    if '//' in path:
        return False
    return path in public_route_catalog()


def owner_inspection_path(path):
    """Existing finite repository inspection views, not a new data/ACL owner."""
    return (path=='/flora/banking/research' or path.startswith('/flora/banking/research/')
            or path in {'/industries/banking/visual-specs','/enterprises/lloyds/understanding',
                        '/enterprises/lloyds/research-diagnostic','/flora/banking/lloyds/research-backlog'})


def owner_inspection_request_target(target):
    if not _request_target(target,public_route_catalog(True)):return False
    parts=urlsplit(target)
    if 'reading' in dict(parse_qsl(parts.query)):return False
    return owner_inspection_path(parts.path) or (parts.path in {'/industries/banking','/enterprises/lloyds'} and 'lens' in dict(parse_qsl(parts.query)))


def public_request_target(target: str) -> bool:
    return _request_target(target,public_route_catalog())


def _request_target(target, catalog):
    if type(target) is not str or len(target)>4096 or not target.startswith('/') or target.startswith('//'):
        return False
    if any(ord(c)<32 or ord(c)==127 for c in target):
        return False
    try:
        parts=urlsplit(target)
        if parts.scheme or parts.netloc or parts.fragment or parts.path not in catalog or not re.fullmatch(r'/[A-Za-z0-9/_-]*',parts.path) or '//'in parts.path:
            return False
        if re.search(r'%(?![0-9A-Fa-f]{2})',parts.query):
            return False
        pairs=parse_qsl(parts.query,keep_blank_values=True,strict_parsing=True,encoding='utf-8',errors='strict',max_num_fields=16)
        policy=catalog[parts.path]
        keys=[k for k,v in pairs]
        if len(keys)!=len(set(keys)) or any(k not in policy.query_keys or len(v)>1024 or any(ord(c)<32 or ord(c)==127 for c in v) for k,v in pairs):
            return False
        if policy.handler.startswith('mundara_'):
            from . import mundara_experience as experience, mundara_warm as warm
            selection = dict(pairs)
            view = selection.get('view', 'landscape')
            if policy.handler == 'mundara_journey':
                if view not in experience.PERSPECTIVES or not experience.valid_topic(parts.path, view, selection.get('topic')):
                    return False
                if 'back' in selection and (view != 'tools' or not experience.valid_back(parts.path,selection['back'])):
                    return False
                if {'find','domain','coverage'} & selection.keys():
                    return view == 'landscape' and selection.get('topic') in {None,'industries'} and warm.valid_gallery(selection)
            if parts.path == '/mundara/scenarios':
                if (selection.get('cost','1') not in experience.COST_SHOCKS
                        or selection.get('context',experience.ROOT) not in experience.PLACES
                        or not experience.valid_back(selection.get('context',experience.ROOT),selection.get('back','landscape'))):
                    return False
            if parts.path == warm.PROFILE:
                from .mundara_profile import SECTIONS
                if selection.get('section') not in (None, *SECTIONS):
                    return False
            if parts.path == warm.EDITION:
                if selection.get('period','weekly') not in warm.EDITIONS or selection.get('story') not in (None,*warm.STORY_IDS):
                    return False
                if 'industry' in selection and (selection['industry'] not in warm.GALLERY_TARGETS
                        or selection.get('period','weekly') != 'weekly' or 'story' in selection):
                    return False
            if policy.handler == 'mundara_atlas_compare':
                if selection and (set(selection) != {'left','right'} or any(
                        path not in experience.PLACES or not experience.PLACES[path].enterprise for path in selection.values())):
                    return False
            if policy.handler == 'mundara_commercial':
                from .mundara_commercial import valid_selection
                return valid_selection(selection)
        if any(k=='reading' and v not in {'facts','insight'} for k,v in pairs):
            return False
        if parts.path.endswith('/explain') and any(k=='question_id' and v!='Q-LBG-CHANGE-EXPLAIN-001' for k,v in pairs):
            return False
        return True
    except (ValueError,UnicodeError):
        return False

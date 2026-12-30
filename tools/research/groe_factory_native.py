"""All-six-industry native quality smoke and change comparison.

The Lloyds/easyJet accepted design contract remains authoritative. Other routes
are checked against their actual existing native shells, not pronounced equal
to those benchmarks. No baseline regeneration or research HTML.
"""
from cios.applications.flora import mundara_experience as e, mundara_p5 as p5
from . import groe_native_quality as quality

SUBJECTS = {
    "banking": (e.BANKING, p5.LLOYDS),
    "aviation": (e.AVIATION, p5.EASYJET),
    "government": (e.connected.GOV, e.connected.DEFRA),
    "energy": (e.ENERGY, e.GRID),
    "technology": (e.connected.TECH, e.connected.ARM),
    "telecommunications": (e.TELECOM, e.connected.BT),
}
ROUTES = {s: tuple(p5.url(p, v) for p in paths for v in ("landscape", "inside", "forces"))
          for s, paths in SUBJECTS.items()}


def capture(read_page, read_art, sectors=tuple(SUBJECTS)):
    """Caller provides native HTTP reads from an isolated candidate or base."""
    results = {}
    for sector in sectors:
        for route in ROUTES[sector]:
            try:
                raw = read_page(route)
                structure = quality.structure(raw)
                assets = {}
                for asset in {x[0] for x in structure["art"]}:
                    data = read_art(asset)
                    if not isinstance(data, bytes) or not data:
                        raise ValueError("Missing artwork")
                    assets[asset] = quality.digest(data)
                results[route] = {"structure": structure, "art": assets, "status": "native_structure_present"}
            except (ValueError, OSError, KeyError, TypeError, AttributeError):
                results[route] = {"status": "HOLD", "reason": "native_structure_or_art_unavailable"}
    return results


def compare(before, after, sectors=tuple(SUBJECTS)):
    required = {route for s in sectors for route in ROUTES[s]}
    result = {}
    for route in sorted(required):
        a, b = before.get(route), after.get(route)
        result[route] = "UNCHANGED_STRUCTURE" if a is not None and a == b and a.get("status") == "native_structure_present" else "HOLD"
    return {"routes": result, "status": "HOLD" if "HOLD" in result.values() else "UNCHANGED_STRUCTURE",
            "authority": "comparative smoke only; not benchmark approval or publication"}


def affected_sectors(confirmed_owned_routes):
    """Only a confirmed existing owner readback may be supplied by the operator.

    This is a coalesced review plan, not a subscription to untrusted Dot events,
    a calculation, or a writer. Unknown routes are held, not fuzzy matched.
    """
    from cios.applications.flora import mundara_experience as exp
    selected, unknown = set(), []
    for route in dict.fromkeys(confirmed_owned_routes):
        if route not in exp.PLACES:
            unknown.append(route)
            continue
        for sector, (industry, _) in SUBJECTS.items():
            if route == industry or exp.PLACES[route].parent == industry:
                selected.add(sector)
                break
        else:
            unknown.append(route)
    return {"sectors": tuple(s for s in SUBJECTS if s in selected),
            "held_routes": tuple(unknown)}

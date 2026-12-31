"""Reusable independent original-data verification, separate from admission.

Rules are approved semantic bindings supplied by the trusted review operator,
never constructed from a Dot payload. This module intentionally has no signer,
network fetcher, private scope lookup, or canonical writer.
"""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import csv
import hashlib
import io
import json
import re

from .groe_factory_inventory import canonical_digest, Group

MAX_ORIGINAL = 16 * 1024 * 1024


class ReviewHold(ValueError):
    pass


@dataclass(frozen=True)
class Rule:
    # The operator explicitly binds these semantics and selectors to the whole
    # group. Context selectors check subject, period, scope, basis and unit.
    field: str
    subject: str
    scope: str
    period: str
    basis: str
    unit: str
    kind: str  # decimal or exact label (not a free-text analysis)
    source: tuple
    format: str
    selector: tuple
    context: tuple  # tuple of (selector, literal)
    candidate_pointer: tuple


@dataclass(frozen=True)
class Plan:
    group_digest: str
    group_id: str
    semantic_review_ref: str
    rules: tuple
    # Explicit complete-group assertion from the independent reviewer, not a
    # researcher flag. Must be pinned together with the rule set.
    complete_claim_set: tuple


def require(ok):
    if not ok:
        raise ReviewHold("Whole-group independent review held")


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result)
        result[key] = value
    return result


def pointer(obj, selector):
    for key in selector:
        if isinstance(obj, dict) and isinstance(key, str):
            obj = obj[key]
        elif isinstance(obj, list) and type(key) is int and 0 <= key < len(obj):
            obj = obj[key]
        else:
            raise ReviewHold("Unsupported source selector")
    return obj


def source_select(raw, fmt, selector):
    if fmt == "json":
        return pointer(json.loads(raw, object_pairs_hook=unique_keys, parse_float=Decimal), selector)
    if fmt == "csv":
        # Exact row selection by unique key, not arbitrary row order.
        require(len(selector) == 3)
        key, value, column = selector
        reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
        require(reader.fieldnames and len(set(reader.fieldnames)) == len(reader.fieldnames))
        rows = [r for r in reader if r.get(key) == value]
        require(len(rows) == 1 and None not in rows[0])
        return rows[0][column]
    if fmt == "html":
        from . import groe_factory_html
        return groe_factory_html.select(raw, selector)
    if fmt == "pdf":
        # Bounded exact text rows; no OCR guess, semantic regex, arbitrary
        # code or researcher-supplied selector. One label, unique row.
        import fitz
        require(len(selector) == 3 and raw.startswith(b"%PDF"))
        page, label, column = selector
        require(type(page) is int and type(column) is int and column >= 0 and isinstance(label, str) and label)
        with fitz.open(stream=raw, filetype="pdf") as doc:
            require(1 <= page <= doc.page_count)
            lines = doc[page - 1].get_text(sort=True).splitlines()
        matching = [re.split(r"\s{2,}", s.strip()) for s in lines]
        matching = [r for r in matching if r[0] == label]
        require(len(matching) == 1 and column < len(matching[0]))
        return matching[0][column]
    raise ReviewHold("Unsupported original format")


def normal(value, kind):
    if kind == "decimal":
        require(type(value) in (str, int, Decimal, float))
        s = str(value)
        # No unit/scale conversion or implicit currency from the source.
        require(bool(re.fullmatch(r"-?(?:\d+|\d{1,3}(?:,\d{3})+)(?:\.\d+)?", s)))
        number = Decimal(s.replace(",", ""))
        require(number.is_finite())
        return number
    require(kind == "label" and isinstance(value, str) and 0 < len(value) <= 256)
    return value


def candidate_axes_match(row,selectors,rule,source_label,raw_axes=None):
    """Exact raw values and independently source-verified aliases only.

    A legacy field label may be the independently reviewed source label.
    A different period label must itself be present in the verified original
    context, alongside the canonical period. Scope, basis and unit must
    match exactly.
    Neither candidate wording nor equality of value establishes mapping.
    """
    expected=(rule.field,rule.scope,rule.period,rule.basis,rule.unit)
    require(len(selectors)==5)
    actual=tuple(pointer(row,p) for p in selectors)
    if raw_axes is None:
        require(actual==expected)
        return
    require(type(raw_axes) is tuple and len(raw_axes)==5 and actual==raw_axes
            and all(isinstance(x,str) and x for x in raw_axes))
    original_context={v for _,v in rule.context}
    for i,(raw,canonical) in enumerate(zip(raw_axes,expected)):
        if raw==canonical:continue
        require((i==0 and raw==source_label) or (raw in original_context and i==2))


def verify(group, row, plan, read_original):
    """Return only receipt identity/count; no archive or source authority."""
    try:
        require(type(group) is Group and group.lane == "independent_review" and type(plan) is Plan
                and group.digest == canonical_digest(row) == plan.group_digest
                and group.id == plan.group_id and bool(plan.semantic_review_ref)
                and 0 < len(plan.rules) <= 40)
        require(all(type(r) is Rule for r in plan.rules))
        pointers = [r.candidate_pointer for r in plan.rules]
        require(len(set(pointers)) == len(pointers) and set(pointers) == set(plan.complete_claim_set)
                and len(plan.complete_claim_set) == len(pointers))
        require({r.source for r in plan.rules} == set(group.pairs))
        originals = {}
        for rule in plan.rules:
            require(all(isinstance(a, str) and a.strip() for a in
                        (rule.field, rule.subject, rule.scope, rule.period, rule.basis, rule.unit)))
            require(len(rule.context) >= 1)
            # Require explicit source-side evidence of each semantic axis, not
            # a bare number that happens to equal the candidate.
            context_values = {expected for _, expected in rule.context}
            require({rule.subject, rule.scope, rule.period, rule.basis, rule.unit} <= context_values)
            if rule.source not in originals:
                raw = read_original(*rule.source)
                require(type(raw) is bytes and 0 < len(raw) <= MAX_ORIGINAL
                        and hashlib.sha256(raw).hexdigest() == rule.source[1])
                originals[rule.source] = raw
            raw = originals[rule.source]
            for selector, expected in rule.context:
                require(source_select(raw, rule.format, selector) == expected)
            observed = normal(source_select(raw, rule.format, rule.selector), rule.kind)
            expected = normal(pointer(row, rule.candidate_pointer), rule.kind)
            require(observed == expected)
        return {"status": "independently_matched_exact_fields", "group_digest": group.digest,
                "semantic_review_ref": plan.semantic_review_ref, "matched_fields": len(plan.rules),
                "authority": "review evidence only; not Source rights or admission"}
    except (KeyError, IndexError, TypeError, ValueError, OSError, InvalidOperation, RuntimeError):
        raise ReviewHold("Whole-group independent review held") from None

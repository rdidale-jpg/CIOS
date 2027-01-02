"""Reusable independent original-data verification, separate from admission.

Rules are approved semantic bindings supplied by the trusted review operator,
never constructed from a Dot payload. This module intentionally has no signer,
network fetcher, private scope lookup, or canonical writer.
"""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, localcontext
import csv
import hashlib
import io
import json
import re

from .groe_factory_inventory import canonical_digest, Group

MAX_ORIGINAL = 16 * 1024 * 1024
MAX_PDF_ORIGINAL = 32 * 1024 * 1024

def original_size_allowed(raw, fmt):
    # Only original PDFs may use the larger bounded envelope. No change to
    # the byte/digest gate or compressed spreadsheet/HTML/JSON/CSV budgets.
    if type(raw) is not bytes or not raw:
        return False
    limit = MAX_PDF_ORIGINAL if fmt == "pdf" and raw.startswith(b"%PDF") else MAX_ORIGINAL
    return len(raw) <= limit


class ReviewHold(ValueError):
    pass


# Finite exact unit spellings; no FX, inferred symbols, rounding or formulas.
MONEY_UNITS = {
    **{c: (c, 0) for c in ("GBP", "USD", "EUR")},
    **{f"{c} thousand": (c, 3) for c in ("GBP", "USD", "EUR")},
    **{f"{c} {u}": (c, 6) for c in ("GBP", "USD", "EUR") for u in ("m", "million")},
    **{f"{c} {u}": (c, 9) for c in ("GBP", "USD", "EUR") for u in ("bn", "billion")},
    **{f"{c}m": (c, 6) for c in ("GBP", "USD", "EUR")},
    **{f"{c}bn": (c, 9) for c in ("GBP", "USD", "EUR")},
    "£": ("GBP", 0), "£000": ("GBP", 3), "£ 000": ("GBP", 3), "£m": ("GBP", 6), "£ million": ("GBP", 6), "£million": ("GBP", 6), "£ millions": ("GBP", 6), "£bn": ("GBP", 9),
    "US$000": ("USD", 3), "US$m": ("USD", 6), "US$bn": ("USD", 9),
    "€000": ("EUR", 3), "€m": ("EUR", 6), "€bn": ("EUR", 9),
}


@dataclass(frozen=True)
class MoneyNormalization:
    """Independent exact aliases, not an inference from a researcher row.

    Source context labels are in order issuer, measure, scope, period, basis,
    unit. Each must be checked against the exact original revision. Candidate
    axes are the five original row strings. The independent reviewer establishes
    the mapping to canonical semantics; code checks the mapping, not entailment.
    """
    candidate_axes: tuple
    source_axes: tuple
    source_sign: str
    source_encoding: str = 'scalar'


@dataclass(frozen=True)
class StructuredNormalization:
    """Exact independently reviewed nonmonetary source/candidate aliases.

    No percentage↔fraction, FTE↔people, annual-rate↔amount or scaled-count
    conversion. Preserve the published precision and denominator.
    """
    candidate_axes: tuple
    source_axes: tuple
    source_encoding: str = "scalar"


# Only exact aliases for the same unit. Semantic mapping separately requires
# the independently reviewed original field, subject, period, basis and scope.
STRUCTURED_ALIASES = {
    "percent": frozenset({"percent", "%", "per cent", "percentage", "percent of assessment score", "% of assessment score"}),
    "FTE": frozenset({"FTE", "full-time equivalent", "full-time equivalents", "whole-time equivalent persons"}),
    "people": frozenset({"people", "persons"}),
    "million calls": frozenset({"million calls", "calls (million)", "calls (millions)"}),
    "seconds": frozenset({"seconds", "sec", "secs"}),
    "months": frozenset({"months", "month"}),
    "quarters": frozenset({"quarters", "quarter"}),
    "calendar days": frozenset({"calendar days", "calendar day"}),
    "working days": frozenset({"working days", "working day"}),
    "bodies": frozenset({"bodies", "public bodies"}),
    "sites": frozenset({"sites", "public sites"}),
}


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
    money: MoneyNormalization | None = None
    structured: StructuredNormalization | None = None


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
    if fmt == "ods":
        from . import groe_factory_ods
        return groe_factory_ods.select(raw, selector)
    if fmt == "html":
        from . import groe_factory_html
        return groe_factory_html.select(raw, selector)
    if fmt == "pdf":
        # Bounded exact text rows; no OCR guess, semantic regex, arbitrary
        # code or researcher-supplied selector. One label, unique row.
        import fitz
        require(raw.startswith(b"%PDF"))
        if (len(selector) == 6 and selector[0] == "box") or (len(selector) == 10 and selector[0] == "two_boxes"):
            # Independently reviewed exact page rectangle in tenth-points.
            # No OCR, fuzzy label, nearest-cell inference or partial words.
            _, page, *coords = selector
            require(type(page) is int and all(type(x) is int and 0 <= x <= 100000 for x in coords))
            with fitz.open(stream=raw, filetype="pdf") as doc:
                require(1 <= page <= doc.page_count)
                p = doc[page - 1]
                rects = [fitz.Rect(*(x / 10 for x in coords[i:i+4])) for i in range(0,len(coords),4)]
                require(all(not rect.is_empty and p.rect.contains(rect) and p.rotation == 0 for rect in rects))
                require(len(rects)==1 or not rects[0].intersects(rects[1]))
                page_words=p.get_text("words", sort=True)
                fragments=[]
                for rect in rects:
                    words=[]
                    for word in page_words:
                        area=fitz.Rect(word[:4])
                        # Use complete horizontal words and vertical centres;
                        # source selectors cannot crop text or guess columns.
                        middle=(area.y0+area.y1)/2
                        if rect.y0 <= middle < rect.y1 and area.x0 < rect.x1 and area.x1 > rect.x0:
                            require(rect.x0 <= area.x0 and area.x1 <= rect.x1)
                            words.append(word[4])
                    require(bool(words))
                    fragments.append(" ".join(words))
                result=" ".join(fragments)
                require(0<len(result)<=300)
                return result
        require(len(selector) == 3)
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



def require_money(rule):
    m = rule.money
    require(rule.structured is None and type(m) is MoneyNormalization and rule.kind == "decimal"
            and type(m.candidate_axes) is tuple and len(m.candidate_axes) == 5
            and type(m.source_axes) is tuple and len(m.source_axes) == 6
            and all(isinstance(x, str) and 0 < len(x) <= 300 for x in (*m.candidate_axes, *m.source_axes)))
    # Canonical monetary transport is always in millions. All three unit
    # declarations must be the same currency and independently pinned.
    canonical = MONEY_UNITS.get(rule.unit)
    candidate = MONEY_UNITS.get(m.candidate_axes[4])
    source = MONEY_UNITS.get(m.source_axes[5])
    require(canonical is not None and canonical[1] == 6 and candidate is not None
            and source is not None and canonical[0] == candidate[0] == source[0])
    context={value for _, value in rule.context}
    if m.source_encoding=="gbp_prefix":
        # The exact original amount must carry its own currency sign. No
        # inference from candidate currency or a neighbouring unlabelled row.
        require(m.source_axes[5]=="£" and set(m.source_axes[:5])<=context)
    else:
        require(m.source_encoding=="scalar" and set(m.source_axes)<=context)
    require(m.source_sign in ("signed", "credit_to_income_magnitude"))
    if m.source_sign == "credit_to_income_magnitude":
        # A negative ledger credit is not always positive income. Only an
        # explicitly reviewed income-magnitude basis is eligible.
        require((rule.field == "income" or rule.field.endswith("_income"))
                and rule.basis.endswith("; income magnitude"))
    return candidate[1], source[1]


def _scale_million(value, exponent):
    require(type(value) is Decimal and len(value.as_tuple().digits) <= 60 and abs(value.adjusted()) <= 60)
    with localcontext() as ctx:
        ctx.prec = 100
        return value.scaleb(exponent - 6).normalize() if value else Decimal(0)


def require_structured(rule):
    from cios.applications.flora.memory import structured_facts as vocabulary
    m = rule.structured
    require(rule.money is None and type(m) is StructuredNormalization
            and type(m.candidate_axes) is tuple and len(m.candidate_axes) == 5
            and type(m.source_axes) is tuple and len(m.source_axes) == 6
            and all(isinstance(x, str) and 0 < len(x) <= 300 for x in (*m.candidate_axes, *m.source_axes))
            and rule.field in vocabulary.PREDICATES
            and vocabulary.PREDICATES[rule.field][1:] == (rule.kind, rule.unit)
            and vocabulary.allowed_axis((rule.scope,rule.field,rule.basis,"actual",rule.unit),vocabulary.POLICY))
    aliases = STRUCTURED_ALIASES.get(rule.unit, frozenset({rule.unit}))
    require(m.candidate_axes[4] in aliases)
    if m.source_encoding=="scalar":
        if rule.unit=="million calls" and m.source_axes[5]=="million":
            require(bool({"calls","calls,","blocked calls"} & {v for _,v in rule.context}))
        else:
            require(m.source_axes[5] in aliases)
    elif m.source_encoding=="decimal_comma_percent":
        require(rule.unit=="percent" and rule.kind=="decimal" and m.source_axes[5]=="%")
    elif m.source_encoding=="duration_minutes_seconds":
        require(rule.field=="average_call_answer_wait" and rule.unit=="seconds"
                and m.source_axes[5]=="minutes" and "seconds" in {v for _,v in rule.context})
    elif m.source_encoding=="monthly_interval":
        require(rule.field=="regulatory_reporting_interval" and rule.unit=="months"
                and m.source_axes[5]=="monthly")
    else:
        raise ReviewHold("Unsupported structured source encoding")
    context={value for _,value in rule.context}
    require((set(m.source_axes[:5]) if m.source_encoding=="decimal_comma_percent" else set(m.source_axes))<=context)
    # No target/forecast/approximation/lower-bound claim enters as an actual.
    # This is conservative lexical rejection in addition to the independent
    # whole-row semantic review, not a classifier proving factual status.
    bad = r"\b(?:forecast|projected|estimated|estimate|proposed|target|approximate(?:ly)?|lower bound|upper bound)\b"
    require(not any(re.search(bad, value, re.I) for value in (*m.candidate_axes, *m.source_axes, rule.basis)))


def structured_amount(value, rule, *, original=False):
    require_structured(rule)
    if original and rule.structured.source_encoding=="decimal_comma_percent":
        match=re.fullmatch(r"(0|[1-9][0-9]{0,2})(?:,([0-9]+))?%",str(value))
        require(match is not None)
        out=Decimal(match[1]+("."+match[2] if match[2] else ""))
        require(0<=out<=100)
        return out
    if original and rule.structured.source_encoding=="duration_minutes_seconds":
        match=re.fullmatch(r"(0|[1-9][0-9]{0,4}) minutes? (0|[1-9][0-9]?) seconds?",str(value))
        require(match is not None and int(match[2])<60)
        return Decimal(int(match[1])*60+int(match[2]))
    if original and rule.structured.source_encoding=="monthly_interval":
        require(value=="monthly")
        return Decimal(1)
    if rule.kind == "decimal" and rule.unit == "percent" and isinstance(value, str) and value.endswith("%"):
        value = value[:-1]
    return normal(value, rule.kind)


def structured_locator(locator, rule):
    if rule.structured is None:
        return locator
    require_structured(rule)
    return (f"{locator}; source unit {rule.structured.source_axes[5]}; candidate unit {rule.structured.candidate_axes[4]}"
            + (f"; encoding {rule.structured.source_encoding}" if rule.structured.source_encoding!="scalar" else ""))



def candidate_amount(row, rule):
    if rule.structured is not None:
        return structured_amount(pointer(row, rule.candidate_pointer), rule)
    amount = normal(pointer(row, rule.candidate_pointer), rule.kind)
    if rule.money is None:
        return amount
    exponent, _ = require_money(rule)
    return _scale_million(amount, exponent)


def original_amount(value, rule):
    if rule.structured is not None:
        return structured_amount(value, rule,original=True)
    if rule.money is None:
        return normal(value, rule.kind)
    _, exponent = require_money(rule)
    if rule.money.source_encoding=="gbp_prefix":
        require(isinstance(value,str) and value.startswith("£"))
        value=value[1:]
    # Accounting parentheses are a minus sign, never an absolute-value rule.
    if isinstance(value, str) and value.startswith("(") and value.endswith(")"):
        require(not value[1:-1].startswith("-"))
        value = "-" + value[1:-1]
    amount = normal(value, "decimal")
    if rule.money.source_sign == "credit_to_income_magnitude":
        require(amount < 0)
        amount = amount.copy_negate()
    return _scale_million(amount, exponent)


def money_locator(locator, rule):
    if rule.money is None:
        return locator
    require_money(rule)
    # Preserve the original unit/sign alongside the immutable original and
    # exact locator without changing the protected Evidence schema.
    return (f"{locator}; source unit {rule.money.source_axes[5]}; "
            f"candidate unit {rule.money.candidate_axes[4]}; sign {rule.money.source_sign}"
            + (f"; encoding {rule.money.source_encoding}" if rule.money.source_encoding!="scalar" else ""))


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
    if rule.structured is not None:
        require_structured(rule)
        require(raw_axes == rule.structured.candidate_axes == actual
                and source_label == rule.structured.source_axes[1])
        return
    if rule.money is not None:
        require_money(rule)
        require(raw_axes == rule.money.candidate_axes == actual
                and source_label == rule.money.source_axes[1])
        return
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
        selections = {}
        for rule in plan.rules:
            require(all(isinstance(a, str) and a.strip() for a in
                        (rule.field, rule.subject, rule.scope, rule.period, rule.basis, rule.unit)))
            require(len(rule.context) >= 1)
            # Require explicit source-side evidence of each semantic axis, not
            # a bare number that happens to equal the candidate.
            context_values = {expected for _, expected in rule.context}
            if rule.structured is not None:
                require_structured(rule)
            elif rule.money is not None:
                require_money(rule)
            else:
                require({rule.subject, rule.scope, rule.period, rule.basis, rule.unit} <= context_values)
            if rule.source not in originals:
                raw = read_original(*rule.source)
                require(original_size_allowed(raw, rule.format)
                        and hashlib.sha256(raw).hexdigest() == rule.source[1])
                originals[rule.source] = raw
            raw = originals[rule.source]
            require(original_size_allowed(raw, rule.format))
            def select(selector):
                key = (rule.source, rule.format, selector)
                if key not in selections:
                    selections[key] = source_select(raw, rule.format, selector)
                return selections[key]
            for selector, expected in rule.context:
                require(select(selector) == expected)
            observed = original_amount(select(rule.selector), rule)
            expected = candidate_amount(row, rule)
            require(observed == expected)
        return {"status": "independently_matched_exact_fields", "group_digest": group.digest,
                "semantic_review_ref": plan.semantic_review_ref, "matched_fields": len(plan.rules),
                "authority": "review evidence only; not Source rights or admission"}
    except (KeyError, IndexError, TypeError, ValueError, OSError, InvalidOperation, RuntimeError):
        raise ReviewHold("Whole-group independent review held") from None

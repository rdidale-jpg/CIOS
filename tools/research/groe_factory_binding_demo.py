"""Generate the owner assurance demonstration in a fresh isolated data root."""
from copy import deepcopy
from decimal import Decimal
from html import escape as e
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import argparse
import json
import os

from cios.applications.flora import mundara_li1_evidence as li1, mundara_p61_economic_evidence as ons
from cios.applications.flora.research_intelligence import source_lifecycle, statement_sources
from tools.research import groe_factory_view_binding as binding
from tools.research.groe_factory_refresh_proof import Stimulus

ROOT=Path(__file__).resolve().parents[2]
TEMPLATE=ROOT/"docs/flora-runtime/groe-factory-binding/assurance.html"
SCENARIOS=(
    ("baseline","Eligible examples","The existing public readers resolve their exact retained revisions in this isolated scenario."),
    ("airline","easyJet source withdrawn","The easyJet revenue card and the associated airline analysis are withheld together. Banking and independent aviation-sector context are unaffected."),
    ("bank","NatWest source withdrawn","The NatWest income bridge and compatible two-bank comparison are withheld. Lloyds’s separate 9-month interest-income card remains."),
    ("sector","Aviation sector source withdrawn","Only the independent aviation-sector result is withheld. Enterprise revenue is not used as a substitute."),
    ("restored","Source restored","Re-reading the restored isolated revisions reproduces the exact baseline. Repeat refresh changes nothing."),
)
SLOT_NAMES={
    binding.LBG:"Lloyds · Landscape / Inside / Economics",
    binding.EZJ:"easyJet · Landscape / Inside / Economics",
    binding.NWG:"NatWest · Landscape / proposed Economics",
    binding.BA:"British Airways · proposed Economics",
    binding.BANK:"Banking · compatible cohort",
    binding.AIR:"Aviation · airline revenue analysis",
    binding.BANK_SECTOR:"Banking · independent sector context",
    binding.AIR_SECTOR:"Aviation · independent sector context",
}


def simulate():
    # No use of existing live data directory. Pins are synthetic test fixtures
    # over the repository's previously retained public Source declarations.
    with TemporaryDirectory(prefix="groe-isolated-assurance-") as temp, patch.dict(os.environ,{"FLORA_DATA_DIR":temp}):
        path=source_lifecycle.lifecycle_path()
        if not path.resolve().is_relative_to(Path(temp).resolve()):
            raise RuntimeError("Refused non-isolated lifecycle path")
        path.parent.mkdir(parents=True,exist_ok=True)
        pins={(doc[1],doc[6]) for batch in (li1,ons) for doc in batch.DOCUMENTS.values()}
        def set_pins(pairs):
            path.write_text(json.dumps(dict(schema_version="1.0",revisions=[
                dict(url=url,sha256=digest,lifecycle="current") for url,digest in sorted(pairs)])))
        set_pins(pins)
        baseline=binding.initial()
        ezj=li1.DOCUMENTS["li1-ezj-h126"]
        s=Stimulus("owned-source-lifecycle",ezj[1])
        set_pins(pins-{(ezj[1],ezj[6])})
        air=binding.refresh(baseline,[s,s])
        replay=binding.refresh(air["snapshot"],[s])
        if replay["changed"]:
            raise AssertionError("Repeated withdrawal must be a no-op")
        set_pins(pins)
        restored=binding.refresh(replay["snapshot"],[s])
        if restored["snapshot"]!=baseline:
            raise AssertionError("Restoration did not reproduce the baseline")
        read=statement_sources._read
        def withdrawn(path):
            record=read(path)
            if path.name=="NWG-EDGAR-2026-H1-POSITION.json":
                record=deepcopy(record); record["withdrawn"]=True
            return record
        with patch.object(statement_sources,"_read",withdrawn):
            bank=binding.refresh(baseline,[Stimulus("public-statement-owner","NWG-EDGAR-2026-H1-POSITION")])
        doc=ons.DOCUMENTS["KZY4"]
        set_pins(pins-{(doc[1],doc[6])})
        sector=binding.refresh(baseline,[Stimulus("owned-source-lifecycle",doc[1])])
        set_pins(pins)
        return {"baseline":dict(snapshot=baseline,changed=()),"airline":air,"bank":bank,
                "sector":sector,"restored":restored},dict(repeated_withdrawal_changed=list(replay["changed"]),
                restored_exact_baseline=restored["snapshot"].digest==baseline.digest)


def money(value):
    return f"£{Decimal(str(value)):,}m"


def source_details(receipt):
    if not receipt["inputs"]:
        return ""
    items="".join("<li>"+e(" · ".join(str(v) for v in dep.values()))+"</li>" for dep in receipt["inputs"])
    return f'<details><summary>Exact input lineage ({len(receipt["inputs"])})</summary><ul class="lineage">{items}</ul></details>'


def card(slot,receipt,changed):
    result=receipt["result"]
    status="Withheld" if result is None else ("Partial analytical result" if receipt["status"]=="hold" else "Bound for review")
    body=""
    if result is None:
        body=f'<div class="hold"><p>{e(receipt["reason"])}</p></div>'
    elif slot in (binding.LBG,binding.EZJ,binding.NWG):
        body=f'<h3>{e(result["title"])}</h3><p class="scope">{e(result["scope"])}</p><div class="metrics">'
        for measure in result["measures"]:
            body+=f'<div class="metric"><strong>{e(money(measure["value"]))}</strong><span>{e(measure["label"])}</span></div>'
        body+=f'</div><p>{e(result["explanation"])}</p>'
    elif slot==binding.BANK:
        body='<h3>Reported profit before tax · two-bank cohort</h3><p class="scope">'+e(result["population"])+'</p><div class="metrics">'
        for row in result["observations"]:
            if row["end"]=="2026-06-30":
                body+=f'<div class="metric"><strong>{e(money(row["pbt_gbp_m"]))}</strong><span>{e(row["enterprise"])} · H1 2026 · IFRS statutory</span></div>'
        body+='</div><p>Compare individually consolidated groups; do not extrapolate to UK banking totals.</p>'
    elif slot==binding.AIR:
        row=result["easyjet_only"]
        body=f'<h3>easyJet revenue growth only</h3><p class="scope">{e(row["scope"])} · {e(row["reporting_period"])}</p><div class="metrics"><div class="metric"><strong>{e(row["passenger_growth_pct"])}%</strong><span>Passenger revenue growth</span></div><div class="metric"><strong>{e(row["ancillary_growth_pct"])}%</strong><span>Ancillary revenue growth</span></div></div><p class="hold">{e(receipt["reason"])}.</p>'
    else:
        target="Financial service activities" if slot==binding.BANK_SECTOR else "Air transport"
        found=next((c for c in result["components"] if target.lower() in c["label"].lower()),None)
        if not found:
            raise ValueError("Expected independent sector component not found")
        body=f'<h3>Official sector output context</h3><p class="scope">{e(result["scope"])} · {e(result["period"])}</p><div class="metrics"><div class="metric"><strong>{e(found["value"])}</strong><span>{e(found["label"])} · {e(result["unit"])}</span></div></div><p>{e(result["note"])}</p>'
    return f'<article class="card{" affected" if changed else ""}" data-slot="{e(slot)}"><div class="cardtop"><b>{e(SLOT_NAMES[slot])}</b><span class="status">{e(status)}</span></div>{body}{source_details(receipt)}</article>'


def build(output,receipt_path=None):
    snapshots,checks=simulate()
    options=[]
    sections=[]
    inputs=[]
    selectors=[]
    for ix,(key,label,description) in enumerate(SCENARIOS):
        inputs.append(f'<input type="radio" class="choice" name="scenario" id="{key}" aria-label="{e(label)}"{" checked" if ix==0 else ""}>')
        options.append(f'<label for="{key}">{e(label)}</label>')
        selectors.append(f'#{key}:checked~.shell label[for="{key}"]{{background:var(--ink);color:white;border-color:var(--ink)}}#{key}:checked~.shell .{key}{{display:block}}#{key}:focus-visible~.shell label[for="{key}"]{{outline:3px solid #a77b4b}}')
        scenario=snapshots[key]
        changed=set(scenario["changed"])
        result=scenario["snapshot"].receipts
        # The owner dashboard uses generated owner-read data, never the static TD-3 demo examples.
        cards="".join(card(slot,result[slot],slot in changed) for slot in (binding.LBG,binding.NWG,binding.EZJ,binding.BA))
        industry="".join(card(slot,result[slot],slot in changed) for slot in (binding.BANK,binding.AIR,binding.BANK_SECTOR,binding.AIR_SECTOR))
        readback="Initial review snapshot" if key=="baseline" else f"{len(changed)} affected view bindings"
        if key=="restored":
            readback+=" · exact original snapshot restored · repeated withdrawal changed zero"
        sections.append(f'<section class="scenario {key}" data-scenario="{key}"><div class="callout"><h2>{e(label)}</h2><p>{e(description)}</p><b>{e(readback)}</b><small>Snapshot digest: {e(scenario["snapshot"].digest[:16])}</small></div><h2 class="section-title">Enterprise intelligence</h2><div class="cards">{cards}</div><h2 class="section-title">Industry intelligence</h2><div class="cards">{industry}</div></section>')
    page=TEMPLATE.read_text().replace("__INPUTS__","".join(inputs)).replace("__OPTIONS__","".join(options)).replace("__SELECTORS__","".join(selectors)).replace("__SECTIONS__","".join(sections))
    output.write_text(page)
    if receipt_path:
        receipt_path.write_text(json.dumps(dict(authority=binding.AUTHORITY,checks=checks,
            scenarios={key:dict(digest=v["snapshot"].digest,changed=v["changed"],receipts=v["snapshot"].receipts)
                       for key,v in snapshots.items()}),indent=2,sort_keys=True)+"\n")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("output",type=Path)
    p.add_argument("--receipt",type=Path)
    args=p.parse_args()
    build(args.output,args.receipt)

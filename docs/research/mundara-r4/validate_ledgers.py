"""Validate internal R4 candidate-ledger consistency. No Source/DB/production operations."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))

def require(label, condition):
    if not condition:
        raise AssertionError(label)
    print("PASS:", label)

def unique(items):
    return len(items) == len(set(items))

def main():
    o = read("organisation-census.json")
    n = read("programme-census.json")
    e = read("departmental-economics.json")
    c = read("contract-supplier-register.json")
    s = read("commercial-programme-screen.json")
    p = read("priority-profile-seeds.json")
    departments = o["departments"]
    affiliations = o["affiliations"]
    department_names = {r["department_name"] for r in departments}
    affiliation_names = {r["affiliated_name"] for r in affiliations}
    march = n["march_programmes"]
    programmes = {r["research_key"]: r for r in march}
    published = [r["published_programme_id"] for r in march if r["published_programme_id"]]
    april = [r["programme_id"] for r in n["april_portfolio"]]
    treasury = e["sources"][0]["rows"]
    contracts = c["contract_chains_and_allocated_programmes"]
    contract_ids = {r["id"] for r in contracts}
    retained = c["retained_r2_role_references"]
    role_ids = {r["retained_relationship_id"] for r in retained}
    cases = s["cases"]
    profiles = p["profiles"]

    require("all six ledgers parse", True)
    require("23 ministerial and 20 non-ministerial directory scopes",
            len(departments) == len(department_names) == 43 and
            sum(r["department_type"] == "ministerial" for r in departments) == 23 and
            sum(r["department_type"] == "non-ministerial" for r in departments) == 20)
    require("384 affiliations; parent links resolve",
            len(affiliations) == 384 and all(r["department_name"] in department_names for r in affiliations))
    require("381 distinct affiliation names; 93 distinct priority names resolve",
            len(affiliation_names) == 381 and len(o["priority_research_queue"]) == 93 and
            unique([r["name"] for r in o["priority_research_queue"]]) and
            all(r["name"] in affiliation_names for r in o["priority_research_queue"]))
    require("189 March records, 187 unique published IDs and two missing",
            len(march) == len(programmes) == 189 and len(published) == 187 and unique(published))
    require("81 April IDs, 78 exact matches",
            len(april) == 81 and unique(april) and len(set(april) & set(published)) == 78)
    require("30 July PESA rows with eight periods; 24 November comparisons",
            len(treasury) == 30 and all(len(r["period_values_gbp_m"]) == 8 for r in treasury) and
            len(e["comparison_of_july_and_november_outturn_labels"]) == 24)
    require("17 distinct contract/programme records and unique OCIDs where provided",
            len(contracts) == len(contract_ids) == 17 and unique([r["ocid"] for r in contracts if r.get("ocid")]))
    require("15 distinct retained roles with retained SHA-256 values",
            len(retained) == len(role_ids) == 15 and all(
                len(r["source"]["retained_source_sha256"]) == 64 and
                all(x in "0123456789abcdef" for x in r["source"]["retained_source_sha256"])
                for r in retained))
    require("62 distinct screens link exactly to source programme name, department and locator",
            len(cases) == 62 and unique([r["research_case_id"] for r in cases]) and
            unique([r["programme_reference"] for r in cases]) and all(
                r["programme_reference"] in programmes and
                r["programme_name"] == programmes[r["programme_reference"]]["programme_name"] and
                r["buyer_scope_unresolved"] == programmes[r["programme_reference"]]["reporting_department_at_snapshot"] and
                r["source_locator"] == programmes[r["programme_reference"]]["source_locator"]
                for r in cases))
    require("all screens are pipeline-ineligible; contract links resolve",
            all(r["qualification"]["pipeline_eligible"] is False and
                (not r["linked_contract_record"] or r["linked_contract_record"] in contract_ids) for r in cases))
    require("20 profile seeds; programme, contract and retained-role references resolve",
            len(profiles) == 20 and unique([r["research_profile_key"] for r in profiles]) and all(
                all(key in programmes for key in r["programme_refs"]) and
                all(key in contract_ids for key in r["contract_record_refs"]) and
                all(role["id"] in role_ids for role in r["retained_roles"]) for r in profiles))
    require("profile economics labels and periods match July PESA",
            all(any(t["reporting_group"] == row["group"] and
                    t["period_values_gbp_m"][4] == row["fy25_26_july_outturn_gbp_m"] and
                    t["period_values_gbp_m"][5] == row["fy26_27_july_plan_gbp_m"] for t in treasury)
                for r in profiles for row in r["treasury_reporting_group_economics"]))
    require("HMRC screens retain human-validation hold",
            all(r["disposition"] == "identity_hold" for r in cases if r["buyer_scope_unresolved"] == "HMRC"))
    print("14 internal consistency checks passed; no Source, runtime, security or browser validation asserted.")

if __name__ == "__main__":
    main()

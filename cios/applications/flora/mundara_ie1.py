"""IE1 factual selections and decision hypotheses for existing governed views."""
from .mundara_government_evidence import _RPA
from .mundara_public_evidence import DOCUMENTS as EXISTING

FRAUD_URL = ('https://www.lloydsbankinggroup.com/media/press-releases/2026/lloyds-banking-group/'
             'lloyds-banking-group-deploys-agentic-ai-to-strengthen-real-time-.html')
AIR_FY_URL = 'https://s203.q4cdn.com/522538739/files/content_files/FY26-RNS-FINAL.pdf'
SFI_PATH = '/government/publications/sustainable-farming-incentive-2026-sfi26/sfi26-scheme-rules-and-guidance'
RPA_AWARD_URL = ('https://www.contractsfinder.service.gov.uk/Published/Notice/Releases/'
                 '4359c472-9ddb-4b32-a05e-a6d43646e2a3-890945.json')
RPA_AWARD_ID = 'ie1-rpa-portal-award'
FRAUD_REVISION = '4dc7629ef2273cb1e6e6740d61277e4f4e9a2733cb195822c58d54074b29bd73'
DOCUMENTS = {
    'ie1-bank': EXISTING['lloyds-q326'],
    'ie1-air': EXISTING['easyjet-h126'],
    'ie1-air-fy': ('easyJet plc', AIR_FY_URL, 'easyJet FY2026 final results', '2026-11-25',
                   'Year ended 30 September 2026', 'issuer_results',
                   '2327f4937ddabdd21dfce2b3cce20a4075b93194d74b5e86b013ff7622d54b31',
                   'https://s203.q4cdn.com/', 'Issuer results from the same origin as the previously reviewed interims.'),
    'ie1-sfi26': ('Defra and Rural Payments Agency', 'https://www.gov.uk/api/content' + SFI_PATH,
                  'SFI26 scheme rules and guidance', '2026-06-02', 'Guidance updated 23 September 2026',
                  'issuer_announcement', '0357f0827e7db0f25b4e70c90f80bd63cb7ca673dfd6a73950d1623390815a5a',
                  'https://www.gov.uk/', 'Official guidance. Programme rules provide no supplier allocation.'),
    'ie1-fraud': ('Lloyds Banking Group plc', FRAUD_URL, 'Lloyds real-time fraud protection announcement',
                  '2026-06-08', 'Announcement on 8 June 2026', 'issuer_announcement', FRAUD_REVISION,
                  'https://www.lloydsbankinggroup.com/', 'Original buyer announcement. Homepage attribution only.'),
    'ie1-rpa-award': ('Rural Payments Agency', RPA_AWARD_URL, 'RPA Land Management System and Customer Portal award',
                      '2026-03-31', 'Reported term 1 April 2026 to 31 March 2028', 'issuer_announcement',
                      '80531fd2cdcca1c30fe6e5de50f082f827d159bf5a16c5c715d197991290f21d',
                      'https://www.contractsfinder.service.gov.uk/', 'Original Contracts Finder award release, OGL v3.0.'),
    'ie1-rpa': (_RPA[3], _RPA[0], _RPA[2], '2026-08-25', 'Year ended 31 March 2026', _RPA[5],
                _RPA[1], 'https://www.gov.uk/', 'Official annual account. OGL v3.0 subject to stated exclusions.'),
}
RETRIEVED = {
    'ie1-bank': '2026-12-20T13:32:44Z', 'ie1-air': '2026-12-20T13:32:44Z',
    'ie1-rpa': '2026-12-20T13:32:43Z', 'ie1-fraud': '2026-12-20T13:33:27Z',
    'ie1-air-fy': '2026-12-20T13:36:52Z', 'ie1-sfi26': '2026-12-20T13:36:54Z', 'ie1-rpa-award': '2026-12-20T13:43:19Z',
}
PUBLIC_LINKS = {'ie1-air': 'https://corporate.easyjet.com/investors',
                'ie1-air-fy': 'https://corporate.easyjet.com/investors',
                'ie1-rpa': _RPA[6], 'ie1-sfi26': 'https://www.gov.uk' + SFI_PATH,
                'ie1-rpa-award': RPA_AWARD_URL}
SOURCES = {'lloyds': ('ie1-bank', 'ie1-fraud'), 'easyjet': ('ie1-air', 'ie1-air-fy'),
           'defra': ('ie1-rpa', 'ie1-sfi26', 'ie1-rpa-award')}


def pins():
    """Exact source dependencies to compare with the owner lifecycle snapshot."""
    return {(row[1], row[6]) for row in DOCUMENTS.values()}


ROWS = {
    'ie1-bank': (
        ('ie1-bank-cost', 'finance', 'Lloyds earned more while operating costs edged up',
         'Group net income rose as net interest and other income increased. Operating costs rose despite savings. '
         'Remediation fell from £912m to £61m. Keep that movement separate from operating savings or AI value.',
         'Lloyds Banking Group · underlying Group basis · comparable 9M periods to 30 September',
         'Printed pages 2, 6 and 8, Group results and costs',
         (('Net income 2026', 14819, 'GBP million'), ('Net income 2025', 13557, 'GBP million'),
          ('Operating costs 2026', 7246, 'GBP million'), ('Operating costs 2025', 7176, 'GBP million'))),
        ('ie1-bank-investment', 'strategy', 'Group investment spend fell quarter on quarter',
         'Lloyds cited lower investment and depreciation alongside higher severance in its quarter-on-quarter cost '
         'discussion. The year-to-date cost bridge also includes growth, inflation and Lloyds Wealth. It does not '
         'identify an Envoy budget or establish a technology saving.',
         'Lloyds Banking Group · Q3 versus Q2 2026 operating costs',
         'Printed page 8, Total costs', ()),
    ),
    'ie1-fraud': (
        ('ie1-bank-fraud', 'technology', 'Lloyds described an Envoy-supported fraud call workflow',
         'Teams across fraud, technology, data and risk built and tested agent support for live fraud calls. '
         'Lloyds described identity, transaction and scam-risk checks feeding colleagues who retain override and '
         'decision responsibility. The announcement names Tom Martin as Business Platform Lead for Economic '
         'Crime Prevention. Deployment volumes, recovery outcomes and supplier workshare are undisclosed.',
         'Lloyds Banking Group · issuer-described colleague workflow and role at announcement date',
         'Scaling AI-led fraud protection, Agentic AI with human accountability and platform lead attribution', ()),
    ),
    'ie1-air': (
        ('ie1-air-holidays', 'finance', 'Holidays grew on both volumes and selling price',
         'Accommodation inflation contributed to faster direct cost growth than revenue growth. The Holidays headline '
         'EBIT comparison is on the issuer’s own basis. This is separate from the airline seat result.',
         'easyJet holidays · H1 FY26 and H1 FY25 · reported revenue and headline EBIT',
         'Printed page 12, Holidays Performance',
         (('Revenue H1 FY26', 518, 'GBP million'), ('Revenue H1 FY25', 400, 'GBP million'),
          ('Headline EBIT H1 FY26', 48, 'GBP million'), ('Headline EBIT H1 FY25', 32, 'GBP million'))),
        ('ie1-air-channel', 'market', 'Direct booking mix differs between Airline and Holidays',
         'The issuer reports the app share of direct bookings for each business. This is channel share, not '
         'conversion per visit, distributor economics or an estimate of sales displaced from another channel.',
         'easyJet airline and easyJet holidays · respective direct bookings in H1 FY26',
         'Printed page 7, mobile app and direct bookings',
         (('Airline app share of direct bookings', 38, '%'), ('Holidays app share of direct bookings', 31, '%'))),
        ('ie1-air-recovery', 'operations', 'easyJet reports wider automated disruption recovery',
         'The company says automation offered affected travellers options and reports a 15 percentage point increase '
         'in self-service. It does not disclose repeat contacts, exceptions or elapsed time by disruption cohort. '
         'Kenton Jarvis is identified as CEO in the release; ownership of the rebooking queue is undisclosed.',
         'easyJet airline · issuer-described disrupted-customer self-service in H1 FY26',
         'Printed pages 2 and 7, CEO comments and Delivering ease and reliability',
         (('Reported customer self-service', 87, '%'), ('Change year on year', 15, 'percentage points'))),
        ('ie1-air-network', 'technology', 'Aircraft utilisation and disruption operations use different levers',
         'easyJet reports annual utilisation above ten hours per day after winter capacity investment. It describes '
         'SkyMax for building the next financial year’s schedule and separate network-control automation under '
         'development. The disclosures do not attribute a disruption saving to either tool.',
         'easyJet airline · H1 FY26 issuer review and next financial year planning',
         'Printed page 8, Delivering ease and reliability and Driving our low-cost model', ()),
    ),
    'ie1-air-fy': (
        ('ie1-air-full-year', 'finance', 'Full-year profit fell despite higher flying capacity',
         'The issuer reported lower headline and statutory profit before tax while available seat kilometres rose '
         '6%. It cited fuel costs and weaker demand linked to the Middle East conflict. These are full-year Group '
         'results. They cannot isolate the value of booking or disruption automation.',
         'easyJet Group · FY26 against FY25 · headline and statutory measures shown separately',
         'Printed pages 1 and 4, results and financial summary',
         (('Headline profit before tax FY26', 71, 'GBP million'), ('Headline profit before tax FY25', 665, 'GBP million'),
          ('Statutory profit before tax FY26', 24, 'GBP million'), ('Statutory profit before tax FY25', 658, 'GBP million'))),
        ('ie1-air-ownership-watch', 'strategy', 'A change of control was pending at the results date',
         'The issuer reported shareholder approval for the recommended acquisition on 11 November. It expected '
         'completion in calendar Q1 2027. Confirm subsequent status before assigning decision authority or '
         'assuming a change to supplier arrangements.',
         'easyJet plc · status as at the 25 November 2026 results',
         'Printed pages 2–3, CEO commentary and Recommended acquisition of easyJet', ()),
    ),
    'ie1-sfi26': (
        ('ie1-rpa-sfi26', 'strategy', 'SFI26 guidance defines quarterly payments',
         'Agreement terms set the amount and schedule. Use the 2026 agreement rules to validate payment-clock '
         'and messaging tests. This public guidance does not identify technology procurement or residual funding.',
         'SFI26 scheme · September 2026 guidance revision',
         'Management of your SFI26 agreement, payments', ()),
    ),
    'ie1-rpa-award': (
        (RPA_AWARD_ID, 'partners', 'Version 1 was awarded RPA portal and land system support',
         'RPA named Version 1 Solutions Limited for application management and support covering the Land Management '
         'System and Customer Portal. The published term is 1 April 2026 to 31 March 2028. It establishes allocated '
         'support. It does not assign scheme policy, SFI closure remediation or new payables work to the supplier.',
         'Rural Payments Agency buyer · scope and term of one call-off',
         'OCDS release 4359c472-9ddb-4b32-a05e-a6d43646e2a3-890945, awards and tender description',
         (('Published award value', '4564162.28', 'GBP'),)),
    ),
    'ie1-rpa': (
        ('ie1-rpa-closure', 'operations', 'An SFI closure exposed a failure in application messaging',
         'The agency linked additional enquiries and complaints to the immediate closure under high demand. A '
         'message inherited from the earlier offer reached some unfinished applicants. A limited reopening gave '
         'roughly 3,000 applicants six weeks to complete applications. RPA says the lessons informed closure '
         'planning, messaging and contingency improvements. No share of annual complaints is attributed to this event.',
         'Rural Payments Agency · SFI 2024 application closure and subsequent limited reopening',
         'Performance report, SFI 2024 closure and reopening', ()),
        ('ie1-rpa-kpi', 'strategy', 'SFI payment timeliness missed target while CS revenue claims exceeded theirs',
         'The SFI due-month measure and the Countryside Stewardship deadline measure represent separate obligations. '
         'Use the same scheme and clock in any test. The report names Oliver Munn as Chief Executive from '
         '12 January 2026 and as Accounting Officer. It does not assign day-to-day ownership of the queue.',
         'Rural Payments Agency · FY2025–26 scheme performance and reported accountability',
         'Performance report, key performance indicators; Accountability report, Accounting Officer and Board',
         (('SFI due-month actual', '88.2', '%'), ('SFI due-month target', 95, '%'),
          ('CS revenue claims by 31 March actual', '98.2', '%'), ('CS revenue claims by 31 March target', 90, '%'))),
    ),
}

def identifiers(enterprise):
    from .mundara_li1_evidence import identifiers as strict_identifiers
    return {row[0] for source in SOURCES.get(enterprise, ()) for row in ROWS[source]} | strict_identifiers(enterprise)


# Editorial analysis keyed to an exact eligible observation. The wording is a proposed
# test, never a reported outcome, budget, buying decision or assignment of authority.
CASES = {
    'ie1-bank-cost': (
        'lloyds', 'Can fraud decisions stay safe when AI support fails?',
        ('Economic boundary', 'Measure one service queue separately from Group overhead, remediation and margin.'),
        ('Three-to-five-year scenario', 'Operate fraud support with traceable risk prompts and a staffed fallback. '
         'Compare the assisted pathway with the current workflow during normal load and an outage exercise.'),
        ('Value test', 'Track median and tail recovery time, decision reversals, missed interventions and false '
         'positives. Size value only after obtaining eligible volumes, avoided loss and incremental control costs.'),
        ('Executive conversation', 'Ask the economic crime service owner and second-line risk how they would '
         'prove safe manual recovery before extending the service. Confirm who owns the recovery objective.'),
    ),
    'ie1-air-recovery': (
        'easyjet', 'Can easyJet make more disrupted journeys self-serve safely?',
        ('Economic boundary', 'Keep airline exception cost per disrupted booking separate from Holidays selling '
         'margin. Direct app share cannot estimate conversion or the cost of serving an exception.'),
        ('Three-to-five-year scenario', 'Bring reaccommodation options, passenger entitlements and assisted '
         'escalation into one trackable itinerary. Keep a staffed route for unavailable and accessibility cases.'),
        ('Value test', 'Measure completion within a defined interval, repeat contacts, time to recovery and '
         'incremental cost per disrupted booking by channel and cause. Compare matched disruption cohorts.'),
        ('Executive conversation', 'Ask the accountable airline operations and customer-service leaders who '
         'owns the transition from network control to rebooking and then to assisted resolution.'),
    ),
    'ie1-rpa-kpi': (
        'defra', 'Can RPA improve scheme delivery without losing control of payments?',
        ('Economic boundary', 'Track the scheme service outcome separately from departmental net DEL. '
         'A departmental underspend supplies no evidence of RPA funding.'),
        ('Three-to-five-year scenario', 'Version scheme rules and messages together, route exceptions to a '
         'caseworker and preserve the evidence supporting every decision. Test closure and reopening before rollout.'),
        ('Value test', 'Against the SFI due-month baseline, track late payments and avoidable contacts per '
         '1,000 eligible applications. Require no deterioration in payment accuracy or audit traceability.'),
        ('Executive conversation', 'Ask the RPA Accounting Officer and scheme delivery owner how they would '
         'test release readiness with Defra policy colleagues, and who owns exception triage.'),
    ),
}

# These are read-only market watches, independent of the private Pipeline.
QUESTIONS = {
    'ie1-bank-fraud': ('banking', 'lloyds',
                      'Lloyds described fraud decision-support built on Envoy. An existing build and assisted '
                      'workflow are evidenced; no additional procurement or funded scope is disclosed.',
                      'Request a service-owner-confirmed recovery baseline, override data and the in-house versus '
                      'supplier responsibility split before suggesting assurance work.', ''),
    'ie1-air-recovery': ('aviation', 'easyjet',
                        'The commercial question is whether '
                        'remaining assisted cases are an addressable gap after incumbent scope is checked.',
                        'Ask for comparable exception and repeat-contact rates by airport and booking channel. '
                        'Verify the incumbent service boundary and any current buyer instruction.', ''),
}

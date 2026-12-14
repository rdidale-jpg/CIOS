"""Small factual selections from inspected first-party releases.

Document revisions stay in the existing Source lifecycle. Record descriptions
are independently worded and no full report text or table layout is retained.
"""

ACQUIRED = '2026-12-12T03:11:00Z'
DOCUMENTS = {
    'bt-h127': ('BT Group plc', 'https://www.bt.com/content/dam/bt-plc/assets/documents/investors/financial-reporting-and-news/quarterly-results/fy27/h1/h1-fy27-media-release.pdf', 'BT half-year results to 30 September 2026', '2026-11-05', 'Six months ended 30 September 2026', 'issuer_results', 'bb1bf3c2d3a921300e0762cab6725bc8d7299cdd88c02c241f9fdfa4c11fbc16', 'https://www.bt.com/', 'Official issuer publication. Scope and date remain attached to each finding.'),
    'bt-business-ai': ('BT Group plc', 'https://newsroom.bt.com/bt-business-collaborates-with-accenture-to-supercharge-ai-deployment/', 'BT Business and Accenture operations programme', '2026-05-18', 'Announcement dated 18 May 2026', 'issuer_announcement', 'ab53a91919ca1c2436e54397750b23edd0df0a310f62bc3674730aca70cf7b4d', 'https://newsroom.bt.com/', 'Official issuer publication. Scope and date remain attached to each finding.'),

    'arm-oci': (
        'Arm Holdings plc',
        'https://newsroom.arm.com/news/arm-agi-cpu-oracle-cloud-infrastructure',
        'Arm AGI CPU is coming to Oracle Cloud Infrastructure', '2026-10-28',
        'Announcement on 28 October 2026', 'issuer_announcement',
        'd57da2ce9711d68c240ed657d8b91555f1fb0369f13427af16a3bc7a27636574',
        'https://newsroom.arm.com/',
        'Official Arm newsroom article. A planned deployment date is not actual delivery.',
    ),
    'defra-2026': (
        'Department for Environment, Food and Rural Affairs',
        'https://assets.publishing.service.gov.uk/media/6a74a43abde92a23046b24a0/Defra-ARA-2025-26-laid-15July26.pdf',
        'Defra annual report and accounts 2025 to 2026', '2026-07-15',
        'Year ended 31 March 2026', 'regulatory_filing',
        '95b32ab98981b7bad6d18bd1f4661251dc592e23bd285cbc7ada292fbe491945',
        'https://assets.publishing.service.gov.uk/',
        'Laid report from the official GOV.UK publication. Third-party material excluded.',
    ),
    'easyjet-h126': (
        'easyJet plc',
        'https://s203.q4cdn.com/522538739/files/doc_financials/2026/q2/1-HY26-Combined-RNS-FINAL.pdf',
        'easyJet interim results to March 2026', '2026-05-21',
        'Six months ended 31 March 2026', 'issuer_results',
        'dfb0e779f299c031c2b69d543083ada43f1861a324e714c572e266c9e1975dc4',
        'https://s203.q4cdn.com/',
        'Issuer results PDF previously registered in research-intelligence-v3. Source location retained; public attribution links to easyJet investor relations.',
    ),
    'lloyds-q326': (
        'Lloyds Banking Group plc',
        'https://www.lloydsbankinggroup.com/assets/pdfs/investors/financial-performance/lloyds-banking-group-plc/2026/q3/2026-lbg-q3-ims.pdf',
        'Lloyds Banking Group Q3 2026 Interim Management Statement', '2026-10-29',
        'Nine months ended 30 September 2026', 'issuer_results',
        'ed140d8f092e26ee85895f5dd8ccd4176501188148984d3374edd43fffed3562',
        'https://www.lloydsbankinggroup.com/',
        'Public Access source-owner factual-use method. No published PDF deep link or table/prose reproduction.',
    ),
    'national-grid-h127': (
        'National Grid plc',
        'https://www.nationalgrid.com/document/601726/download',
        'National Grid 2026/27 Half Year Results Statement', '2026-11-05',
        'Six months ended 30 September 2026', 'issuer_results',
        'b18cec2a645beb5aea85cc71da1133291e407e6a65eab124e2ed75acd8af33f8',
        'https://www.nationalgrid.com/',
        'Re-inspected results PDF. This is the same revision used by the capital investment view.',
    ),
}

# Use an exact firm key then one or more source records. An unavailable newer
# source does not suppress a separately eligible older source.
ORGANISATION_SOURCES = {
    'arm': ('arm', 'arm-oci'),
    'bt': ('bt', 'bt-h127', 'bt-business-ai'),
    'defra': ('defra-2026', 'defra'),
    'easyjet': ('easyjet-h126',),
    'lloyds': ('lloyds-q326',),
    'national-grid': ('national-grid-h127',),
}
PUBLIC_LINKS = {
    'defra-2026': 'https://www.gov.uk/government/publications/defras-annual-report-and-accounts-2025-to-2026',
    'easyjet-h126': 'https://corporate.easyjet.com/investors',
}
ROWS = {
    'bt-h127': (
        ('bt-h127-service-revenue', 'finance', 'Reported revenue rose while adjusted service revenue declined',
         'Group reported revenue rose by £53m and adjusted service revenue declined by £41m compared with the prior half-year. BT cited the continuing effect of voice on service revenue. The two measures have different definitions.',
         'BT Group · six months to September 2026 and 2025', 'Page 2, Group results table',
         (('Revenue H1 FY27', 8753, 'GBP million'), ('Revenue H1 FY26', 8700, 'GBP million'),
          ('Adjusted service revenue H1 FY27', 7685, 'GBP million'), ('Adjusted service revenue H1 FY26', 7726, 'GBP million'))),
    ),
    'bt-business-ai': (
        ('bt-business-ai-ops', 'partners', 'BT Business announced an operations programme with Accenture',
         'BT identified ServiceNow as its existing service-management platform. BT Business CEO Jon James spoke for BT Business and Andrew McCaffer for Accenture. The announcement sets out intended improvements to managed service operations and customer journeys. It supplies no delivered outcomes, milestones by customer or further purchasing decision.',
         'BT Business · issuer-attributed multi-year programme', '18 May 2026 newsroom announcement, programme scope and named spokespeople', ()),
    ),
    'arm-oci': (
        ('arm-oci-roadmap', 'partners', 'Oracle put Arm-designed silicon on its cloud roadmap',
         'Arm said Oracle plans to offer the Arm AGI CPU on Oracle Cloud Infrastructure in autumn 2027. Ampere-powered Arm options and NVIDIA Vera-based options were described separately. The new Arm design was a future plan, with no commercial terms, volume or availability confirmed.',
         'Oracle Cloud Infrastructure · publisher-attributed roadmap', 'Opening paragraphs and “Arm’s expanding role across OCI”', ()),
    ),
    'defra-2026': (
        ('defra-fy26-outturn', 'finance', 'Defra group spent £7.81bn against an £8.26bn net DEL budget',
         'The reported £448m variance was 5.4% of budget. Ring-fenced budgets accounted for £304m, about 68% of the variance. Compare amounts against the same scope and funding basis rather than combining with UK-wide spending.',
         'Defra group · audited net Departmental Expenditure Limit', 'Printed page 61, group spend against net budgets',
         (('Budget', 8262, 'GBP million'), ('Spend', 7814, 'GBP million'), ('Ring-fenced underspend', 304, 'GBP million'))),
        ('defra-fy26-fte', 'people', 'The group reported about 833 fewer full-time equivalents',
         'The report attributes the reduction to its savings and efficiency plan, including voluntary exit schemes across the department, Rural Payments Agency and Natural England. It is a group payroll measure, with the prior year taken from the same table.',
         'Defra group · payroll FTE at 31 March 2026 and 2025', 'Printed page 10, regional FTE table',
         (('31 March 2026', 30783.5, 'FTE'), ('31 March 2025', 31616.43, 'FTE'))),
        ('defra-fy26-flood', 'operations', '34,355 more properties were better protected in 2025–26',
         'Defra reports improved protection from flooding and coastal erosion in England. The investment programme cumulative total reached 150,170 since April 2021. Improved protection is different from the elimination of risk.',
         'England · flood and coastal investment programme', 'Printed page 40, key performance information and figure 15',
         (('Annual properties better protected', 34355, 'properties'), ('Programme cumulative', 150170, 'properties'))),
        ('defra-fy26-remit', 'strategy', 'The core department sets policy for a varied delivery network',
         'Defra describes a ministerial department alongside agencies and public bodies of differing size, remit and independence. The Permanent Secretary is accountable for the Defra Estimate. Identify the delivery body before attributing any individual procurement.',
         'Defra · core department and delivery bodies', 'Printed page 5, Defra’s structure and business model', ()),
    ),
    'easyjet-h126': (
        ('easyjet-h126-units', 'operations', 'Seat revenue rose as the cost per seat rose faster',
         'The airline reported a 90% load factor against 88% a year earlier. Revenue and headline cost per seat have comparable half-year windows. Headline cost exceeded revenue by £13.09 per seat, up from £9.77, a £3.32 widening. Sector length also increased, so the difference does not isolate like-for-like route economics.',
         'easyJet airline · H1 FY26 and H1 FY25', 'Printed pages 1 and 5, highlights and airline unit economics',
         (('Revenue per seat H1 FY26', '73.36', 'GBP'), ('Revenue per seat H1 FY25', '69.78', 'GBP'),
          ('Headline cost per seat H1 FY26', '86.45', 'GBP'), ('Headline cost per seat H1 FY25', '79.55', 'GBP'))),
        ('easyjet-h126-customer', 'market', 'Higher demand coincided with modest service gains',
         'Passenger growth was 6% year on year in the half. Airline customer satisfaction improved two percentage points and on-time performance one point, as reported by the issuer. These do not show performance on a specific airport or customer cohort.',
         'easyJet airline · H1 FY26 operating indicators', 'Printed page 1, operational highlights',
         (('Load factor', 90, '%'), ('On-time performance', 78, '%'), ('Customer satisfaction', 84, '%'))),
        ('easyjet-h126-liquidity', 'finance', 'Net cash rose while available liquidity declined',
         'The two numbers measure different aspects of the balance sheet. Liquidity includes cash and access to funding. Use the reported prior-year dates separately from the income statement period.',
         'easyJet group · 31 March 2026 and 31 March 2025', 'Printed page 2, balance sheet',
         (('Net cash, March 2026', 434, 'GBP million'), ('Net cash, March 2025', 327, 'GBP million'),
          ('Liquidity, March 2026', '4.7', 'GBP billion'), ('Liquidity, March 2025', '5.3', 'GBP billion'))),
        ('easyjet-h126-fleet', 'strategy', 'easyJet planned to retire its A319 fleet by FY29',
         'Management tied the planned retirement to larger aircraft and annual efficiency improvements. The disclosure states a forward plan; it does not verify completed aircraft deliveries or achieved savings.',
         'easyJet airline · issuer plan from May 2026', 'Printed page 1, execution priorities', ()),
    ),
    'lloyds-q326': (
        ('lloyds-q326-income', 'market', 'Other income moved in different directions across the divisions',
         'Retail and Insurance, Pensions and Investments recorded 10% and 14% growth respectively. Commercial Banking fell 3% as lower markets income outweighed gains in transaction banking and loan markets. These are movements in a defined income measure, not division-level profit.',
         'Lloyds Banking Group divisions · underlying other income, 9M FY26 against 9M FY25',
         'Printed page 7, review of performance, underlying other income',
         (('Retail', 10, '%'), ('Insurance, Pensions and Investments', 14, '%'), ('Commercial Banking', -3, '%'))),
        ('lloyds-q326-curve', 'timeline', 'Lloyds completed the Curve acquisition in May 2026',
         'Lloyds said the acquisition used seven basis points of capital in the capital reconciliation. Completion does not establish future integration results, costs or buying decisions.',
         'Lloyds Banking Group · May transaction, reported in Q3 2026',
         'Printed page 10, capital and capital reconciliation',
         (('Capital used for the acquisition', 7, 'basis points'),)),
        ('lloyds-q326-capital', 'strategy', 'Capital growth and risk-weighted assets moved together',
         'The group reported 153 basis points of CET1 capital generation in the first nine months, partially offset by customer-lending-led growth in risk-weighted assets. The September closing CET1 ratio also reflects capital distributions.',
         'Lloyds Banking Group · 9M capital flow and September closing ratio',
         'Printed page 10, capital reconciliation',
         (('Capital generation', 153, 'basis points'), ('CET1 ratio at 30 September', '13.3', '%'),
          ('Risk-weighted assets at 30 September', '247.4', 'GBP billion'))),
    ),
    'national-grid-h127': (
        ('grid-h127-profit', 'finance', 'UK transmission and distribution followed different profit paths',
         'Transmission statutory operating profit rose £337m (41.6%), while distribution fell £11m (2.3%). Both are on an actual-currency basis and on a matched half-year window. The comparison does not identify a tariff or profit margin.',
         'National Grid UK Electricity Transmission and Distribution · actual-currency statutory operating profit',
         'Printed page 3, financial performance',
         (('Transmission HY27', 1147, 'GBP million'), ('Transmission HY26', 810, 'GBP million'),
          ('Distribution HY27', 477, 'GBP million'), ('Distribution HY26', 488, 'GBP million'))),
        ('grid-h127-connections', 'operations', 'Transmission brought new generation and storage onto the network',
         'The issuer reported 2.5 GW of connections energised during the half year, including Uskmouth battery storage and Sofia offshore wind. The individual examples are part of the aggregate, not new capacity to add to it.',
         'National Grid UK Electricity Transmission · reported half-year energisations',
         'Printed page 4, capital delivery',
         (('All reported energisations', '2.5', 'GW'), ('Sofia offshore wind', '1.4', 'GW'),
          ('Uskmouth battery storage', '0.35', 'GW'))),
        ('grid-h127-projects', 'timeline', 'UK transmission projects moved through different delivery stages',
         'The issuer reported September completion of the Grain to Tilbury main tunnel, end-of-October development consent for Sea Link and early-November consent submissions for Eastern Green Links 3 and 4. A submitted application, consent and completed work are separate milestones.',
         'National Grid UK Electricity Transmission · September to November 2026',
         'Printed page 4, capital delivery', ()),
        ('grid-h127-people', 'people', 'Recruitment rose alongside a simplified executive structure',
         'National Grid reported reducing the Group Executive Committee from 13 to eight members in August and recruiting more than 3,600 people in the half, including over 400 graduates and apprentices. The recruited headcount is a flow rather than a net workforce increase.',
         'National Grid group · reported half-year recruitment and August operating model',
         'Printed page 7, Leadership, People and Performance', ()),
    ),
    'bt': (
        ('bt-unit-ebitda', 'market', 'Openreach and Consumer account for distinct earnings streams',
         'Openreach and Consumer reported separate adjusted EBITDA amounts using BT’s presentation. Other units and group eliminations mean this selection cannot be added up as Group EBITDA.',
         'BT Group · selected reporting units, FY26 adjusted EBITDA',
         'Printed page 3, customer-facing unit updates',
         (('Openreach', 4225, 'GBP million'), ('Consumer', 2602, 'GBP million'),
          ('Business', 1266, 'GBP million'))),
        ('bt-fy26-workforce', 'people', 'BT reported lower labour resource and network energy use',
         'The issuer cited a 7% reduction in total labour resource to 108,000 and a 6% year-on-year reduction in network energy use. Total labour resource is the issuer’s measure. It should not be substituted for payroll headcount.',
         'BT Group · FY26 issuer transformation measures',
         'Printed page 1, strategic priorities',
         (('Total labour resource', 108000, 'reported'), ('Network energy use reduction', 6, '%'))),
    ),
}

# Supplier research, R1. Preserve the separate retrieval date for this batch.
DOCUMENTS.update({'r1-ib': ('IBM',
           'https://newsroom.ibm.com/2026-10-21-IBM-RELEASES-THIRD-QUARTER-RESULTS',
           'IBM Q3 results • segment results',
           '2026-10-21',
           'Q3 2026',
           'issuer_results',
           '7fff8783a66711edbb27f272bf924b97fc25154fa59ad0ee916dd1a84be4d40f',
           'https://newsroom.ibm.com/',
           'First-party factual review. Publication dates for filings refer to filing date. Undated pages '
           'carry inspection date only.'),
 'r1-accounts': ('IBM United Kingdom Limited',
                 'https://find-and-update.company-information.service.gov.uk/company/00741598/filing-history/MzUzNTI0Njg2N2FkaXF6a2N4/document',
                 'IBM United Kingdom Limited • FY2025 strategic report pp 2–4',
                 '2026-08-03',
                 'FY2025',
                 'regulatory_filing',
                 'cca1f9d9b469cef7a415005b067fe53392357cd50071d3ba97d522f5fddc775e',
                 'https://find-and-update.company-information.service.gov.uk/',
                 'First-party factual review. Publication dates for filings refer to filing date. Undated '
                 'pages carry inspection date only.'),
 'r1-aws': ('IBM',
            'https://newsroom.ibm.com/2026-12-09-ibm-and-aws-launch-new-transformation-group-to-help-enterprises-scale-certified-ai-agents-and-prepare-for-quantum-risks',
            'IBM and AWS • Transformation Group launch',
            '2026-12-09',
            '2026-12-09',
            'issuer_announcement',
            'f6328838467de12a09bd9804e0aa4732af9a85b683e7e065da240831592a3e56',
            'https://newsroom.ibm.com/',
            'First-party factual review. Publication dates for filings refer to filing date. Undated pages '
            'carry inspection date only.'),
 'r1-sbi': ('IBM',
            'https://www.ibm.com/case-studies/state-bank-of-india',
            'IBM • State Bank of India case study',
            None,
            'March 2022',
            'issuer_announcement',
            '47ca51b8659128dc711feeea0717bd51f5e2dbd7a93529bec1d334263f387fbd',
            'https://www.ibm.com/',
            'First-party factual review. Publication dates for filings refer to filing date. Undated pages '
            'carry inspection date only.'),
 'r1-sc': ('Sopra Steria Group',
           'https://www.soprasteria.com/about-us',
           'Sopra Steria • Group overview',
           None,
           'Undated page inspected 14 December 2026',
           'issuer_announcement',
           '9b5f659c1a2e046a287b8e0b86381caf24621208edf92b3e5020b412a67290d9',
           'https://www.soprasteria.com/',
           'First-party factual review. Publication dates for filings refer to filing date. Undated pages '
           'carry inspection date only.'),
 'r1-sop': ('Sopra Steria Group',
            'https://www.soprasteria.com/docs/librariesprovider2/sopra-steria-corporate/finance/cp-fi/29102026_sop_q326-revenues_eng.pdf',
            'Sopra Steria Q3 revenue',
            '2026-10-29',
            'Q3 2026',
            'issuer_results',
            '33aa2c35ba8136ff538a3b478ada2b5941dc08dcc73eb2c2f61003af29e51f1d',
            'https://www.soprasteria.com/',
            'First-party factual review. Publication dates for filings refer to filing date. Undated pages '
            'carry inspection date only.'),
 'r1-gov': ('Sopra Steria Group',
            'https://www.soprasteria.com/docs/librariesprovider2/sopra-steria-corporate/finance/cp-fi/08122026_sopra_steria_governance_en.pdf',
            'Board announcement • governance',
            '2026-12-08',
            '2026-12-08',
            'issuer_announcement',
            '3bc9442d0eea6825153cf9f4a73eff5bc5b839b586b76c75b5b7d9dcd41c8e16',
            'https://www.soprasteria.com/',
            'First-party factual review. Publication dates for filings refer to filing date. Undated pages '
            'carry inspection date only.'),
 'r1-sa': ('Sopra Steria Limited',
           'https://find-and-update.company-information.service.gov.uk/company/04077975/filing-history/MzUyNzMxODUyNGFkaXF6a2N4/document',
           'Sopra Steria Limited • FY2025 strategic report pp 2–6',
           '2026-06-19',
           'FY2025',
           'regulatory_filing',
           'dcd886b6d93103aa75ddfe7ff0fc50e215122b9af60138d57369c5a5b280e9b2',
           'https://find-and-update.company-information.service.gov.uk/',
           'First-party factual review. Publication dates for filings refer to filing date. Undated pages '
           'carry inspection date only.'),
 'r1-psc': ('Companies House',
            'https://find-and-update.company-information.service.gov.uk/company/08460577/persons-with-significant-control',
            'Companies House • Shared Services Connected Ltd (08460577)',
            None,
            'Undated page inspected 14 December 2026',
            'regulatory_filing',
            '92af126c03b9cfe526ca753f859c58e729b9fb94915d893ae968d13e53f9a804',
            'https://find-and-update.company-information.service.gov.uk/',
            'First-party factual review. Publication dates for filings refer to filing date. Undated pages '
            'carry inspection date only.'),
 'r1-clients': ('SSCL',
                'https://sscl.com/our-clients/',
                'SSCL • clients',
                None,
                'Undated page inspected 14 December 2026',
                'issuer_announcement',
                '05df634e9525095670946076ef9f55abe19167abc65ea592379ef3ebfb8d3dfd',
                'https://sscl.com/',
                'First-party factual review. Publication dates for filings refer to filing date. Undated pages '
                'carry inspection date only.'),
 'r1-ss': ('SSCL',
           'https://www.sscl.com/',
           'SSCL • services',
           None,
           'Undated page inspected 14 December 2026',
           'issuer_announcement',
           '75416c648ad6516dc10b5e72015c832d072bfe09ff0583e6deeb5a351011056e',
           'https://www.sscl.com/',
           'First-party factual review. Publication dates for filings refer to filing date. Undated pages '
           'carry inspection date only.'),
 'r1-nhs': ('NHS SBS',
            'https://www.sbs.nhs.uk/about/',
            'NHS Shared Business Services • about',
            None,
            'Undated page inspected 14 December 2026',
            'issuer_announcement',
            '4c7c7a186fa31da753a0b1cc08fd576b63ac0160f7c7964a0a969a37a7d8c1f7',
            'https://www.sbs.nhs.uk/',
            'First-party factual review. Publication dates for filings refer to filing date. Undated pages '
            'carry inspection date only.'),
 'r1-fa': ('NHS SBS',
           'https://www.sbs.nhs.uk/services/finance-and-accounting/fa-and-ep2p-service/',
           'NHS SBS • finance and accounting',
           None,
           'Undated page inspected 14 December 2026',
           'issuer_announcement',
           'a95d496e4ee7ae0d1d85f426d8023f0059892b023a5218a61236ded3ba712f94',
           'https://www.sbs.nhs.uk/',
           'First-party factual review. Publication dates for filings refer to filing date. Undated pages '
           'carry inspection date only.')})
ORGANISATION_SOURCES.update({'ibm': ('r1-ib', 'r1-accounts', 'r1-aws', 'r1-sbi'),
 'sopra-steria': ('r1-sc', 'r1-sop', 'r1-gov', 'r1-sa', 'r1-psc', 'r1-clients', 'r1-ss', 'r1-nhs', 'r1-fa')})
ROWS.update({'r1-ib': (('r1-ib',
            'finance',
            'IBM • Group and segments',
            'International Business Machines Corporation (NYSE IBM) reported $17.1bn revenue in Q3 2026 under '
            'chair, president and CEO Arvind Krishna. Software ($7.8bn) includes Red Hat hybrid cloud, data '
            'and automation. Infrastructure ($3.7bn) includes IBM Z and support. IBM Consulting ($5.3bn) spans '
            'Strategy and Technology and Intelligent Operations. Consulting was flat as reported but grew 2% '
            'at constant currency. These are selected segments, not an exhaustive reconciliation.',
            'IBM • Group and segments',
            'IBM Q3 results • segment results',
            ()),),
 'r1-accounts': (('r1-accounts',
                  'finance',
                  'IBM • UK entity',
                  'IBM United Kingdom Limited (00741598) is a subsidiary of International Business Machines '
                  'Corporation. FY2025 revenue rose 10.7% to £3,370.7m, while operating profit fell from '
                  '£99.7m to £65.5m. Infrastructure profitability weighed on gross margin. The company cites '
                  'price, technical innovation, trust and service as competitive factors. These figures cover '
                  'this company, not UK Consulting.',
                  'IBM • UK entity',
                  'IBM United Kingdom Limited • FY2025 strategic report pp 2–4',
                  ()),),
 'r1-aws': (('r1-aws',
             'strategy',
             'IBM Consulting • delivery and partners',
             'IBM identifies Mohamad Ali as head of Consulting. Joint teams with AWS plan to modernise core '
             'systems and apply auditable agents to regulated operations using technologies including Amazon '
             'Bedrock. Quantum Safe Transformation Services on AWS targets cryptography migration. Southwest '
             'Gas describes modernisation and resilience work, not adoption of every new service.',
             'IBM Consulting • delivery and partners',
             'IBM and AWS • Transformation Group launch',
             ()),),
 'r1-sbi': (('r1-sbi',
             'technology',
             'IBM • banking delivery',
             'IBM describes State Bank of India’s digital platform using API Connect, App Connect and MQ and '
             'lists IBM Consulting among solution components. This historical Indian reference supports an '
             'integration capability, not a UK customer claim.',
             'IBM • banking delivery',
             'IBM • State Bank of India case study',
             ()),),
 'r1-sc': (('r1-sc',
            'market',
            'Sopra Steria • identity',
            'Sopra Steria Group is listed on Euronext Paris (SOP). Its group identity does not identify the '
            'supplier on a UK purchase order.',
            'Sopra Steria • identity',
            'Sopra Steria • Group overview',
            ()),),
 'r1-sop': (('r1-sop',
             'finance',
             'Sopra Steria • Group and UK reporting',
             'Q3 2026 Group revenue was €1,420.1m, up 4.3% organically. The UK reporting unit contributed '
             '€232.3m, up 8.2% organically against a weak comparator. NHS SBS and next-generation business '
             'process services grew. Management expected a weaker Q4 comparison. The release names Rajesh '
             'Krishnamurthy as CEO at the time.',
             'Sopra Steria • Group and UK reporting',
             'Sopra Steria Q3 revenue • pp 1–2',
             ()),),
 'r1-gov': (('r1-gov',
             'people',
             'Sopra Steria • succession',
             'The board chaired by Pierre Pasquier announced Rajesh Krishnamurthy’s immediate departure. Éric '
             'Pasquier takes interim executive management. Hervé Forestier is due to become Group CEO by 12 '
             'May 2027. Check the effective appointment before attributing decisions to him.',
             'Sopra Steria • succession',
             'Board announcement • governance',
             ()),),
 'r1-sa': (('r1-sa',
            'finance',
            'Sopra Steria • UK economics',
            'Sopra Steria Limited (04077975) is a UK trading and holding company. FY2025 turnover fell to '
            '£436.398m from £462.979m and profit before tax to £35.830m from £70.695m. Management cites '
            'contract completions, platform investment and delays. These entity accounts cover a different '
            'perimeter and period from the UK reporting unit.',
            'Sopra Steria • UK economics',
            'Sopra Steria Limited • FY2025 strategic report pp 2–6',
            ()),
           ('r1-sa-delivery',
            'operations',
            'Sopra Steria • UK delivery',
            'The company reports a Defra cloud award, continued work on National Highways’ traffic information '
            'service and migration of over 22 clients to its ServiceNow platform. It describes Microsoft, AWS '
            'and Salesforce practices and public spending constraints on consulting through Sopra Steria Next. '
            'The award does not establish an open procurement.',
            'Sopra Steria • UK delivery',
            'Sopra Steria Limited • FY2025 strategic report pp 3, 6',
            ())),
 'r1-psc': (('r1-psc',
             'partners',
             'SSCL • control',
             'Sopra Steria Limited is registered as controlling at least 75% of shares and votes in Shared '
             'Services Connected Ltd. The register threshold alone does not give an exact stake.',
             'SSCL • control',
             'Companies House • Shared Services Connected Ltd (08460577)',
             ()),),
 'r1-clients': (('r1-clients',
                 'partners',
                 'SSCL • public services',
                 'SSCL lists the Metropolitan Police Service and Construction Industry Training Board among '
                 'its customers. Confirm contract scope and expiry separately.',
                 'SSCL • public services',
                 'SSCL • clients',
                 ()),),
 'r1-ss': (('r1-ss',
            'operations',
            'SSCL • delivery',
            'Shared Services Connected Ltd trades as SSCL and provides public sector finance, HR, payroll, '
            'procurement and pension administration.',
            'SSCL • delivery',
            'SSCL • services',
            ()),),
 'r1-nhs': (('r1-nhs',
             'partners',
             'NHS SBS • joint venture',
             'NHS Shared Business Services describes a joint venture involving the Department of Health and '
             'Social Care and Sopra Steria. Confirm the legal counterparty and procurement route independently '
             'of SSCL.',
             'NHS SBS • joint venture',
             'NHS Shared Business Services • about',
             ()),),
 'r1-fa': (('r1-fa',
            'technology',
            'NHS SBS • finance',
            'NHS SBS markets finance and electronic purchase-to-pay services and describes reconciliation '
            'automation with NCL and UiPath. This is a delivery reference, not a universal technology '
            'requirement.',
            'NHS SBS • finance',
            'NHS SBS • finance and accounting',
            ()),)})

DOCUMENTS['r1-io'] = (
    'Companies House', 'https://find-and-update.company-information.service.gov.uk/company/00741598/officers',
    'IBM United Kingdom Limited • Current officers', None, 'Register inspected 14 December 2026',
    'regulatory_filing', '9b898977a25121d08da53bd87cec6cd32071ac3c004b5d605aad53f9ac8ee142',
    'https://find-and-update.company-information.service.gov.uk/', 'Selected corporate roles only.',
)
ORGANISATION_SOURCES['ibm'] += ('r1-io',)
ROWS['r1-io'] = (
    ('r1-io', 'people', 'IBM United Kingdom Limited • Statutory accountability',
     'The register lists Leon Butler (appointed 8 January 2025) and Andrew Baldwin (1 June 2026) among active directors. A board appointment does not establish Consulting sales or contract authority.',
     'IBM United Kingdom Limited', 'Officers • active directors', ()),
)

DOCUMENTS['r1-so'] = (
    'Companies House', 'https://find-and-update.company-information.service.gov.uk/company/04077975/officers',
    'Sopra Steria Limited • Current officers', None, 'Register inspected 14 December 2026',
    'regulatory_filing', '5588bc4200b12bea9e6b8df29590564c97fd5e43dca595a7dbc0bb371adbf9af',
    'https://find-and-update.company-information.service.gov.uk/', 'Selected corporate roles only.',
)
ORGANISATION_SOURCES['sopra-steria'] += ('r1-so',)
ROWS['r1-so'] = (
    ('r1-so', 'people', 'Sopra Steria Limited • Statutory accountability',
     'The register lists Mark Hildreth (appointed 1 April 2026) and Craig Wilson (1 July 2026) among active directors. Confirm delegation separately for subsidiaries and joint ventures.',
     'Sopra Steria Limited', 'Officers • active directors', ()),
)

ROWS['r1-sa'] += (
    ('r1-sa-finance-services', 'partners', 'Sopra Steria Financial Services Limited',
     'The UK parent identifies this subsidiary in its financial services business and reports expanding platform-based debt management into remediation during 2025. Verify the regulated entity and permission scope before discussing delivery.',
     'UK financial services subsidiary', 'FY2025 strategic report p 2', ()),
)

RETRIEVED = {
    'r1-ib': '2026-12-14T19:54:01Z',
    'r1-accounts': '2026-12-14T19:54:44Z',
    'r1-aws': '2026-12-14T19:54:01Z',
    'r1-sbi': '2026-12-14T19:54:43Z',
    'r1-sc': '2026-12-14T19:54:22Z',
    'r1-sop': '2026-12-14T19:54:03Z',
    'r1-gov': '2026-12-14T19:54:02Z',
    'r1-sa': '2026-12-14T19:55:22Z',
    'r1-psc': '2026-12-14T19:55:11Z',
    'r1-clients': '2026-12-14T19:54:22Z',
    'r1-ss': '2026-12-14T19:54:01Z',
    'r1-nhs': '2026-12-14T19:54:43Z',
    'r1-fa': '2026-12-14T19:55:12Z',
    'r1-io': '2026-12-14T20:03:15Z',
    'r1-so': '2026-12-14T20:03:15Z',
}

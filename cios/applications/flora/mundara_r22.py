"""R2.2 statutory accounts, buyer-side research and distinct service propositions."""

DOCUMENTS = {'r2-next-deloitte': ('Deloitte LLP',
                      'https://find-and-update.company-information.service.gov.uk/company/OC303675/filing-history/MzU1MDA4MzY4M2FkaXF6a2N4/document',
                      'Deloitte LLP consolidated revenue reached £5.809bn',
                      '2026-10-13',
                      'Year ended 31 May 2026',
                      'regulatory_filing',
                      '372a0fc935c87faae4084766ab8a40321c5757ab98d78e74602a324e7cc488c7',
                      'https://find-and-update.company-information.service.gov.uk/',
                      'Original public document inspected. Explicit reporting perimeter retained; no '
                      'inference of commercial authority.'),
 'r2-next-equal-experts': ('Equal Experts UK Limited',
                           'https://find-and-update.company-information.service.gov.uk/company/06191086/filing-history/MzQ5NTIwMDEwNWFkaXF6a2N4/document',
                           'Equal Experts reported higher group sales and a lower operating margin',
                           '2025-12-18',
                           'Year ended 31 March 2025',
                           'regulatory_filing',
                           '0d2012b9ad316779606175f91ed049e8ab97419d8736c70e49b7f577876347d8',
                           'https://find-and-update.company-information.service.gov.uk/',
                           'Original public document inspected. Explicit reporting perimeter retained; no '
                           'inference of commercial authority.'),
 'r2-next-ntt-data': ('NTT DATA UK Limited',
                      'https://find-and-update.company-information.service.gov.uk/company/03085018/filing-history/MzU1MjU4MTkzMWFkaXF6a2N4/document',
                      'NTT DATA UK Limited reported reduced revenue and a 0.7% operating margin',
                      '2026-10-26',
                      'Year ended 31 March 2026',
                      'regulatory_filing',
                      'a505b027f9d337724faf0a4188a57c435f9600312357932c019dc4f000f8d515',
                      'https://find-and-update.company-information.service.gov.uk/',
                      'Original public document inspected. Explicit reporting perimeter retained; no '
                      'inference of commercial authority.'),
 'r2-next-version-1': ('Version 1 Solutions Limited',
                       'https://find-and-update.company-information.service.gov.uk/company/03438874/filing-history/MzU0NzU4OTk0NGFkaXF6a2N4/document',
                       'Version 1 Solutions Limited reported £199.1m of turnover',
                       '2026-09-25',
                       'Year ended 31 December 2025',
                       'regulatory_filing',
                       '0405afad72ad9f99d00a5a8d3808c227893c1955106578956bd47c4e85485b5b',
                       'https://find-and-update.company-information.service.gov.uk/',
                       'Original public document inspected. Explicit reporting perimeter retained; no '
                       'inference of commercial authority.'),
 'r2-next-fujitsu': ('Fujitsu Services Limited',
                     'https://find-and-update.company-information.service.gov.uk/company/00096056/filing-history/MzQ4NjU5NjIzMGFkaXF6a2N4/document',
                     'Fujitsu describes three delivery lines and a proposed platform separation',
                     '2025-10-28',
                     'Year ended 31 March 2025',
                     'regulatory_filing',
                     '8ab0fd8cca31a515e3a2c2d186b75ae11d13601f5127725cf5f499e3b936c542',
                     'https://find-and-update.company-information.service.gov.uk/',
                     'Original public document inspected. Explicit reporting perimeter retained; no '
                     'inference of commercial authority.'),
 'r2-next-po-horizon': ('Department for Business and Trade',
                        'https://www.gov.uk/government/publications/post-office-future-technology-portfolio-summary-business-case/summary-business-case',
                        'Post Office set out two lots for the Fujitsu Horizon exit',
                        '2026-07-14',
                        'July 2026 summary business case',
                        'issuer_announcement',
                        'c2408bc6196c049681d25bda7c0e17de24109179883e6bb59684611ab3ac4bac',
                        'https://www.gov.uk/',
                        'Original public document inspected. Explicit reporting perimeter retained; no '
                        'inference of commercial authority.'),
 'r2-next-ibm-cloudability': ('IBM Apptio',
                              'https://www.apptio.com/products/cloudability/',
                              'IBM Apptio · IBM Cloudability · Cloud cost allocation',
                              None,
                              'Undated product documentation, inspected December 2026',
                              'issuer_announcement',
                              'b37d2e68f57e960da06a50d70a9800f6e49917693b2a75de87ede2bc5b62c928',
                              'https://www.apptio.com/',
                              'Original public document inspected. Explicit reporting perimeter retained; '
                              'no inference of commercial authority.'),
 'r2-next-ibm-watsonx-data': ('IBM',
                              'https://www.ibm.com/products/watsonx-data',
                              'IBM · IBM watsonx.data · Open-format lakehouse',
                              None,
                              'Undated product documentation, inspected December 2026',
                              'issuer_announcement',
                              '66ac993f1fea9b8e04dd2596c247490d08f675072950d682b7d50bb9182b5831',
                              'https://www.ibm.com/',
                              'Original public document inspected. Explicit reporting perimeter retained; '
                              'no inference of commercial authority.'),
 'r2-next-ibm-turbonomic': ('IBM',
                            'https://www.ibm.com/products/turbonomic',
                            'IBM · IBM Turbonomic · Policy-controlled workload rightsizing',
                            None,
                            'Undated product documentation, inspected December 2026',
                            'issuer_announcement',
                            'e3eed3fc9322de6b50f346e678d703887c09faaec4a02628f5f32f2873e25b93',
                            'https://www.ibm.com/',
                            'Original public document inspected. Explicit reporting perimeter retained; no '
                            'inference of commercial authority.'),
 'r2-next-sopra-mortgage': ('Sopra Steria UK',
                            'https://www.soprasteria.co.uk/transformation/end-2-end-financial-services/mortgage-and-loan-business-process-services',
                            'Sopra Steria UK · Sopra Steria · Mortgage and loan servicing',
                            None,
                            'Undated product documentation, inspected December 2026',
                            'issuer_announcement',
                            'ed23d49120903cab4effdfa7dd727b3f2ac6e9535807fa478dd7324a391ec235',
                            'https://www.soprasteria.co.uk/',
                            'Original public document inspected. Explicit reporting perimeter retained; no '
                            'inference of commercial authority.'),
 'r2-next-sopra-savings': ('Sopra Steria UK',
                           'https://www.soprasteria.co.uk/transformation/end-2-end-financial-services/savings-business-process-services',
                           'Sopra Steria UK · Sopra Steria · Savings operations',
                           None,
                           'Undated product documentation, inspected December 2026',
                           'issuer_announcement',
                           '36c8b956402111f9e39a1ffe9d3aa8c7733643af0685b9448c3c822a4d879d24',
                           'https://www.soprasteria.co.uk/',
                           'Original public document inspected. Explicit reporting perimeter retained; no '
                           'inference of commercial authority.')}

ROWS = {'r2-next-deloitte': (('r2-next-deloitte-finance',
                       'finance',
                       'Deloitte LLP consolidated revenue reached £5.809bn',
                       'The consolidated income statement reports £5,809m in revenue and £854m in '
                       'operating profit, versus £5,676m and £776m respectively in the prior year. This is '
                       'the Deloitte LLP consolidation, which separately reports insurance revenue. The '
                       'figures do not measure Technology consulting turnover.',
                       'Deloitte LLP group consolidation · GBP million',
                       'Consolidated income statement, printed page 16',
                       (('Revenue FY26', 5809, 'GBP million'),
                        ('Revenue FY25', 5676, 'GBP million'),
                        ('Operating profit FY26', 854, 'GBP million'),
                        ('Operating profit FY25', 776, 'GBP million'))),
                      ('r2-next-deloitte-governance',
                       'people',
                       'Deloitte LLP discloses UK delivery and oversight responsibilities',
                       'The Report to the Members assigns service delivery, strategy and financial '
                       'performance to the Chief Executive and UK Executive Group. Audit oversight is '
                       'separate. Confirm the applicable practice and engagement leader rather than '
                       'attributing client delivery to the wider Deloitte NSE board.',
                       'Deloitte LLP group governance during FY26',
                       'Report to the Members, Governance and Management',
                       ())),
 'r2-next-equal-experts': (('r2-next-equal-finance',
                            'finance',
                            'Equal Experts reported higher group sales and a lower operating margin',
                            'The group strategic report puts revenue at £210m versus £203.1m. Operating '
                            'margin fell to 9.2% from 13.9%. Management attributes the decline mainly to '
                            'people investment and identifies increased UK government work, particularly '
                            'at Defra, as a sales contributor. The group figures do not disclose '
                            'individual contracts or UK-only turnover.',
                            'Equal Experts UK Limited group · FY25 and FY24',
                            'Group strategic report, printed page 1',
                            (('Group revenue FY25', 210, 'GBP million'),
                             ('Group revenue FY24', 203.1, 'GBP million'),
                             ('Group operating margin FY25', 9.2, '%'),
                             ('Group operating margin FY24', 13.9, '%'))),
                           ('r2-next-equal-delivery',
                            'operations',
                            'Equal Experts describes a UK associate-led delivery model',
                            'The group describes using an associate network particularly in the UK, '
                            'alongside employee growth across India, South Africa and the US. It '
                            'identifies UK off-payroll rules as a material regulatory risk. For a '
                            'procurement review, separate employment status, delivery location and '
                            'data-access obligations.',
                            'Equal Experts UK Limited group · FY25 strategic report',
                            'Group strategic report, Outlook and Principal risks',
                            ())),
 'r2-next-ntt-data': (('r2-next-ntt-finance',
                       'finance',
                       'NTT DATA UK Limited reported reduced revenue and a 0.7% operating margin',
                       'Company revenue fell 1.4% from the prior year. Its reported operating margin fell '
                       'from 0.8% to 0.7%. Management describes client pricing pressure offset partly by '
                       'higher-value services and access to regional and global delivery centres. The '
                       'margins are company measures rather than rates for every UK and Ireland operating '
                       'company.',
                       'NTT DATA UK Limited · FY26 versus FY25',
                       'Strategic report, printed page 2',
                       (('Revenue change', -1.4, '%'),
                        ('Operating margin FY26', 0.7, '%'),
                        ('Operating margin FY25', 0.8, '%'))),
                      ('r2-next-ntt-model',
                       'operations',
                       'NTT DATA UK Limited describes a shared UK and Ireland leadership structure',
                       'The company reports that UK and Ireland cluster leadership covers three operating '
                       'companies under NTT DATA Inc. Delivery access to group regional and global centres '
                       'can expand capacity, while the named contracting entity and responsibility for '
                       'data handling still need to be established on each programme.',
                       'NTT DATA UK Limited · cluster description as reported for FY26',
                       'Strategic report, printed page 2',
                       ())),
 'r2-next-version-1': (('r2-next-version-finance',
                        'finance',
                        'Version 1 Solutions Limited reported £199.1m of turnover',
                        'Reported company turnover was £199.1m versus £147.5m and the pre-tax loss was '
                        '£24.0m versus £18.7m, rounded. The current loss includes a £33.0m impairment of '
                        'subsidiary investments. These figures are for the named trading company, and the '
                        'impairment cannot be read as a trading deterioration for the whole group.',
                        'Version 1 Solutions Limited company only · 2025 versus 2024',
                        'Strategic report, Review of the Business',
                        (('2025 turnover', 199.1, 'GBP million'),
                         ('2024 turnover', 147.5, 'GBP million'),
                         ('2025 pre-tax result', -24.0, 'GBP million'),
                         ('2024 pre-tax result', -18.7, 'GBP million'))),
                       ('r2-next-version-perimeter',
                        'strategy',
                        'Version 1 realigned its trading-company perimeter',
                        'The company reports transferring several subsidiary investments to its immediate '
                        'parent, Version 1 Software UK Limited, on 23 December 2025. The filing says the '
                        'company remains an IT consultancy trading company. Confirm the actual supplier '
                        'entity before comparing group scale or contract exposure.',
                        'Version 1 Solutions Limited · December 2025 restructuring',
                        'Strategic report, Principal Activities',
                        ())),
 'r2-next-fujitsu': (('r2-next-fujitsu-services-model',
                      'operations',
                      'Fujitsu describes three delivery lines and a proposed platform separation',
                      'In its FY25 filing the company separates IT Services, Enterprise Platform Services '
                      'and Platform. It describes the enterprise platform line as modernising mainframe '
                      'delivery and reports a plan to move the Platform business into a separate group '
                      'during FY26. Verify the post-reorganisation contracting perimeter before comparing '
                      'delivery capabilities or exposure.',
                      'Fujitsu Services Limited only · FY25 filing and reported plans',
                      'Strategic report, Corporate restructuring and Operating Model',
                      ()),),
 'r2-next-po-horizon': (('r2-next-po-horizon',
                         'partners',
                         'Post Office set out two lots for the Fujitsu Horizon exit',
                         'The published business case separates taking over and transforming the existing '
                         'Horizon system from introducing an off-the-shelf EPOS system for branches. Its '
                         'delivery approach calls for milestone-linked payments and strategic lotting. It '
                         'describes the transition and procurement strategy. Check current notices for '
                         'award, term or delivery status.',
                         'Post Office Future Technology Portfolio · Fujitsu Exit project',
                         'Commercial case, procurement approach and contract management',
                         ()),),
 'r2-next-ibm-cloudability': (('r2-next-ibm-cloudability',
                               'technology',
                               'IBM Cloudability · Cloud cost allocation',
                               'Cloudability documents allocation of cloud and container spend, commitment '
                               'analysis, forecasting and budget alerts. This supports a '
                               'cost-accountability investigation where the buyer has reliable billing and '
                               'tagging inputs.',
                               'IBM Apptio product or service description',
                               'Features: cost allocation, budgets and forecasts, commitment-based '
                               'discounts',
                               ()),),
 'r2-next-ibm-watsonx-data': (('r2-next-ibm-watsonx-data',
                               'technology',
                               'IBM watsonx.data · Open-format lakehouse',
                               'IBM documents Presto and Spark engines and open table formats including '
                               'Iceberg. Evaluate workload portability and governance using an actual '
                               'workload and its data-residency constraints.',
                               'IBM product or service description',
                               'Features and open lakehouse architecture',
                               ()),),
 'r2-next-ibm-turbonomic': (('r2-next-ibm-turbonomic',
                             'technology',
                             'IBM Turbonomic · Policy-controlled workload rightsizing',
                             'IBM describes mapping resource dependencies and executing policy-driven '
                             'resource actions for VMs and Kubernetes workloads. Evaluate human approval '
                             'and rollback on a representative environment before enabling automated '
                             'changes.',
                             'IBM product or service description',
                             'Application resource management and Kubernetes cost optimisation',
                             ()),),
 'r2-next-sopra-mortgage': (('r2-next-sopra-mortgage',
                             'technology',
                             'Sopra Steria · Mortgage and loan servicing',
                             'The UK service page describes designing and deploying mortgage and lending '
                             'business process services for banks and building societies, with an '
                             'outcome-based servicing model. Check the product book and retained '
                             'regulatory responsibilities.',
                             'Sopra Steria UK product or service description',
                             'Service overview and operating model',
                             ()),),
 'r2-next-sopra-savings': (('r2-next-sopra-savings',
                            'technology',
                            'Sopra Steria · Savings operations',
                            'The UK service page describes flexible savings operations that can scale with '
                            'demand and support customer attraction and retention. Ask how product rules, '
                            'staffing capacity and escalations are handled.',
                            'Sopra Steria UK product or service description',
                            'Service overview and operating model',
                            ()),)}

ORGANISATION_SOURCES = {'deloitte': ('r2-next-deloitte',),
 'equal-experts': ('r2-next-equal-experts',),
 'ntt-data': ('r2-next-ntt-data',),
 'version-1': ('r2-next-version-1',),
 'fujitsu': ('r2-next-fujitsu', 'r2-next-po-horizon'),
 'ibm': ('r2-next-ibm-cloudability', 'r2-next-ibm-watsonx-data', 'r2-next-ibm-turbonomic'),
 'sopra-steria': ('r2-next-sopra-mortgage', 'r2-next-sopra-savings')}

PORTFOLIO = (('ibm',
  'advisory-01',
  'IBM Cloudability · Cloud cost allocation',
  ('r2-next-ibm-cloudability',),
  'Cloudability documents allocation of cloud and container spend, commitment analysis, forecasting and '
  'budget alerts. This supports a cost-accountability investigation where the buyer has reliable billing '
  'and tagging inputs.',
  'Which allocation rules and cost ownership decisions are currently disputed?'),
 ('ibm',
  'data-01',
  'IBM watsonx.data · Open-format lakehouse',
  ('r2-next-ibm-watsonx-data',),
  'IBM documents Presto and Spark engines and open table formats including Iceberg. Evaluate workload '
  'portability and governance using an actual workload and its data-residency constraints.',
  'Which queries need migration, and what is the comparable cost and latency baseline?'),
 ('ibm',
  'cloud-01',
  'IBM Turbonomic · Policy-controlled workload rightsizing',
  ('r2-next-ibm-turbonomic',),
  'IBM describes mapping resource dependencies and executing policy-driven resource actions for VMs and '
  'Kubernetes workloads. Evaluate human approval and rollback on a representative environment before '
  'enabling automated changes.',
  'Which resource actions may run automatically under the customer’s policy and service objectives?'),
 ('sopra-steria',
  'managed-02',
  'Sopra Steria · Mortgage and loan servicing',
  ('r2-next-sopra-mortgage',),
  'The UK service page describes designing and deploying mortgage and lending business process services '
  'for banks and building societies, with an outcome-based servicing model. Check the product book and '
  'retained regulatory responsibilities.',
  'Which origination and servicing activities could move, and who remains accountable for regulated '
  'outcomes?'),
 ('sopra-steria',
  'managed-02',
  'Sopra Steria · Savings operations',
  ('r2-next-sopra-savings',),
  'The UK service page describes flexible savings operations that can scale with demand and support '
  'customer attraction and retention. Ask how product rules, staffing capacity and escalations are '
  'handled.',
  'Which savings-product lifecycle events drive peaks, and which service levels must remain in house?'))

RELATIONSHIPS = (('r2-next-fujitsu-post-office-exit',
  'fujitsu',
  'Post Office',
  '',
  'r2-next-po-horizon',
  'Buyer-side transition business case; two proposed lots',
  'engineering-02',
  'Which notices and award decisions establish the transition responsibilities and incumbent handover '
  'term?'),)

RETRIEVED = {'r2-next-deloitte': '2026-12-15T06:15:06Z',
 'r2-next-equal-experts': '2026-12-15T06:15:05Z',
 'r2-next-fujitsu': '2026-12-15T06:15:05Z',
 'r2-next-ntt-data': '2026-12-15T06:15:05Z',
 'r2-next-version-1': '2026-12-15T06:15:05Z',
 'r2-next-cgi': '2026-12-15T06:20:52Z',
 'r2-next-po-horizon': '2026-12-15T06:17:13Z',
 'r2-next-ibm-cloudability': '2026-12-15T06:17:06Z',
 'r2-next-ibm-watsonx-data': '2026-12-15T06:16:22Z',
 'r2-next-ibm-turbonomic': '2026-12-15T06:17:33Z',
 'r2-next-sopra-mortgage': '2026-12-15T06:17:57Z',
 'r2-next-sopra-savings': '2026-12-15T06:18:00Z'}

ROWS['r2-next-fujitsu'] += (
    (
        'r2-next-fujitsu-finance',
        'finance',
        'Fujitsu Services Limited reported a return to operating profit',
        'Revenue fell to £1,062.9m from £1,170.9m, while the operating result moved from a £139.5m loss '
        'to a £17.8m profit. These are the reported legal-entity results after rationalisation expenditure. '
        'They do not measure Fujitsu Group or the post-reorganisation scope.',
        'Fujitsu Services Limited only · year ended 31 March 2025 and prior year',
        'Statement of Profit or Loss, printed page 25',
        (('Revenue FY25', 1062.9, 'GBP million'), ('Revenue FY24', 1170.9, 'GBP million'),
         ('Operating result FY25', 17.8, 'GBP million'), ('Operating result FY24', -139.5, 'GBP million')),
    ),
)

DOCUMENTS['r2-next-cgi'] = (
    'CGI IT UK Limited',
    'https://find-and-update.company-information.service.gov.uk/company/00947968/filing-history/MzUzNDU3NTQ5MGFkaXF6a2N4/document',
    'CGI IT UK Limited statutory accounts',
    '2026-07-26', 'Year ended 30 September 2025', 'regulatory_filing',
    'b93ce46514b626e1ad5092fa62bfe88d8c47f1b6b6c99e3713cbbc15807aa2fb',
    'https://find-and-update.company-information.service.gov.uk/',
    'Company-only statutory results. Management attribution does not allocate growth to individual customers.',
)
ORGANISATION_SOURCES['cgi'] = ('r2-next-cgi',)
ROWS['r2-next-cgi'] = ((
    'r2-next-cgi-finance', 'finance', 'CGI IT UK Limited reported higher revenue and lower operating profit',
    'The company reported revenue of £1,115.1m versus £1,031.2m and operating profit of £174.1m versus '
    '£189.6m, rounded. The directors attribute revenue growth to both the BJSS acquisition and organic '
    'growth in government. The filing does not isolate the revenue or margin of the acquired business.',
    'CGI IT UK Limited legal entity · FY25 and FY24',
    'Strategic report, business review and key performance indicators',
    (('Revenue FY25', 1115.1, 'GBP million'), ('Revenue FY24', 1031.2, 'GBP million'),
     ('Operating profit FY25', 174.1, 'GBP million'), ('Operating profit FY24', 189.6, 'GBP million')),
),)

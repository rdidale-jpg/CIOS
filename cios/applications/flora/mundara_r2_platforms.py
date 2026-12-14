"""Batch B: bounded public facts from inspected first-party sources.

Publication, attribution, period and legal perimeter remain with each record.
These analytical rows do not create canonical identities, contracts or opportunities.
"""

DOCUMENTS = {'r2-platform-msft-annual': ('Microsoft',
                             'https://www.microsoft.com/investor/reports/ar26/',
                             'Microsoft FY2026 annual report',
                             '2026-10-14',
                             'FY ended 30 June 2026',
                             'issuer_results',
                             '513b5a3161adde8c8b2e7d0edc6723d34e9c652cc47d4ab43e6eeb84a84370d0',
                             'https://www.microsoft.com/',
                             'Global issuer disclosure. Cloud is a company-defined measure across product '
                             'lines.'),
 'r2-platform-sap-annual': ('SAP SE (SEC filing)',
                            'https://www.sec.gov/Archives/edgar/data/1000184/000110465926020058/sap-20251231x20f.htm',
                            'SAP 2025 Form 20-F',
                            None,
                            'Year ended 31 December 2025',
                            'regulatory_filing',
                            'd3b10b07f038425cdaa6e655598590d185d5d0ea1dec2d6a9144bab8d5c2c646',
                            'https://www.sec.gov/',
                            'Global consolidated IFRS report. Cloud revenue includes more than Cloud ERP '
                            'Suite.'),
 'r2-platform-sap-centrica': ('SAP',
                              'https://news.sap.com/uk/2026/05/centrica-adopts-rise-with-sap-to-support-ai-driven-transformation/',
                              'Centrica adopts RISE with SAP',
                              '2026-05-27',
                              'May 2026 announcement',
                              'issuer_announcement',
                              '5ffd2d53a73f5a85146e808e54d64ef13912f654ef73515c3baccca81ebe6c6e',
                              'https://news.sap.com/',
                              'Supplier announcement with attributed Centrica executive. Distinguishes '
                              'reported completion from a scheduled milestone.'),
 'r2-platform-oracle-lloyds': ('Oracle',
                               'https://www.oracle.com/news/announcement/lloyds-banking-group-expands-collaboration-with-oracle-to-support-tech-transformation-2025-03-20/',
                               'Lloyds and Oracle distributed database announcement',
                               '2025-03-20',
                               'March 2025 announcement',
                               'issuer_announcement',
                               '6dc75c4ad9077c09e6974793821d12dfd1f102fc0b20e09be6c483ed382024be',
                               'https://www.oracle.com/',
                               'Supplier release quoting a Lloyds CIO; deployment environments have '
                               'distinct roles.'),
 'r2-platform-salesforce-heathrow': ('Salesforce',
                                     'https://www.salesforce.com/news/stories/heathrow-airport-customer/',
                                     'Heathrow Customer 360 case',
                                     '2023-08-30',
                                     'August 2023 customer case',
                                     'issuer_announcement',
                                     '75952f3c6189a3bb48eb310b4fff2a27d6eb0989bae81bd808cbdc505f98ce6c',
                                     'https://www.salesforce.com/',
                                     'Vendor case with named Heathrow attribution. Describes '
                                     'period-specific service and retail scope.'),
 'r2-platform-aws-uk': ('Amazon UK',
                        'https://www.aboutamazon.co.uk/news/job-creation-and-investment/aws-plans-to-invest-8-billion-in-the-uk',
                        'AWS UK data centre investment plan',
                        '2024-09-10',
                        'Plan for 2024 to 2028',
                        'issuer_announcement',
                        '228d0fdf6fc1c4b412bdec057e31fc5b73ce97804b9a31c169e8a1b339141287',
                        'https://www.aboutamazon.co.uk/',
                        'Supplier-reported forward investment programme. Capex and opex are not separately '
                        'identified in this number.'),
 'r2-platform-aws-amzn-q3': ('Amazon.com Inc.',
                             'https://ir.aboutamazon.com/news-release/news-release-details/2026/Amazon-com-Announces-Third-Quarter-Results/default.aspx',
                             'Amazon Q3 2026 segment results',
                             '2026-10-29',
                             'Quarter ended September 30, 2026',
                             'issuer_results',
                             'f555944506cdc33db1ae4d6ab423cac30d7095409a568851f7f6c02bc2c638e0',
                             'https://ir.aboutamazon.com/',
                             'Worldwide segment figures; not consolidated group or UK-only sales.'),
 'r2-platform-google-john-lewis': ('Google Cloud',
                                   'https://cloud.google.com/blog/products/application-development/simplifying-platform-engineering-at-john-lewis-part-one',
                                   'Platform engineering at John Lewis',
                                   '2025-06-26',
                                   'June 2025 architecture case',
                                   'issuer_announcement',
                                   '3397deb450140bc41d3f0b89e4c0fd0cbc795f036b9c95f025e8dcbba33aedfc',
                                   'https://cloud.google.com/',
                                   'Case published on the provider site. Covers the John Lewis e-commerce '
                                   'platform, not the whole partnership.'),
 'r2-platform-snowflake-aviva': ('Snowflake',
                                 'https://www.snowflake.com/en/customers/all-customers/case-study/aviva/',
                                 'Aviva data migration to Snowflake',
                                 None,
                                 'Undated case inspected',
                                 'issuer_announcement',
                                 '18d94dbd6c89235d0ac779102cf1df81059c81280bee2b7035304a986e7460e9',
                                 'https://www.snowflake.com/',
                                 'Supplier case with named customer statements. Workload coverage is '
                                 'bounded to the described migration.'),
 'r2-platform-snowflake-fy26': ('Snowflake Inc.',
                                'https://investors.snowflake.com/news/news-details/2026/Snowflake-Reports-Financial-Results-for-the-Fourth-Quarter-and-Full-Year-of-Fiscal-2026/default.aspx',
                                'Snowflake FY2026 results',
                                '2026-02-25',
                                'FY ended January 31, 2026',
                                'issuer_results',
                                '40173f3e5a0639446b36edb7c38e8db2dcfad5a874b0e7b7102beca04bf286b2',
                                'https://investors.snowflake.com/',
                                'Worldwide full-year product revenue excludes professional services.'),
 'r2-platform-databricks-rr': ('Databricks',
                               'https://www.databricks.com/customers/rolls-royce',
                               'Rolls-Royce Civil Aerospace engine analytics',
                               None,
                               'Undated customer case inspected',
                               'issuer_announcement',
                               'f78365602a4c6c201f019cae361db4bef4984efcab45f67f4d6655d389ff742c',
                               'https://www.databricks.com/',
                               'Vendor case describing named live workload; no contract period or value '
                               'supplied.'),
 'r2-platform-nvidia-uk': ('NVIDIA',
                           'https://nvidianews.nvidia.com/news/nvidia-commits-250-million-to-advance-uk-agentic-safety-and-security-research-over-the-next-five-years',
                           'NVIDIA UK agentic safety research commitment',
                           '2026-10-13',
                           'Five-year programme announced in October 2026',
                           'issuer_announcement',
                           '3023dbdfc2b0ab476ef8c091698309c74aa607aa48edbc81ccf6ac5a7486ee09',
                           'https://nvidianews.nvidia.com/',
                           'Commitment is stated compute-access value. Provider selection and terms '
                           'remained to be agreed.'),
 'r2-platform-nvidia-fy26': ('NVIDIA Corporation',
                             'https://nvidianews.nvidia.com/news/nvidia-announces-financial-results-for-fourth-quarter-and-fiscal-2026',
                             'NVIDIA Q4 and FY2026 results',
                             '2026-02-25',
                             'FY ended January 25, 2026',
                             'issuer_results',
                             '2192ac6621509a96df4804b034eb4c1eab41520f3dac427c2b9f02ef791f7d51',
                             'https://nvidianews.nvidia.com/',
                             'Consolidated global FY figures and one quarter of Data Center revenue are '
                             'separate periods.'),
 'r2-platform-arm-fy26': ('Arm Holdings plc (SEC filing)',
                          'https://www.sec.gov/Archives/edgar/data/1973239/000197323926000097/arm-20260331.htm',
                          'Arm Holdings FY2026 Form 20-F',
                          None,
                          'FY ended March 31, 2026',
                          'regulatory_filing',
                          'a0cb93cb13135e3e305ea1bb8ff281fc78f8886cd3f691719b661616ad2684f0',
                          'https://www.sec.gov/',
                          'Worldwide SEC filing; separates licensing and royalty revenue from prospective '
                          'product activity.'),
 'r2-platform-cisco-overview': ('Cisco',
                                'https://www.cisco.com/c/en/us/about.html',
                                'Cisco product and company overview',
                                None,
                                'Undated company description inspected',
                                'issuer_announcement',
                                'da8b4da8808d0fe5c4cf9c080dd4278f6fd3d502eecb4f5d17a678ec7d2ebd90',
                                'https://www.cisco.com/',
                                'Issuer description of its available product categories. Does not identify '
                                'named deployments or regional revenue.'),
 'r2-platform-cisco-10k': ('Cisco Systems Inc. (SEC filing)',
                           'https://www.sec.gov/Archives/edgar/data/858877/000085887726000132/csco-20260725.htm',
                           'Cisco FY2026 Form 10-K',
                           '2026-09-02',
                           'FY ended July 25, 2026',
                           'regulatory_filing',
                           '008455de4ece3f52fec41c8f1287b65efdc69c94fe2d37caa29c0276699312db',
                           'https://www.sec.gov/',
                           'Consolidated and selected country reporting. UK product growth does not '
                           'establish local statutory turnover.'),
 'r2-platform-cisco-sdwan': ('Cisco',
                             'https://www.cisco.com/site/us/en/solutions/networking/sdwan/index.html',
                             'Cisco SD-WAN variants and named deployments',
                             None,
                             'Undated product overview inspected',
                             'issuer_announcement',
                             '078458a8887a7e64d0e40c67a474ccd20ee41c348da0710eceb4938ba250a058',
                             'https://www.cisco.com/',
                             'Offer and case descriptions are issuer statements; customer results and '
                             'contract terms are not independently verified.'),
 'r2-platform-oracle-10k': ('Oracle Corporation (SEC filing)',
                            'https://www.sec.gov/Archives/edgar/data/1341439/000119312526277521/orcl-20260531.htm',
                            'Oracle FY2026 Form 10-K',
                            '2026-06-22',
                            'FY ended May 31, 2026',
                            'regulatory_filing',
                            'cd22b697dd9f88ed134234c9dfed44a820e810e456c07472f053fab4fa96e98e',
                            'https://www.sec.gov/',
                            'Consolidated global results. Relative contribution to cloud growth uses '
                            'Oracle’s constant currency basis.'),
 'r2-platform-salesforce-10k': ('Salesforce Inc. (SEC filing)',
                                'https://www.sec.gov/Archives/edgar/data/1108524/000110852426000060/crm-20260131.htm',
                                'Salesforce FY2026 Form 10-K',
                                '2026-03-02',
                                'FY ended January 31, 2026',
                                'regulatory_filing',
                                '7b86fb43ca1dce0ed7e2f063b32e311a34c17367435dc48ff91b3c8d17d42524',
                                'https://www.sec.gov/',
                                'Worldwide GAAP. Subscription and support includes multiple product '
                                'offerings.'),
 'r2-platform-servicenow-10k': ('ServiceNow Inc. (SEC filing)',
                                'https://www.sec.gov/Archives/edgar/data/1373715/000137371526000007/now-20251231.htm',
                                'ServiceNow FY2025 Form 10-K',
                                '2026-01-29',
                                'Year ended December 31, 2025',
                                'regulatory_filing',
                                '1685b7f80f8d9f6618e578247b156a47b7e60d5bd7d25f622b1e71a85c9c4789',
                                'https://www.sec.gov/',
                                'Consolidated worldwide results. Excludes assumption that subscription '
                                'billing and revenue recognition happen at the same time.'),
 'r2-platform-google-10k': ('Alphabet Inc. (SEC filing)',
                            'https://www.sec.gov/Archives/edgar/data/1652044/000165204426000018/goog-20251231.htm',
                            'Alphabet 2025 Form 10-K',
                            '2026-02-05',
                            'Year ended December 31, 2025',
                            'regulatory_filing',
                            '6342ed563babd202898efa5c6da46c2ebdc787bc739c56c2c2da36cacfa08bc4',
                            'https://www.sec.gov/',
                            'Worldwide Google Cloud segment and consolidated group figures are separate '
                            'perimeters.'),
 'r2-platform-aws-bedrock': ('Amazon Web Services',
                             'https://aws.amazon.com/bedrock/',
                             'Amazon Bedrock model access and agent capabilities',
                             None,
                             'Undated product page inspected',
                             'issuer_announcement',
                             '2af1f7472d286512593d03728b410b25a4e6c44b6f063efea7e34335a52d4bbb',
                             'https://aws.amazon.com/',
                             'Provider product specifications include evolving and preview features. No '
                             'generalised deployment guarantees.'),
 'r2-platform-sap-btp': ('SAP',
                         'https://www.sap.com/products/technology-platform.html',
                         'SAP Business Technology Platform product portfolio',
                         None,
                         'Undated product page inspected',
                         'issuer_announcement',
                         '86bf66c5899fee534b1e80236a280de079d6a7b5d1d9ac9b64d5830c41e79e2a',
                         'https://www.sap.com/',
                         'SAP product documentation and supplier-authored examples. Scope and outcomes '
                         'need customer verification.'),
 'r2-platform-databricks-7b': ('Databricks',
                               'https://www.databricks.com/company/newsroom/press-releases/databricks-grows-80-yoy-surpasses-7b-revenue-run-rate-scales',
                               'Databricks Q2 growth and strategic funding update',
                               '2026-08-13',
                               'Q2 2026 run-rate disclosed in August 2026',
                               'issuer_announcement',
                               '446874c6745a54db8372b50ec5045defe2d4f2a5a6d5b523271a9f6b4957c315',
                               'https://www.databricks.com/',
                               'Private company figures from issuer publicity. Run-rate and financing are '
                               'not reported annual turnover.'),
 'r2-platform-databricks-850m': ('Databricks',
                                 'https://www.databricks.com/company/newsroom/press-releases/databricks-announces-850m-uk-investment-accelerate-enterprise-data',
                                 'Databricks UK investment and delivery plan',
                                 '2026-03-31',
                                 'Three-year plan announced March 2026',
                                 'issuer_announcement',
                                 '26e475fb39723b40deff008acdc01cd2a300a47055a349dc0d9cbaa383a16578',
                                 'https://www.databricks.com/',
                                 'Forward company commitment. UK investment, UK and Ireland workforce and '
                                 'EMEA hub cover different geographies.')}

RETRIEVED = {'r2-platform-msft-annual': '2026-12-14T22:23:50Z',
 'r2-platform-sap-annual': '2026-12-14T22:23:54Z',
 'r2-platform-sap-centrica': '2026-12-14T22:23:48Z',
 'r2-platform-oracle-lloyds': '2026-12-14T22:23:49Z',
 'r2-platform-salesforce-heathrow': '2026-12-14T22:23:50Z',
 'r2-platform-aws-uk': '2026-12-14T22:23:49Z',
 'r2-platform-aws-amzn-q3': '2026-12-14T22:24:48Z',
 'r2-platform-google-john-lewis': '2026-12-14T22:23:52Z',
 'r2-platform-snowflake-aviva': '2026-12-14T22:23:48Z',
 'r2-platform-snowflake-fy26': '2026-12-14T22:24:49Z',
 'r2-platform-databricks-rr': '2026-12-14T22:23:48Z',
 'r2-platform-nvidia-uk': '2026-12-14T22:23:48Z',
 'r2-platform-nvidia-fy26': '2026-12-14T22:24:48Z',
 'r2-platform-arm-fy26': '2026-12-14T22:23:50Z',
 'r2-platform-cisco-overview': '2026-12-14T22:23:50Z',
 'r2-platform-cisco-10k': '2026-12-14T22:27:49Z',
 'r2-platform-cisco-sdwan': '2026-12-14T22:27:25Z',
 'r2-platform-oracle-10k': '2026-12-14T22:27:50Z',
 'r2-platform-salesforce-10k': '2026-12-14T22:27:49Z',
 'r2-platform-servicenow-10k': '2026-12-14T22:27:48Z',
 'r2-platform-google-10k': '2026-12-14T22:27:48Z',
 'r2-platform-aws-bedrock': '2026-12-14T22:27:25Z',
 'r2-platform-sap-btp': '2026-12-14T22:27:25Z',
 'r2-platform-databricks-7b': '2026-12-14T22:30:12Z',
 'r2-platform-databricks-850m': '2026-12-14T22:30:12Z'}

ORGANISATION_SOURCES = {'microsoft': ('r2-platform-msft-annual',),
 'sap': ('r2-platform-sap-annual', 'r2-platform-sap-centrica', 'r2-platform-sap-btp'),
 'oracle': ('r2-platform-oracle-lloyds', 'r2-platform-oracle-10k'),
 'salesforce': ('r2-platform-salesforce-heathrow', 'r2-platform-salesforce-10k'),
 'servicenow': ('r2-platform-servicenow-10k',),
 'aws': ('r2-platform-aws-uk', 'r2-platform-aws-amzn-q3', 'r2-platform-aws-bedrock'),
 'google-cloud': ('r2-platform-google-john-lewis', 'r2-platform-google-10k'),
 'snowflake': ('r2-platform-snowflake-aviva', 'r2-platform-snowflake-fy26'),
 'databricks': ('r2-platform-databricks-rr', 'r2-platform-databricks-7b', 'r2-platform-databricks-850m'),
 'nvidia': ('r2-platform-nvidia-uk', 'r2-platform-nvidia-fy26'),
 'arm': ('r2-platform-arm-fy26',),
 'cisco': ('r2-platform-cisco-overview', 'r2-platform-cisco-10k', 'r2-platform-cisco-sdwan')}

ROWS = {'r2-platform-msft-annual': (('r2-platform-msft-annual-finance',
                              'finance',
                              'Azure growth sits within a larger Microsoft cloud mix',
                              'Microsoft reported $331.8bn in group revenue and $155.2bn in operating '
                              'income. Microsoft Cloud revenue was $214.4bn, while Azure exceeded $100bn '
                              'at 41% growth. Azure is within the cloud mix. Do not add those values or '
                              'use them as UK turnover.',
                              'Microsoft Corporation, worldwide consolidated FY2026',
                              'CEO shareholder letter; fiscal-year highlights',
                              (('Group revenue', '331.8', 'USD billion'),
                               ('Operating income', '155.2', 'USD billion'),
                               ('Microsoft Cloud revenue', '214.4', 'USD billion'),
                               ('Azure annual growth', '41', '%'))),
                             ('r2-platform-msft-annual-strategy',
                              'strategy',
                              'Copilot adoption changes the integration questions',
                              'Microsoft reported more than 30 million paid Microsoft 365 Copilot seats '
                              'and described Work IQ as its business-context layer. A paid seat does not '
                              'establish active use or a measured productivity gain. Test where workload, '
                              'identity and data controls must stay portable.',
                              'Global product strategy and company-reported paid seats',
                              'CEO shareholder letter; Work IQ and Copilot',
                              ())),
 'r2-platform-sap-annual': (('r2-platform-sap-annual-finance',
                             'finance',
                             'Cloud ERP Suite led SAP’s growth',
                             'Global revenue increased from €34.176bn in 2024 to €36.800bn in 2025. Cloud '
                             'rose from €17.141bn to €21.023bn and Cloud ERP Suite reached €18.119bn. '
                             'Cloud ERP Suite is part of cloud revenue. The figures are not SAP UK '
                             'turnover or customer expenditure.',
                             'SAP group; FY2024 and FY2025 IFRS',
                             'Item 5, operating results; total revenue and cloud components',
                             (('2024 total revenue', '34.176', 'EUR billion'),
                              ('2025 total revenue', '36.800', 'EUR billion'),
                              ('2024 cloud revenue', '17.141', 'EUR billion'),
                              ('2025 cloud revenue', '21.023', 'EUR billion'),
                              ('2025 Cloud ERP Suite revenue', '18.119', 'EUR billion'))),
                            ('r2-platform-sap-annual-delivery',
                             'operations',
                             'The term of a cloud subscription shapes SAP revenue recognition',
                             'SAP describes service revenue from continuously available SaaS, PaaS, IaaS '
                             'or premium cloud support. Most offerings are recognised across the '
                             'contracted service period. Split the ERP subscription, implementation and '
                             'provider infrastructure responsibilities when estimating migration '
                             'economics.',
                             'SAP group; FY2025 revenue policy',
                             'Consolidated financial statements, note A.1',
                             ())),
 'r2-platform-sap-centrica': (('r2-platform-sap-centrica-centrica',
                               'partners',
                               'Centrica’s RISE decision followed a Business Data Cloud milestone',
                               'SAP reports a first Business Data Cloud go-live in February 2026. It '
                               'separately reports Centrica’s RISE decision, initially in finance, and a '
                               'July 2026 target. Microsoft and systems integrators are referenced without '
                               'named integrator ownership. Verify which milestones were subsequently '
                               'delivered.',
                               'Centrica corporate services; supplier report with customer attribution',
                               'Announcement and Darren Miles statement',
                               ()),),
 'r2-platform-oracle-lloyds': (('r2-platform-oracle-lloyds-lloyds',
                                'partners',
                                'Lloyds selects two Oracle database deployment environments',
                                'Oracle reports Lloyds adopted Database@Azure for Oracle database services '
                                'in Azure data centres and Exadata Cloud@Customer for a number of '
                                'databases in its own estate. This describes a multicloud design and does '
                                'not identify a separate Microsoft implementation award, a delivery '
                                'partner, volume or completed whole-estate migration.',
                                'Lloyds Banking Group; Oracle report quoting the customer',
                                'Opening release and remarks from Joe Soule',
                                ()),
                               ('r2-platform-oracle-lloyds-product',
                                'technology',
                                'Database@Azure and Cloud@Customer place service delivery differently',
                                'Database@Azure couples Oracle database infrastructure with Azure data '
                                'centres. Exadata Cloud@Customer places the service in the customer data '
                                'centre. Discovery should compare operational responsibilities and '
                                'migration windows for each placement.',
                                'Oracle public product descriptions in customer announcement',
                                'Deployment descriptions and product background',
                                ())),
 'r2-platform-salesforce-heathrow': (('r2-platform-salesforce-heathrow-heathrow',
                                      'partners',
                                      'Heathrow brings retail and passenger workflows together',
                                      'Salesforce describes Marketing Cloud for targeted communications, '
                                      'Service Cloud for enquiry handling and Commerce Cloud for airport '
                                      'retail. It identifies Capgemini as integration lead across those '
                                      'clouds. An Einstein deal cited in 2023 had a two-year term; current '
                                      'coverage and any renewal require confirmation.',
                                      'Heathrow Airport digital passenger and retail services; supplier '
                                      'case',
                                      'Passenger messaging, service and integration sections',
                                      ()),),
 'r2-platform-aws-uk': (('r2-platform-aws-uk-investment',
                         'strategy',
                         'AWS plans build-and-operate investment in UK data centres',
                         'AWS announced an £8bn 2024–28 plan for building, operating and maintaining UK '
                         'data centres. Its supply-chain impact estimates address construction, '
                         'engineering, telecoms and facility work. The announcement is a plan and does not '
                         'show actual spend or a procurement award.',
                         'AWS UK operations; forward plan 2024–28',
                         'Primary investment announcement',
                         (('Planned build, operate and maintain investment', '8', 'GBP billion'),)),),
 'r2-platform-aws-amzn-q3': (('r2-platform-aws-amzn-q3-finance',
                              'finance',
                              'AWS segment operating income grew alongside sales',
                              'Amazon reported AWS segment sales of $46.0bn, up 39% year over year. '
                              'Operating income was $17.8bn against $11.4bn in the prior-year quarter. The '
                              'figures cover the AWS segment globally and cannot be reconciled to UK local '
                              'spend from this release.',
                              'Amazon worldwide AWS reportable segment, Q3 2026 vs Q3 2025',
                              'Third-quarter segment financial highlights',
                              (('AWS segment sales', '46.0', 'USD billion'),
                               ('AWS operating income', '17.8', 'USD billion'),
                               ('Prior-year AWS operating income', '11.4', 'USD billion'))),),
 'r2-platform-google-john-lewis': (('r2-platform-google-john-lewis-john-lewis',
                                    'partners',
                                    'John Lewis uses GKE with platform guardrails',
                                    'The case describes moving away from a monolithic e-commerce platform '
                                    'to Google Kubernetes Engine, letting teams bring their own containers '
                                    'subject to shared controls. Pub/Sub and managed data services '
                                    'supplement GKE for selected workloads. The account does not extend to '
                                    'Waitrose or identify a new purchase.',
                                    'John Lewis retail e-commerce; provider-hosted case',
                                    'Bring your own container and product choice sections',
                                    ()),
                                   ('r2-platform-google-john-lewis-model',
                                    'operations',
                                    'A self-service platform relocates work across teams',
                                    'The case separates platform ownership from development-team '
                                    'responsibilities and describes managed messaging and storage as ways '
                                    'to lower the platform team’s operational burden. Validate incident '
                                    'handoffs and retained operational accountability before proposing '
                                    'similar changes.',
                                    'John Lewis e-commerce platform engineering',
                                    'Platform responsibilities and search feature example',
                                    ())),
 'r2-platform-snowflake-aviva': (('r2-platform-snowflake-aviva-aviva',
                                  'partners',
                                  'Aviva moves a defined data estate to Snowflake on AWS',
                                  'Snowflake attributes the migration of 1.3 PB to a joint delivery '
                                  'programme with its Professional Services team and NextPathway. AWS '
                                  'hosted the target estate. The case does not establish that all Aviva '
                                  'workloads moved from Oracle or that the same teams hold renewal '
                                  'responsibility.',
                                  'Aviva data programme; provider case with customer attribution',
                                  'Migration highlights and delivery partner section',
                                  (('Data migrated in the described programme', '1.3', 'PB'),)),
                                 ('r2-platform-snowflake-aviva-constraints',
                                  'operations',
                                  'Aviva’s migration criteria put portability next to speed',
                                  'The customer case outlines a cloud-native stack with support for '
                                  'multiple clouds, modular components and flexible connections. A later '
                                  'commercial investigation should test actual portability at workload '
                                  'level and separate it from the supplier’s performance claims.',
                                  'Aviva scoped migration; reported design criteria',
                                  'Aviva Zero to comprehensive data transformation',
                                  ())),
 'r2-platform-snowflake-fy26': (('r2-platform-snowflake-fy26-finance',
                                 'finance',
                                 'Snowflake sells usage rather than recognising all capacity evenly',
                                 'Snowflake reported $4,472.3m in FY2026 product revenue, up 29% from '
                                 'FY2025. Revenue reflects consumption of compute, storage and transfer; '
                                 'contracted capacity, remaining obligations and recognised product '
                                 'revenue measure different things.',
                                 'Snowflake worldwide FY2026 product revenue',
                                 'Fiscal 2026 table; Key Business Metrics',
                                 (('FY2026 product revenue', '4472.3', 'USD million'),
                                  ('Year-on-year product revenue growth', '29', '%'))),),
 'r2-platform-databricks-rr': (('r2-platform-databricks-rr-rolls-royce',
                                'partners',
                                'Rolls-Royce Civil Aerospace applies streaming analytics to engine '
                                'monitoring',
                                'Databricks describes Rolls-Royce processing streaming datasets, including '
                                'environmental measurements, for its in-service engines. The case gives a '
                                'bounded example of use and does not establish Databricks as an '
                                'enterprise-wide standard, identify a cloud contract, or report a '
                                'comparable causal performance baseline.',
                                'Rolls-Royce Civil Aerospace; provider-authored account',
                                'Rolls-Royce Civil Aerospace case summary',
                                ()),),
 'r2-platform-nvidia-uk': (('r2-platform-nvidia-uk-programme',
                            'strategy',
                            'NVIDIA’s UK commitment is compute access for research',
                            'NVIDIA announced a five-year compute donation valued at $250m and named work '
                            'with BOLD, SOFAIR and Imperial College London. It plans to deliver access '
                            'through UK-based NVIDIA Cloud Partners. The announcement leaves technical '
                            'architecture, supplier selection and commercial terms open.',
                            'UK research programme; vendor announcement with named research participants',
                            'Programme summary and partner delivery statement',
                            (('Announced compute-access value', '250', 'USD million'),)),),
 'r2-platform-nvidia-fy26': (('r2-platform-nvidia-fy26-finance',
                              'finance',
                              'Data Center accounts for most NVIDIA revenue in its fourth quarter',
                              'NVIDIA reported $215.9bn global revenue in FY2026, up 65%. Fourth-quarter '
                              'Data Center revenue was $62.3bn within quarterly total revenue of $68.1bn. '
                              'This concentration shows exposure to data-centre demand, without measuring '
                              'UK spend or programme utilisation.',
                              'NVIDIA consolidated FY2026 and Q4 FY2026',
                              'Press release opening financial measures',
                              (('FY2026 revenue', '215.9', 'USD billion'),
                               ('Q4 total revenue', '68.1', 'USD billion'),
                               ('Q4 Data Center revenue', '62.3', 'USD billion'))),),
 'r2-platform-arm-fy26': (('r2-platform-arm-fy26-finance',
                           'finance',
                           'Arm earns royalties on shipped chips and revenue from license arrangements',
                           'Arm reported $4,920m in total FY2026 revenue against $4,007m the prior year. '
                           'Royalties depend on customers’ shipments and agreed rates; licence and other '
                           'revenue responds to agreements and related timing. These reported figures are '
                           'global and do not estimate silicon sales or UK revenue.',
                           'Arm Holdings group, FY2026 and FY2025',
                           'Item 5, revenue drivers and consolidated results',
                           (('FY2026 group revenue', '4920', 'USD million'),
                            ('FY2025 group revenue', '4007', 'USD million'))),
                          ('r2-platform-arm-fy26-silicon',
                           'strategy',
                           'Arm’s own silicon extends its exposure beyond IP design',
                           'Arm reports introducing Arm AGI CPU in March 2026. The filing says sales of '
                           'Arm-designed silicon may put it in competition with some licensees and '
                           'increase its exposure to third-party fabrication, yields and supply '
                           'commitments. Introduction does not establish volume production or revenue.',
                           'Arm strategy and risk disclosure, March 2026 milestone',
                           'Items 3 and 4; production silicon risks and company business',
                           ())),
 'r2-platform-cisco-overview': (('r2-platform-cisco-overview-model',
                                 'operations',
                                 'Cisco combines connectivity with adjacent security and operational '
                                 'visibility',
                                 'Cisco describes a portfolio covering networking, security, '
                                 'collaboration, observability and cloud management. Those categories '
                                 'support different purchasing decisions. A network estate relationship '
                                 'alone is insufficient evidence that the customer chose Cisco for '
                                 'security, collaboration or observability.',
                                 'Cisco group product portfolio; company description',
                                 'Products and services section',
                                 ()),),
 'r2-platform-cisco-10k': (('r2-platform-cisco-10k-finance',
                            'finance',
                            'Cisco reported UK product revenue growing faster than the group',
                            'Cisco reported $63.3bn in global FY2026 revenue, up 12%. Product revenue rose '
                            '16%, while services were flat globally. UK product revenue increased 31%, a '
                            'growth rate for one revenue category. The filing does not use it as UK '
                            'statutory company turnover.',
                            'Cisco group and separately stated UK product fluctuation, FY2026 vs FY2025',
                            'Item 7, financial performance and geographic discussion',
                            (('Group revenue', '63.3', 'USD billion'),
                             ('Group revenue growth', '12', '%'),
                             ('UK product revenue growth', '31', '%'))),
                           ('r2-platform-cisco-10k-pressure',
                            'strategy',
                            'Cisco links cloud demand and product margin pressures to different drivers',
                            'Cisco attributes Americas service-provider and cloud product growth chiefly '
                            'to AI Infrastructure. It cites product mix and memory costs as factors '
                            'putting pressure on product gross margin. It reports global professional '
                            'services growth offsetting lower support-services revenue. Confirm whether '
                            'these shifts are visible separately in the UK.',
                            'Cisco group and Americas segment, FY2026',
                            'Item 7, gross margin and regional revenue analysis',
                            ())),
 'r2-platform-cisco-sdwan': (('r2-platform-cisco-sdwan-offer',
                              'technology',
                              'Cisco offers distinct cloud-managed and configurable SD-WAN variants',
                              'Cisco presents a simplified cloud-managed approach for lean IT and a more '
                              'configurable fabric for complex estates. Both have security controls, but '
                              'buyers need to compare operational control, segmentation and deployment '
                              'model before treating the variants as interchangeable.',
                              'Cisco product portfolio, vendor description',
                              'SD-WAN solutions comparison',
                              ()),
                             ('r2-platform-cisco-sdwan-nestle',
                              'partners',
                              'Nestlé standardises network management in Cisco’s case',
                              'Cisco describes a global Nestlé network transformation using SD-WAN across '
                              '1,700 sites. The vendor does not supply a separate UK site count, contract '
                              'expiry or third-party confirmation of the reported performance.',
                              'Nestlé global estate; issuer case cited on product overview',
                              'Nestlé customer use case',
                              (('Reported sites covered', '1700', 'sites'),)),
                             ('r2-platform-cisco-sdwan-united',
                              'partners',
                              'United Airlines uses SD-WAN for central network management',
                              'Cisco cites United Airlines using its SD-WAN for central network '
                              'management, improved visibility and automation across global operations. '
                              'This is a different airline from easyJet; no comparative performance, '
                              'purchase value or current contract term is established.',
                              'United Airlines global operations; Cisco account',
                              'United Airlines customer use case',
                              ())),
 'r2-platform-oracle-10k': (('r2-platform-oracle-10k-finance',
                             'finance',
                             'Cloud infrastructure drives the larger share of Oracle’s cloud growth',
                             'Oracle reported consolidated revenue of $67,357m in FY2026. The issuer '
                             'attributes 84% of its cloud revenue growth on a constant currency basis to '
                             'cloud infrastructure and 16% to applications. That split is of growth, '
                             'without implying an 84% infrastructure revenue share.',
                             'Oracle consolidated operations, FY2026 versus FY2025',
                             'Item 7, total revenue and cloud and software segment discussion',
                             (('FY2026 consolidated revenue', '67357', 'USD million'),
                              ('Infrastructure contribution to cloud growth', '84', '%'))),
                            ('r2-platform-oracle-10k-model',
                             'operations',
                             'Oracle reports cloud and software alongside hardware and services',
                             'Oracle separately reports cloud and software, hardware, and services '
                             'activities. It identifies Exadata as one of the drivers of hardware revenue '
                             'growth and consulting as driving part of the services increase. Check '
                             'product, hosting and service-line ownership before linking contract scope to '
                             'one business line.',
                             'Oracle global business lines, FY2026',
                             'Item 7 business results by reported activity',
                             ())),
 'r2-platform-salesforce-10k': (('r2-platform-salesforce-10k-finance',
                                 'finance',
                                 'Salesforce is predominantly subscription and support funded',
                                 'Salesforce reported FY2026 group revenue of $41,525m against $37,895m in '
                                 'FY2025. Subscription and support accounted for $39,388m in FY2026. These '
                                 'are consolidated results and do not indicate subscription economics of '
                                 'an individual UK product or customer.',
                                 'Salesforce worldwide consolidated GAAP',
                                 'Item 7, results of operations revenue categories',
                                 (('FY2026 total revenue', '41525', 'USD million'),
                                  ('FY2025 total revenue', '37895', 'USD million'),
                                  ('FY2026 subscription and support revenue', '39388', 'USD million'))),),
 'r2-platform-servicenow-10k': (('r2-platform-servicenow-10k-finance',
                                 'finance',
                                 'ServiceNow’s subscription business includes different hosting '
                                 'arrangements',
                                 'ServiceNow reported FY2025 total revenue of $13,278m, with $12,883m from '
                                 'subscriptions. Subscription revenue generally accrues across the term; '
                                 'it includes $492m recognised upfront for software delivered with '
                                 'self-hosted offerings. Do not treat all subscriptions as hosted '
                                 'recurring cash receipts.',
                                 'ServiceNow worldwide consolidated results, calendar 2025',
                                 'Item 7, revenues and self-hosted subscription discussion',
                                 (('2025 total revenue', '13278', 'USD million'),
                                  ('2025 subscription revenue', '12883', 'USD million'),
                                  ('2025 upfront self-hosted subscription revenue', '492', 'USD million'))),
                                ('r2-platform-servicenow-10k-ecosystem',
                                 'operations',
                                 'ServiceNow reports spending on its partner ecosystem',
                                 'ServiceNow attributes some cost growth in professional services and '
                                 'related activities to greater partner ecosystem spending. It cites '
                                 'headcount and support for regulated markets among factors behind higher '
                                 'subscription costs. This supports checking which delivery partner and '
                                 'environment are required in a regulated case.',
                                 'ServiceNow group cost commentary, calendar 2025',
                                 'Item 7, costs of subscription, professional services and other revenues',
                                 ())),
 'r2-platform-google-10k': (('r2-platform-google-10k-finance',
                             'finance',
                             'Infrastructure and platform services drove Google Cloud growth',
                             'Alphabet reported $58,705m Google Cloud segment revenue in 2025 against '
                             '$43,229m in 2024. It attributes the increase mainly to Google Cloud '
                             'Platform, with infrastructure and platform services accounting for much of '
                             'that growth. Figures are global and do not isolate UK turnover.',
                             'Alphabet worldwide Google Cloud reportable segment',
                             'Item 7, segment revenues and Google Cloud commentary',
                             (('2025 Google Cloud revenue', '58705', 'USD million'),
                              ('2024 Google Cloud revenue', '43229', 'USD million'))),
                            ('r2-platform-google-10k-investment',
                             'strategy',
                             'Alphabet increased infrastructure investment for wider group needs',
                             'Alphabet reported capital expenditure of $91.4bn in 2025 versus $52.5bn in '
                             '2024. It identifies technical infrastructure for AI among the drivers and '
                             'describes demand across internal and external uses. Do not assign the group '
                             'total to Google Cloud or to UK facilities.',
                             'Alphabet consolidated cash capital expenditure, 2024 and 2025',
                             'Liquidity and Capital Resources; technical infrastructure investment',
                             (('2025 group capital expenditure', '91.4', 'USD billion'),
                              ('2024 group capital expenditure', '52.5', 'USD billion')))),
 'r2-platform-aws-bedrock': (('r2-platform-aws-bedrock-offer',
                              'technology',
                              'Amazon Bedrock gives a choice of model families within AWS control '
                              'boundaries',
                              'AWS describes hosted model inference, evaluation and agent tooling with '
                              'shared IAM, networking and logging controls. Agent runtimes and '
                              'model-specific functionality differ in maturity. Check region, prompt '
                              'handling and model commitments separately from general product claims.',
                              'AWS product description, named offering only',
                              'Model choice, agent tooling and controls sections',
                              ()),),
 'r2-platform-sap-btp': (('r2-platform-sap-btp-integration',
                          'technology',
                          'SAP BTP separates integration and extensions from the core ERP',
                          'SAP groups Integration Suite connectors and APIs, Business Data Cloud, and SAP '
                          'Build capabilities under BTP. This is useful for distinguishing data and '
                          'integration work from the ERP migration itself. Product availability and '
                          'interface requirements should be checked by environment.',
                          'SAP BTP product scope; provider documentation',
                          'Integration, data and build product descriptions',
                          ()),
                         ('r2-platform-sap-btp-harrods',
                          'partners',
                          'Harrods is cited using SAP integration and process automation',
                          'SAP identifies Harrods in its case material for connecting systems with '
                          'Integration Suite and automating workflows with SAP Build Process Automation. '
                          'The case reference gives a product pairing without establishing all affected '
                          'retail operations or a current procurement.',
                          'Harrods, supplier-reported case reference',
                          'Customer success references',
                          ())),
 'r2-platform-databricks-7b': (('r2-platform-databricks-7b-finance',
                                'finance',
                                'Databricks reports usage run-rate separately from financing',
                                'Databricks reports that its Q2 revenue run-rate exceeded $7bn and that it '
                                'closed a $5bn funding round. A run-rate annualises a current pace and '
                                'does not establish booked annual revenue or revenue within a country. '
                                'Lakehouse and Lakebase run-rates are product submeasures.',
                                'Databricks, worldwide issuer-reported momentum',
                                'Financial momentum and strategic funding paragraphs',
                                ()),
                               ('r2-platform-databricks-7b-lakebase',
                                'technology',
                                'Lakebase is a managed PostgreSQL database for applications and agents',
                                'Databricks presents Lakebase as a serverless PostgreSQL store for '
                                'operational data inside application and agent workflows. Evaluate '
                                'compatibility, backups and lock-in separately from the surrounding '
                                'analytical warehouse and the company’s run-rate metrics.',
                                'Databricks product description, August 2026',
                                'Lakebase and agent architecture descriptions',
                                ()),
                               ('r2-platform-databricks-7b-genie',
                                'technology',
                                'Genie connects business questions to enterprise data',
                                'Databricks describes Genie as a conversational and task-oriented '
                                'interface over business data. Domain definitions, permission boundaries '
                                'and accepted answer quality are essential to evaluate it; the product '
                                'description is not evidence of delivered productivity.',
                                'Databricks product description, August 2026',
                                'Future of Data and AI; Genie',
                                ()),
                               ('r2-platform-databricks-7b-gateway',
                                'technology',
                                'Unity AI Gateway addresses multi-model governance and spend',
                                'Databricks describes Unity AI Gateway as a control layer for routing and '
                                'cost governance across models. Verify protected data flows, how budgets '
                                'are enforced, and whether gateway controls remain observable in existing '
                                'monitoring systems.',
                                'Databricks product description, August 2026',
                                'Future of Data and AI; Unity AI Gateway',
                                ())),
 'r2-platform-databricks-850m': (('r2-platform-databricks-850m-uk-investment',
                                  'strategy',
                                  'Databricks plans UK expansion including an EMEA base in London',
                                  'Databricks announced a plan to invest more than $850m in the UK over '
                                  'three years, with an expanded London base, local R&D and delivery '
                                  'capacity. The company’s workforce figure combines UK and Ireland. '
                                  'Forecast hiring and investment should be tracked against actual '
                                  'occupancy and hiring, which this release does not confirm.',
                                  'UK investment programme; workforce planning for UK and Ireland, March '
                                  '2026',
                                  'Announcement opening and Expanded office footprint',
                                  ()),
                                 ('r2-platform-databricks-850m-accountability',
                                  'people',
                                  'Databricks names UK and Ireland and EMEA leadership separately',
                                  'Michael Green is attributed as the UK and Ireland managing director and '
                                  'Samuel Bonamigo as SVP and general manager for EMEA. The expansion '
                                  'description distinguishes London delivery and research activity from '
                                  'engineering sites elsewhere in EMEA.',
                                  'Databricks UK and Ireland and EMEA executive roles at publication',
                                  'Executive quotes and expanded office section',
                                  ()))}

PORTFOLIO = (('microsoft',
  'software-02',
  'Dynamics 365 Contact Centre adviser adoption',
  ('r2-customer-easyjet-contact',),
  'Consider an airline contact centre with separate voice, digital channels and approved knowledge. Human '
  'review is a control point for generated replies.',
  'Which enquiry types require adviser approval, how will escalation be tested, and which data must stay '
  'in the current systems?'),
 ('sap',
  'strategic-complex-legacy-modernisation',
  'RISE with SAP for corporate-finance migration',
  ('r2-platform-sap-centrica-centrica',),
  'Assess workloads and partners separately from the ERP entitlement. An initial finance deployment need '
  'not cover supply-chain processes.',
  'Which finance milestones and compatibility constraints are confirmed, and what remains on legacy '
  'interfaces?'),
 ('oracle',
  'cloud-01',
  'Oracle Database@Azure migration',
  ('r2-platform-oracle-lloyds-product',),
  'Examine Azure facility placement when database services and application landing zones are being '
  'coordinated.',
  'Which databases can move to Azure, which latency or residency constraints apply, and who operates the '
  'landing zone?'),
 ('oracle',
  'cloud-01',
  'Exadata Cloud@Customer placement',
  ('r2-platform-oracle-lloyds-product', 'r2-platform-oracle-lloyds-lloyds'),
  'Consider placing database services in the customer facility where estate controls or adjacent systems '
  'constrain a move.',
  'Which workloads need customer-site placement, and who owns the network, maintenance and release '
  'boundaries?'),
 ('oracle',
  'software-01',
  'Oracle Fusion Cloud Applications for shared finance',
  ('r2-customer-nhs-sbs-oracle',),
  'Investigate a common finance platform where transaction handling and service hubs span multiple bodies.',
  'Who controls finance process templates and exceptions, and what migration and integration work '
  'remains?'),
 ('salesforce',
  'software-02',
  'Salesforce Service Cloud for passenger enquiries',
  ('r2-platform-salesforce-heathrow-heathrow',),
  'Review how enquiry resolution works across airport contacts, retail transactions and digital services.',
  'What is the currently contracted support scope and which services are delivered by the integration '
  'partner?'),
 ('salesforce',
  'engineering-02',
  'Commerce Cloud integration for airport retail',
  ('r2-platform-salesforce-heathrow-heathrow',),
  'Explore order and retail integration as a separate decision from customer enquiry automation.',
  'Which retailers, parking products and order interfaces are in scope, and which connections are already '
  'covered?'),
 ('servicenow',
  'managed-01',
  'ServiceNow Service Bridge for connected service management',
  ('r2-customer-bt-servicenow',),
  'Connect service workflows across telecom provider and customer operations with a defined support '
  'boundary.',
  'Which customers can connect to the shared workflow and who retains incident ownership across the '
  'boundary?'),
 ('servicenow',
  'data-02',
  'Now Assist for Telecom Service Management',
  ('r2-customer-bt-servicenow',),
  'The customer announcement describes a pilot for adviser workflows. Measure case handling and quality '
  'independently before rollout.',
  'How would the customer test case handling, accuracy, auditability and escalation quality before judging '
  'wider rollout?'),
 ('google-cloud',
  'cloud-01',
  'Google Kubernetes Engine with shared platform guardrails',
  ('r2-platform-google-john-lewis-john-lewis',),
  'Give e-commerce teams deployment independence while operating common platform safeguards and '
  'dependencies.',
  'Which teams need managed cluster capabilities, and what change controls and recovery tests will they '
  'share?'),
 ('google-cloud',
  'engineering-02',
  'Cloud Pub/Sub for e-commerce eventing',
  ('r2-platform-google-john-lewis-john-lewis', 'r2-platform-google-john-lewis-model'),
  'Use managed messaging for selected service dependencies where application teams need asynchronous '
  'handoffs.',
  'Which producers and consumers are affected, and what ordering, retention and operational response '
  'requirements apply?'),
 ('snowflake',
  'data-01',
  'Snowflake data modernisation with migration partners',
  ('r2-platform-snowflake-aviva-aviva', 'r2-platform-snowflake-fy26-finance'),
  'Separate workload migration, consumption costs and the operating model of a multi-cloud data estate.',
  'How will the customer compare stage-by-stage costs, prove portability and agree delivery '
  'responsibilities?'),
 ('databricks',
  'data-01',
  'Databricks streaming analytics for industrial monitoring',
  ('r2-platform-databricks-rr-rolls-royce',),
  'Explore a streaming workload with a service availability outcome and a clearly identifiable equipment '
  'population.',
  'Which telemetry is usable in real time, and how will operators measure benefit against their current '
  'baseline?'),
 ('nvidia',
  'frontier-01',
  'NVIDIA Cloud Partner accelerated research compute',
  ('r2-platform-nvidia-uk-programme',),
  'Assess research compute access through partners and distinguish workload selection from committed '
  'deployment.',
  'Which providers have been selected, what is the workload allocation, and what technical or security '
  'criteria constrain delivery?'),
 ('arm',
  'frontier-02',
  'Arm compute IP licensing for design integration',
  ('r2-platform-arm-fy26-finance', 'r2-platform-arm-fy26-silicon'),
  'Assess design, integration and software dependencies with separate licensing and royalty assumptions.',
  'Which IP and tools are needed, and how does the commercial model change between licensee design and '
  'buying Arm-designed silicon?'),
 ('cisco',
  'network-01',
  'Cisco SD-WAN common network fabric',
  ('r2-platform-cisco-sdwan-offer',),
  'Consider differentiated cloud-managed and configurable options according to security, operations and '
  'segmentation needs.',
  'Which locations need greater policy control, who is accountable for edge security, and when does '
  'existing WAN support change?'),
 ('aws',
  'data-02',
  'Amazon Bedrock model and agent evaluation',
  ('r2-platform-aws-bedrock-offer',),
  'Trial model choice and evaluation for one proposed workflow while retaining AWS account controls.',
  'Which model and region can meet the processing and logging obligations, and what baseline can the team '
  'use to evaluate cost and quality?'),
 ('sap',
  'engineering-02',
  'SAP Integration Suite APIs and events',
  ('r2-platform-sap-btp-integration',),
  'Separate integration and process compatibility work from the underlying ERP transition and its '
  'migration contract.',
  'Which endpoints and workflows need to remain independent of the core ERP timetable?'),
 ('sap',
  'engineering-01',
  'SAP Build Process Automation with Integration Suite',
  ('r2-platform-sap-btp-integration', 'r2-platform-sap-btp-harrods'),
  'Assess retail process automation where operating systems are already connected but exception paths '
  'remain manual.',
  'Who owns exceptions, and can the proposed workflow be measured independently from benefits attributed '
  'to system integration?'),
 ('databricks',
  'engineering-02',
  'Lakebase for application and agent state',
  ('r2-platform-databricks-7b-lakebase',),
  'Evaluate a bounded application or agent that needs PostgreSQL data and an explicit backup and recovery '
  'model.',
  'Where must application state reside, and what compatibility and interruption tolerances does the '
  'operational owner require?'),
 ('databricks',
  'data-02',
  'Genie enterprise data discovery',
  ('r2-platform-databricks-7b-genie',),
  'Test a conversational data interface against known definitions and accepted answers in one governed '
  'domain.',
  'Who owns the domain definitions and can the proposed access boundaries and answer quality be evaluated '
  'on known questions?'),
 ('databricks',
  'data-02',
  'Unity AI Gateway policy and consumption checks',
  ('r2-platform-databricks-7b-gateway',),
  'Explore monitoring and limits across multiple AI models where runtime behaviour and charges need to be '
  'traced.',
  'Which systems are already the authorities for budgets and audit events, and how will bypass or '
  'unexpected routing be identified?'))

RELATIONSHIPS = (('r2-platform-sap-centrica-programme',
  'sap',
  'Centrica',
  '',
  'r2-platform-sap-centrica-centrica',
  'Supplier report quoting Centrica. Programme decided, one data milestone reported, RISE target requires '
  'follow-up.',
  'strategic-complex-legacy-modernisation',
  'Confirm finance go-live and identify the systems integration owner.'),
 ('r2-platform-oracle-lloyds-programme',
  'oracle',
  'Lloyds Banking Group',
  'lloyds',
  'r2-platform-oracle-lloyds-lloyds',
  'Supplier report quoting customer CIO. Adoption announced; deployment scope and completion unconfirmed.',
  'cloud-01',
  'Which workloads will run in each location, and which delivery responsibilities remain internal?'),
 ('r2-platform-salesforce-heathrow-programme',
  'salesforce',
  'Heathrow Airport',
  '',
  'r2-platform-salesforce-heathrow-heathrow',
  'Supplier case quoting Heathrow and naming Capgemini integration. 2023 term; present renewal unknown.',
  'software-02',
  'Verify current cloud usage, delivery partner and renewal status before assuming any available scope.'),
 ('r2-platform-google-john-lewis-programme',
  'google-cloud',
  'John Lewis',
  '',
  'r2-platform-google-john-lewis-john-lewis',
  'Provider-hosted architecture case. Deployment recorded within e-commerce perimeter only.',
  'cloud-01',
  'Reconfirm GKE responsibilities, platform guardrails and events that need a resiliency review.'),
 ('r2-platform-snowflake-aviva-programme',
  'snowflake',
  'Aviva',
  '',
  'r2-platform-snowflake-aviva-aviva',
  'Supplier-reported implemented migration; AWS hosting and named delivery roles. Timing and renewal '
  'remain open.',
  'data-01',
  'Which migration phases or operational changes are confirmed separately by the customer?'),
 ('r2-platform-databricks-rolls-royce-programme',
  'databricks',
  'Rolls-Royce Civil Aerospace',
  '',
  'r2-platform-databricks-rr-rolls-royce',
  'Undated supplier-reported live use for a named workload. Geographic perimeter and contract status '
  'unknown.',
  'data-01',
  'Identify the workload owner and ascertain operational evidence independently of the vendor account.'),
 ('r2-platform-nvidia-imperial-research',
  'nvidia',
  'Imperial College London',
  '',
  'r2-platform-nvidia-uk-programme',
  'Vendor announces future research compute access. This is not an award to a cloud supplier.',
  'frontier-01',
  'Which delivery and commercial terms have been agreed since the announcement?'),
 ('r2-platform-cisco-nestle-network',
  'cisco',
  'Nestlé',
  '',
  'r2-platform-cisco-sdwan-nestle',
  'Provider case describes worldwide deployment. UK share and renewal unknown.',
  'network-01',
  'Check operational split by location and available customer confirmation.'),
 ('r2-platform-cisco-united-network',
  'cisco',
  'United Airlines',
  '',
  'r2-platform-cisco-sdwan-united',
  'Provider case describes a deployed network use. Time and contract scope are unknown.',
  'network-01',
  'Verify sites and security responsibilities directly with the airline before identifying additional '
  'scope.'),
 ('r2-platform-sap-harrods-integration',
  'sap',
  'Harrods',
  '',
  'r2-platform-sap-btp-harrods',
  'Supplier case reference identifies products in use; timing and independent workload details unknown.',
  'engineering-02',
  'Confirm which transactions and integration ownership are in scope.'))


"""Batch C reviewed public factual selections with source identity and scope."""

DOCUMENTS = {}
ROWS = {}
ORGANISATION_SOURCES = {}
RETRIEVED = {}

DOCUMENTS['r2-breadth-adobe'] = (
    'Adobe', 'https://www.adobe.com/uk/about-adobe.html',
    'Adobe · Creative Cloud, Acrobat and Firefly address different workflows', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', '19308fefcf25378c7bbe2496d8f9304d3dfaeb761118ba4b4ccd473181d41c24',
    'https://www.adobe.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['adobe'] = ('r2-breadth-adobe',)
ROWS['r2-breadth-adobe'] = (
    ('r2-breadth-adobe', 'technology', 'Creative Cloud, Acrobat and Firefly address different workflows',
     'Adobe’s UK-facing corporate page describes creative production, document workflows and generative AI through separate offerings. Check which products and licences a customer actually uses.',
     'Adobe', "Official page body", ()),
)
RETRIEVED['r2-breadth-adobe'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-autodesk'] = (
    'Autodesk', 'https://www.autodesk.com/company',
    'Autodesk · Design and make software spans several customer industries', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', '43c618226b4f1e6b1a997c1f75b718bf06f621acb16004e7d11b48357d815e37',
    'https://www.autodesk.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['autodesk'] = ('r2-breadth-autodesk',)
ROWS['r2-breadth-autodesk'] = (
    ('r2-breadth-autodesk', 'technology', 'Design and make software spans several customer industries',
     'Autodesk’s company description covers architecture, engineering, construction, manufacturing and media. Compare adoption by workflow before attributing value across industries.',
     'Autodesk', "Official page body", ()),
)
RETRIEVED['r2-breadth-autodesk'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-aveva'] = (
    'AVEVA', 'https://www.aveva.com/en/about/',
    'AVEVA · Industrial software has a distinct ownership boundary', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', 'a4ff89998d6d89cd4465516e9083a465b7034657dc0a89d7add9e975234b1af6',
    'https://www.aveva.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['aveva'] = ('r2-breadth-aveva',)
ROWS['r2-breadth-aveva'] = (
    ('r2-breadth-aveva', 'strategy', 'Industrial software has a distinct ownership boundary',
     'AVEVA identifies Schneider Electric as its owner and positions its software around industrial operations. Establish which legal entity supplies or supports a specific deployment.',
     'AVEVA', "Official page body", ()),
)
RETRIEVED['r2-breadth-aveva'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-ovhcloud'] = (
    'OVHcloud', 'https://www.ovhcloud.com/en-gb/about-us/',
    'OVHcloud · Cloud and dedicated infrastructure are separate offers', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', 'cd61e444e42eb54250ccaf05e842f745408fe921ef86e713eb0b35b64ca079dc',
    'https://www.ovhcloud.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['ovhcloud'] = ('r2-breadth-ovhcloud',)
ROWS['r2-breadth-ovhcloud'] = (
    ('r2-breadth-ovhcloud', 'technology', 'Cloud and dedicated infrastructure are separate offers',
     'OVHcloud describes public cloud, private cloud and dedicated servers. Where a customer requires UK hosting or operational control, check the terms and deployed region for the specific service.',
     'OVHcloud', "Official page body", ()),
)
RETRIEVED['r2-breadth-ovhcloud'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-rackspace'] = (
    'Rackspace', 'https://www.rackspace.com/en-gb/about/',
    'Rackspace · Rackspace combines cloud expertise and managed delivery', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', '9352c33f34e119983aab677781c4edb655ae0b9b72256797ec40dfcd31d64e8d',
    'https://www.rackspace.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['rackspace'] = ('r2-breadth-rackspace',)
ROWS['r2-breadth-rackspace'] = (
    ('r2-breadth-rackspace', 'operations', 'Rackspace combines cloud expertise and managed delivery',
     'Rackspace describes cloud services and technical expertise. Contract-level examination is needed to identify what Rackspace operates and what the underlying platform provider operates.',
     'Rackspace', "Official page body", ()),
)
RETRIEVED['r2-breadth-rackspace'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-digital-realty'] = (
    'Digital Realty', 'https://www.digitalrealty.com/data-centers/emea/london',
    'Digital Realty · London facilities have separate operating footprints', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', '01b63e6c1a721b543fc37af0f8cc64c0e0b6cb95cb8e0a7bf152725f4481ea72',
    'https://www.digitalrealty.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['digital-realty'] = ('r2-breadth-digital-realty',)
ROWS['r2-breadth-digital-realty'] = (
    ('r2-breadth-digital-realty', 'operations', 'London facilities have separate operating footprints',
     'Digital Realty lists London data-centre facilities. A local site search can narrow a colocation investigation; the listing does not establish power availability for a given workload.',
     'Digital Realty', "Official page body", ()),
)
RETRIEVED['r2-breadth-digital-realty'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-pulsant'] = (
    'Pulsant', 'https://www.pulsant.com/',
    'Pulsant · Pulsant combines edge infrastructure and colocation', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', '3d8cad471ae03a6934d0b34d8036222bb4b364e5d700af421afb2b4a0807d50d',
    'https://www.pulsant.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['pulsant'] = ('r2-breadth-pulsant',)
ROWS['r2-breadth-pulsant'] = (
    ('r2-breadth-pulsant', 'technology', 'Pulsant combines edge infrastructure and colocation',
     'Pulsant presents its UK edge platform and colocation services. Test workload locality and site connectivity against actual customer requirements.',
     'Pulsant', "Official page body", ()),
)
RETRIEVED['r2-breadth-pulsant'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-dell'] = (
    'Dell', 'https://www.dell.com/en-uk',
    'Dell · Dell UK sells computing equipment and infrastructure', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', '9358b38529f2a48bb15727c4d0547b070ad0b6affeb52f71b240a8fd56c3e805',
    'https://www.dell.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['dell'] = ('r2-breadth-dell',)
ROWS['r2-breadth-dell'] = (
    ('r2-breadth-dell', 'technology', 'Dell UK sells computing equipment and infrastructure',
     'Dell’s UK catalogue includes end-user computers and infrastructure products. Catalogue visibility alone cannot confirm which products are supplied to a customer under contract.',
     'Dell', "Official page body", ()),
)
RETRIEVED['r2-breadth-dell'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-cityfibre'] = (
    'CityFibre', 'https://cityfibre.com/about-us',
    'CityFibre · CityFibre builds and operates fibre infrastructure', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', '1c081d74ae8a9048752b153c47ddfdc35b914d14f3cfe466d977344e96c5212e',
    'https://cityfibre.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['cityfibre'] = ('r2-breadth-cityfibre',)
ROWS['r2-breadth-cityfibre'] = (
    ('r2-breadth-cityfibre', 'operations', 'CityFibre builds and operates fibre infrastructure',
     'CityFibre’s description concerns its network role. Retail provision and the network owner should be checked separately when reviewing service levels and buyer responsibility.',
     'CityFibre', "Official page body", ()),
)
RETRIEVED['r2-breadth-cityfibre'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-oqc'] = (
    'OQC', 'https://oqc.tech/company/',
    'OQC · OQC develops quantum computing systems', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', '06fd64b962160b6d4796fcb7689a6360863ce9a6e3ecd979fe343c80cd829741',
    'https://oqc.tech/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['oqc'] = ('r2-breadth-oqc',)
ROWS['r2-breadth-oqc'] = (
    ('r2-breadth-oqc', 'technology', 'OQC develops quantum computing systems',
     'OQC describes quantum hardware and computing access. Distinguish available systems from a claim that a specific enterprise workload has achieved commercial advantage.',
     'OQC', "Official page body", ()),
)
RETRIEVED['r2-breadth-oqc'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-nu-quantum'] = (
    'Nu Quantum', 'https://www.nu-quantum.com/about-us',
    'Nu Quantum · Nu Quantum addresses networking between quantum systems', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', '38b55da08fa95b51fd2ae1559970f0f22a615a822054e47c70d63d7cb406eefd',
    'https://www.nu-quantum.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['nu-quantum'] = ('r2-breadth-nu-quantum',)
ROWS['r2-breadth-nu-quantum'] = (
    ('r2-breadth-nu-quantum', 'technology', 'Nu Quantum addresses networking between quantum systems',
     'Nu Quantum describes quantum networking technology. This is a different delivery role from error correction or general-purpose quantum computing.',
     'Nu Quantum', "Official page body", ()),
)
RETRIEVED['r2-breadth-nu-quantum'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-lenovo'] = (
    'Lenovo', 'https://www.lenovo.com/gb/en/about/who-we-are/',
    'Lenovo · Lenovo’s device history spans PCs and smartphones', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', '118ab8c278bd6d7a576eb3daccef262dea7f818b5d4f1eff46369b7e1105726c',
    'https://www.lenovo.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['lenovo'] = ('r2-breadth-lenovo',)
ROWS['r2-breadth-lenovo'] = (
    ('r2-breadth-lenovo', 'technology', 'Lenovo’s device history spans PCs and smartphones',
     'Lenovo’s UK company history identifies its branded PCs and smartphone activities. This group history cannot establish the scope or contracting entity of a UK public award.',
     'Lenovo', "Official page body", ()),
)
RETRIEVED['r2-breadth-lenovo'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-vodafonethree'] = (
    'VodafoneThree', 'https://www.vodafonethree.com/about/',
    'VodafoneThree · The UK combination includes two networks', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', '3db12dc49a245f14db0e401098bf8fba528d80d5c496b8198343255d3c14feb4',
    'https://www.vodafonethree.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['vodafonethree'] = ('r2-breadth-vodafonethree',)
ROWS['r2-breadth-vodafonethree'] = (
    ('r2-breadth-vodafonethree', 'strategy', 'The UK combination includes two networks',
     'VodafoneThree describes the combined Vodafone and Three operation. Distinguish the combined organisation from a specific contract, service or brand.',
     'VodafoneThree', "Official page body", ()),
)
RETRIEVED['r2-breadth-vodafonethree'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-virgin-media-o2'] = (
    'Virgin Media O2', 'https://www.virginmediao2business.co.uk/about-us/',
    'Virgin Media O2 · Fixed and mobile services sit in one UK business organisation', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', '670fbd60984dabf9b5673ffd46db9b464507cb65c460c7d0845301707a7604aa',
    'https://www.virginmediao2business.co.uk/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['virgin-media-o2'] = ('r2-breadth-virgin-media-o2',)
ROWS['r2-breadth-virgin-media-o2'] = (
    ('r2-breadth-virgin-media-o2', 'operations', 'Fixed and mobile services sit in one UK business organisation',
     'Virgin Media O2 Business presents fixed and mobile services through the business organisation. Check the contracted service and whether the underlying capability is fixed or mobile.',
     'Virgin Media O2', "Official page body", ()),
)
RETRIEVED['r2-breadth-virgin-media-o2'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-intel'] = (
    'Intel', 'https://www.intel.com/content/www/us/en/content-details/868923/new-registered-address-for-intel-corporation-uk-limited.html',
    'Intel · Intel publishes an address notice for its UK entity', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', '41a543746e13d0f2cdf4fc064e3b73abae594f3acb65256ad15960a926367eaa',
    'https://www.intel.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['intel'] = ('r2-breadth-intel',)
ROWS['r2-breadth-intel'] = (
    ('r2-breadth-intel', 'people', 'Intel publishes an address notice for its UK entity',
     'Intel identifies Intel Corporation (UK) Limited in its registered address notice. This supports the entity’s identity, without establishing local manufacturing or commercial scale.',
     'Intel', "Official page body", ()),
)
RETRIEVED['r2-breadth-intel'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-workday'] = (
    'Workday', 'https://www.workday.com/en-gb/company/about-workday.html',
    'Workday · Workday links finance and people applications', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', '098e48158e774b72884764578404663f15aada8b22ae8735e8f89b403abae4b3',
    'https://www.workday.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['workday'] = ('r2-breadth-workday',)
ROWS['r2-breadth-workday'] = (
    ('r2-breadth-workday', 'technology', 'Workday links finance and people applications',
     'Workday presents finance and HR capabilities through its cloud applications. Compare the subscribed modules and the implementation partner’s responsibilities for a specific rollout.',
     'Workday', "Official page body", ()),
)
RETRIEVED['r2-breadth-workday'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-pega'] = (
    'Pega', 'https://www.pega.com/about',
    'Pega · Decisioning and workflow automation serve distinct needs', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', 'cd438aca96548e54dd8cf5eb8797a8c3671d7a6ad66f43c130fd8d0fa8990a27',
    'https://www.pega.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['pega'] = ('r2-breadth-pega',)
ROWS['r2-breadth-pega'] = (
    ('r2-breadth-pega', 'technology', 'Decisioning and workflow automation serve distinct needs',
     'Pega describes enterprise workflow automation and decisioning. Procurement investigation should distinguish platform licences from integration and operating services.',
     'Pega', "Official page body", ()),
)
RETRIEVED['r2-breadth-pega'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-access-group'] = (
    'Access Group', 'https://hgcapital.com/portfolio/access',
    'Access Group · Business management software spans several functions', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', '6a41e56c3b34a989d67c2b6244990492b4ef4d1663d6f03111f10e29f100300b',
    'https://hgcapital.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['access-group'] = ('r2-breadth-access-group',)
ROWS['r2-breadth-access-group'] = (
    ('r2-breadth-access-group', 'operations', 'Business management software spans several functions',
     'The publisher describes The Access Group’s software portfolio. Confirm the relevant product and customer sector before assuming it meets a specific operational requirement.',
     'Access Group', "Official page body", ()),
)
RETRIEVED['r2-breadth-access-group'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-oneadvanced'] = (
    'OneAdvanced', 'https://www.oneadvanced.com/about-us/',
    'OneAdvanced · Sector software and managed services are separate lines', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', '9cd225d6d6b8a61847ea2f8a3dff0d7ae2615428fbc62bb85c922eca93c035ff',
    'https://www.oneadvanced.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['oneadvanced'] = ('r2-breadth-oneadvanced',)
ROWS['r2-breadth-oneadvanced'] = (
    ('r2-breadth-oneadvanced', 'operations', 'Sector software and managed services are separate lines',
     'OneAdvanced describes industry software and managed services. Verify the relevant contracting scope before treating a software customer as a managed-service customer.',
     'OneAdvanced', "Official page body", ()),
)
RETRIEVED['r2-breadth-oneadvanced'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-openai'] = (
    'OpenAI', 'https://openai.com/index/introducing-openai-london/',
    'OpenAI · OpenAI announced a London office in June 2023', '2023-06-28', 'Publication dated 2023-06-28',
    'issuer_announcement', 'ff3f54447283fcca90d8cc1a2003ca9e9880d22956888724a126894207c19ef4',
    'https://openai.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['openai'] = ('r2-breadth-openai',)
ROWS['r2-breadth-openai'] = (
    ('r2-breadth-openai', 'strategy', 'OpenAI announced a London office in June 2023',
     'OpenAI describes London as its first international office. A dated operating footprint is separate from the legal entity or contractual terms of a UK deployment.',
     'OpenAI', "Official page body", ()),
)
RETRIEVED['r2-breadth-openai'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-anthropic'] = (
    'Anthropic', 'https://www.anthropic.com/company',
    'Anthropic · Claude is part of Anthropic’s product estate', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', '2757909f028605c2a38da6e677e838653c576b8aceb7d3c260e8b07346824b0b',
    'https://www.anthropic.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['anthropic'] = ('r2-breadth-anthropic',)
ROWS['r2-breadth-anthropic'] = (
    ('r2-breadth-anthropic', 'technology', 'Claude is part of Anthropic’s product estate',
     'Anthropic’s company page identifies Claude. Verify deployment route, operating responsibility and legal entity before treating a platform partnership as a customer contract.',
     'Anthropic', "Official page body", ()),
)
RETRIEVED['r2-breadth-anthropic'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-google-deepmind'] = (
    'Google DeepMind', 'https://deepmind.google/about/',
    'Google DeepMind · Google DeepMind develops AI systems within Google', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', '737b12ebf834286333b7dff49500e10b581f9ff7f2b7a54b2a7329108c578c4d',
    'https://deepmind.google/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['google-deepmind'] = ('r2-breadth-google-deepmind',)
ROWS['r2-breadth-google-deepmind'] = (
    ('r2-breadth-google-deepmind', 'technology', 'Google DeepMind develops AI systems within Google',
     'Google DeepMind describes research and products including Gemini. Treat it as part of Google’s ecosystem without counting it as a standalone independent supplier group.',
     'Google DeepMind', "Official page body", ()),
)
RETRIEVED['r2-breadth-google-deepmind'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-palo-alto-networks'] = (
    'Palo Alto Networks', 'https://www.paloaltonetworks.co.uk/company/what-we-do',
    'Palo Alto Networks · Network security is a distinct offered capability', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', 'a0b7e638addec2d98d351733250f04163bf2ca1d2cbce1d173abb914d895862a',
    'https://www.paloaltonetworks.co.uk/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['palo-alto-networks'] = ('r2-breadth-palo-alto-networks',)
ROWS['r2-breadth-palo-alto-networks'] = (
    ('r2-breadth-palo-alto-networks', 'technology', 'Network security is a distinct offered capability',
     'Palo Alto Networks describes security offerings. Catalogue claims establish positioning; test the proposed controls and workload perimeter before inferring security outcomes.',
     'Palo Alto Networks', "Official page body", ()),
)
RETRIEVED['r2-breadth-palo-alto-networks'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-fortinet'] = (
    'Fortinet', 'https://www.fortinet.com/uk/corporate/about-us/about-us',
    'Fortinet · Fortinet positions security and networking together', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', '270fe632f0c3ebf43a2a4a85df8e7f26c574f4f8d1fb40507f1a8536f066b995',
    'https://www.fortinet.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['fortinet'] = ('r2-breadth-fortinet',)
ROWS['r2-breadth-fortinet'] = (
    ('r2-breadth-fortinet', 'technology', 'Fortinet positions security and networking together',
     'Fortinet describes its security and networking portfolio. Determine the product, channel role and deployment perimeter before attributing any specific operational control.',
     'Fortinet', "Official page body", ()),
)
RETRIEVED['r2-breadth-fortinet'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-quantexa'] = (
    'Quantexa', 'https://www.quantexa.com/resources/holistic-view-of-financial-crime/',
    'Quantexa · Quantexa names banking financial-crime users', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', '342fe38115809e860bdb88baf05a62ccc1632f4741077599865e874710edb199',
    'https://www.quantexa.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['quantexa'] = ('r2-breadth-quantexa',)
ROWS['r2-breadth-quantexa'] = (
    ('r2-breadth-quantexa', 'partners', 'Quantexa names banking financial-crime users',
     'Quantexa’s publication discusses HSBC and Standard Chartered in the financial-crime context. The publisher is the supplier, so deployment geography, outcomes and current scope require customer confirmation.',
     'Quantexa', "Official page body", ()),
)
RETRIEVED['r2-breadth-quantexa'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-faculty'] = (
    'Faculty', 'https://faculty.ai/en-gb/industries/health-and-care',
    'Faculty · Faculty describes applied AI in health and care', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', 'fe54d744e2745327f4c1d952b0bf334ae4f18beafe091960b15c31b49e6c2495',
    'https://faculty.ai/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['faculty'] = ('r2-breadth-faculty',)
ROWS['r2-breadth-faculty'] = (
    ('r2-breadth-faculty', 'partners', 'Faculty describes applied AI in health and care',
     'Faculty describes AI work in health and care and NHS-facing applications. Check the specific NHS body, decision rights and independently measured operational impact.',
     'Faculty', "Official page body", ()),
)
RETRIEVED['r2-breadth-faculty'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-ncc-group'] = (
    'NCC Group', 'https://www.nccgroup.com/newsroom/ncc-group-completes-sale-of-escode/',
    'NCC Group · NCC completed the sale of Escode', '2026-05-29', 'Publication dated 2026-05-29',
    'issuer_announcement', '13db55f3214ed9c79bdd7671b37a16f084631be761b8ee6f9afe403380326a0f',
    'https://www.nccgroup.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['ncc-group'] = ('r2-breadth-ncc-group',)
ROWS['r2-breadth-ncc-group'] = (
    ('r2-breadth-ncc-group', 'strategy', 'NCC completed the sale of Escode',
     'NCC Group announced completion of the sale of Escode. Keep the historical connection separate from the supplier’s present perimeter before attributing the software escrow business.',
     'NCC Group', "Official page body", ()),
)
RETRIEVED['r2-breadth-ncc-group'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-sophos'] = (
    'Sophos', 'https://www.sophos.com/en-us/partner-news/sophos-completes-secureworks-acquisition',
    'Sophos · Sophos completed its acquisition of Secureworks', '2025-02-03', 'Publication dated 2025-02-03',
    'issuer_announcement', 'f8da07318789d80b0b93e55319168fa12221dc547681b862323a80f08b6cd0db',
    'https://www.sophos.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['sophos'] = ('r2-breadth-sophos',)
ROWS['r2-breadth-sophos'] = (
    ('r2-breadth-sophos', 'strategy', 'Sophos completed its acquisition of Secureworks',
     'Sophos announced completion of its acquisition of Secureworks. Account mapping should distinguish the acquisition from migration or consolidation of an individual customer’s security services.',
     'Sophos', "Official page body", ()),
)
RETRIEVED['r2-breadth-sophos'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-darktrace'] = (
    'Thoma Bravo', 'https://www.thomabravo.com/press-releases/thoma-bravo-completes-acquisition-of-darktrace',
    'Darktrace · Thoma Bravo completed the acquisition of Darktrace', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', '5f4f1f1642d51be0fff7a754a9184fddecd38ffe78bf5bd31abc5a63ef32084e',
    'https://www.thomabravo.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['darktrace'] = ('r2-breadth-darktrace',)
ROWS['r2-breadth-darktrace'] = (
    ('r2-breadth-darktrace', 'strategy', 'Thoma Bravo completed the acquisition of Darktrace',
     'Thoma Bravo’s announcement records completion of the acquisition. Ownership changed, while customer implementation and contracting scope require separate evidence.',
     'Darktrace', "Official page body", ()),
)
RETRIEVED['r2-breadth-darktrace'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-crowdstrike'] = (
    'CrowdStrike', 'https://www.crowdstrike.com/en-us/resources/customer-stories/berkeley-group/',
    'CrowdStrike · CrowdStrike describes Berkeley Group security automation', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', '0279be8ba4c498e09448b866988d9379932a36e72c6c4aa49cde78f0bc7db03c',
    'https://www.crowdstrike.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['crowdstrike'] = ('r2-breadth-crowdstrike',)
ROWS['r2-breadth-crowdstrike'] = (
    ('r2-breadth-crowdstrike', 'partners', 'CrowdStrike describes Berkeley Group security automation',
     'The supplier’s Berkeley Group case identifies Falcon Fusion SOAR. The case describes a specific technology and named customer. It does not independently verify results or establish the current buying position.',
     'CrowdStrike', "Official page body", ()),
)
RETRIEVED['r2-breadth-crowdstrike'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-rubrik'] = (
    'Rubrik', 'https://ir.rubrik.com/news-events/press-releases/news-details/2026/Rubrik-Announces-375-Million-UK-Investment-and-Names-London-as-EMEA-Headquarters/default.aspx',
    'Rubrik · Rubrik announced future UK investment', '2026-07-09', 'Publication dated 2026-07-09',
    'issuer_announcement', 'dee966fd244bf04f7fe7d84f6c75c1003d7893a246f470bf30a628eac0967256',
    'https://ir.rubrik.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['rubrik'] = ('r2-breadth-rubrik',)
ROWS['r2-breadth-rubrik'] = (
    ('r2-breadth-rubrik', 'strategy', 'Rubrik announced future UK investment',
     'Rubrik named London as its EMEA headquarters and announced a UK investment programme. The commitment is prospective; validate realised spend and deployment dates separately.',
     'Rubrik', "Official page body", ()),
)
RETRIEVED['r2-breadth-rubrik'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-computacenter'] = (
    'Computacenter', 'https://investors.computacenter.com/news-releases/news-release-details/computacenter-2026-half-year-results',
    'Computacenter · UK sourcing and services have different revenue measures', '', 'Undated page inspected 2026-12-14',
    'issuer_results', '90dcc5bbca90c306cee526ede3485d56f6f6cd94a7e08988587ee1bfb61706ea',
    'https://investors.computacenter.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['computacenter'] = ('r2-breadth-computacenter',)
ROWS['r2-breadth-computacenter'] = (
    ('r2-breadth-computacenter', 'finance', 'UK sourcing and services have different revenue measures',
     'Computacenter’s half-year results distinguish UK reported revenue, gross invoiced income and services revenue. Use the same measure for distribution and services comparisons.',
     'Computacenter', "Official page body", ()),
)
RETRIEVED['r2-breadth-computacenter'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-softcat'] = (
    'Softcat', 'https://www.softcat.com/',
    'Softcat · Softcat combines workplace and infrastructure capabilities', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', 'ab620ec6ba4ed86e118dd7383d04c1056f7d767d6aba2cbc9c4985f2ca6cb01d',
    'https://www.softcat.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['softcat'] = ('r2-breadth-softcat',)
ROWS['r2-breadth-softcat'] = (
    ('r2-breadth-softcat', 'technology', 'Softcat combines workplace and infrastructure capabilities',
     'Softcat markets workspace, cloud and cyber security capabilities. Verify supplier responsibility for product resale versus managed operation on a particular contract.',
     'Softcat', "Official page body", ()),
)
RETRIEVED['r2-breadth-softcat'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-scc'] = (
    'SCC', 'https://www.scc.com/about-scc/',
    'SCC · SCC identifies Rigby Group ownership', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', '1bb85b1339cfd6aac85edf099a5a0926536e7dfff468235de80f7a5b93537495',
    'https://www.scc.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['scc'] = ('r2-breadth-scc',)
ROWS['r2-breadth-scc'] = (
    ('r2-breadth-scc', 'strategy', 'SCC identifies Rigby Group ownership',
     'SCC identifies Rigby Group as its parent. Keep group ownership separate from the entity responsible for a public contract or managed service.',
     'SCC', "Official page body", ()),
)
RETRIEVED['r2-breadth-scc'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-td-synnex'] = (
    'Companies House', 'https://find-and-update.company-information.service.gov.uk/company/01691472',
    'TD SYNNEX · TD SYNNEX UK Limited has a separately identifiable UK entity', '', 'Undated page inspected 2026-12-14',
    'regulatory_filing', 'f8f8f4d43d04dc486c7db4c6e02c4c06e1dcbbf7dcef69c25b6fd1a72fbcc775',
    'https://find-and-update.company-information.service.gov.uk/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['td-synnex'] = ('r2-breadth-td-synnex',)
ROWS['r2-breadth-td-synnex'] = (
    ('r2-breadth-td-synnex', 'operations', 'TD SYNNEX UK Limited has a separately identifiable UK entity',
     'Companies House identifies TD SYNNEX UK LIMITED as company 01691472. Use that identifier when reconciling a UK contract and distinguish it from group financing and acquisition vehicles.',
     'TD SYNNEX', "Official page body", ()),
)
RETRIEVED['r2-breadth-td-synnex'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-ingram-micro'] = (
    'Ingram Micro', 'https://uk-corp.ingrammicro.com/discover/company',
    'Ingram Micro · Ingram Micro works through a technology partner ecosystem', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', 'c8442a28bbdba44fa752135eb51f248630271c28694921230ef56954e2654f85',
    'https://uk-corp.ingrammicro.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['ingram-micro'] = ('r2-breadth-ingram-micro',)
ROWS['r2-breadth-ingram-micro'] = (
    ('r2-breadth-ingram-micro', 'operations', 'Ingram Micro works through a technology partner ecosystem',
     'Ingram Micro’s UK company site distinguishes reseller, vendor and supplier participation. Verify which role the organisation holds in an individual deployment.',
     'Ingram Micro', "Official page body", ()),
)
RETRIEVED['r2-breadth-ingram-micro'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-equinix'] = (
    'Equinix', 'https://www.equinix.com/data-centers/europe-colocation/united-kingdom-colocation',
    'Equinix · UK colocation footprint spans London and Manchester', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', '7cdbb00db276dc584a0e55c571fe9ca2ae78cea47da272d9dca4509773d3dbe5',
    'https://www.equinix.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['equinix'] = ('r2-breadth-equinix',)
ROWS['r2-breadth-equinix'] = (
    ('r2-breadth-equinix', 'operations', 'UK colocation footprint spans London and Manchester',
     'Equinix lists locations in London and Manchester. A footprint listing does not establish which customer workloads are operated by Equinix or by a tenant.',
     'Equinix', "Official page body", ()),
)
RETRIEVED['r2-breadth-equinix'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-telehouse'] = (
    'Telehouse', 'https://www.telehouse.net/data-centre-services/uk/',
    'Telehouse · UK data-centre offers include connectivity', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', 'fcf1ee131416ee6765cf28af26680fb10591dc2a0b01d1574b6f8f5d40e9ee94',
    'https://www.telehouse.net/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['telehouse'] = ('r2-breadth-telehouse',)
ROWS['r2-breadth-telehouse'] = (
    ('r2-breadth-telehouse', 'technology', 'UK data-centre offers include connectivity',
     'Telehouse describes UK data-centre services combining colocation and connectivity. Check service and site scope separately during supplier comparison.',
     'Telehouse', "Official page body", ()),
)
RETRIEVED['r2-breadth-telehouse'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-bt'] = (
    'BT', 'https://www.bt.com/about/bt/our-company/group-businesses',
    'BT · BT distinguishes customer-facing units and Openreach', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', 'cc7704e2bb4606abf850594fdfc895c480a4726915eb2d43ae2fe650b0918038',
    'https://www.bt.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['bt'] = ('r2-breadth-bt',)
ROWS['r2-breadth-bt'] = (
    ('r2-breadth-bt', 'operations', 'BT distinguishes customer-facing units and Openreach',
     'BT’s corporate description separates its group businesses and includes Openreach. Group-level customer evidence does not automatically identify the delivery unit or the contracting entity.',
     'BT', "Official page body", ()),
)
RETRIEVED['r2-breadth-bt'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-broadcom-vmware'] = (
    'Broadcom / VMware', 'https://www.vmware.com/products/cloud-infrastructure/vmware-cloud-foundation',
    'Broadcom / VMware · VMware Cloud Foundation is positioned as private cloud software', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', '48f41aca6949179cd2efc1530310b564d2acffefcc3e84a17de60b55483f821b',
    'https://www.vmware.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['broadcom-vmware'] = ('r2-breadth-broadcom-vmware',)
ROWS['r2-breadth-broadcom-vmware'] = (
    ('r2-breadth-broadcom-vmware', 'technology', 'VMware Cloud Foundation is positioned as private cloud software',
     'The publisher identifies VMware Cloud Foundation as a private cloud platform. Check the subscribed components and partner responsibility on a specific deployment.',
     'Broadcom / VMware', "Official page body", ()),
)
RETRIEVED['r2-breadth-broadcom-vmware'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-amd'] = (
    'AMD', 'https://www.amd.com/en/corporate/locations.html',
    'AMD · AMD lists locations in the United Kingdom', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', '74c004f5d5d566c5a9726d574d150fb327d851c747ff8c4bd1e4dc5379d84282',
    'https://www.amd.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['amd'] = ('r2-breadth-amd',)
ROWS['r2-breadth-amd'] = (
    ('r2-breadth-amd', 'people', 'AMD lists locations in the United Kingdom',
     'AMD’s corporate locations directory lists UK locations. A corporate location does not establish financial scale, semiconductor fabrication or the controlling entity for a particular sale.',
     'AMD', "Official page body", ()),
)
RETRIEVED['r2-breadth-amd'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-riverlane'] = (
    'Quantinuum', 'https://ir.quantinuum.com/news-releases/news-release-details/quantinuum-rolls-royce-riverlane-and-university-edinburgh-sign',
    'Riverlane · Riverlane contributes error correction to a quantum collaboration', '2026-07-14', 'Publication dated 2026-07-14',
    'issuer_announcement', 'b85f089a11f1a76a1acfc66755735a05eb040bc76163a9cfae5a3311b840e527',
    'https://ir.quantinuum.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['riverlane'] = ('r2-breadth-riverlane',)
ROWS['r2-breadth-riverlane'] = (
    ('r2-breadth-riverlane', 'partners', 'Riverlane contributes error correction to a quantum collaboration',
     'The joint announcement names Riverlane’s contribution in quantum error correction with Quantinuum, Rolls-Royce and the University of Edinburgh. This is collaborative research without proof of procurement or commercial advantage.',
     'Riverlane', "Official page body", ()),
)
RETRIEVED['r2-breadth-riverlane'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-quantinuum'] = (
    'Quantinuum', 'https://ir.quantinuum.com/news-releases/news-release-details/quantinuum-rolls-royce-riverlane-and-university-edinburgh-sign',
    'Quantinuum · Quantinuum participates in industrial quantum research', '2026-07-14', 'Publication dated 2026-07-14',
    'issuer_announcement', 'b85f089a11f1a76a1acfc66755735a05eb040bc76163a9cfae5a3311b840e527',
    'https://ir.quantinuum.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['quantinuum'] = ('r2-breadth-quantinuum',)
ROWS['r2-breadth-quantinuum'] = (
    ('r2-breadth-quantinuum', 'partners', 'Quantinuum participates in industrial quantum research',
     'An announcement names Quantinuum, Rolls-Royce, Riverlane and the University of Edinburgh as collaborators. Treat industrial simulation as a research objective rather than established production adoption.',
     'Quantinuum', "Official page body", ()),
)
RETRIEVED['r2-breadth-quantinuum'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-sage'] = (
    'Sage', 'https://www.sage.com/investors/financial-information/financial-performance/',
    'Sage · Sage distinguishes annual statutory results from operating measures', '', 'Undated page inspected 2026-12-14',
    'issuer_results', 'a285e990503025ec0e9fb26a8ae0221582c3a69f5fb83c7bd41701e89ff1beab',
    'https://www.sage.com/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['sage'] = ('r2-breadth-sage',)
ROWS['r2-breadth-sage'] = (
    ('r2-breadth-sage', 'finance', 'Sage distinguishes annual statutory results from operating measures',
     'Sage’s financial performance page reports statutory measures separately from commercial operating measures. Check period and basis before comparing with other software providers.',
     'Sage', "Official page body", ()),
)
RETRIEVED['r2-breadth-sage'] = '2026-12-14T22:26:24Z'

DOCUMENTS['r2-breadth-virtus'] = (
    'Companies House', 'https://find-and-update.company-information.service.gov.uk/company/06762600',
    'VIRTUS · VIRTUS data centres has a separately identifiable UK entity', '', 'Undated page inspected 2026-12-14',
    'regulatory_filing', 'cb8ab16b094746bc36ad60ffc343cd2f285b3572e94779a1c0c4b91b0a30f2ec',
    'https://find-and-update.company-information.service.gov.uk/', "Original official publication. Preserve its own operating scope.",
)
ORGANISATION_SOURCES['virtus'] = ('r2-breadth-virtus',)
ROWS['r2-breadth-virtus'] = (
    ('r2-breadth-virtus', 'operations', 'VIRTUS data centres has a separately identifiable UK entity',
     'Companies House identifies VIRTUS (DATA CENTRES) LTD as company 06762600. Check the precise operator and contracting entity for each site, including separately registered property entities.',
     'VIRTUS', "Official page body", ()),
)
RETRIEVED['r2-breadth-virtus'] = '2026-12-14T22:26:24Z'

# Each portfolio entry names a specific disclosed offering and stays within the
# source's scope. Archetypes are analytical lenses, not seller qualifications.
PORTFOLIO = (
    ('adobe', 'workplace-01', 'Adobe Creative Cloud', ('r2-breadth-adobe',),
     'Creative production desktop and cloud estate. Confirm application mix and actual seat usage.',
     'Which creative teams need which applications and entitlements?'),
    ('adobe', 'software-01', 'Adobe Acrobat', ('r2-breadth-adobe',),
     'Document workflows. Verify edition and document controls.',
     'Where do document approval, security and archival requirements sit?'),
    ('adobe', 'data-02', 'Adobe Firefly', ('r2-breadth-adobe',),
     'Generative creative workflows. Confirm access, acceptable inputs and output review.',
     'Which creative workflow has an approved evaluation and clearly measured outcome?'),
    ('workday', 'software-01', 'Workday Human Capital Management', ('r2-breadth-workday-hcm',),
     'Cloud HR applications. Confirm selected modules and integrations.',
     'Who owns employee data quality and the migration of HR service workflows?'),
    ('pega', 'software-01', 'Pega Platform', ('r2-breadth-pega-products',),
     'Workflow automation. Compare platform scope with implementation and operations responsibilities.',
     'Which cases merit automation and which decisions still require human review?'),
    ('pega', 'software-02', 'Pega Customer Decision Hub', ('r2-breadth-pega-products',),
     'Customer decisioning. Confirm eligible channels, customer-data scope and operational governance.',
     'How will policy, consent and outcome measurement constrain the decision rules?'),
    ('ovhcloud', 'cloud-01', 'OVHcloud Public Cloud', ('r2-breadth-ovhcloud',),
     'Public-cloud hosting. Check UK availability for each selected service.',
     'Which services and regions satisfy data location and resilience requirements?'),
    ('ovhcloud', 'cloud-01', 'OVHcloud Hosted Private Cloud', ('r2-breadth-ovhcloud',),
     'Private cloud is a separate operating option. Validate product configuration and management boundaries.',
     'Which workloads need dedicated infrastructure and how will capacity expand?'),
    ('ovhcloud', 'cloud-02', 'OVHcloud dedicated servers', ('r2-breadth-ovhcloud',),
     'Dedicated compute. Compare server delivery with the operator and support scope.',
     'What recovery time objective and replacement-capacity commitments are required?'),
    ('pulsant', 'cloud-02', 'Pulsant platformEDGE', ('r2-breadth-pulsant-edge',),
     'UK edge platform. Confirm locality, inter-site network and site service scope.',
     'Which workloads benefit from distributed hosting instead of central capacity?'),
    ('quantexa', 'data-01', 'Quantexa Decision Intelligence platform', ('r2-breadth-quantexa',),
     'Supplier-reported financial-crime use. No current deployment or measured outcome presumed.',
     'Which customer, transaction and entity records would have sufficient coverage for an investigation?'),
    ('sophos', 'cyber-01', 'Sophos Managed Detection and Response', ('r2-breadth-sophos-mdr',),
     'Security service offered by Sophos. Confirm monitored controls and incident response entitlement.',
     'Who responds when a detection is escalated and what evidence does the customer retain?'),
    ('crowdstrike', 'cyber-01', 'CrowdStrike Falcon Fusion SOAR', ('r2-breadth-crowdstrike',),
     'Automation illustrated in a supplier case. Check actual orchestration, automation guardrails and ownership.',
     'Which permitted response actions warrant automation and which need human approval?'),
    ('rubrik', 'strategic-cybersecurity-resilience', 'Rubrik Security Cloud', ('r2-breadth-rubrik-platform',),
     'Cyber resilience proposition. Evaluate workload and restore scope separately from announced UK investment.',
     'Which critical workloads require provable recovery and when were restores last tested?'),
    ('fortinet', 'strategic-cybersecurity-resilience', 'Fortinet Security Fabric with FortiOS', ('r2-breadth-fortinet-stack',),
     'Security and networking portfolio. Confirm FortiOS components, deployment model and channel responsibility.',
     'Which policy domains would be inside the managed boundary?'),
    ('scc', 'managed-01', 'SCC managed services', ('r2-breadth-scc-services',),
     'Managed delivery is distinct from resale and staff augmentation.',
     'Which services are taken over and which remain under the customer’s management?'),
    ('scc', 'consulting-02', 'SCC staff augmentation', ('r2-breadth-scc-services',),
     'Staff supply differs from transferring operational ownership.',
     'Which specialist roles are scarce and how would knowledge transfer be verified?'),
    ('softcat', 'channel-01', 'Softcat software licensing', ('r2-breadth-softcat',),
     'Channel capability. Actual vendor agreements and licence rights require scope checks.',
     'Who controls the licence inventory and what is the next verified renewal date?'),
    ('oneadvanced', 'managed-02', 'OneAdvanced managed services', ('r2-breadth-oneadvanced',),
     'Managed delivery separate from sector software licences.',
     'Is the customer seeking a managed support obligation or an application upgrade?'),
    ('hpe', 'cloud-01', 'HPE GreenLake', ('r2-customer-dwp-hpe',),
     'Consumption-based infrastructure. The DWP case concerns potential savings, with no verified realised outcome.',
     'What minimum commitment and demand volatility drive costs in the existing operation?'),
    ('broadcom-vmware', 'cloud-01', 'VMware Cloud Foundation', ('r2-breadth-broadcom-vmware',),
     'Private cloud platform. Delivery and partner responsibilities vary.',
     'Which existing services would migrate, and what operating and commercial constraints apply?'),
    ('oqc', 'frontier-01', 'OQC Toshiko', ('r2-breadth-oqc-toshiko',),
     'Quantum computing access. Evaluate benchmark suitability without assuming commercial quantum advantage.',
     'Which benchmark can discriminate from the best classical baseline?'),
    ('amd', 'frontier-01', 'AMD EPYC processors', ('r2-breadth-amd-estate',),
     'Server processor family. Evaluate architecture compatibility and workload profile.',
     'Which utilisation and system configuration define the CPU baseline?'),
    ('amd', 'frontier-01', 'AMD Instinct accelerators', ('r2-breadth-amd-estate',),
     'Accelerator family. Throughput and power should be evaluated on a real workload and software stack.',
     'Which workload, precision and latency requirements constrain accelerator choice?'),
    ('equinix', 'cloud-02', 'Equinix UK colocation', ('r2-breadth-equinix',),
     'London and Manchester facilities. Availability, contracted capacity and customer operating scope require a site check.',
     'Which metro locations satisfy latency, resilience and committed capacity requirements?'),
    ('telehouse', 'cloud-02', 'Telehouse UK colocation and connectivity', ('r2-breadth-telehouse',),
     'UK data-centre service. Check cross-connect requirements, location and service levels.',
     'Which network partners must be available in the selected facility?'),
)

# Extend factual selections when a proposition or relationship needs more
# specific evidence than the initial breadth statement.
ROWS['r2-breadth-workday'] += (
    ('r2-breadth-workday-hcm', 'technology', 'Workday offers Human Capital Management',
     'Workday lists Human Capital Management in its products. This is a group offer, without a scoped UK contract or deployment.',
     'Workday group product portfolio', 'Product navigation', ()),
)
ROWS['r2-breadth-pega'] += (
    ('r2-breadth-pega-products', 'technology', 'Pega Platform and Customer Decision Hub',
     'The provider lists Pega Platform and Customer Decision Hub separately. Verify licence scope and delivery roles before attributing use to a customer.',
     'Pega group product portfolio', 'Product navigation', ()),
)
ROWS['r2-breadth-pulsant'] += (
    ('r2-breadth-pulsant-edge', 'technology', 'platformEDGE combines infrastructure and services',
     'Pulsant names platformEDGE and offers UK edge infrastructure and colocation. Location and contracted coverage still require customer-specific verification.',
     'Pulsant UK portfolio', 'Platform and colocation navigation', ()),
)
ROWS['r2-breadth-rubrik'] += (
    ('r2-breadth-rubrik-customers', 'partners', 'Rubrik names UK customers alongside its investment announcement',
     'Rubrik identifies Harbour Energy, Manchester City Council and the Scottish Government as customers. This does not identify a live procurement or establish each customer’s contract scope.',
     'Named customers in supplier announcement', 'UK customer examples', ()),
    ('r2-breadth-rubrik-platform', 'technology', 'Rubrik Security Cloud',
     'Rubrik describes Rubrik Security Cloud in its UK investment release. The announced programme does not establish individual customer product scope.',
     'Rubrik group platform', 'Security platform description', ()),
)
ROWS['r2-breadth-scc'] += (
    ('r2-breadth-scc-services', 'operations', 'SCC distinguishes managed services and specialist staffing',
     'SCC lists managed services and staff augmentation as separate customer propositions.',
     'SCC public service portfolio', 'Service navigation', ()),
)
ROWS['r2-breadth-sophos'] += (
    ('r2-breadth-sophos-mdr', 'technology', 'Sophos describes managed detection and response',
     'Sophos names managed detection and response in its Secureworks acquisition announcement.',
     'Sophos group offer description', 'Acquisition release and portfolio description', ()),
)
ROWS['r2-breadth-fortinet'] += (
    ('r2-breadth-fortinet-stack', 'technology', 'Fortinet names Security Fabric and FortiOS',
     'Fortinet identifies FortiOS and Security Fabric in its corporate description. Product capabilities do not establish coverage for a specific customer.',
     'Fortinet group technology', 'Corporate technology overview', ()),
)
ROWS['r2-breadth-oqc'] += (
    ('r2-breadth-oqc-toshiko', 'technology', 'OQC Toshiko is part of its quantum systems portfolio',
     'OQC lists Toshiko in its quantum computing systems footprint. Any enterprise performance claim requires workload-specific evidence.',
     'OQC systems portfolio', 'Company systems description', ()),
)

RELATIONSHIPS = (
    ('r2-breadth-quantexa-hsbc', 'quantexa', 'HSBC', '', 'r2-breadth-quantexa',
     'Supplier-reported financial-crime use. Date, entity and deployment scope unverified.', 'data-01',
     'Which group entity owns deployment and does it still use the platform?'),
    ('r2-breadth-quantexa-standard-chartered', 'quantexa', 'Standard Chartered', '', 'r2-breadth-quantexa',
     'Supplier-reported financial-crime use. Date, entity and deployment scope unverified.', 'data-01',
     'Which customer records and reporting obligations are in scope?'),
    ('r2-breadth-crowdstrike-berkeley', 'crowdstrike', 'Berkeley Group', '', 'r2-breadth-crowdstrike',
     'Supplier case describing Falcon Fusion SOAR. Current contract status unknown.', 'cyber-01',
     'Which endpoint controls are governed by Berkeley and which by suppliers?'),
    ('r2-breadth-rubrik-harbour', 'rubrik', 'Harbour Energy', '', 'r2-breadth-rubrik-customers',
     'Named in supplier release. Product, term and procurement stage unspecified.', '',
     'Which workloads are covered and who controls business recovery requirements?'),
    ('r2-breadth-rubrik-manchester', 'rubrik', 'Manchester City Council', '', 'r2-breadth-rubrik-customers',
     'Named in supplier release. Product, term and procurement stage unspecified.', '',
     'What is the contract number, service scope and planned expiry?'),
    ('r2-breadth-rubrik-scotland', 'rubrik', 'Scottish Government', '', 'r2-breadth-rubrik-customers',
     'Named in supplier release. Product, term and procurement stage unspecified.', '',
     'Which public body holds the agreement and is the service used centrally?'),
    ('r2-breadth-quantinuum-rolls-royce', 'quantinuum', 'Rolls-Royce', '', 'r2-breadth-quantinuum',
     'Research collaboration on industrial simulation. No award or buying decision evidenced.', '',
     'Which performance benchmark and user-owned acceptance decision would show utility?'),
    ('r2-breadth-riverlane-rolls-royce', 'riverlane', 'Rolls-Royce', '', 'r2-breadth-riverlane',
     'Error-correction contribution in the same joint research programme. No prime contractor inferred.', '',
     'Which system test would show whether error correction improves the target workload?'),
)

DOCUMENTS['r2-breadth-amd-estate'] = (
    'AMD', 'https://www.amd.com/en/corporate.html', 'AMD corporate product estate', '', 'Undated page inspected 2026-12-14',
    'issuer_announcement', '4fe4a9e10c5f8319e77569989b6f8cd0927aeedaf2faf45cf9d76e340f432761',
    'https://www.amd.com/', 'Official company overview. Global portfolio scope.',
)
ORGANISATION_SOURCES['amd'] += ('r2-breadth-amd-estate',)
ROWS['r2-breadth-amd-estate'] = (
    ('r2-breadth-amd-estate', 'technology', 'AMD lists EPYC and Instinct in its product estate',
     'AMD identifies EPYC processors and Instinct accelerators. Validate operating requirements and benchmark results on the actual workload.',
     'AMD group product estate', 'Corporate product description', ()),
)
RETRIEVED['r2-breadth-amd-estate'] = '2026-12-14T22:26:24Z'


# Customer and product originals for the ecosystem follow-up.
DOCUMENTS['r2-breadth-ecosystem-network'] = (
    'Darktrace', 'https://www.darktrace.com/products/network', 'Darktrace offers hybrid network detection and response',
    '', 'Original inspected 2026-12-14', "issuer_announcement",
    '7ba5a93fa768e824a0b13cc48001c0df2ddef1785dd7e91b9a09c0cb93a2f176', 'https://www.darktrace.com/',
    "Supplier-authored account. Scope and limitations retained.",
)
ORGANISATION_SOURCES['darktrace'] += ('r2-breadth-ecosystem-network',)
ROWS['r2-breadth-ecosystem-network'] = (
    ('r2-breadth-ecosystem-network', 'technology', 'Darktrace offers hybrid network detection and response',
     'The Darktrace Hybrid Network page describes detection and response for network environments. Validate sensor coverage and response permissions before assuming it protects a specific estate.',
     'Darktrace', 'Product page, Hybrid Network introduction', ()),
)
RETRIEVED['r2-breadth-ecosystem-network'] = '2026-12-14T22:35:25Z'

DOCUMENTS['r2-breadth-ecosystem-cortex'] = (
    'Palo Alto Networks', 'https://www.paloaltonetworks.com/cortex/cortex-xdr', 'Cortex XDR is positioned around endpoint detection and response',
    '', 'Original inspected 2026-12-14', "issuer_announcement",
    'c14cd86be9e5b0f0820164363244b1636acd2309db5fe1c7b687b245bd434523', 'https://www.paloaltonetworks.com/',
    "Supplier-authored account. Scope and limitations retained.",
)
ORGANISATION_SOURCES['palo-alto-networks'] += ('r2-breadth-ecosystem-cortex',)
ROWS['r2-breadth-ecosystem-cortex'] = (
    ('r2-breadth-ecosystem-cortex', 'technology', 'Cortex XDR is positioned around endpoint detection and response',
     'The product page describes Cortex XDR for endpoint security. Any wider integration, security response and monitoring scope should be checked on the specific deployment.',
     'Palo Alto Networks', 'Product page, Cortex XDR introduction', ()),
)
RETRIEVED['r2-breadth-ecosystem-cortex'] = '2026-12-14T22:35:25Z'

DOCUMENTS['r2-breadth-ecosystem-fortigate'] = (
    'Fortinet', 'https://www.fortinet.com/products/next-generation-firewall', 'Fortinet offers FortiGate next-generation firewalls',
    '', 'Original inspected 2026-12-14', "issuer_announcement",
    '7fbffd464c09bf97919c2f9c721fe9abeb12a2a90540e78ad8c340e940b95f66', 'https://www.fortinet.com/',
    "Supplier-authored account. Scope and limitations retained.",
)
ORGANISATION_SOURCES['fortinet'] += ('r2-breadth-ecosystem-fortigate',)
ROWS['r2-breadth-ecosystem-fortigate'] = (
    ('r2-breadth-ecosystem-fortigate', 'technology', 'Fortinet offers FortiGate next-generation firewalls',
     'Fortinet describes FortiGate as its next-generation firewall product. Match appliance, services and management responsibility to the specific network before comparing an offer.',
     'Fortinet', 'FortiGate product page, overview', ()),
)
RETRIEVED['r2-breadth-ecosystem-fortigate'] = '2026-12-14T22:35:25Z'

DOCUMENTS['r2-breadth-ecosystem-sophos'] = (
    'Sophos', 'https://www.sophos.com/en-us/products/endpoint-antivirus', 'Sophos Endpoint includes exploit mitigation and ransomware rollback',
    '', 'Original inspected 2026-12-14', "issuer_announcement",
    '3327bc1f14d0cddb069a7cb081e4e0e03a8bafe02fc6c2f3cbe3bbac18b38b3f', 'https://www.sophos.com/',
    "Supplier-authored account. Scope and limitations retained.",
)
ORGANISATION_SOURCES['sophos'] += ('r2-breadth-ecosystem-sophos',)
ROWS['r2-breadth-ecosystem-sophos'] = (
    ('r2-breadth-ecosystem-sophos', 'technology', 'Sophos Endpoint includes exploit mitigation and ransomware rollback',
     'Sophos Endpoint describes exploit mitigation and CryptoGuard rollback in its endpoint agent. A managed detection service is a different operating responsibility.',
     'Sophos', 'Product page, endpoint agent and CryptoGuard', ()),
)
RETRIEVED['r2-breadth-ecosystem-sophos'] = '2026-12-14T22:35:25Z'

DOCUMENTS['r2-breadth-ecosystem-cityfibre'] = (
    'CityFibre', 'https://cityfibre.com/partners', 'CityFibre offers dark fibre and Ethernet to network partners',
    '', 'Original inspected 2026-12-14', "issuer_announcement",
    '3466616baf922c1fb5757950dee8df2c3a8ba705d461d4f182cf5863a14de53c', 'https://cityfibre.com/',
    "Supplier-authored account. Scope and limitations retained.",
)
ORGANISATION_SOURCES['cityfibre'] += ('r2-breadth-ecosystem-cityfibre',)
ROWS['r2-breadth-ecosystem-cityfibre'] = (
    ('r2-breadth-ecosystem-cityfibre', 'technology', 'CityFibre offers dark fibre and Ethernet to network partners',
     'CityFibre describes dark fibre and Ethernet as separate partner offers. It identifies local-authority, mobile and retail-provider roles among its partner groups, without naming a specific contracted customer in the catalogue.',
     'CityFibre', 'Partners page, products and partner types', ()),
)
RETRIEVED['r2-breadth-ecosystem-cityfibre'] = '2026-12-14T22:35:25Z'

DOCUMENTS['r2-breadth-ecosystem-lenovo'] = (
    'Lenovo', 'https://www.lenovo.com/gb/en/servers-storage/servers/', 'Lenovo UK lists ThinkSystem data-centre servers',
    '', 'Original inspected 2026-12-14', "issuer_announcement",
    '9012dc9f031e9bcc13ccae03f20fa42eb2f765e248dcdbede8e4eb4329107455', 'https://www.lenovo.com/',
    "Supplier-authored account. Scope and limitations retained.",
)
ORGANISATION_SOURCES['lenovo'] += ('r2-breadth-ecosystem-lenovo',)
ROWS['r2-breadth-ecosystem-lenovo'] = (
    ('r2-breadth-ecosystem-lenovo', 'technology', 'Lenovo UK lists ThinkSystem data-centre servers',
     'The UK product page describes ThinkSystem data-centre servers, including rack options. This confirms an OEM product scope without identifying customers, operating partners or lead times.',
     'Lenovo', 'UK server catalogue, rack servers', ()),
)
RETRIEVED['r2-breadth-ecosystem-lenovo'] = '2026-12-14T22:35:25Z'

PORTFOLIO += (
    ('darktrace', 'cyber-01', 'Darktrace Hybrid Network', ('r2-breadth-ecosystem-network',),
     'Network detection and response across hybrid estates. Confirm sensors and policy authority.',
     'Which network segments and encrypted paths remain invisible to current tools?'),
    ('palo-alto-networks', 'cyber-01', 'Palo Alto Networks Cortex XDR', ('r2-breadth-ecosystem-cortex',),
     'Supplier positions the product around endpoint security. Confirm data connectors and incident ownership.',
     'What endpoint evidence would reduce triage time without widening sensor access?'),
    ('sophos', 'strategic-cybersecurity-resilience', 'Sophos Endpoint with CryptoGuard', ('r2-breadth-ecosystem-sophos',),
     'Endpoint agent product. Check rollback conditions, configuration and actual recovery coverage.',
     'Which critical endpoints can be rolled back in an isolated restoration exercise?'),
    ('fortinet', 'strategic-cybersecurity-resilience', 'Fortinet FortiGate next-generation firewalls', ('r2-breadth-ecosystem-fortigate',),
     'Network firewall appliance or service scope is distinct from the overall Security Fabric architecture.',
     'Which perimeter, branch and segmentation policies must the tender support?'),
    ('lenovo', 'cloud-02', 'Lenovo ThinkSystem rack servers', ('r2-breadth-ecosystem-lenovo',),
     'OEM server equipment. Check rack power, cooling, maintenance and partner delivery.',
     'Which rack profile, workload and service window define the next validated server configuration?'),
    ('dell', 'workplace-01', 'Dell PC as a Service', ('r2-customer-ccs-dell',),
     'Supplier case illustrates an OEM and reseller delivery model. Check device and support terms for the intended customer.',
     'Which fleet refresh cohorts warrant a price-per-device model and who controls return logistics?'),
    ('cityfibre', 'network-01', 'CityFibre Ethernet Services', ('r2-breadth-ecosystem-cityfibre',),
     'Partner Ethernet connectivity. Confirm resilience and service responsibility at the identified site.',
     'Which connections require dedicated bandwidth and who owns escalation?'),
    ('cityfibre', 'network-01', 'CityFibre Dark Fibre', ('r2-breadth-ecosystem-cityfibre',),
     'Partner dark fibre. Separately investigate who supplies active equipment and runs the links.',
     'Which routes justify self-managed optics and what physical diversity is evidenced?'),
)
RELATIONSHIPS += (
)


# Product-level scope and investigation questions.
DOCUMENTS['r2-breadth-offer-intacct'] = (
    'Sage', 'https://www.sage.com/en-gb/sage-business-cloud/intacct/', 'Sage Intacct', "",
    "Original inspected 2026-12-14", "issuer_announcement",
    'd247fedd46108f5357b165ebd86f7277f9e0bbe7656546c3fb434036745237a8', 'https://www.sage.com/',
    "Official supplier product scope. No buyer intent or contract inferred.",
)
ORGANISATION_SOURCES.setdefault('sage', ())
ORGANISATION_SOURCES['sage'] += ('r2-breadth-offer-intacct',)
ROWS['r2-breadth-offer-intacct'] = (
    ('r2-breadth-offer-intacct', "technology", 'Sage Intacct',
     'Sage UK presents Sage Intacct as cloud financial-management software with multi-entity reporting. Check implementation and accounting controls against the actual finance estate.',
     'Sage', "Product overview", ()),
)
RETRIEVED['r2-breadth-offer-intacct'] = '2026-12-14T22:37:25Z'

DOCUMENTS['r2-breadth-offer-autocad'] = (
    'Autodesk', 'https://www.autodesk.com/uk/products/autocad/overview', 'Autodesk AutoCAD', "",
    "Original inspected 2026-12-14", "issuer_announcement",
    'c5106ec63ee2a3c32f6b9281dd001cfc74143ba25ae361d926542365e7b04f0b', 'https://www.autodesk.com/',
    "Official supplier product scope. No buyer intent or contract inferred.",
)
ORGANISATION_SOURCES.setdefault('autodesk', ())
ORGANISATION_SOURCES['autodesk'] += ('r2-breadth-offer-autocad',)
ROWS['r2-breadth-offer-autocad'] = (
    ('r2-breadth-offer-autocad', "technology", 'Autodesk AutoCAD',
     'The UK product page describes AutoCAD for 2D and 3D design and drafting. Check role-specific licences and the drawing handover workflow.',
     'Autodesk', "Product overview", ()),
)
RETRIEVED['r2-breadth-offer-autocad'] = '2026-12-14T22:37:25Z'

DOCUMENTS['r2-breadth-offer-fusion'] = (
    'Autodesk', 'https://www.autodesk.com/uk/products/fusion-360/overview', 'Autodesk Fusion', "",
    "Original inspected 2026-12-14", "issuer_announcement",
    '2a4e1038cce6b11ebdfce82f506754aa282d4d1b02292afd82c2506a75e475b7', 'https://www.autodesk.com/',
    "Official supplier product scope. No buyer intent or contract inferred.",
)
ORGANISATION_SOURCES.setdefault('autodesk', ())
ORGANISATION_SOURCES['autodesk'] += ('r2-breadth-offer-fusion',)
ROWS['r2-breadth-offer-fusion'] = (
    ('r2-breadth-offer-fusion', "technology", 'Autodesk Fusion',
     'Autodesk Fusion combines design and manufacturing capabilities including CAD and CAM. This suits engineering-to-manufacturing handovers with real integration needs.',
     'Autodesk', "Product overview", ()),
)
RETRIEVED['r2-breadth-offer-fusion'] = '2026-12-14T22:37:25Z'

DOCUMENTS['r2-breadth-offer-aveva'] = (
    'AVEVA', 'https://www.aveva.com/en/products/pi-system/', 'AVEVA PI System', "",
    "Original inspected 2026-12-14", "issuer_announcement",
    '4906d4e6bf06610e5c3cb9973146f462a35fc6200e0bc84c3c8e6985ffaf3cdc', 'https://www.aveva.com/',
    "Official supplier product scope. No buyer intent or contract inferred.",
)
ORGANISATION_SOURCES.setdefault('aveva', ())
ORGANISATION_SOURCES['aveva'] += ('r2-breadth-offer-aveva',)
ROWS['r2-breadth-offer-aveva'] = (
    ('r2-breadth-offer-aveva', "technology", 'AVEVA PI System',
     'AVEVA positions PI System around collecting and using operational data. Compare site connectivity and the operating-data model with the existing historian estate.',
     'AVEVA', "Product overview", ()),
)
RETRIEVED['r2-breadth-offer-aveva'] = '2026-12-14T22:37:25Z'

DOCUMENTS['r2-breadth-offer-riverlane'] = (
    'Riverlane', 'https://www.riverlane.com/deltaflow', 'Riverlane Deltaflow', "",
    "Original inspected 2026-12-14", "issuer_announcement",
    '313f7b34f1318535844eb6a4d79b9ee04392d2d5a68499009d1cf4a03650f051', 'https://www.riverlane.com/',
    "Official supplier product scope. No buyer intent or contract inferred.",
)
ORGANISATION_SOURCES.setdefault('riverlane', ())
ORGANISATION_SOURCES['riverlane'] += ('r2-breadth-offer-riverlane',)
ROWS['r2-breadth-offer-riverlane'] = (
    ('r2-breadth-offer-riverlane', "technology", 'Riverlane Deltaflow',
     'Riverlane describes Deltaflow as a real-time quantum error correction system. Compare it on the target hardware without inferring commercial advantage.',
     'Riverlane', "Product overview", ()),
)
RETRIEVED['r2-breadth-offer-riverlane'] = '2026-12-14T22:37:25Z'

DOCUMENTS['r2-breadth-offer-openai'] = (
    'OpenAI', 'https://openai.com/chatgpt/enterprise/', 'ChatGPT Enterprise', "",
    "Original inspected 2026-12-14", "issuer_announcement",
    '305c66a566fd436b5f558f0d23584aaa0922d82a0538e4d08590ff1e14daca1f', 'https://openai.com/',
    "Official supplier product scope. No buyer intent or contract inferred.",
)
ORGANISATION_SOURCES.setdefault('openai', ())
ORGANISATION_SOURCES['openai'] += ('r2-breadth-offer-openai',)
ROWS['r2-breadth-offer-openai'] = (
    ('r2-breadth-offer-openai', "technology", 'ChatGPT Enterprise',
     'OpenAI presents an enterprise ChatGPT offering. Establish organisational controls and measurement before expanding authorised use.',
     'OpenAI', "Product overview", ()),
)
RETRIEVED['r2-breadth-offer-openai'] = '2026-12-14T22:37:25Z'

DOCUMENTS['r2-breadth-offer-darktrace'] = (
    'Darktrace', 'https://www.darktrace.com/products/email', 'Darktrace Email', "",
    "Original inspected 2026-12-14", "issuer_announcement",
    'b341e3a4a8b1c3b305b9ec564247143c9efb9aab09f3ea43899f3da011066df7', 'https://www.darktrace.com/',
    "Official supplier product scope. No buyer intent or contract inferred.",
)
ORGANISATION_SOURCES.setdefault('darktrace', ())
ORGANISATION_SOURCES['darktrace'] += ('r2-breadth-offer-darktrace',)
ROWS['r2-breadth-offer-darktrace'] = (
    ('r2-breadth-offer-darktrace', "technology", 'Darktrace Email',
     'The product page describes AI-based email threat protection. Confirm deployment architecture and which messages or mailboxes can be inspected.',
     'Darktrace', "Product overview", ()),
)
RETRIEVED['r2-breadth-offer-darktrace'] = '2026-12-14T22:37:25Z'

DOCUMENTS['r2-breadth-offer-gemini'] = (
    'Google DeepMind', 'https://deepmind.google/models/gemini/', 'Google Gemini models', "",
    "Original inspected 2026-12-14", "issuer_announcement",
    '85889005f16565a07f4ff7d7f87492df6b5e7d71f7ffbfb15f4957310da007f1', 'https://deepmind.google/',
    "Official supplier product scope. No buyer intent or contract inferred.",
)
ORGANISATION_SOURCES.setdefault('google-deepmind', ())
ORGANISATION_SOURCES['google-deepmind'] += ('r2-breadth-offer-gemini',)
ROWS['r2-breadth-offer-gemini'] = (
    ('r2-breadth-offer-gemini', "technology", 'Google Gemini models',
     'Google DeepMind describes Gemini model capabilities. Choose an actual product and contracting route separately from the model publisher.',
     'Google DeepMind', "Product overview", ()),
)
RETRIEVED['r2-breadth-offer-gemini'] = '2026-12-14T22:37:25Z'

DOCUMENTS['r2-breadth-offer-intel'] = (
    'Intel', 'https://www.intel.com/content/www/us/en/products/details/processors/xeon.html', 'Intel Xeon processors', "",
    "Original inspected 2026-12-14", "issuer_announcement",
    '0040c89e8423f692b480bdd9921ae0230625319af3907c5be24081057bbd1ccf', 'https://www.intel.com/',
    "Official supplier product scope. No buyer intent or contract inferred.",
)
ORGANISATION_SOURCES.setdefault('intel', ())
ORGANISATION_SOURCES['intel'] += ('r2-breadth-offer-intel',)
ROWS['r2-breadth-offer-intel'] = (
    ('r2-breadth-offer-intel', "technology", 'Intel Xeon processors',
     'Intel presents Xeon as a processor family for server-oriented workloads. Compare configuration, workload and performance per watt.',
     'Intel', "Product overview", ()),
)
RETRIEVED['r2-breadth-offer-intel'] = '2026-12-14T22:37:25Z'

DOCUMENTS['r2-breadth-offer-digital'] = (
    'Digital Realty', 'https://www.digitalrealty.com/platform-digital', 'Digital Realty PlatformDIGITAL', "",
    "Original inspected 2026-12-14", "issuer_announcement",
    '4862bf12e7b3f977a59fbd72581749982778ac5f4265853da869d28a40967b91', 'https://www.digitalrealty.com/',
    "Official supplier product scope. No buyer intent or contract inferred.",
)
ORGANISATION_SOURCES.setdefault('digital-realty', ())
ORGANISATION_SOURCES['digital-realty'] += ('r2-breadth-offer-digital',)
ROWS['r2-breadth-offer-digital'] = (
    ('r2-breadth-offer-digital', "technology", 'Digital Realty PlatformDIGITAL',
     'Digital Realty names PlatformDIGITAL in its data-centre platform description. Check site, interconnection and capacity commitments against the customer footprint.',
     'Digital Realty', "Product overview", ()),
)
RETRIEVED['r2-breadth-offer-digital'] = '2026-12-14T22:37:25Z'

DOCUMENTS['r2-breadth-offer-quantexa'] = (
    'Quantexa', 'https://www.quantexa.com/platform/', 'Quantexa Entity Resolution', "",
    "Original inspected 2026-12-14", "issuer_announcement",
    'ce63e8dfa95272fda377e99d003fb94d4b3fc6b384950bfe8cd898aed39f6b34', 'https://www.quantexa.com/',
    "Official supplier product scope. No buyer intent or contract inferred.",
)
ORGANISATION_SOURCES.setdefault('quantexa', ())
ORGANISATION_SOURCES['quantexa'] += ('r2-breadth-offer-quantexa',)
ROWS['r2-breadth-offer-quantexa'] = (
    ('r2-breadth-offer-quantexa', "technology", 'Quantexa Entity Resolution',
     'Quantexa lists Entity Resolution as a specific platform capability. Validate eligible source datasets, matching errors and stewardship.',
     'Quantexa', "Product overview", ()),
)
RETRIEVED['r2-breadth-offer-quantexa'] = '2026-12-14T22:37:25Z'

DOCUMENTS['r2-breadth-offer-palo'] = (
    'Palo Alto Networks', 'https://www.paloaltonetworks.com/prisma/cloud', 'Palo Alto Networks Prisma Cloud', "",
    "Original inspected 2026-12-14", "issuer_announcement",
    '6594c8d703ccfc147e8161f53cb9948745a56af206124576d8f260f73305ffa9', 'https://www.paloaltonetworks.com/',
    "Official supplier product scope. No buyer intent or contract inferred.",
)
ORGANISATION_SOURCES.setdefault('palo-alto-networks', ())
ORGANISATION_SOURCES['palo-alto-networks'] += ('r2-breadth-offer-palo',)
ROWS['r2-breadth-offer-palo'] = (
    ('r2-breadth-offer-palo', "technology", 'Palo Alto Networks Prisma Cloud',
     'Palo Alto Networks presents Prisma Cloud as cloud security. This differs from the endpoint focus of Cortex XDR.',
     'Palo Alto Networks', "Product overview", ()),
)
RETRIEVED['r2-breadth-offer-palo'] = '2026-12-14T22:37:25Z'

DOCUMENTS['r2-breadth-offer-fortinet'] = (
    'Fortinet', 'https://www.fortinet.com/products/endpoint-security/fortiedr', 'Fortinet FortiEDR', "",
    "Original inspected 2026-12-14", "issuer_announcement",
    '0ce457b9c29f8e65c83575b880d1c5f14a47222d02dde9e6e0c5c14a2606a56b', 'https://www.fortinet.com/',
    "Official supplier product scope. No buyer intent or contract inferred.",
)
ORGANISATION_SOURCES.setdefault('fortinet', ())
ORGANISATION_SOURCES['fortinet'] += ('r2-breadth-offer-fortinet',)
ROWS['r2-breadth-offer-fortinet'] = (
    ('r2-breadth-offer-fortinet', "technology", 'Fortinet FortiEDR',
     'Fortinet presents FortiEDR as an endpoint detection and response solution. Check endpoint support and response authority separately from firewall design.',
     'Fortinet', "Product overview", ()),
)
RETRIEVED['r2-breadth-offer-fortinet'] = '2026-12-14T22:37:25Z'

DOCUMENTS['r2-breadth-offer-quantinuum'] = (
    'Quantinuum', 'https://www.quantinuum.com/', 'Quantinuum Helios', "",
    "Original inspected 2026-12-14", "issuer_announcement",
    '4f795be742321195bfa67c0a038c204057f5ba44312f36dffea133a5fa3d16f9', 'https://www.quantinuum.com/',
    "Official supplier product scope. No buyer intent or contract inferred.",
)
ORGANISATION_SOURCES.setdefault('quantinuum', ())
ORGANISATION_SOURCES['quantinuum'] += ('r2-breadth-offer-quantinuum',)
ROWS['r2-breadth-offer-quantinuum'] = (
    ('r2-breadth-offer-quantinuum', "technology", 'Quantinuum Helios',
     'Quantinuum names Helios in its quantum hardware portfolio. An availability or performance assertion needs workload-specific evidence.',
     'Quantinuum', "Product overview", ()),
)
RETRIEVED['r2-breadth-offer-quantinuum'] = '2026-12-14T22:37:25Z'

DOCUMENTS['r2-breadth-offer-anthropic'] = (
    'Anthropic', 'https://www.anthropic.com/claude', 'Claude Enterprise', "",
    "Original inspected 2026-12-14", "issuer_announcement",
    '58e7f2ca9becdb410e1c9c647f89f5e99cb9137c0223aafcf2d2d57b49071efa', 'https://www.anthropic.com/',
    "Official supplier product scope. No buyer intent or contract inferred.",
)
ORGANISATION_SOURCES.setdefault('anthropic', ())
ORGANISATION_SOURCES['anthropic'] += ('r2-breadth-offer-anthropic',)
ROWS['r2-breadth-offer-anthropic'] = (
    ('r2-breadth-offer-anthropic', "technology", 'Claude Enterprise',
     'Anthropic’s Claude product page lists enterprise use. Evaluate deployment and governance before concluding benefits.',
     'Anthropic', "Product overview", ()),
)
RETRIEVED['r2-breadth-offer-anthropic'] = '2026-12-14T22:37:25Z'

DOCUMENTS['r2-breadth-offer-inteld'] = (
    'Intel', 'https://www.intel.com/content/www/us/en/products/details/processors/core-ultra.html', 'Intel Core Ultra Series 3', "",
    "Original inspected 2026-12-14", "issuer_announcement",
    '53a75c11eee5110b98f1702309899357b8034aba94763fa3d1bc758d3b043043', 'https://www.intel.com/',
    "Official supplier product scope. No buyer intent or contract inferred.",
)
ORGANISATION_SOURCES.setdefault('intel', ())
ORGANISATION_SOURCES['intel'] += ('r2-breadth-offer-inteld',)
ROWS['r2-breadth-offer-inteld'] = (
    ('r2-breadth-offer-inteld', "technology", 'Intel Core Ultra Series 3',
     'Intel presents Core Ultra Series 3 as a PC processor line. An endpoint refresh needs validated model availability and application compatibility.',
     'Intel', "Product overview", ()),
)
RETRIEVED['r2-breadth-offer-inteld'] = '2026-12-14T22:37:25Z'

DOCUMENTS['r2-breadth-offer-workday'] = (
    'Workday', 'https://www.workday.com/en-us/products/financial-management/overview.html', 'Workday Financial Management', "",
    "Original inspected 2026-12-14", "issuer_announcement",
    '29c3d3cf3a065e5b3807106bab69238393d569488c0cf4d5421e6c7002391b40', 'https://www.workday.com/',
    "Official supplier product scope. No buyer intent or contract inferred.",
)
ORGANISATION_SOURCES.setdefault('workday', ())
ORGANISATION_SOURCES['workday'] += ('r2-breadth-offer-workday',)
ROWS['r2-breadth-offer-workday'] = (
    ('r2-breadth-offer-workday', "technology", 'Workday Financial Management',
     'Workday positions its financial management offering around enterprise finance. Verify UK requirements separately from this global product overview.',
     'Workday', "Product overview", ()),
)
RETRIEVED['r2-breadth-offer-workday'] = '2026-12-14T22:37:25Z'

DOCUMENTS['r2-breadth-offer-palo2'] = (
    'Palo Alto Networks', 'https://www.paloaltonetworks.com/prisma/sase', 'Palo Alto Networks Prisma SASE', "",
    "Original inspected 2026-12-14", "issuer_announcement",
    'fe522129a8cfb66dc3889a3aecb17ca4df214ad6c7ad3b9f2e01aa5d3edce835', 'https://www.paloaltonetworks.com/',
    "Official supplier product scope. No buyer intent or contract inferred.",
)
ORGANISATION_SOURCES.setdefault('palo-alto-networks', ())
ORGANISATION_SOURCES['palo-alto-networks'] += ('r2-breadth-offer-palo2',)
ROWS['r2-breadth-offer-palo2'] = (
    ('r2-breadth-offer-palo2', "technology", 'Palo Alto Networks Prisma SASE',
     'Palo Alto Networks presents Prisma SASE as a distinct network-and-security offer. Check access routes and operational ownership in scope.',
     'Palo Alto Networks', "Product overview", ()),
)
RETRIEVED['r2-breadth-offer-palo2'] = '2026-12-14T22:37:25Z'

DOCUMENTS['r2-breadth-offer-sage'] = (
    'Sage', 'https://www.sage.com/en-gb/sage-business-cloud/accounting/', 'Sage Accounting', "",
    "Original inspected 2026-12-14", "issuer_announcement",
    '86334fb34f1794621b93cf0ec5431222feac515e848e8b6d8a216d5db02bc667', 'https://www.sage.com/',
    "Official supplier product scope. No buyer intent or contract inferred.",
)
ORGANISATION_SOURCES.setdefault('sage', ())
ORGANISATION_SOURCES['sage'] += ('r2-breadth-offer-sage',)
ROWS['r2-breadth-offer-sage'] = (
    ('r2-breadth-offer-sage', "technology", 'Sage Accounting',
     'Sage UK positions Sage Accounting for small and medium businesses. Check reporting and bookkeeping needs before comparing with mid-market Intacct.',
     'Sage', "Product overview", ()),
)
RETRIEVED['r2-breadth-offer-sage'] = '2026-12-14T22:37:25Z'

DOCUMENTS['r2-breadth-offer-fortinet2'] = (
    'Fortinet', 'https://www.fortinet.com/products/sd-wan', 'Fortinet Secure SD-WAN', "",
    "Original inspected 2026-12-14", "issuer_announcement",
    '553de5ad0871b42154bff8fc91f52a84655abed50a920e5e0a775702591c62af', 'https://www.fortinet.com/',
    "Official supplier product scope. No buyer intent or contract inferred.",
)
ORGANISATION_SOURCES.setdefault('fortinet', ())
ORGANISATION_SOURCES['fortinet'] += ('r2-breadth-offer-fortinet2',)
ROWS['r2-breadth-offer-fortinet2'] = (
    ('r2-breadth-offer-fortinet2', "technology", 'Fortinet Secure SD-WAN',
     'Fortinet describes a Secure SD-WAN offer. This can involve branch transport and security policies without implying an outsourced operations contract.',
     'Fortinet', "Product overview", ()),
)
RETRIEVED['r2-breadth-offer-fortinet2'] = '2026-12-14T22:37:25Z'

DOCUMENTS['r2-breadth-offer-bt'] = (
    'BT', 'https://business.bt.com/products/broadband/', 'BT Business Broadband', "",
    "Original inspected 2026-12-14", "issuer_announcement",
    '4bd21502762b6de9295641a6fb6792cea3f46c65446dd64977326d2afc7c5a14', 'https://business.bt.com/',
    "Official supplier product scope. No buyer intent or contract inferred.",
)
ORGANISATION_SOURCES.setdefault('bt', ())
ORGANISATION_SOURCES['bt'] += ('r2-breadth-offer-bt',)
ROWS['r2-breadth-offer-bt'] = (
    ('r2-breadth-offer-bt', "technology", 'BT Business Broadband',
     'BT markets business broadband separately from wholesale access and enterprise projects. Check address-level availability and the contracted provider.',
     'BT', "Product overview", ()),
)
RETRIEVED['r2-breadth-offer-bt'] = '2026-12-14T22:37:25Z'

PORTFOLIO += (
    ('sage', 'software-01', 'Sage Intacct', ('r2-breadth-offer-intacct',),
     'Sage UK presents Sage Intacct as cloud financial-management software with multi-entity reporting. Check implementation and accounting controls against the actual finance estate.',
     'Which entities, reporting calendars and approvals must the finance platform support?'),
    ('autodesk', 'software-01', 'Autodesk AutoCAD', ('r2-breadth-offer-autocad',),
     'The UK product page describes AutoCAD for 2D and 3D design and drafting. Check role-specific licences and the drawing handover workflow.',
     'Which teams author or review drawings and which file standards constrain migration?'),
    ('autodesk', 'engineering-02', 'Autodesk Fusion', ('r2-breadth-offer-fusion',),
     'Autodesk Fusion combines design and manufacturing capabilities including CAD and CAM. This suits engineering-to-manufacturing handovers with real integration needs.',
     'Which CAD-to-machine handoffs introduce rework and how would the new process be verified?'),
    ('aveva', 'data-01', 'AVEVA PI System', ('r2-breadth-offer-aveva',),
     'AVEVA positions PI System around collecting and using operational data. Compare site connectivity and the operating-data model with the existing historian estate.',
     'Which operating data needs reliable collection and which teams own its access and retention?'),
    ('riverlane', 'frontier-02', 'Riverlane Deltaflow', ('r2-breadth-offer-riverlane',),
     'Riverlane describes Deltaflow as a real-time quantum error correction system. Compare it on the target hardware without inferring commercial advantage.',
     'Which error-correction benchmark and interface can be tested on the system the customer actually owns?'),
    ('openai', 'data-02', 'ChatGPT Enterprise', ('r2-breadth-offer-openai',),
     'OpenAI presents an enterprise ChatGPT offering. Establish organisational controls and measurement before expanding authorised use.',
     'Which bounded workflow, data classes and review obligations can an enterprise trial support?'),
    ('darktrace', 'cyber-01', 'Darktrace Email', ('r2-breadth-offer-darktrace',),
     'The product page describes AI-based email threat protection. Confirm deployment architecture and which messages or mailboxes can be inspected.',
     'Which email patterns should the security team benchmark and how will it measure false positives?'),
    ('google-deepmind', 'data-02', 'Google Gemini models', ('r2-breadth-offer-gemini',),
     'Google DeepMind describes Gemini model capabilities. Choose an actual product and contracting route separately from the model publisher.',
     'Which inputs, latency and quality benchmarks determine appropriate model use?'),
    ('intel', 'frontier-01', 'Intel Xeon processors', ('r2-breadth-offer-intel',),
     'Intel presents Xeon as a processor family for server-oriented workloads. Compare configuration, workload and performance per watt.',
     'What sustained compute workload and system power profile should be benchmarked?'),
    ('digital-realty', 'cloud-02', 'Digital Realty PlatformDIGITAL', ('r2-breadth-offer-digital',),
     'Digital Realty names PlatformDIGITAL in its data-centre platform description. Check site, interconnection and capacity commitments against the customer footprint.',
     'Which connected sites and capacity milestones must be secured?'),
    ('quantexa', 'data-01', 'Quantexa Entity Resolution', ('r2-breadth-offer-quantexa',),
     'Quantexa lists Entity Resolution as a specific platform capability. Validate eligible source datasets, matching errors and stewardship.',
     'What reference identity set could measure false matches and omitted links?'),
    ('palo-alto-networks', 'strategic-cybersecurity-resilience', 'Palo Alto Networks Prisma Cloud', ('r2-breadth-offer-palo',),
     'Palo Alto Networks presents Prisma Cloud as cloud security. This differs from the endpoint focus of Cortex XDR.',
     'Which cloud workload and configuration control needs demonstrable coverage?'),
    ('fortinet', 'cyber-01', 'Fortinet FortiEDR', ('r2-breadth-offer-fortinet',),
     'Fortinet presents FortiEDR as an endpoint detection and response solution. Check endpoint support and response authority separately from firewall design.',
     'Which endpoint estates are supported and who can authorise automated containment?'),
    ('quantinuum', 'frontier-01', 'Quantinuum Helios', ('r2-breadth-offer-quantinuum',),
     'Quantinuum names Helios in its quantum hardware portfolio. An availability or performance assertion needs workload-specific evidence.',
     'What industrial calculation and best classical baseline should determine evaluation?'),
    ('anthropic', 'data-02', 'Claude Enterprise', ('r2-breadth-offer-anthropic',),
     'Anthropic’s Claude product page lists enterprise use. Evaluate deployment and governance before concluding benefits.',
     'What task, data perimeter and review process would make an enterprise trial safe and measurable?'),
    ('intel', 'workplace-01', 'Intel Core Ultra Series 3', ('r2-breadth-offer-inteld',),
     'Intel presents Core Ultra Series 3 as a PC processor line. An endpoint refresh needs validated model availability and application compatibility.',
     'Which employee device cohorts need local acceleration and which applications must be verified?'),
    ('workday', 'software-01', 'Workday Financial Management', ('r2-breadth-offer-workday',),
     'Workday positions its financial management offering around enterprise finance. Verify UK requirements separately from this global product overview.',
     'Which reporting controls and consolidation rules are critical in the migration?'),
    ('palo-alto-networks', 'network-01', 'Palo Alto Networks Prisma SASE', ('r2-breadth-offer-palo2',),
     'Palo Alto Networks presents Prisma SASE as a distinct network-and-security offer. Check access routes and operational ownership in scope.',
     'Which users and branches are inside the planned access and policy migration?'),
    ('sage', 'software-01', 'Sage Accounting', ('r2-breadth-offer-sage',),
     'Sage UK positions Sage Accounting for small and medium businesses. Check reporting and bookkeeping needs before comparing with mid-market Intacct.',
     'Which small-business controls and integration needs are actually required?'),
    ('fortinet', 'network-01', 'Fortinet Secure SD-WAN', ('r2-breadth-offer-fortinet2',),
     'Fortinet describes a Secure SD-WAN offer. This can involve branch transport and security policies without implying an outsourced operations contract.',
     'Which branch paths and policy enforcement decisions justify redesign?'),
    ('bt', 'network-01', 'BT Business Broadband', ('r2-breadth-offer-bt',),
     'BT markets business broadband separately from wholesale access and enterprise projects. Check address-level availability and the contracted provider.',
     'Which locations require an assured service and which can use standard broadband?'),
)

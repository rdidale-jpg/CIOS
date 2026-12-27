"""P6.2 exact retained-observation presentation plans for existing native routes.

No new facts, Source pins, identities, canonical writes or completeness claim.
Each measure and analytical lens is conditional on its existing observation.
"""


def _banking_aviation(Plan, Measure, Lens, B, A):
    return {
        B+'/monzo': Plan(B, 'Technology investment rose. Profit depends on the reporting basis.',
            ('p59-r3tw-f014', 'p59-r3tw-f015'),
            (
                Measure('p59-r3tw-f014', 'Technology spending', 'Group FY2026 expenditure on technology, not an external supplier budget or investment return.', '£77.4m'),
                Measure('p59-r3tw-f015', 'Statutory profit before tax', 'Accounting profit for the consolidated group; do not substitute adjusted earnings.', '£87.288m'),
                Measure('p59-r3tw-f015', 'Adjusted profit before tax', 'Management’s adjusted basis is distinct; the prior adjusted comparator was restated.', '£172.640m'),
            ), (
                Lens('Technology investment', 'p59-r3tw-f014', 'Investment in service capabilities can affect both delivery and costs; the issuer reports spending growth, not its causal financial benefit.', 'How much of the reported spend is capital or operating expense, and which measured service outcomes does it support?'),
                Lens('Continuity during disruption', 'p59-r3tw-f014', 'Monzo attributes use of its Stand-In capability to a January 2026 disruption; the report is not independent proof of all resilience controls.', 'Which journeys were maintained, at what service levels, and how were recovery and customer impacts verified?'),
                Lens('Banking economics', 'p59-r3tw-f015', 'Different exclusions explain the need to reconcile statutory and adjusted group profit rather than rank mixed measures.', 'Which income, funding, credit and expense components reconcile the two profit measures?'),
            ), 'Current leadership and credit-risk accountability, complete funding and lending model, service-outcome denominators, suppliers and the technology estate remain unverified by these selected reports.'),
        B+'/metro-bank': Plan(B, 'Deposit costs eased. Underlying revenue increased.',
            ('r31-metro-deposit-cost', 'r31-metro-revenue'),
            (
                Measure('r31-metro-deposit-cost', 'Cost of deposits', 'Interim group funding-cost measure, not the interest margin or a market ranking.', '0.98%'),
                Measure('r31-metro-revenue', 'Total underlying revenue', 'Issuer-defined interim alternative performance measure; not directly equivalent to another bank’s gross revenue.', '£301.0m'),
            ), (
                Lens('Customer funding', 'r31-metro-deposit-cost', 'The half-year report shows a lower deposit cost than H1 2025; asset yields and funding mix are separate drivers of returns.', 'Which types of deposit and repricing periods explain the change?'),
                Lens('Revenue and operating model', 'r31-metro-revenue', 'The group reports underlying revenue growth on its own alternative performance basis.', 'How do interest income, fees and exclusions reconcile to statutory income and profit?'),
                Lens('Physical distribution milestones', 'r31-metro-stores', 'Signed store leases are an expansion milestone but do not demonstrate open locations or new technology contracts.', 'Which locations are operational and what customer activity and ongoing costs are evidenced?'),
            ), 'Loan performance, capital ratios, disclosed store-versus-digital economics, leadership, technology suppliers and measured customer outcomes are not established by the selected interim statements.'),
        B+'/allica': Plan(B, 'Profit measures differ. Account integrations have a specific scope.',
            ('r31-allica-statutory', 'r31-allica-quickbooks'),
            (
                Measure('r31-allica-statutory', 'Statutory profit before tax', 'Reported accounting profit for Allica Bank consolidated FY2025.'),
                Measure('r31-allica-statutory', 'Underlying profit before tax', 'Issuer-defined alternative measure; reconcile the exclusions before peer comparison.'),
            ), (
                Lens('Specialist bank economics', 'r31-allica-statutory', 'Statutory and underlying returns require an explicit profit bridge; the difference is not itself a new operating cost.', 'Which funding, interest income, lending and expense lines reconcile each reported measure?'),
                Lens('Business-account workflows', 'r31-allica-quickbooks', 'The reported QuickBooks integration is a feature of the Business Rewards Account, not evidence of a bank-wide platform contract.', 'Which customer workflows, participation and measured benefits are evidenced for this integration?'),
            ), 'Business-lending mix, deposit economics, credit controls, named leaders, accounting integration ownership, suppliers and realised customer outcomes remain unquantified in the selected evidence.'),
        B+'/oaknorth': Plan(B, 'Capital ratio fell. Undrawn lending commitments grew.',
            ('r31-oak-cet1', 'r31-oak-commitments'),
            (
                Measure('r31-oak-cet1', '2025 CET1', 'Consolidated prudential ratio at year-end 2025; management’s loan-growth attribution is distinct from proof of future resilience.'),
                Measure('r31-oak-cet1', '2024 CET1', 'Prior year-end comparator on the retained reporting basis, not a current industry benchmark.'),
                Measure('r31-oak-commitments', '2025 undrawn loan commitments', 'Off-balance-sheet committed lending capacity; not drawn credit, realised revenue or available funding.', '£644.2m'),
            ), (
                Lens('Capital and credit exposure', 'r31-oak-cet1', 'The prudential disclosure relates a lower capital ratio principally to loan-book growth; ratio movement alone is not a peer safety ranking.', 'Which changes in capital, risk-weighted exposure and lending account for the trend?'),
                Lens('Committed capacity', 'r31-oak-commitments', 'Undrawn commitments are distinct from drawn loans and can create future funding and risk needs.', 'What amount was drawn, cancelled or retained, and how were risk limits and funding managed?'),
            ), 'Actual lending economics, portfolio concentration, operating credit model, leadership, technology and supplier relationships require admission of further scope-specific evidence.'),
        B+'/bank-of-england': Plan(B, 'Renewing settlement infrastructure is not commercial bank lending.',
            ('r2-service-accenture-rtgs',),
            (
                Measure('r2-service-accenture-rtgs', 'Announced contract ceiling', 'The 2020 announced RTGS technology delivery ceiling, not actual spend, revenue, a new contract or an extension.'),
            ), (
                Lens('Wholesale settlement infrastructure', 'r2-service-accenture-rtgs', 'A central-bank settlement service is a distinct enabling mechanism from banks’ customer products and profits.', 'What current evidence establishes actual settlement capacity and operational resilience on the renewed service?'),
                Lens('Technology delivery accountability', 'r2-service-accenture-rtgs', 'The appointment names the technology delivery partner and a contract ceiling; any additional functionality is a separate option.', 'Which delivered services, milestones, responsibilities and contractual dates have been independently confirmed?'),
            ), 'Only the historical RTGS procurement disclosure supports this scoped programme profile. Current service implementation, outcomes, actual spending, governance, other partners and wider central-bank functions require further evidence.'),
        A+'/virgin-atlantic': Plan(A, 'Revenue and load factor rose. Statutory loss widened.',
            ('p59-virgin-atlantic-results', 'p59-virgin-atlantic-traffic'),
            (
                Measure('p59-virgin-atlantic-results', 'Revenue 2025', 'Consolidated group revenue, not revenue from UK airports, a route or the airline industry.'),
                Measure('p59-virgin-atlantic-results', 'Statutory loss 2025', 'Reported loss shown as a positive magnitude; do not interpret it as profit or mix with adjusted earnings.'),
                Measure('p59-virgin-atlantic-traffic', 'Load factor', 'The issuer’s group traffic utilisation measure; a higher load factor alone does not establish profitability.'),
            ), (
                Lens('Demand and utilisation', 'p59-virgin-atlantic-traffic', 'Reported passenger volume and load factor increased; they describe group journeys and utilisation, not UK airport market shares.', 'What route, capacity, cabin and yield changes explain reported utilisation?'),
                Lens('Revenue generation', 'p59-virgin-atlantic-results', 'Group revenue rose, but revenue growth alone does not establish the contribution of fares, cargo or individual routes.', 'How do revenue categories, capacity and passenger revenue reconcile on matched periods?'),
                Lens('Returns and cost base', 'p59-virgin-atlantic-results', 'The statutory loss widened; issuer-adjusted results are a separate basis.', 'Which fuel, fleet, finance and operational costs reconcile reported revenue to statutory and separately adjusted earnings?'),
            ), 'Route and fleet economics, leadership, financing, reliability, technology estate, supplier responsibilities and customer outcomes require further evidenced reconciliation.'),
        A+'/mag': Plan(A, 'Passenger throughput grew across a three-airport group.',
            ('p59-mag-traffic',),
            (
                Measure('p59-mag-traffic', 'June group passengers', 'Reported passenger journeys for the whole group in June 2026; not unique people or a single airport.'),
                Measure('p59-mag-traffic', 'Rolling 12-month passengers', 'The rolling year includes June; never add the two figures together, or add Stansted again.'),
            ), (
                Lens('Airport network', 'p59-mag-traffic', 'The reported group covers Manchester, Stansted and East Midlands; subsidiary and group results overlap.', 'Which traffic and service measures belong to each airport, and which remain consolidated?'),
                Lens('Throughput and asset utilisation', 'p59-mag-traffic', 'Passenger journeys measure throughput, not terminal capacity, airport margins or airline earnings.', 'How do traffic mix, airport charges, retail income, capacity and capital investment reconcile by airport?'),
            ), 'Only group traffic is selected. Airport-specific financials, ownership and leadership, capacity and reliability outcomes, operating costs, systems and suppliers are not established by that update.'),
        A+'/nats': Plan(A, 'Airspace investment planning is subject to regulatory review.',
            ('p59-growth-nats',), (), (
                Lens('Air navigation business planning', 'p59-growth-nats', 'NATS reported submitting its proposed NR28 business plan. Submission is not regulatory approval, funding, or operational achievement.', 'What activities and service outcomes will be authorised at the relevant decision stage?'),
                Lens('Regulatory decision boundary', 'p59-growth-nats', 'Separate the air navigation provider’s proposal from the CAA’s own review and any subsequent determination.', 'Which regulatory milestones and requirements are established by dated authoritative decisions?'),
            ), 'Programme submission only. No eligible financial, traffic or operational performance measures, named leadership, approved investment, technology or suppliers in the selected disclosure.'),
        A+'/london-stansted': Plan(A, 'Terminal capacity changes have distinct delivery milestones.',
            ('p59-growth-stansted-skylinks',), (), (
                Lens('Passenger circulation and infrastructure', 'p59-growth-stansted-skylinks', 'The airport describes terminal-to-satellite walkways as enabling eventual people-mover removal. A described future outcome is not a completed operational change.', 'Which construction, testing and passenger service milestones are independently confirmed?'),
                Lens('Named project accountability', 'p59-growth-stansted-skylinks', 'The airport names Farrans for the walkway construction and identifies the Capital Delivery Programme Director; this is a bounded airport appointment rather than a group-wide supplier role.', 'Which programme work packages and contractual responsibilities are disclosed, and what delivery evidence follows the appointment?'),
            ), 'Only the scoped construction appointment is connected. Standalone airport financials, actual passenger throughput, investment value, service outcomes, wider leadership, systems and other supplier responsibilities require evidence; do not reuse MAG totals as Stansted results.'),
        A+'/rolls-royce-civil-aerospace': Plan(A, 'Streaming engine data supports a disclosed monitoring activity.',
            ('r2-platform-databricks-rr-rolls-royce',), (), (
                Lens('In-service engine monitoring', 'r2-platform-databricks-rr-rolls-royce', 'The provider describes streaming engine data, including environmental measurements, for an in-service use case; this is not a measured reliability or maintenance improvement.', 'Which fleet and engine populations, alert performance and maintenance outcomes are evidenced?'),
                Lens('Engine analytics technology', 'r2-platform-databricks-rr-rolls-royce', 'The supplier case supports a specific monitoring activity rather than an enterprise-wide platform standard or cloud contract.', 'Which lifecycle, architecture, operating teams and other provider responsibilities can be verified for this scope?'),
            ), 'Engine services economics, accountable leaders, maintenance and reliability metrics, technology estate, actual contractual roles and outcome evidence remain absent from this supplier-authored case.'),
    }


def _government_energy(Plan, Measure, Lens, G, N):
    return {
        G+'/dwp': Plan(G, 'Commercial savings and channel modernisation are distinct.',
            ('p59-r4-priority-02', 'p59-r4-priority-02-context'),
            (
                Measure('p59-r4-priority-02', 'Cashable Commercial team savings',
                        'Reported for the Commercial function, not the return from contact-centre modernisation.', '£340 million'),
                Measure('p59-r4-priority-02-context', 'Reported programme efficiency savings',
                        'A separately reported measure; do not add the two savings figures without reconciling overlap.', '£186m'),
            ), (
                Lens('Commercial function', 'p59-r4-priority-02',
                     'Reported cashable savings concern commercial management rather than delivery outcomes from one technology programme.',
                     'Which contract-level baselines and independently verified savings reconcile to the reported Commercial result?'),
                Lens('Contact-centre operations', 'p59-r4-priority-02',
                     'Scheduling, monitoring and data are separately described elements of the channel modernisation programme.',
                     'How do completion times, channel performance, demand and exception handling change on a matched service basis?'),
                Lens('Shared-services telephony', 'p59-r4-priority-02-context',
                     'SSCL’s reported introduction of LUNA is a distinct shared-services change, not evidence of adoption, savings or a new contract.',
                     'What dated delivery, usage and independently measured service outcomes establish the scope of the assistant?'),
            ), 'Department-wide funding and benefits-service performance, complete delivery accountability, technology architecture, current supplier contracts and independently validated programme outcomes remain to be reconciled.'),
        G+'/dhsc': Plan(G, 'Elective target exceeded. Referral inflow rose.',
            ('p59-r4-priority-08', 'p59-r4-priority-08-context'),
            (
                Measure('p59-r4-priority-08', 'March 2026 within 18 weeks',
                        'An England referral-to-treatment performance measure reported by the sponsor department, not an individual trust result.', '65.3%'),
                Measure('p59-r4-priority-08', 'Waiting-list additions versus 2024–25',
                        'A change in inflow, not a change in total list size or a measure of cancellations.', '2.6% higher'),
                Measure('p59-r4-priority-08-context', 'Digital GP registrations',
                        'Reported transactions through the digital registration service; not unique patients, trust-level adoption or demonstrated savings.', 'over 7.8 million'),
            ), (
                Lens('Elective system performance', 'p59-r4-priority-08',
                     'The national result exceeded the year’s reported ambition; additions to the waiting list are a separate demand measure.',
                     'Which comparable trust and referral pathways explain variation in reported 18-week outcomes?'),
                Lens('Digital registration', 'p59-r4-priority-08-context',
                     'Digital registrations describe service activity rather than the department’s own operational throughput.',
                     'Which provider coverage, completion rates and independent patient outcomes are available?'),
                Lens('Patient communications', 'p59-r4-priority-08-context',
                     'The reported replacement of letters with digital messages uses a different denominator from GP registrations.',
                     'How are delivery, accessibility and exception handling measured without inferring financial savings?'),
            ), 'Sponsor, NHS England and provider funding and delivery responsibilities, trust-level evidence, leaders, independently verified platform scopes and supplier roles remain distinct and incomplete.'),
        G+'/cabinet-office': Plan(G, 'Central capabilities support savings across government.',
            ('p59-r4-priority-10', 'p59-r4-priority-10-context'),
            (
                Measure('p59-r4-priority-10', 'Cross-government savings',
                        'Reported through Cabinet Office functions; not a reduction in the department’s own operating budget.', '£7.53 billion'),
                Measure('p59-r4-priority-10-context', 'Building closures delivered',
                        'A stated Government Property programme completion count; not the whole government estates footprint.', 'four of 11'),
                Measure('p59-r4-priority-10-context', 'Reported property programme savings',
                        'A narrower reported figure; not demonstrably additional to the cross-government aggregate.', '£17.5m'),
            ), (
                Lens('Cross-government central functions', 'p59-r4-priority-10',
                     'The reported cross-government performance measure concerns activity beyond the Cabinet Office’s own departmental boundary.',
                     'Which departments and functions contribute to the reported savings, and how are overlaps removed?'),
                Lens('Government Property', 'p59-r4-priority-10-context',
                     'Closure milestones and cash measures describe different aspects of the stated property programme.',
                     'What schedule, disposal or relocation outcome and cost definitions establish the programme’s realised performance?'),
            ), 'Detailed function-level expenditure, delivery body and contracting responsibilities, operating control measures, leaders, property dependencies, technology and supplier relationships remain to be evidenced.'),
        G+'/dvla': Plan(G, 'Digital entry is not end-to-end automation.',
            ('p59-r4-priority-17', 'p59-r4-priority-17-context'),
            (
                Measure('p59-r4-priority-17', 'Customer transactions',
                        'Annual transaction count, not unique customers or completely automated cases.', 'over 100 million'),
                Measure('p59-r4-priority-17-context', 'Digital transactions',
                        'The business-plan measure describes initial channel; manual downstream fulfilment can remain.', '85.8%'),
                Measure('p59-r4-priority-17-context', 'Digital transaction target',
                        'The reported plan target uses the same initial-channel definition; it is not a target for complete automation.', '84%'),
            ), (
                Lens('Transaction and channel scale', 'p59-r4-priority-17',
                     'Customer transaction volume and digital entry describe distinct dimensions of the agency’s operations.',
                     'How do licence and registration service volumes, fulfilment times and channel exceptions compare?'),
                Lens('Initial channel and downstream fulfilment', 'p59-r4-priority-17-context',
                     'The published definition allows manual work after digital entry, so digital share cannot establish straight-through processing.',
                     'Which channel-specific manual exceptions and end-to-end completion measures are independently reported?'),
            ), 'Fee and operating-cost reconciliation, service-specific performance, accountable leadership, technology estate, suppliers and controls over exception handling remain incomplete.'),
        G+'/companies-house': Plan(G, 'Registry economics and verification obligations are distinct.',
            ('p59-r4-priority-20', 'p59-r4-priority-20-context'),
            (
                Measure('p59-r4-priority-20', 'Net cash inflow from revenue activities',
                        'Trading-fund cash flow, not statutory revenue, profit or a verification programme saving.', '£107.5 million'),
                Measure('p59-r4-priority-20', 'Prior-year net cash inflow',
                        'The 2024–25 comparator concerns the same reported cash-flow activity, not the number of registry filings.', '£72.5 million'),
                Measure('p59-r4-priority-20-context', 'Transfer to the Consolidated Fund from the Trust',
                        'A separate receipts transfer, not additional independent revenue or a cost of verification.', '£96.3m'),
            ), (
                Lens('Registry financial flows', 'p59-r4-priority-20',
                     'Net cash flow from revenue activities and the registry reform milestones answer different questions.',
                     'What fee income, operating cost, investment and cash-flow reconciliation is available on the trading-fund basis?'),
                Lens('Identity assurance', 'p59-r4-priority-20',
                     'The reported transition to compulsory verification starts in November 2025 and spans 12 months; it does not establish completed adoption.',
                     'What dated verification volumes, exceptions, transition completion and independent assurance outcomes are evidenced?'),
                Lens('Trust receipts and transfer', 'p59-r4-priority-20-context',
                     'The Trust transfer is distinct from trading-fund cash inflow and does not establish another source of registry operating income.',
                     'How do Trust receipts and transfers reconcile separately from Companies House operating accounts?'),
            ), 'Verification provider roles, completed reform outcomes, fees and financial statements, registry service quality, technology architecture and accountable leadership remain to be reconciled.'),
        N+'/scottish-power-transmission': Plan(N, 'Core allowance is below the submission.',
            ('p59-scottish-power-transmission-allowance',),
            (
                Measure('p59-scottish-power-transmission-allowance', 'Core baseline totex allowance',
                        'Ofgem-determined core allowance in 2023/24 prices, not actual network expenditure.', '£1,999.4m'),
                Measure('p59-scottish-power-transmission-allowance', 'Submitted core baseline totex',
                        'SPT’s submitted comparator is on the same stated price basis; not an approved funding amount.', '£2,224.2m'),
                Measure('p59-scottish-power-transmission-allowance', 'Ex ante allowances',
                        'This broader regulatory allowance includes other categories; never add it to the core baseline allowance.', '£3,548.3m'),
            ), (
                Lens('Price-control determination', 'p59-scottish-power-transmission-allowance',
                     'The core baseline determination is distinct from the network operator’s submission and the broader ex ante amount.',
                     'Which determined cost categories, output obligations and adjustments explain the difference?'),
                Lens('Network delivery', 'p59-scottish-power-transmission-allowance',
                     'Regulatory allowance is not realised expenditure, commissioned capacity, supplier spend or the wider ScottishPower group investment plan.',
                     'Which actual project costs and delivered transmission outputs reconcile against the determinations in the same price basis?'),
            ), 'Regulatory obligation details, realised cost and asset-base performance, investment milestones, operating and leadership accountabilities, network technology and named contractor scopes remain incomplete.'),
        N+'/octopus-energy': Plan(N, 'Energy retail and platform licensing are distinct.',
            ('p59-octopus-energy-platform',),
            (
                Measure('p59-octopus-energy-platform', 'Kraken contracted household and business accounts',
                        'Global contracted platform accounts at the 2025 announcement; not active accounts, Octopus retail customers, UK market share or recognised revenue.', 'more than 70m'),
            ), (
                Lens('Utility retail and software platform roles', 'p59-octopus-energy-platform',
                     'The announced Kraken spin-off highlights distinct retail and technology licensing activities; the platform number does not measure retail scale.',
                     'Which separate retail and platform economics and customer populations are evidenced on matched perimeters?'),
                Lens('Platform separation', 'p59-octopus-energy-platform',
                     'An announced spin-off and contracted platform footprint establish a point-in-time strategy, not completed separation or delivered migration.',
                     'Which subsequent dated ownership, operational separation and active platform account outcomes are independently confirmed?'),
            ), 'This is a narrow September 2025 strategy disclosure, not a current capital structure or complete energy retailer model. Financials, UK retail supply, operational adoption, leadership, technology estate and partner terms remain incomplete.'),
        N+'/eon-next': Plan(N, 'A flexibility launch is not proof of adoption.',
            ('p59-eon-next-flex',),
            (
                Measure('p59-eon-next-flex', 'Stated UK addressable energy customers',
                        'Kraken’s May 2025 launch announcement describes the addressable E.ON energy customer population, not Flex registrations, active users, savings or wider E.ON group customers.', 'more than five million'),
            ), (
                Lens('Residential flexible demand', 'p59-eon-next-flex',
                     'The announced service covers automated household charging and heating; scope of a launch is not a measure of dispatch or customer adoption.',
                     'What consented, active and participating household counts and delivered flexibility outcomes are independently verified?'),
                Lens('Retailer and platform relationship', 'p59-eon-next-flex',
                     'The named Kraken supplier announcement is evidence of a bounded service launch, not commercial terms, whole-retailer implementation or supplier spending.',
                     'What dated programme scope, technology integration, service outcomes and current contractual responsibilities are independently established?'),
            ), 'This is a supplier-reported May 2025 launch only. UK supply economics, actual active customer numbers, service and smart-device adoption, accountable leadership, current supplier terms and broader technology estate remain unverified.'),
    }


def _technology_telecom(Plan, Measure, Lens, T, C):
    return {
        T+'/arm': Plan(T, 'Royalties and licences underpin Arm. Silicon changes the risk.',
            ('arm-revenue', 'r2-platform-arm-fy26-silicon'),
            (
                Measure('arm-revenue', 'Total revenue', 'Quarterly group revenue; licensing and royalties form the disclosed components, subject to rounding.'),
                Measure('arm-revenue', 'Licensing and other revenue', 'Agreements and associated recognition timing affect this component.'),
                Measure('arm-revenue', 'Royalty revenue', 'Royalties depend on chip shipments and agreed rates; not the full chip selling price.'),
            ), (
                Lens('Intellectual property economics', 'r2-platform-arm-fy26-finance', 'Compare full-year global revenue separately from the quarterly mix; licensing and royalties follow different mechanisms.', 'What changes in shipments, royalty rates or licence agreements explain the mix?'),
                Lens('Reported demand', 'arm-demand', 'Growth in data-centre royalties does not establish the absolute royalty base or customer split.', 'Which end-market disclosures reconcile demand and royalty mix?'),
                Lens('Risk and investment in silicon', 'r2-platform-arm-fy26-silicon', 'Selling Arm-designed silicon introduces distinct fabrication, yield and supply exposure alongside licensing.', 'What production milestones, commitments and incremental revenue are actually established?'),
                Lens('Cloud infrastructure ecosystem', 'r2-platform-arm-google-tpu-case', 'Google Cloud’s host-CPU architecture is a bounded combination with an accelerator, not whole-platform adoption.', 'Which infrastructure combinations are generally available and where?'),
                Lens('Preview rather than delivery', 'r2-platform-arm-aws-new-case', 'The preview of a Graviton5-based EC2 instance is a product milestone, not evidence of customer purchases or UK availability.', 'What subsequent product release, deployment or region-specific availability is independently confirmed?'),
            ), 'UK revenue and margins, customer-level licence or royalty terms, realised silicon sales, leadership responsibilities and third-party manufacturing commitments remain incompletely evidenced.'),
        T+'/aws': Plan(T, 'Cloud scale today. UK investment remains a plan.',
            ('r2-platform-aws-amzn-q3-finance', 'r2-platform-aws-uk-investment'),
            (
                Measure('r2-platform-aws-amzn-q3-finance', 'AWS segment sales', 'Amazon reports AWS as a global reportable segment, not a UK revenue figure.'),
                Measure('r2-platform-aws-amzn-q3-finance', 'AWS operating income', 'Segment operating income is separate from sales and not data-centre project profit.'),
                Measure('r2-platform-aws-uk-investment', 'Planned build, operate and maintain investment', 'Announced UK plan over 2024–28; not capital already spent or procurement awarded.'),
            ), (
                Lens('Cloud segment returns', 'r2-platform-aws-amzn-q3-finance', 'Read worldwide segment sales and operating income on the reported quarterly basis.', 'Which eligible disclosures identify the separate economics of compute, storage and other cloud services?'),
                Lens('UK infrastructure investment', 'r2-platform-aws-uk-investment', 'Infrastructure build, operation and maintenance are part of an announced plan, not observed project expenditure.', 'Which sites and capacity are operational, and what actual expenditure has been separately reported?'),
                Lens('Hosted model services', 'r2-platform-aws-bedrock-offer', 'Model inference and agent tooling draw on common controls, but maturity and availability vary by model and region.', 'Which deployments evidence appropriate access controls, operating costs and outcomes?'),
                Lens('Bounded customer workflow', 'r2-platform-aws-astrazeneca-assistant', 'The disclosed R&D agent workflow concerns a defined data platform, not clinical outcome improvement.', 'Which agent workflows are operational at scale, and how is traceability evaluated?'),
                Lens('Cloud competition', 'r2-platform-cma-final-competition', 'UK market competition findings do not establish AWS UK turnover or customer-level switching outcomes.', 'What switching or multi-cloud constraints are evidenced in the selected workload?'),
            ), 'UK-specific segment financials, project-by-project realised investment, leadership responsibilities and independent customer outcomes or contract boundaries remain unverified.'),
        T+'/snowflake': Plan(T, 'Consumption drives revenue. Workloads drive adoption.',
            ('r2-platform-snowflake-fy26-finance', 'r2-platform-snowflake-aviva-aviva'),
            (
                Measure('r2-platform-snowflake-fy26-finance', 'FY2026 product revenue', 'Worldwide recognised product revenue follows consumption; contracted commitments are different.'),
                Measure('r2-platform-snowflake-fy26-finance', 'Year-on-year product revenue growth', 'Growth compares the disclosed global product revenue, not UK sales or system usage alone.'),
                Measure('r2-platform-snowflake-aviva-aviva', 'Data migrated in the described programme', 'Supplier-reported Aviva migration scope, not the total estate, recurring usage or sector outcome.'),
            ), (
                Lens('Consumption economics', 'r2-platform-snowflake-fy26-finance', 'Compute, storage and transfer consumption drive product revenue; commitments and earned revenue remain separate.', 'What disclosures reconcile customer consumption, contracted capacity and recognised revenue?'),
                Lens('Data estate migration', 'r2-platform-snowflake-aviva-aviva', 'Snowflake, NextPathway and AWS had distinct roles in a bounded provider-reported migration.', 'Which workloads, dates and outcomes can be independently confirmed by the customer?'),
                Lens('Architecture and portability', 'r2-platform-snowflake-aviva-constraints', 'Modular design and multi-cloud support are design criteria, not proof of workload portability.', 'Which tested workloads can move, and under what operational or contractual constraints?'),
                Lens('AI-enabled operational interface', 'r2-platform-snowflake-rac-cortex', 'Cortex summaries expose selected warehouse information to call handlers through an API.', 'How do data selection, permissions and controls affect the reliability of summaries?'),
                Lens('Reported service outcome', 'r2-platform-snowflake-rac-rac', 'A reported reduction in handling time relates to the referenced RAC workload, not the industry.', 'Which period, sample, quality measure and baseline substantiate this supplier-reported outcome?'),
            ), 'UK revenue and customer scope, independently verified migration and service outcomes, leadership and current delivery or renewal responsibilities remain unresolved.'),
        T+'/servicenow': Plan(T, 'Subscription economics. Workflow transformation.',
            ('r2-platform-servicenow-10k-finance', 'r2-platform-servicenow-10k-ecosystem'),
            (
                Measure('r2-platform-servicenow-10k-finance', '2025 total revenue', 'Worldwide consolidated revenue, not UK turnover or customer savings.'),
                Measure('r2-platform-servicenow-10k-finance', '2025 subscription revenue', 'Included within group revenue; hosting arrangements and recognition timing differ.'),
                Measure('r2-platform-servicenow-10k-finance', '2025 upfront self-hosted subscription revenue', 'Included within subscription revenue; not an additional segment or a hosted recurring cash receipt.'),
            ), (
                Lens('Subscription and hosting model', 'r2-platform-servicenow-10k-finance', 'Software and subscription recognition differ where self-hosted delivery occurs.', 'How do delivery environments, subscription arrangements and renewal obligations differ?'),
                Lens('Partner-delivered implementation', 'r2-platform-servicenow-10k-ecosystem', 'The issuer reports partner ecosystem spending and support for regulated markets as cost factors.', 'Which delivery responsibilities remain with the provider, partners and clients?'),
                Lens('Public service workflow', 'r2-platform-snow-defra-hr-case', 'Selected staff and citizen service workflows differ from adoption across every agency.', 'Which functions and service quality outcomes are separately verified?'),
                Lens('Skills and operating capacity', 'r2-platform-snow-defra-training-case', 'Training and an internal delivery team are distinct from platform installation.', 'Which roles maintain the service and how is in-house capability measured?'),
                Lens('Telecommunications service workflow', 'r2-customer-bt-servicenow', 'The customer announced group expansion, a planned Service Bridge connection and proposed pilot; no complete rollout is established.', 'Which units and stages subsequently went live, with measured results and defined responsibilities?'),
                Lens('Corporate sustainability and risk', 'r2-platform-snow-grid-case', 'Corporate IT and sustainability data do not establish a power-grid control platform award.', 'Which disclosed corporate functions use the platform and what benefit is independently substantiated?'),
            ), 'UK-specific financials, operating leadership, customer deployment completion, commercial terms and independently evidenced outcomes require further reconciliation.'),
        T+'/accenture': Plan(T, 'Consulting and managed services are different delivery models.',
            ('r2-service-accenture-fy26-finance',),
            (
                Measure('r2-service-accenture-fy26-finance', 'Group revenue', 'FY2026 worldwide group revenue; not UK turnover.'),
                Measure('r2-service-accenture-fy26-finance', 'Managed Services revenue', 'Reported type of work, included within group revenue.'),
                Measure('r2-service-accenture-fy26-finance', 'Consulting revenue', 'Reported type of work, included within group revenue; not a standalone subsidiary.'),
            ), (
                Lens('Delivery model and returns', 'r2-service-accenture-fy26-finance', 'Consulting and managed services describe different delivery economics; read GAAP and adjusted operating margins on their own bases.', 'How do revenue, capacity, delivery risks and margins vary across the reported types of work?'),
                Lens('Accountability', 'r2-service-accenture-fy26-leadership', 'Group Chair and CEO accountability differs from delegated authority for a named UK engagement.', 'What local operating responsibilities and contractual authority are evidenced?'),
                Lens('Public infrastructure build', 'r2-service-accenture-rtgs', 'The Bank of England named Accenture as technology delivery partner; the historical contract ceiling is distinct from recognised revenue or spend.', 'What scope and milestones were actually delivered against the original appointment?'),
                Lens('Service operation', 'r2-service-accenture-rt2', 'The renewed service entered operation after the messaging milestone, which does not establish ongoing supplier operation.', 'What later customer disclosures identify support ownership and achieved service outcomes?'),
            ), 'UK financials, local leadership and contracting authorities, current client responsibilities, delivery outcomes and commercial terms need further evidence.'),
        C+'/bt': Plan(C, 'Network reach is not take-up. Investment remains material.',
            ('bt-openreach', 'bt-finance'),
            (
                Measure('bt-finance', 'Capital expenditure', 'Reported BT Group FY26 capex including spectrum, not Openreach-only build expenditure.'),
                Measure('bt-openreach', 'Premises passed', 'Reported Openreach availability; the wider group capex and network reach have different organisational scopes.'),
                Measure('bt-openreach', 'Premises connected', 'Actual Openreach connections are distinct from network reach, not the entire UK market.'),
            ), (
                Lens('Group and network economics', 'bt-finance', 'Reported group revenue and profit differ from capital expenditure; no unit margin follows from group totals.', 'How do revenue, capital investment and reported profit develop on a comparable basis?'),
                Lens('Openreach access and take-up', 'bt-openreach', 'The disclosed fibre footprint and active connections are separate activity measures.', 'Which subsequent disclosures reconcile build, connections and revenue with the same network perimeter?'),
                Lens('Mobile network coverage', 'bt-ee', 'EE’s reported 5G+ population coverage differs from customer adoption and site-level quality.', 'Which independently comparable service outcome and usage measures are available?'),
                Lens('Service revenue mechanism', 'bt-h127-service-revenue', 'Reported group revenue and adjusted service revenue moved differently; these are separate reporting bases.', 'Which later same-basis disclosures explain changes by customer product and business unit?'),
                Lens('Operating transformation', 'bt-transformation', 'Reported gross annualised savings, costs to achieve and the wider forward target are distinct.', 'Which costs, actual cash effects and service outcomes reconcile with the transformation plan?'),
                Lens('Enterprise connectivity', 'bt-business', 'Named connectivity/security relationships and the AI data-centre partnership have separate scopes.', 'Which disclosed contractual entities, service milestones and independently measured outcomes are confirmed?'),
                Lens('Managed service change', 'bt-business-ai-ops', 'The multi-year programme concerns intended service-management and customer workflow changes, not demonstrated realised impacts.', 'Which affected services and operating responsibilities were subsequently verified?'),
            ), 'Division-level financial reconciliation, current operating metrics, customer adoption, named contract ownership and realised transformation outcomes still need evidence. Any later perimeter change must not be folded into historical group figures without a reconciled disclosure.'),
        T+'/equinix': Plan(C, 'Interconnection links infrastructure and cloud services.',
            ('r2-breadth-equinix', 'r2-customer-dojo'), (), (
                Lens('Colocation infrastructure', 'r2-breadth-equinix', 'The UK location list identifies infrastructure footprint, not operator coverage or tenant workload ownership.', 'Which capacities, utilisation and contracted service boundaries are verified for the relevant sites?'),
                Lens('Customer interconnection', 'r2-customer-dojo', 'The historic Dojo case describes interconnection with several cloud providers in distinct roles, not exclusivity or a current procurement decision.', 'Which service responsibilities, customer workloads and outcomes are independently established today?'),
            ), 'No eligible quantified measures establish this operator’s current UK capacity, revenue, margins, leadership or utilisation. Historical customer-case scope is not a current supplier contract or the UK telecommunications market.'),
    }


def build(Plan, Measure, Lens, B, A, G, N, T, C):
    groups = (
        _banking_aviation(Plan, Measure, Lens, B, A),
        _government_energy(Plan, Measure, Lens, G, N),
        _technology_telecom(Plan, Measure, Lens, T, C),
    )
    plans = {}
    for group in groups:
        if set(plans) & set(group):
            raise ValueError('Duplicate existing enterprise path in P6.2')
        plans.update(group)
    return plans

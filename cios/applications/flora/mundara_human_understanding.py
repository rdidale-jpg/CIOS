"""Presentation-only explanations for existing Groe reading patterns.

No facts, sources, permissions or canonical models are created here. Conceptual
stage explanations are keyed to the existing diagram/title, never inferred from
a company name. Unknown stages get no invented explanation.
"""
from decimal import Decimal


STAGE_READINGS = {
    "How the system creates value": {
        "Funding": "Deposits and other borrowing provide money banks can use.",
        "Assets & origination": "Assess borrowers and create loans that earn interest; new loans differ from balances already owed.",
        "Payments": "Move money and provide services; reliability and fees affect the business.",
        "Risk & resilience": "Manage potential credit losses, cash needs and service interruptions.",
        "Returns & capital": "Income less costs and losses supports capital, investment and shareholder or member outcomes.",
        "Demand": "Passengers decide whether to travel and what fare they will pay.",
        "Capacity": "Aircraft, crew, airport access and schedules determine how many seats can be offered.",
        "Production": "Coordinate the flight and airport services to deliver the booked journey.",
        "Cost": "Fuel, people, aircraft and airport services consume revenue; delays can add cost.",
        "Returns": "What remains after costs supports reinvestment; fuller planes alone do not guarantee profit.",
    },
    "Follow a decision through the system": {
        "Customer relationship": "Understand the customer’s need and which banking service could meet it.",
        "Origination": "Assess an application, price the risk and complete the loan or service.",
        "Service & payments": "Maintain the relationship, service accounts and transfer money.",
        "Controls": "Limit fraud, credit losses and service failure; controls also cost money.",
        "Returns": "Income, expenses and losses determine the earnings available to support capital and investment.",
        "Capacity decision": "Choose routes, frequency and seats against expected demand and available aircraft.",
        "Aircraft & crew": "Schedule safe, serviceable aircraft and appropriately qualified people.",
        "Turnaround": "Prepare the aircraft for its next departure; time on the ground constrains aircraft use.",
        "Delivered flight": "Transport booked passengers safely; interruptions can add cost and affect later flights.",
        "Economic return": "Revenue per seat and operating cost determine the contribution; investment and financing also matter.",
    },
    "From customer relationship to economic value": {
        "Customer relationships": "Customers use deposits, loans and other banking services.",
        "Lending and services": "Interest and service income depend on demand, pricing and the risk taken.",
        "Income": "Interest after funding costs plus other revenue, before operating costs and losses.",
        "Cost & impairment": "Running the bank and recognising expected credit losses reduce earnings.",
        "Capital and returns": "Retained profit can support capital or distributions; profit is not the capital ratio.",
    },
    "The economics of a flight": {
        "Flight capacity & yield": "Seats offered, seats sold and revenue per passenger shape airline income.",
        "Flight delivery and cost": "Aircraft, people, fuel and airport services determine the cost of carrying passengers.",
        "Packaged travel": "Holidays combines flight capacity with accommodation and services; it has separate revenue and cost drivers.",
        "Returns and investment": "Compare airline and Holidays results on their own reporting bases before judging group performance.",
    },
    "What makes a route profitable?": {
        "Demand & fare": "How many travellers want the route and how much they are prepared to pay.",
        "Load factor": "The share of offered seats filled; it does not measure the fare earned.",
        "Aircraft time": "Time flying rather than idle helps spread aircraft costs, subject to safety and schedule limits.",
        "Route cost": "Fuel, crew, airport, maintenance and other costs must be covered by revenue.",
    },
}


def stage_reading(title, label):
    return STAGE_READINGS.get(title, {}).get(label, "")


def mosaic_reading(unit):
    """Interpret geometry only after the existing composition guard passes."""
    if unit == "parts per thousand of UK GDP output weight":
        return ("A UK output weight tells us how much influence an activity has when calculating changes "
                "in UK economic output. One per thousand (‰) is 0.1 percentage points of that weight. "
                "Each tile’s area shows its share of the displayed industry group, not its share of company "
                "sales or a cash value. A small tile can still be commercially important.")
    return ("A larger tile represents a larger reported component within this displayed group. "
            "The key gives the original measurement and scope; this is not a ranking of individual businesses.")


def percentage_point_reading(prior, current):
    """Exact compatible percentage inputs must be selected by the caller."""
    if not all(isinstance(v, Decimal) and v.is_finite() for v in (prior, current)):
        return ""
    change = current - prior
    if not change:
        return "The reported ratio did not change."
    direction = "fell" if change < 0 else "rose"
    return f"The reported ratio {direction} by {abs(change):.1f} percentage points."


def currency_ratio_reading(entity, prior, current):
    """Explain an already validated ratio, not an additional source or comparison."""
    if not all(isinstance(v, Decimal) and v.is_finite() for v in (prior, current)):
        return ""
    if entity == "lloyds":
        return (f"For every £100 of reported Group net income, operating costs were about £{current:.1f}, "
                f"compared with £{prior:.1f} a year earlier. This is not a measure of cash flow or technology savings.")
    if entity == "easyjet":
        return (f"For every £100 of Holidays revenue, reported headline operating earnings were about £{current:.1f}, "
                f"compared with £{prior:.1f} a year earlier. This is before interest and tax, not airline profit or cash.")
    return ""

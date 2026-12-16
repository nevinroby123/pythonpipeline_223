"""Small, transparent calculations for housing affordability scenarios."""


def monthly_mortgage_payment(principal, annual_interest_percent, term_years):
    """Return the monthly payment for a standard fixed-rate amortizing loan."""
    if principal <= 0 or term_years <= 0:
        return 0.0

    number_of_payments = term_years * 12
    monthly_rate = annual_interest_percent / 100 / 12
    if monthly_rate == 0:
        return principal / number_of_payments

    rate_factor = (1 + monthly_rate) ** number_of_payments
    return principal * monthly_rate * rate_factor / (rate_factor - 1)


def estimate_purchase_scenario(
    price, gross_annual_income, savings, annual_interest_percent, term_years,
    income_multiple=4.0, minimum_deposit_percent=10.0,
):
    """Estimate deposit, borrowing cap, monthly payment, and price gap.

    This simplified scenario excludes fees, taxes, insurance, and lender-specific
    affordability checks. It is an educational estimate, not a loan offer.
    """
    required_deposit = price * minimum_deposit_percent / 100
    income_based_limit = gross_annual_income * income_multiple
    maximum_loan = min(
        income_based_limit,
        price * (1 - minimum_deposit_percent / 100),
    )
    loan_needed = max(0.0, price - savings)
    estimated_loan = min(loan_needed, maximum_loan)
    deposit_gap = max(0.0, required_deposit - savings)
    cash_gap = max(0.0, price - savings - estimated_loan)
    income_gap = max(0.0, loan_needed - income_based_limit)
    payment = monthly_mortgage_payment(
        estimated_loan, annual_interest_percent, term_years
    )

    return {
        "required_deposit": required_deposit,
        "income_based_limit": income_based_limit,
        "maximum_loan": maximum_loan,
        "loan_needed": loan_needed,
        "estimated_loan": estimated_loan,
        "cash_gap": cash_gap,
        "deposit_gap": deposit_gap,
        "income_gap": income_gap,
        "monthly_payment": payment,
        "is_deposit_ready": savings >= required_deposit,
        "fits_income_limit": loan_needed <= income_based_limit,
    }


def rent_to_income_percent(monthly_rent, monthly_net_income):
    """Return monthly rent as a share of take-home income, or None if absent."""
    if monthly_net_income <= 0:
        return None
    return monthly_rent / monthly_net_income * 100


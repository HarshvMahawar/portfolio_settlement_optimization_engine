from bank_settlement.utils.expected_balances import (
    get_expected_balances_from_aggregated_product_accounts,
    get_balances_from_account_transfers_list,
)
from typing import Dict, List
from src.bank_settlement.models.account_transfer import AccountTransfer
from decimal import Decimal


def validate_expected_balances(
    aggregated_product_accounts: Dict[str, Dict[str, Decimal]],
    account_transfers: List[AccountTransfer],
) -> bool:
    """
    Checks during runtime if generated account transfers results in expected bank account states i.e. expected balances

    Expected bank accounts state is computed using aggregates product accounts (from original xml)

    Note: Passing does not imply optimal number of account transfers generated
    """
    expected_balances = get_expected_balances_from_aggregated_product_accounts(
        aggregated_product_accounts
    )
    generated_balances = get_balances_from_account_transfers_list(account_transfers)
    if expected_balances == generated_balances:
        return True
    else:
        return False

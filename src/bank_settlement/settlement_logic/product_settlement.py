from collections import defaultdict, deque, namedtuple
from typing import Dict, List

from bank_settlement.models.account_transfer import AccountTransfer
from bank_settlement.utils.transfer_id import get_unique_transfer_id
from decimal import Decimal


def settle_product_accounts(
    product_id: str, product_accounts: Dict[str, Decimal]
) -> List[AccountTransfer]:
    """
    Runs per product computations on accounts with some quantity (non-zero) to get desired consistent
    account balance state with minimal bank transfers required between accounts

    Uses exact matching (1 transfer fulfills both) + greedy matching (at least 1 creditor or debitor is fulfilled) technique
    """
    Position = namedtuple("Position", "acc qty")
    creditors = [Position(acc, qty) for acc, qty in product_accounts.items() if qty > 0]
    debtors = [Position(acc, -qty) for acc, qty in product_accounts.items() if qty < 0]

    transfers: List[AccountTransfer] = []

    # Lookup dict for finding exact match of debitors with creditors so 1 bank transfer can fulfil both
    creditors_lookup = defaultdict(list)

    for creditor in creditors:
        creditors_lookup[creditor.qty].append(creditor)

    unmatched_debtors = deque()
    # Exact matching
    for debtor in debtors:
        matches = creditors_lookup.get(debtor.qty)

        if matches:
            creditor = matches.pop()
            matched_qty = creditor.qty
            transfers.append(
                AccountTransfer(
                    prd_id=product_id,
                    from_account=debtor.acc,
                    to_account=creditor.acc,
                    quantity=matched_qty,
                    transfer_id=get_unique_transfer_id(),
                )
            )
            if not matches:
                del creditors_lookup[matched_qty]

        else:
            unmatched_debtors.append(debtor)

    unmatched_creditors = deque()
    for creditor_list in creditors_lookup.values():
        unmatched_creditors.extend(creditor_list)

    # Greedy matching
    while unmatched_creditors and unmatched_debtors:
        debtor = unmatched_debtors[0]
        creditor = unmatched_creditors[0]

        # Amount to transfer
        qty = min(debtor.qty, creditor.qty)

        transfers.append(
            AccountTransfer(
                prd_id=product_id,
                from_account=debtor.acc,
                to_account=creditor.acc,
                quantity=qty,
                transfer_id=get_unique_transfer_id(),
            )
        )

        # Update remaining amounts
        if debtor.qty > qty:
            unmatched_debtors[0] = Position(debtor.acc, debtor.qty - qty)
        else:
            unmatched_debtors.popleft()

        if creditor.qty > qty:
            unmatched_creditors[0] = Position(creditor.acc, creditor.qty - qty)
        else:
            unmatched_creditors.popleft()

    return transfers

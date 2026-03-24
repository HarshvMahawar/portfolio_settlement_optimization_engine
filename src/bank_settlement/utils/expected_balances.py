import json
import xml.etree.ElementTree as ET
from collections import defaultdict
from typing import Dict, Tuple, List
from decimal import Decimal
from src.bank_settlement.models.account_transfer import AccountTransfer


def get_expected_balances_from_portfolio_transfers_xml(
    accounts_json_path: str,
    trsfs_xml_path: str,
) -> Dict[Tuple[str, str], Decimal]:
    """
    Compute the expected final (product, account) balances if we apply given
    original portfolio transfers
    """

    with open(accounts_json_path, "r") as f:
        portfolio_to_account = json.load(f)

    balances = defaultdict(Decimal)

    context = ET.iterparse(trsfs_xml_path, events=("end",))
    for _, elem in context:
        if elem.tag != "Trsf":
            continue

        prd_id = elem.findtext("PrdId")
        portfolio = elem.findtext("PrtflNm")
        qty = Decimal(elem.findtext("Qty"))
        side = elem.findtext("Side")

        account = portfolio_to_account[portfolio]

        signed_qty = qty if side == "BUY" else -qty
        balances[(prd_id, account)] += signed_qty

        elem.clear()
    return dict(balances)


def get_expected_balances_from_aggregated_product_accounts(
    aggregated_product_accounts: Dict[str, Dict[str, Decimal]],
) -> Dict[Tuple[str, str], Decimal]:
    """
    Computes the expected final (product, account) balances given
    aggregated product accounts
    """
    balances: Dict[Tuple[str, str], Decimal] = defaultdict(Decimal)

    for prd_id, account_map in aggregated_product_accounts.items():
        for account, qty in account_map.items():
            if qty != 0:
                balances[(prd_id, account)] = qty

    return dict(balances)


def get_balances_from_account_transfers_xml(
    account_trsfs_xml_path: str,
) -> Dict[Tuple[str, str], Decimal]:
    """
    Computes the final (product, account) balances if we apply given
    project generated account transfers given the output.xml path
    """

    transfers = []

    context = ET.iterparse(account_trsfs_xml_path, events=("end",))
    for _, elem in context:
        if elem.tag != "Trsf":
            continue

        transfers.append(
            AccountTransfer(
                prd_id=elem.findtext("PrdId"),
                from_account=elem.findtext("AccFrom"),
                to_account=elem.findtext("AccTo"),
                quantity=Decimal(elem.findtext("Qty")),
                transfer_id=elem.findtext("TrsfId"),
            )
        )

        elem.clear()

    return get_balances_from_account_transfers_list(transfers)


def get_balances_from_account_transfers_list(
    transfers: List[AccountTransfer],
) -> Dict[Tuple[str, str], Decimal]:
    """
    Computes the final (product, account) balances if we apply given
    project generated account transfers given the list of account transfers
    """
    balances: Dict[Tuple[str, str], Decimal] = defaultdict(Decimal)

    for t in transfers:
        balances[(t.prd_id, t.from_account)] -= t.quantity
        balances[(t.prd_id, t.to_account)] += t.quantity
    return dict(balances)

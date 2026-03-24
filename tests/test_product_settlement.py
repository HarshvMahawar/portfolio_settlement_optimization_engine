from decimal import Decimal

from bank_settlement.utils.expected_balances import (
    get_balances_from_account_transfers_list,
)

from bank_settlement.settlement_logic.product_settlement import (
    settle_product_accounts,
)


def test_simple_one_to_one_settlement():
    """
    Single transfer can fulfill both accounts
    """
    product_accounts = {
        "ACC_A": Decimal("10"),
        "ACC_B": Decimal("-10"),
    }

    transfers = settle_product_accounts("P1", product_accounts)
    assert len(transfers) == 1

    final = get_balances_from_account_transfers_list(transfers)

    assert final == {
        ("P1", "ACC_A"): Decimal("10"),
        ("P1", "ACC_B"): Decimal("-10"),
    }


def test_many_debtors_single_creditor():
    """
    N-1 account transfers if there is no exact match
    """
    product_accounts = {
        "ACC_A": Decimal("10"),
        "ACC_B": Decimal("-4"),
        "ACC_C": Decimal("-6"),
    }

    transfers = settle_product_accounts("P1", product_accounts)
    assert len(transfers) == 2

    final = get_balances_from_account_transfers_list(transfers)

    assert final == {
        ("P1", "ACC_A"): Decimal("10"),
        ("P1", "ACC_B"): Decimal("-4"),
        ("P1", "ACC_C"): Decimal("-6"),
    }


def test_many_creditors_single_debtor():
    """
    N-1 transfers if there is no single match
    """
    product_accounts = {
        "ACC_A": Decimal("3"),
        "ACC_B": Decimal("7"),
        "ACC_C": Decimal("-10"),
    }

    transfers = settle_product_accounts("P1", product_accounts)
    assert len(transfers) == 2

    final = get_balances_from_account_transfers_list(transfers)

    assert final == {
        ("P1", "ACC_A"): Decimal("3"),
        ("P1", "ACC_B"): Decimal("7"),
        ("P1", "ACC_C"): Decimal("-10"),
    }


def test_exact_quantity_matching_fast_path():
    """
    2 Exact matches therefore 2 transfers
    """
    product_accounts = {
        "ACC_A": Decimal("5"),
        "ACC_B": Decimal("-5"),
        "ACC_C": Decimal("7"),
        "ACC_D": Decimal("-7"),
    }

    transfers = settle_product_accounts("P1", product_accounts)
    assert len(transfers) == 2

    final = get_balances_from_account_transfers_list(transfers)

    assert final == {
        ("P1", "ACC_A"): Decimal("5"),
        ("P1", "ACC_B"): Decimal("-5"),
        ("P1", "ACC_C"): Decimal("7"),
        ("P1", "ACC_D"): Decimal("-7"),
    }


def test_no_transfers_when_all_positive():
    """
    If data is corrupted, no transfer should be generated and flagged
    """
    product_accounts = {
        "ACC_A": Decimal("5"),
        "ACC_B": Decimal("3"),
    }

    transfers = settle_product_accounts("P1", product_accounts)
    assert transfers == []


def test_no_transfers_when_all_negative():
    """
    If data is corrupted, no transfer should be generated and flagged
    """
    product_accounts = {
        "ACC_A": Decimal("-5"),
        "ACC_B": Decimal("-3"),
    }

    transfers = settle_product_accounts("P1", product_accounts)
    assert transfers == []


def test_total_quantity_is_preserved():
    """
    Overall sum must be 0
    """
    product_accounts = {
        "ACC_A": Decimal("12"),
        "ACC_B": Decimal("-5"),
        "ACC_C": Decimal("-7"),
    }

    transfers = settle_product_accounts("P1", product_accounts)

    final = get_balances_from_account_transfers_list(transfers)

    assert sum(final.values()) == Decimal("0")

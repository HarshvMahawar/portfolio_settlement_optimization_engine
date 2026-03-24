from decimal import Decimal
import pytest

from bank_settlement.models.portfolio_transfer import PortfolioTransfer
from bank_settlement.settlement_logic.aggregate_transfers import (
    aggregate_portfolio_transfers,
)


@pytest.fixture
def portfolio_transfers():
    """
    Test portfolio transfers
    """
    return [
        PortfolioTransfer(
            prd_id="P1",
            portfolio="PORT_A",
            signed_quantity=Decimal("10"),
        ),
        PortfolioTransfer(
            prd_id="P1",
            portfolio="PORT_B",
            signed_quantity=Decimal("-6"),
        ),
        PortfolioTransfer(
            prd_id="P1",
            portfolio="PORT_C",
            signed_quantity=Decimal("-4"),
        ),
        PortfolioTransfer(
            prd_id="P2",
            portfolio="PORT_A",
            signed_quantity=Decimal("3"),
        ),
        PortfolioTransfer(
            prd_id="P2",
            portfolio="PORT_B",
            signed_quantity=Decimal("-3"),
        ),
    ]


@pytest.fixture
def accounts_mapping():
    """
    Test accounts json mapping
    """
    return {
        "PORT_A": "ACC_1",
        "PORT_B": "ACC_2",
        "PORT_C": "ACC_1",
    }


def test_aggregate_single_product_multiple_portfolios(
    accounts_mapping, portfolio_transfers
):
    """
    Same product, multiple portfolios, some mapping to same account.
    """
    net = aggregate_portfolio_transfers(accounts_mapping, iter(portfolio_transfers))

    assert net["P1"] == {
        "ACC_1": Decimal("6"),  # +10 - 4
        "ACC_2": Decimal("-6"),
    }


def test_aggregate_multiple_products(accounts_mapping, portfolio_transfers):
    """
    Multiple products
    """
    net = aggregate_portfolio_transfers(accounts_mapping, iter(portfolio_transfers))

    assert net == {
        "P1": {
            "ACC_1": Decimal("6"),
            "ACC_2": Decimal("-6"),
        },
        "P2": {
            "ACC_1": Decimal("3"),
            "ACC_2": Decimal("-3"),
        },
    }

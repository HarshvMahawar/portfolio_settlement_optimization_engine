'''
from dataclasses import dataclass
from decimal import Decimal

from bank_settlement.models.side import Side


@dataclass(frozen=True)
class PortfolioTransfer:
    """
    Represents each portfolio transfer object that we receive from xml
    """

    prd_id: str
    portfolio: str
    quantity: Decimal
    side: Side
    transfer_id: str

    @property
    def signed_quantity(self) -> Decimal:
        """
        For easier mathematical computations
        """
        return self.side.sign() * self.quantity

'''

from decimal import Decimal


class PortfolioTransfer:
    __slots__ = ("prd_id", "portfolio", "signed_quantity")

    def __init__(self, prd_id: str, portfolio: str, signed_quantity: Decimal):
        self.prd_id = prd_id
        self.portfolio = portfolio
        self.signed_quantity = signed_quantity

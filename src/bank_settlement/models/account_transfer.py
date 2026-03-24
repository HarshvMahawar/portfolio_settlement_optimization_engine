from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class AccountTransfer:
    """
    Represents each account transfer object that we output in xml
    """

    prd_id: str
    from_account: str
    to_account: str
    quantity: Decimal
    transfer_id: str

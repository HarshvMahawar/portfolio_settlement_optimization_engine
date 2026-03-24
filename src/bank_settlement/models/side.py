'''
from enum import Enum


class Side(Enum):
    """
    Represents order type
    """

    BUY = "BUY"
    SELL = "SELL"

    def sign(self) -> int:
        """
        Quantifying order type
        """
        return 1 if self == Side.BUY else -1

'''

from enum import Enum


class Side(Enum):
    BUY = "BUY"
    SELL = "SELL"


SIDE_SIGN_MAP = {"BUY": 1, "SELL": -1}

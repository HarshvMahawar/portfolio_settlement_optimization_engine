from collections import defaultdict
from decimal import Decimal
from typing import Dict, Iterator

from bank_settlement.models.portfolio_transfer import PortfolioTransfer
import logging

logger = logging.getLogger("Bank Settlement Logger")


def aggregate_portfolio_transfers(
    json_accounts: Dict[str, str], ite: Iterator[PortfolioTransfer]
) -> Dict[str, Dict[str, Decimal]]:
    """
    Loads portfolio transfers from xml using iterator and aggregates by product and account
    """
    aggregated_product_accounts: Dict[str, Dict[str, Decimal]] = defaultdict(
        lambda: defaultdict(Decimal)
    )
    # To get interative processing state for CLI usage, gives real-time no. of processed transfers
    record_count = 0
    for portfolio_trans in ite:
        prd_id = portfolio_trans.prd_id
        aggregated_product_accounts[prd_id][
            json_accounts[portfolio_trans.portfolio]
        ] += portfolio_trans.signed_quantity

        # To log no. of transfers processed to keep user engaged
        record_count += 1
        if record_count % 500000 == 0:
            logger.info(f"   ... {record_count} transfers processed")

    logger.info(f"   ... {record_count} transfers processed")
    return aggregated_product_accounts

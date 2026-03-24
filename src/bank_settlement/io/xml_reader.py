'''
import xml.etree.ElementTree as ET
from decimal import Decimal
from typing import Iterator

from bank_settlement.models.portfolio_transfer import PortfolioTransfer
from bank_settlement.models.side import Side


def stream_transfers(xml_path: str) -> Iterator[PortfolioTransfer]:
    """
    Streams portfolio transfers one by one from xml
    """
    xml_data = ET.iterparse(xml_path, events=("end",))

    for _, item in xml_data:
        if item.tag != "Trsf":
            continue

        try:
            transfer = PortfolioTransfer(
                prd_id=item.findtext("PrdId"),
                portfolio=item.findtext("PrtflNm"),
                quantity=Decimal(item.findtext("Qty")),
                side=Side(item.findtext("Side")),
                transfer_id=item.findtext("TrsfId"),
            )

        finally:
            item.clear()

        yield transfer

'''

from lxml import etree
from decimal import Decimal
from typing import Iterator
from bank_settlement.models.portfolio_transfer import PortfolioTransfer


def stream_transfers(xml_path: str) -> Iterator[PortfolioTransfer]:

    context = etree.iterparse(xml_path, events=("end",), tag="Trsf")

    for _, item in context:
        # children[0]=PrdId, children[1]=PrtflNm, children[2]=Qty, children[3]=Side
        children = item.getchildren()

        prd_id = children[0].text
        portfolio = children[1].text
        qty_val = Decimal(children[2].text)
        side_str = children[3].text

        signed_qty = qty_val if side_str == "BUY" else -qty_val

        yield PortfolioTransfer(
            prd_id=prd_id, portfolio=portfolio, signed_quantity=signed_qty
        )

        item.clear()
        while item.getprevious() is not None:
            del item.getparent()[0]

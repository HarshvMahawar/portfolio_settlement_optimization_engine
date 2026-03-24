import xml.etree.ElementTree as ET
from typing import List

from bank_settlement.models.account_transfer import AccountTransfer


def write_account_transfers(
    transfers: List[AccountTransfer],
    output_path: str,
) -> None:
    """
    Writes account transfers into output file
    """

    root = ET.Element("Trsfs")

    for transfer in transfers:
        trsf_elem = ET.SubElement(root, "Trsf")

        ET.SubElement(trsf_elem, "PrdId").text = transfer.prd_id
        ET.SubElement(trsf_elem, "AccFrom").text = transfer.from_account
        ET.SubElement(trsf_elem, "AccTo").text = transfer.to_account
        ET.SubElement(trsf_elem, "Qty").text = str(transfer.quantity)
        ET.SubElement(trsf_elem, "TrsfId").text = transfer.transfer_id

    ET.indent(root, space="  ")

    tree = ET.ElementTree(root)
    tree.write(
        output_path,
        encoding="utf-8",
        xml_declaration=True,
    )

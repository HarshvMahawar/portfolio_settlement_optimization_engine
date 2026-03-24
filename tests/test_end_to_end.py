from pathlib import Path

from bank_settlement.utils.expected_balances import (
    get_expected_balances_from_portfolio_transfers_xml,
    get_balances_from_account_transfers_xml,
)

from bank_settlement.main import run


def test_end_to_end_settlement(tmp_path: Path):
    """
    End-to-end test:
    Asserts if account level transfers generated results in same account states as
    as portfolio level transfers (which are assumed to result in desired state)

    Fixutres (accounts.json & test_trsfs) are derived original xml to simulate

    test_trsfs.xml - contains portfolio transfers of 2 products, prd_id: (JFFGCCT, EDEIIBE)
    """

    accounts_path = Path("tests/fixtures/accounts.json")
    input_xml = Path("tests/fixtures/test_trsfs.xml")

    output_xml = tmp_path / "output.xml"

    run(
        accounts_json_path=str(accounts_path),
        trsfs_xml_path=str(input_xml),
        output_xml_path=str(output_xml),
    )

    expected = get_expected_balances_from_portfolio_transfers_xml(
        str(accounts_path),
        str(input_xml),
    )

    actual = get_balances_from_account_transfers_xml(
        str(output_xml),
    )

    assert expected == actual

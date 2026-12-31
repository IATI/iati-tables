import contextlib
import datetime
import json
from decimal import Decimal
from typing import Any
from unittest import mock
from unittest.mock import MagicMock

import pytest
from deepdiff import DeepDiff
from iatikit.data.dataset import Dataset
from sqlalchemy import text

from iati_tables import modelling, run_all
from iati_tables.database import get_engine

mock_iatikit_data = MagicMock()
mock_iatikit_data.datasets = {
    Dataset(data_path="tests/fixtures/test_prefix/test_activity.xml"),
    Dataset(data_path="tests/fixtures/test_prefix/test_organisation.xml"),
}
mock_iatikit_data.last_updated = datetime.datetime.now()
mock_iatikit = MagicMock()
mock_iatikit.data.return_value = mock_iatikit_data


@pytest.fixture(scope="module", autouse=True)
@mock.patch("iati_tables.load.iatikit", mock_iatikit)
@mock.patch("iati_tables.modelling.iatikit", mock_iatikit)
@mock.patch("iati_tables.download_registry", MagicMock())
def run_pipeline() -> None:
    run_all(refresh=False)


def assert_table_contents(table_name: str, expected_rows: list[dict[str, Any]]) -> None:
    with get_engine().begin() as connection:
        result = connection.execute(text(f"SELECT * FROM {table_name}"))
        actual = [dict(row) for row in result.mappings().all()]
        expected_count = len(expected_rows)
        assert (
            len(actual) == expected_count
        ), f"Expected there to be {expected_count} rows in {table_name} table"
        diff = DeepDiff(actual, expected_rows, ignore_order=True)
        assert (
            diff == {}
        ), f"Differences between expected and actual:\n{json.dumps(diff, default=str, indent=4)}"


def test_activity() -> None:
    assert_table_contents(
        "activity",
        expected_rows=[
            {
                "_link": "1",
                "_link_activity": "1",
                "dataset": "test_activity",
                "prefix": "test_prefix",
                "lastupdateddatetime": datetime.datetime(2014, 9, 10, 7, 15, 37),
                "lang": "en",
                "defaultcurrency": "USD",
                "defaultcurrencyname": "US Dollar",
                "humanitarian": True,
                "hierarchy": Decimal(1),
                "linkeddatauri": "http://data.example.org/123456789",
                "budgetnotprovided": "1",
                "budgetnotprovidedname": "Commercial Restrictions",
                "iatiidentifier": "AA-AAA-123456789-ABC123",
                "reportingorg_ref": "AA-AAA-123456789",
                "reportingorg_type": "40",
                "reportingorg_typename": "Multilateral",
                "reportingorg_secondaryreporter": False,
                "reportingorg_narrative": "Organisation name, FR: Nom de l'organisme",
                "title_narrative": "Activity title, FR: Titre de l'activit\u00e9, ES: T\u00edtulo de la actividad",
                "activitystatus_code": "2",
                "activitystatus_codename": "Implementation",
                "plannedstart": datetime.date(2012, 4, 15),
                "actualstart": datetime.date(2012, 4, 28),
                "plannedend": datetime.date(2015, 12, 31),
                "activityscope_code": "3",
                "activityscope_codename": "Multi-national",
                "countrybudgetitems_vocabulary": "4",
                "countrybudgetitems_vocabularyname": "Reporting Organisation",
                "collaborationtype_code": "1",
                "collaborationtype_codename": "Bilateral",
                "defaultflowtype_code": "10",
                "defaultflowtype_codename": "ODA",
                "defaultfinancetype_code": "110",
                "defaultfinancetype_codename": "Standard grant",
                "defaulttiedstatus_code": "3",
                "defaulttiedstatus_codename": "Partially tied",
                "capitalspend_percentage": Decimal(88.8).__round__(2),
                "conditions_attached": True,
                "crsadd_loanterms_rate1": Decimal(4.0),
                "crsadd_loanterms_rate2": Decimal(3.0),
                "crsadd_loanterms_repaymenttype_code": "1",
                "crsadd_loanterms_repaymentplan_code": "4",
                "crsadd_loanterms_commitmentdate_isodate": datetime.date(2013, 9, 1),
                "crsadd_loanterms_repaymentfirstdate_isodate": datetime.date(
                    2014, 1, 1
                ),
                "crsadd_loanterms_repaymentfinaldate_isodate": datetime.date(
                    2020, 12, 31
                ),
                "crsadd_loanstatus_year": Decimal(2014.0),
                "crsadd_loanstatus_currency": "GBP",
                "crsadd_loanstatus_valuedate": datetime.date(2013, 5, 24),
                "crsadd_loanstatus_interestreceived": Decimal(200000.0),
                "crsadd_loanstatus_principaloutstanding": Decimal(1500000.0),
                "crsadd_loanstatus_principalarrears": Decimal(0.0),
                "crsadd_loanstatus_interestarrears": Decimal(0.0),
                "crsadd_channelcode": "21039",
                "fss_extractiondate": datetime.date(2014, 5, 6),
                "fss_priority": True,
                "fss_phaseoutyear": Decimal(2016.0),
            },
        ],
    )


def test_description():
    assert_table_contents(
        "description",
        expected_rows=[
            {
                "_link": "1.description.0",
                "_link_activity": "1",
                "dataset": "test_activity",
                "prefix": "test_prefix",
                "iatiidentifier": "AA-AAA-123456789-ABC123",
                "reportingorg_ref": "AA-AAA-123456789",
                "type": "1",
                "typename": "General",
                "narrative": "General activity description text. Long description of the activity with no\n        particular structure., FR: Activit\u00e9 g\u00e9n\u00e9rale du texte de description. Longue description de\n        l'activit\u00e9 sans structure particuli\u00e8re.",  # noqa: E501
            },
            {
                "_link": "1.description.1",
                "_link_activity": "1",
                "dataset": "test_activity",
                "prefix": "test_prefix",
                "iatiidentifier": "AA-AAA-123456789-ABC123",
                "reportingorg_ref": "AA-AAA-123456789",
                "type": "2",
                "typename": "Objectives",
                "narrative": "Objectives for the activity, for example from a logical framework., FR: Objectifs de l'activit\u00e9, par exemple \u00e0 partir d'un cadre logique.",  # noqa: E501
            },
            {
                "_link": "1.description.2",
                "_link_activity": "1",
                "dataset": "test_activity",
                "prefix": "test_prefix",
                "iatiidentifier": "AA-AAA-123456789-ABC123",
                "reportingorg_ref": "AA-AAA-123456789",
                "type": "3",
                "typename": "Target Groups",
                "narrative": "Statement of groups targeted to benefit from the activity., FR: D\u00e9claration de groupes cibl\u00e9s pour b\u00e9n\u00e9ficier de l'activit\u00e9.",  # noqa: E501
            },
        ],
    )


def test_description_narrative():
    assert_table_contents(
        "description_narrative",
        expected_rows=[
            {
                "dataset": "test_activity",
                "_link": "1.description.0.narrative.0",
                "_link_activity": "1",
                "_link_description": "1.description.0",
                "prefix": "test_prefix",
                "iatiidentifier": "AA-AAA-123456789-ABC123",
                "reportingorg_ref": "AA-AAA-123456789",
                "_": "General activity description text. Long description of the activity with no\n        particular structure.",  # noqa: E501
                "lang": None,
            },
            {
                "dataset": "test_activity",
                "_link": "1.description.0.narrative.1",
                "_link_activity": "1",
                "_link_description": "1.description.0",
                "prefix": "test_prefix",
                "iatiidentifier": "AA-AAA-123456789-ABC123",
                "reportingorg_ref": "AA-AAA-123456789",
                "_": "Activité générale du texte de description. Longue description de\n        l'activité sans structure particulière.",  # noqa: E501
                "lang": "fr",
            },
            {
                "dataset": "test_activity",
                "_link": "1.description.1.narrative.0",
                "_link_activity": "1",
                "_link_description": "1.description.1",
                "prefix": "test_prefix",
                "iatiidentifier": "AA-AAA-123456789-ABC123",
                "reportingorg_ref": "AA-AAA-123456789",
                "_": "Objectives for the activity, for example from a logical framework.",
                "lang": None,
            },
            {
                "dataset": "test_activity",
                "_link": "1.description.1.narrative.1",
                "_link_activity": "1",
                "_link_description": "1.description.1",
                "prefix": "test_prefix",
                "iatiidentifier": "AA-AAA-123456789-ABC123",
                "reportingorg_ref": "AA-AAA-123456789",
                "_": "Objectifs de l'activité, par exemple à partir d'un cadre logique.",
                "lang": "fr",
            },
            {
                "dataset": "test_activity",
                "_link": "1.description.2.narrative.0",
                "_link_activity": "1",
                "_link_description": "1.description.2",
                "prefix": "test_prefix",
                "iatiidentifier": "AA-AAA-123456789-ABC123",
                "reportingorg_ref": "AA-AAA-123456789",
                "_": "Statement of groups targeted to benefit from the activity.",
                "lang": None,
            },
            {
                "dataset": "test_activity",
                "_link": "1.description.2.narrative.1",
                "_link_activity": "1",
                "_link_description": "1.description.2",
                "prefix": "test_prefix",
                "iatiidentifier": "AA-AAA-123456789-ABC123",
                "reportingorg_ref": "AA-AAA-123456789",
                "_": "Déclaration de groupes ciblés pour bénéficier de l'activité.",
                "lang": "fr",
            },
        ],
    )


def test_transaction_sector() -> None:
    # The fixture also has two activity sectors. Use the transaction's own sector once.
    with get_engine().begin() as connection:
        rows = connection.execute(
            text(
                """
                SELECT sector_code, sector_vocabulary, value, percentage_used
                FROM transaction_breakdown WHERE _link_transaction = '1.transaction.0'
                """
            )
        ).all()
        field = connection.execute(
            text(
                """
                SELECT type, count FROM _fields
                WHERE table_name = 'transaction_breakdown' AND field = 'sector_vocabulary'
                """
            )
        ).one()
        coded = connection.execute(
            text("SELECT count(sector_code) FROM transaction_breakdown")
        ).scalar_one()
    assert rows == [("111", "2", 1000, 1)]
    assert field == ("string", coded)


def test_sector_splits() -> None:
    # Run the breakdown in one uncommitted transaction to leave the pipeline tables intact.
    with get_engine().connect() as connection:
        connection.execute(
            text(
                """
                INSERT INTO transaction (_link, _link_activity, sector_code, value, value_usd) VALUES
                    ('a', 'split', NULL, 100, 200),
                    ('b', 'both', NULL, 100, 200),
                    ('c', 'split', '11110', 100, 200),
                    ('d', 'other', NULL, 100, 200),
                    ('e', 'other', NULL, 100, 200);
                INSERT INTO sector (_link_activity, vocabulary, code, percentage) VALUES
                    ('split', '2', '111', 20), ('split', '2', '112', 60), ('split', '1', '11110', 0),
                    ('both', NULL, '11110', 50), ('both', '1', '11220', 50),
                    ('both', '2', '111', 100), ('other', '99', 'A1', 100);
                INSERT INTO recipientcountry (_link_activity, code, percentage) VALUES
                    ('split', 'AF', 50), ('split', 'AG', 50);
                INSERT INTO transaction_sector (_link_transaction, vocabulary, code) VALUES
                    ('b', '2', '121'), ('c', '2', '111'),
                    ('e', '2', '111'), ('e', '2', '112');
                """
            )
        )
        with mock.patch.object(modelling, "get_engine") as engine:
            engine.return_value.begin.return_value = contextlib.nullcontext(connection)
            modelling.transaction_breakdown()
        rows = connection.execute(
            text(
                """
                SELECT _link_transaction, sector_code, sector_vocabulary, recipientcountry_code, value, value_usd
                FROM transaction_breakdown WHERE _link_transaction IN ('a', 'b', 'c', 'd', 'e')
                ORDER BY _link_transaction, sector_code, recipientcountry_code
                """
            )
        ).all()
    assert rows == [
        ("a", "111", "2", "AF", 12.5, 25),
        ("a", "111", "2", "AG", 12.5, 25),
        ("a", "112", "2", "AF", 37.5, 75),
        ("a", "112", "2", "AG", 37.5, 75),
        ("b", "11110", "1", None, 50, 100),
        ("b", "11220", "1", None, 50, 100),
        ("c", "11110", "1", "AF", 50, 100),
        ("c", "11110", "1", "AG", 50, 100),
        ("d", None, None, None, 100, 200),
        ("e", None, None, None, 100, 200),
    ]

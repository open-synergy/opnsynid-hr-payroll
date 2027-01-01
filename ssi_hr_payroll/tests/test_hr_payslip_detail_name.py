# Copyright 2027 OpenSynergy Indonesia
# Copyright 2027 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestHrPayslipDetailName(YamlTransactionCase):
    """Display names and m2o search of the payroll detail models.

    Pure Python, trigger ``P1`` (``L-01``/``L-02``): the assertions are
    about the return values of ``name_get()`` and ``name_search()``.
    """

    def setUp(self):
        """Create one employee, payslip and input types for the tests."""
        super().setUp()
        journal = self.env["account.journal"].create(
            {"name": "Name Journal", "code": "NAMJ", "type": "general"}
        )
        category = self.env["hr.salary_rule_category"].create(
            {"name": "Name Category", "code": "NAMCAT"}
        )
        self.rules = self.env["hr.salary_rule"]
        for name in ("Zulurule", "Yankeerule"):
            self.rules |= self.env["hr.salary_rule"].create(
                {"name": name, "code": name, "category_id": category.id}
            )
        structure = self.env["hr.salary_structure"].create(
            {"name": "Name Structure", "code": "NAMSTR"}
        )
        payslip_type = self.env["hr.payslip_type"].create(
            {"name": "Name Type", "code": "NAMTYPE", "journal_id": journal.id}
        )
        self.employees = self.env["hr.employee"]
        self.payslips = self.env["hr.payslip"]
        for name, number in (
            ("Quebecworker", "SLIP-ALPHA"),
            ("Romeoworker", "SLIP-BRAVO"),
        ):
            employee = self.env["hr.employee"].create({"name": name})
            self.employees |= employee
            self.payslips |= self.env["hr.payslip"].create(
                {
                    "name": number,
                    "employee_id": employee.id,
                    "type_id": payslip_type.id,
                    "structure_id": structure.id,
                    "journal_id": journal.id,
                    "date_start": "2024-01-01",
                    "date_end": "2024-01-31",
                    "date": "2024-01-31",
                }
            )

    def _check_names(self, model, records, expected, terms):
        """Assert the display names and the search of two records.

        :param model: technical name of the model under test
        :param records: list with the two records, first and second
        :param expected: display name of the first record
        :param terms: texts matching only the first record, one for each
            searched field
        """
        self.assertEqual(records[0].name_get(), [(records[0].id, expected)])
        ids = [record.id for record in records]
        for term in terms:
            found = self.env[model].name_search(term, args=[("id", "in", ids)])
            self.assertEqual([item[0] for item in found], [records[0].id])

    def test_employee_input_name(self):
        """``hr.employee_input`` is named and searched by two fields.

        Pure Python: ``P1``, ``L-01``.
        """
        records = []
        for employee, name in zip(self.employees, ("Sierratype", "Tangotype")):
            input_type = self.env["hr.employee_input_type"].create(
                {"name": name, "code": name}
            )
            records.append(
                self.env["hr.employee_input"].create(
                    {"employee_id": employee.id, "input_type_id": input_type.id}
                )
            )
        self._check_names(
            "hr.employee_input",
            records,
            "Quebecworker - Sierratype",
            ("Quebec", "Sierra"),
        )

    def test_payslip_input_name(self):
        """``hr.payslip_input`` is named and searched by two fields.

        Pure Python: ``P1``, ``L-01``.
        """
        records = []
        for payslip, name in zip(self.payslips, ("Uniformtype", "Victortype")):
            input_type = self.env["hr.payslip_input_type"].create(
                {"name": name, "code": name}
            )
            records.append(
                self.env["hr.payslip_input"].create(
                    {"payslip_id": payslip.id, "input_type_id": input_type.id}
                )
            )
        self._check_names(
            "hr.payslip_input",
            records,
            "SLIP-ALPHA - Uniformtype",
            ("ALPHA", "Uniform"),
        )

    def test_payslip_line_name(self):
        """``hr.payslip_line`` is named and searched by two fields.

        Pure Python: ``P1``, ``L-01``.
        """
        records = [
            self.env["hr.payslip_line"].create(
                {"payslip_id": payslip.id, "rule_id": rule.id}
            )
            for payslip, rule in zip(self.payslips, self.rules)
        ]
        self._check_names(
            "hr.payslip_line",
            records,
            "SLIP-ALPHA - Zulurule",
            ("ALPHA", "Zulu"),
        )

# Copyright 2027 OpenSynergy Indonesia
# Copyright 2027 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestHrPayslipBatchAccess(YamlTransactionCase):
    """Tests Data Ownership, record rules and entry lookup of batches."""

    def test_hr_payslip_batch_access(self):
        """Runs the record rule read scenarios of every ownership level."""
        self.run_yaml_scenario("test_data_hr_payslip_batch_access.yaml")

    def test_data_ownership_chain(self):
        """Only the All group implies the other ownership groups.

        Python: P3, L-06 (absence from a many2many cannot be asserted).
        """
        prefix = "ssi_hr_payroll_batch.hr_payslip_batch_"
        company = self.env.ref(prefix + "company_group")
        all_company = self.env.ref(prefix + "all_company_group")
        all_group = self.env.ref(prefix + "all_group")

        self.assertNotIn(all_group, company.trans_implied_ids)
        self.assertNotIn(all_group, all_company.trans_implied_ids)
        self.assertIn(all_company, all_group.trans_implied_ids)
        self.assertIn(company, all_group.trans_implied_ids)

    def test_employee_sees_batch_name_on_payslip(self):
        """An employee reads the batch name of an own payslip.

        Python: P1, L-01 (the value returned by ``read`` is asserted).
        """
        user = self.env["res.users"].create(
            {
                "name": "Batch Name Employee",
                "login": "batch_name_employee@example.com",
                "groups_id": [(6, 0, [self.env.ref("base.group_user").id])],
            }
        )
        employee = self.env["hr.employee"].create(
            {"name": "Batch Name Employee", "user_id": user.id}
        )
        batch = self._create_batch("BATCH-NAME-CHECK", "BNCHK")
        structure = self.env["hr.salary_structure"].create(
            {"name": "Batch Name Structure", "code": "BNSTR"}
        )
        payslip = self.env["hr.payslip"].create(
            {
                "employee_id": employee.id,
                "type_id": batch.type_id.id,
                "structure_id": structure.id,
                "journal_id": batch.type_id.journal_id.id,
                "batch_id": batch.id,
                "date_start": "2024-08-01",
                "date_end": "2024-08-31",
                "date": "2024-08-31",
            }
        )

        values = payslip.with_user(user).read(["batch_id"])[0]

        self.assertEqual(values["batch_id"], (batch.id, batch.display_name))

    def test_account_entry_name_search(self):
        """Entries are found by batch name or salary rule name.

        Python: P1, L-01 (the value returned by ``name_search``).
        """
        category = self.env["hr.salary_rule_category"].create(
            {"name": "Lookup Category", "code": "LKPCAT"}
        )
        rule_a = self._create_rule("Lookup Alpha Rule", "LKPA", category)
        rule_b = self._create_rule("Lookup Bravo Rule", "LKPB", category)
        batch_a = self._create_batch("LOOKUP-ALPHA-BATCH", "LKALP")
        batch_b = self._create_batch("LOOKUP-BRAVO-BATCH", "LKBRV")
        model = self.env["hr.payslip_batch_account_entry"]
        entry_a = model.create({"batch_id": batch_a.id, "rule_id": rule_a.id})
        entry_b = model.create({"batch_id": batch_b.id, "rule_id": rule_b.id})

        by_batch = model.name_search("LOOKUP-ALPHA")
        by_rule = model.name_search("Lookup Bravo Rule")

        self.assertEqual([item[0] for item in by_batch], entry_a.ids)
        self.assertEqual([item[0] for item in by_rule], entry_b.ids)

    def _create_batch(self, name, journal_code):
        """Create a payslip batch with its own payslip type.

        :param name: document number given to the batch
        :param journal_code: unique code of the batch's journal
        :return: ``hr.payslip_batch`` record
        """
        journal = self.env["account.journal"].create(
            {"name": name, "code": journal_code, "type": "general"}
        )
        payslip_type = self.env["hr.payslip_type"].create(
            {"name": name, "code": name, "journal_id": journal.id}
        )
        return self.env["hr.payslip_batch"].create(
            {
                "name": name,
                "type_id": payslip_type.id,
                "date_start": "2024-08-01",
                "date_end": "2024-08-31",
                "date": "2024-08-31",
            }
        )

    def _create_rule(self, name, code, category):
        """Create a minimal salary rule.

        :param name: rule name
        :param code: rule code
        :param category: ``hr.salary_rule_category`` record
        :return: ``hr.salary_rule`` record
        """
        return self.env["hr.salary_rule"].create(
            {"name": name, "code": code, "category_id": category.id}
        )

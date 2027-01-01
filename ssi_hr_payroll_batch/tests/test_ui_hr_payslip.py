# Copyright 2027 OpenSynergy Indonesia
# Copyright 2027 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiHrPayslip(HttpSavepointCase):
    """Tour test for the batch additions to the employee payslip."""

    @classmethod
    def setUpClass(cls):
        """Prepare a payslip that belongs to a batch for the admin user."""
        super().setUpClass()
        cls.user_admin = cls.env.ref("base.user_admin")
        cls.env.ref("ssi_hr_payroll.hr_payslip_validator_group").sudo().write(
            {"users": [(4, cls.user_admin.id)]}
        )

        journal = cls.env["account.journal"].create(
            {"name": "TOUR Batch Field Journal", "code": "TBFJ", "type": "general"}
        )
        payslip_type = cls.env["hr.payslip_type"].create(
            {
                "name": "TOUR Batch Field Type",
                "code": "TOURBFT",
                "journal_id": journal.id,
            }
        )
        structure = cls.env["hr.salary_structure"].create(
            {"name": "TOUR Batch Field Structure", "code": "TOURBFS"}
        )
        employee = cls.env["hr.employee"].create({"name": "TOUR BATCH FIELD"})
        batch = cls.env["hr.payslip_batch"].create(
            {
                "name": "TOUR-BATCH-FIELD",
                "type_id": payslip_type.id,
                "date_start": "2024-08-01",
                "date_end": "2024-08-31",
                "date": "2024-08-31",
            }
        )
        cls.env["hr.payslip"].create(
            {
                "user_id": cls.user_admin.id,
                "employee_id": employee.id,
                "type_id": payslip_type.id,
                "structure_id": structure.id,
                "journal_id": journal.id,
                "batch_id": batch.id,
                "date_start": "2024-08-01",
                "date_end": "2024-08-31",
                "date": "2024-08-31",
            }
        )

    def test_batch_field(self):
        """IK: docs/hr_payslip/01-create.md"""
        self.start_tour(
            "/web",
            "ssi_hr_payroll_batch_hr_payslip_field",
            login="admin",
        )

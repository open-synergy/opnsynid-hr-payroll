# Copyright 2027 OpenSynergy Indonesia
# Copyright 2027 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestHrPayslipDataOwnership(YamlTransactionCase):
    """Test suite for the payslip data ownership groups and rules."""

    def test_hr_payslip_data_ownership(self):
        """Read payslips, lines and inputs at every ownership level.

        Also covers the group implication chain, portal users reading
        nothing, and a payslip user creating and computing a payslip.
        """
        self.run_yaml_scenario("test_data_hr_payslip_data_ownership.yaml")

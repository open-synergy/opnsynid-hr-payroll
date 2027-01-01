# Copyright 2022 OpenSynergy Indonesia
# Copyright 2022 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl-3.0-standalone.html).
# pylint: disable=duplicate-code

from odoo import api, fields, models
from odoo.osv import expression


class HrEmployeeInput(models.Model):  # pylint: disable=too-few-public-methods
    """
    Stores a recurring payroll input amount for one employee.

    Each line pairs an ``hr.employee_input_type`` with an ``amount``
    that salary rule Python code can read through the ``emp_inputs``
    local variable, independently of any single payslip.
    """

    _name = "hr.employee_input"

    _description = "Employee Input"

    employee_id = fields.Many2one(
        string="Payslip",
        comodel_name="hr.employee",
        required=True,
        ondelete="cascade",
    )
    input_type_id = fields.Many2one(
        string="Input Type",
        comodel_name="hr.employee_input_type",
        required=True,
        ondelete="restrict",
    )
    amount = fields.Float(
        string="Amount",
        required=True,
        default=0.0,
    )

    def name_get(self):
        """Compose the display name from employee and input type.

        :return: list of ``(id, name)`` tuples, ``/`` for a missing part
        """
        result = []
        for record in self:
            name = "%s - %s" % (
                record.employee_id.name or "/",
                record.input_type_id.name or "/",
            )
            result.append((record.id, name))
        return result

    @api.model
    def _name_search(
        self, name, args=None, operator="ilike", limit=100, name_get_uid=None
    ):
        """Search by employee name or input type name.

        :param name: the text typed by the user
        :param args: extra domain to combine with the search
        :param operator: the domain operator applied to both names
        :param limit: maximum number of records returned
        :param name_get_uid: user used to check access rights
        :return: ids of the matching records
        """
        if not name or operator in expression.NEGATIVE_TERM_OPERATORS:
            return super()._name_search(
                name,
                args=args,
                operator=operator,
                limit=limit,
                name_get_uid=name_get_uid,
            )
        domain = [
            "|",
            ("employee_id.name", operator, name),
            ("input_type_id.name", operator, name),
        ]
        return self._search(
            expression.AND([domain, args or []]),
            limit=limit,
            access_rights_uid=name_get_uid,
        )

    @api.onchange("input_type_id")
    def onchange_amount(self):
        """Copy the default amount from the selected input type.

        Sets ``amount`` to ``input_type_id.default_amount`` so the
        user starts from the type's usual value instead of ``0.0``.
        """
        if self.input_type_id:
            self.amount = self.input_type_id.default_amount

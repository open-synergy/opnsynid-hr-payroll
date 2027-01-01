# Copyright 2027 OpenSynergy Indonesia
# Copyright 2027 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import logging

from openupgradelib import openupgrade

_logger = logging.getLogger(__name__)


def _group_id(cr, xml_name):
    """Resolve the database id of a group of this module.

    :param cr: the database cursor
    :param xml_name: the XML ID of the group, without the module prefix
    :return: ``res.groups`` id, or ``None`` when the group is not found
    """
    cr.execute(
        """
        SELECT res_id FROM ir_model_data
        WHERE module = 'ssi_hr_payroll'
          AND model = 'res.groups'
          AND name = %s
        """,
        (xml_name,),
    )
    row = cr.fetchone()
    return row and row[0] or None


@openupgrade.migrate()
def migrate(env, version):
    """Reverse the payslip ``All`` and ``All Company`` implication.

    ``All Company`` used to imply ``All``, which gave its members the
    unrestricted record rule. The implication is removed, together with
    the ``All`` membership of every ``All Company`` user. Nothing is done
    when the old implication no longer exists, so running the script
    again changes nothing.

    :param env: the migration environment
    :param version: the version being migrated from (unused)
    :return: nothing; updates ``res_groups_implied_rel`` and
        ``res_groups_users_rel`` rows
    """
    cr = env.cr
    all_id = _group_id(cr, "hr_payslip_all_group")
    all_company_id = _group_id(cr, "hr_payslip_all_company_group")
    if not all_id or not all_company_id:
        return
    cr.execute(
        """
        SELECT 1 FROM res_groups_implied_rel
        WHERE gid = %s AND hid = %s
        """,
        (all_company_id, all_id),
    )
    if not cr.fetchone():
        return
    openupgrade.logged_query(
        cr,
        """
        DELETE FROM res_groups_implied_rel
        WHERE gid = %s AND hid = %s
        """,
        (all_company_id, all_id),
    )
    cr.execute(
        """
        SELECT a.uid FROM res_groups_users_rel a
        JOIN res_groups_users_rel b ON b.uid = a.uid AND b.gid = %s
        WHERE a.gid = %s
        ORDER BY a.uid
        """,
        (all_company_id, all_id),
    )
    user_ids = [row[0] for row in cr.fetchall()]
    if user_ids:
        openupgrade.logged_query(
            cr,
            """
            DELETE FROM res_groups_users_rel
            WHERE gid = %s AND uid IN %s
            """,
            (all_id, tuple(user_ids)),
        )
    _logger.info(
        "Removed payslip 'All' membership from %s user(s): %s",
        len(user_ids),
        user_ids,
    )

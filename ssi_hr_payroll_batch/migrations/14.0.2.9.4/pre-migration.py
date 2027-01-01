# Copyright 2027 OpenSynergy Indonesia
# Copyright 2027 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
#
# Migration: 14.0.2.9.3 -> 14.0.2.9.4
#
# Changes: the payslip batch Data Ownership chain is reversed. The Company
#          group used to imply the All group; now All implies All Company,
#          which implies Company. Data files only add implied groups and
#          members, so the old implication and the All memberships it
#          materialised would survive the upgrade and keep the company
#          restriction ineffective.

import logging

from openupgradelib import openupgrade

_logger = logging.getLogger(__name__)


def _get_group_id(cr, xml_name):
    """Return the database ID of a payslip batch group.

    :param cr: database cursor
    :param xml_name: XML ID name of the group in this module
    :return: group ID, or ``None`` when the XML ID does not exist
    """
    cr.execute(
        """
        SELECT res_id
        FROM ir_model_data
        WHERE module = 'ssi_hr_payroll_batch'
          AND model = 'res.groups'
          AND name = %s
        """,
        (xml_name,),
    )
    row = cr.fetchone()
    return row and row[0] or None


@openupgrade.migrate()
def migrate(env, version):
    """Drop the Company to All implication and the memberships it created.

    Every member of the Company group loses the All group; the root and
    administrator users get it back from the data file. Users who really
    need All have to be granted it again manually.

    :param env: the migration environment
    :param version: the version being migrated from (unused)
    :return: nothing; deletes rows of ``res_groups_implied_rel`` and
        ``res_groups_users_rel``
    """
    cr = env.cr
    company_id = _get_group_id(cr, "hr_payslip_batch_company_group")
    all_id = _get_group_id(cr, "hr_payslip_batch_all_group")
    if not company_id or not all_id:
        return
    rows = openupgrade.logged_query(
        cr,
        """
        DELETE FROM res_groups_implied_rel
        WHERE gid = %s AND hid = %s
        """,
        (company_id, all_id),
    )
    if not rows:
        # Already reversed: a later All membership is legitimate
        return
    cr.execute(
        """
        SELECT uid
        FROM res_groups_users_rel
        WHERE gid = %s
          AND uid IN (SELECT uid FROM res_groups_users_rel WHERE gid = %s)
        ORDER BY uid
        """,
        (all_id, company_id),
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
        "Revoked payslip batch Data Ownership 'All' from %s user(s), IDs: %s",
        len(user_ids),
        user_ids,
    )

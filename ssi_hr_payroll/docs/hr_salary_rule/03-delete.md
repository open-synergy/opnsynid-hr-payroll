# Delete Salary Rule

> **Module:** `ssi_hr_payroll`\
> **Model:** `hr.salary_rule`\
> **Menu:** Human Resource > Configuration > Payroll > Salary Rules\
> **Actor:** user in group `Human Resource - Configurator / Salary Rule`\
> **Requires:** `01-create`

## Pre-Condition

- **Data:** The record is not used by any salary structure.
- **Record:** The record has no child salary rule (the **Children** tab is empty).
- **Data:** The record has never produced a payslip line.

## Flow

1. Open the **Human Resource > Configuration > Payroll > Salary Rules** menu.
2. Select one or more records to delete (check the checkbox).
3. Click **Action** > **Delete**.
4. Click **OK** to confirm.

## Post-Condition

- The selected records are permanently removed from the system.
- If a record is still used by a salary structure, still has a child salary rule, or has
  already produced a payslip line, the deletion is rejected and an error message
  appears. Deactivate the record instead.

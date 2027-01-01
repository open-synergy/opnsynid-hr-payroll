odoo.define("ssi_hr_payroll_batch.hr_payslip_field_tour", function (require) {
    "use strict";

    var tour = require("web_tour.tour");

    // IK: docs/hr_payslip/01-create.md
    tour.register(
        "ssi_hr_payroll_batch_hr_payslip_field",
        {
            test: true,
            url: "/web",
        },
        [
            // ── Open the Human Resource > Payroll > Payslips menu.
            tour.stepUtils.showAppsMenuItem(),
            {
                content: "Open the Human Resource app",
                trigger: '.o_app[data-menu-xmlid="ssi_hr.menu_root_human_resource"]',
            },
            {
                content: "Open the Payroll menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="ssi_hr_payroll.hr_payroll_root_menu"]',
            },
            {
                content: "Open the Payslips menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="ssi_hr_payroll.hr_payslip_menu"]',
            },
            {
                content: "Payslips list is displayed",
                trigger: ".o_control_panel .breadcrumb-item.active:contains(Payslips)",
                extra_trigger: ".o_list_view",
                run: function () {
                    // Assertion only; do not trigger the default click action.
                },
            },

            // ── Additional Post-Condition: the Payslip Batch group-by filter.
            {
                content: "Open the Group By menu",
                trigger: ".o_search_options .o_group_by_menu > button",
            },
            {
                content: "The Payslip Batch filter is available",
                trigger: ".o_group_by_menu .o_menu_item a:contains(Payslip Batch)",
                run: function () {
                    // Assertion only; do not trigger the default click action.
                },
            },
            {
                content: "Close the Group By menu",
                trigger: ".o_search_options .o_group_by_menu > button",
            },

            // ── Additional Fields: Payslip Batch on the Accounting tab.
            {
                content: "Open the payslip",
                trigger: ".o_data_row:contains(TOUR BATCH FIELD) .o_data_cell:first",
                extra_trigger: ".o_list_view",
            },
            {
                content: "Open the Accounting tab",
                trigger: ".o_notebook .nav-link:contains(Accounting)",
                extra_trigger: ".o_form_view",
            },
            {
                content: "The Payslip Batch field is displayed",
                trigger: ".tab-pane.active .o_field_widget[name='batch_id']",
                run: function () {
                    // Assertion only; do not trigger the default click action.
                },
            },
        ]
    );
});

from odoo import http
from odoo.http import request


class FinanceWorkflow(http.Controller):

    @http.route(['/my/fincancial/independency/workflow'], website=True, auth='public')
    def finance_workflow(self):
        return http.request.render('addons.main_financial_independency_workflow_page')
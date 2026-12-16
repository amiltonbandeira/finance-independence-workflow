import math
from odoo import http
from odoo.http import request


class FinanceWorkflow(http.Controller):

    @http.route(['/my/financial/independency/workflow'], type='http', auth='public', methods=['GET', 'POST'], csrf=False)
    def finance_workflow(self, **post):
        # Valores padrão para a primeira abertura da página (GET)
        values = {
            'monthly_expenses': float(post.get('monthly_expenses') or 1500),
            'essential_expenses': float(post.get('essential_expenses') or 900),
            'monthly_income': float(post.get('monthly_income') or 2500),
            'current_invested': float(post.get('current_invested') or 5000),
            'part_time_income': float(post.get('part_time_income') or 400),
            'real_return_pct': float(post.get('real_return_pct') or 6.0),
            'years_to_retire': int(post.get('years_to_retire') or 20),
            'currency': post.get('currency') or 'USD',
            'results': None,
        }

        if request.httprequest.method == 'POST':
            m_exp = max(values['monthly_expenses'], 0.0)
            e_exp = max(values['essential_expenses'], 0.0)
            m_inc = max(values['monthly_income'], 0.0)
            pv = max(values['current_invested'], 0.0)
            pt_inc = max(values['part_time_income'], 0.0)
            r = max(values['real_return_pct'] / 100.0, 0.0001)
            n_years = max(values['years_to_retire'], 1)

            annual_exp = m_exp * 12.0
            essential_annual_exp = e_exp * 12.0
            monthly_savings = max(m_inc - m_exp, 0.0)
            savings_rate = ((m_inc - m_exp) / m_inc * 100.0) if m_inc > 0 else 0.0

            # 1. Metodologias FIRE
            fire_standard = annual_exp * 25.0                        # Regra dos 4%
            fire_conservative = annual_exp / 0.035                   # Regra dos 3.5% (~28.57x)
            lean_fire = essential_annual_exp * 25.0                  # Apenas gastos essenciais
            fat_fire = (annual_exp * 1.30) * 25.0                    # +30% de margem de conforto
            coast_fire = fire_standard / ((1.0 + r) ** n_years)      # Valor hoje para crescer sozinho
            barista_deficit = max(annual_exp - (pt_inc * 12.0), 0.0)
            barista_fire = barista_deficit * 25.0                    # Semi-reforma com part-time

            # 2. Tempo estimado até atingir o FIRE Padrão (Juros Compostos Mensais)
            years_needed = None
            if pv >= fire_standard:
                years_needed = 0.0
            elif monthly_savings > 0 or pv > 0:
                i_monthly = (1.0 + r) ** (1.0 / 12.0) - 1.0
                numerator = fire_standard * i_monthly + monthly_savings
                denominator = pv * i_monthly + monthly_savings
                if denominator > 0 and numerator > denominator:
                    months = math.log(numerator / denominator) / math.log(1.0 + i_monthly)
                    years_needed = round(months / 12.0, 1)

            values['results'] = {
                'annual_exp': annual_exp,
                'monthly_savings': monthly_savings,
                'savings_rate': round(savings_rate, 1),
                'fire_standard': fire_standard,
                'fire_conservative': fire_conservative,
                'lean_fire': lean_fire,
                'fat_fire': fat_fire,
                'coast_fire': coast_fire,
                'barista_fire': barista_fire,
                'years_needed': years_needed,
            }

        return request.render('fiw.main_financial_independency_workflow_page', values)

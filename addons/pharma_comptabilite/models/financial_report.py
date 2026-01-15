from odoo import models, fields, api
from datetime import datetime, timedelta

class FinancialReport(models.Model):
    _name = 'pharma_comptabilite.financial_report'
    _description = 'Financial Report'
    _rec_name = 'name'

    name = fields.Char(string='Report Name', readonly=True)
    date_from = fields.Date(string='Start Date', required=True)
    date_to = fields.Date(string='End Date', required=True)
    
    report_type = fields.Selection([
        ('income_statement', 'Income Statement'),
        ('cash_flow', 'Cash Flow'),
        ('aged_receivables', 'Aged Receivables'),
        ('aged_payables', 'Aged Payables'),
        ('sales_summary', 'Sales Summary'),
        ('purchase_summary', 'Purchase Summary'),
    ], string='Report Type', required=True)
    
    # Calculated fields
    total_sales = fields.Float(string='Total Sales', compute='_compute_totals', store=False)
    total_purchases = fields.Float(string='Total Purchases', compute='_compute_totals', store=False)
    total_payments_received = fields.Float(string='Total Payments Received', compute='_compute_totals', store=False)
    total_payments_made = fields.Float(string='Total Payments Made', compute='_compute_totals', store=False)
    total_taxes = fields.Float(string='Total Taxes Collected', compute='_compute_totals', store=False)
    net_income = fields.Float(string='Net Income', compute='_compute_totals', store=False)
    
    # Report data
    report_data = fields.Text(string='Report Data', readonly=True)
    
    state = fields.Selection([
        ('draft', 'Draft'),
        ('generated', 'Generated'),
    ], string='Status', default='draft')

    @api.depends('date_from', 'date_to')
    def _compute_totals(self):
        for report in self:
            if not report.date_from or not report.date_to:
                report.total_sales = 0.0
                report.total_purchases = 0.0
                report.total_payments_received = 0.0
                report.total_payments_made = 0.0
                report.total_taxes = 0.0
                report.net_income = 0.0
                continue

            # Calculate sales total
            factures_vente = self.env['pharma_vente.facture'].search([
                ('date', '>=', report.date_from),
                ('date', '<=', report.date_to),
                ('state', '!=', 'brouillon'),
            ])
            report.total_sales = sum(f.amount_total for f in factures_vente)

            # Calculate purchases total
            invoices_supplier = self.env['pharma_comptabilite.invoice_supplier'].search([
                ('date_facture', '>=', report.date_from),
                ('date_facture', '<=', report.date_to),
                ('state', '!=', 'brouillon'),
            ])
            report.total_purchases = sum(inv.amount_total for inv in invoices_supplier)

            # Calculate payments received (customer payments)
            payments_received = self.env['pharma_comptabilite.payment'].search([
                ('date', '>=', report.date_from),
                ('date', '<=', report.date_to),
                ('payment_type', '=', 'customer'),
                ('state', '=', 'confirmed'),
            ])
            report.total_payments_received = sum(p.amount for p in payments_received)

            # Calculate payments made (supplier payments)
            payments_made = self.env['pharma_comptabilite.payment'].search([
                ('date', '>=', report.date_from),
                ('date', '<=', report.date_to),
                ('payment_type', '=', 'supplier'),
                ('state', '=', 'confirmed'),
            ])
            report.total_payments_made = sum(p.amount for p in payments_made)

            # Calculate total taxes
            report.total_taxes = sum(inv.amount_tax for inv in invoices_supplier)

            # Net income
            report.net_income = report.total_sales - report.total_purchases

    def action_generate_report(self):
        """Generate the financial report"""
        for report in self:
            report.name = f"{dict(report._fields['report_type'].selection).get(report.report_type, 'Report')} ({report.date_from} to {report.date_to})"
            report.state = 'generated'

    def action_export_pdf(self):
        """Export report to PDF (placeholder for actual implementation)"""
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'pharma_comptabilite.financial_report',
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
        }


class AgedReceivables(models.Model):
    """Model to track aged customer invoices"""
    _name = 'pharma_comptabilite.aged_receivables'
    _description = 'Aged Receivables Report'
    _auto = False
    _rec_name = 'facture_id'

    facture_id = fields.Many2one('pharma_vente.facture', string='Invoice')
    client_id = fields.Many2one('pharma_vente.client', string='Customer')
    amount_total = fields.Float(string='Invoice Amount')
    amount_paid = fields.Float(string='Amount Paid')
    amount_due = fields.Float(string='Amount Due')
    days_overdue = fields.Integer(string='Days Overdue', compute='_compute_days_overdue')
    
    aging_bucket = fields.Selection([
        ('current', 'Current'),
        ('30_days', '30+ Days'),
        ('60_days', '60+ Days'),
        ('90_days', '90+ Days'),
    ], string='Aging Bucket')

    @api.depends()
    def _compute_days_overdue(self):
        for record in self:
            if record.facture_id and record.facture_id.date:
                days = (fields.Date.today() - record.facture_id.date).days
                record.days_overdue = max(0, days)
            else:
                record.days_overdue = 0


class AgedPayables(models.Model):
    """Model to track aged supplier invoices"""
    _name = 'pharma_comptabilite.aged_payables'
    _description = 'Aged Payables Report'
    _auto = False
    _rec_name = 'facture_id'

    facture_id = fields.Many2one('pharma_comptabilite.invoice_supplier', string='Invoice')
    fournisseur_id = fields.Many2one('pharma_stock.fournisseur', string='Supplier')
    amount_total = fields.Float(string='Invoice Amount')
    amount_paid = fields.Float(string='Amount Paid')
    amount_due = fields.Float(string='Amount Due')
    days_overdue = fields.Integer(string='Days Overdue', compute='_compute_days_overdue')
    
    aging_bucket = fields.Selection([
        ('current', 'Current'),
        ('30_days', '30+ Days'),
        ('60_days', '60+ Days'),
        ('90_days', '90+ Days'),
    ], string='Aging Bucket')

    @api.depends()
    def _compute_days_overdue(self):
        for record in self:
            if record.facture_id and record.facture_id.date_echeance:
                days = (fields.Date.today() - record.facture_id.date_echeance).days
                record.days_overdue = max(0, days)
            else:
                record.days_overdue = 0

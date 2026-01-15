from odoo import models, fields, api
from odoo.exceptions import ValidationError

class Payroll(models.Model):
    _name = 'pharma_rh.payroll'
    _description = 'Payroll / Pay Slip'
    _rec_name = 'payroll_number'

    payroll_number = fields.Char(string='Payroll Number', readonly=True, default='Nouveau')
    employee_id = fields.Many2one('pharma_rh.employee', string='Employee', required=True, ondelete='cascade')
    contract_id = fields.Many2one('pharma_rh.contract', string='Contract', required=True)
    
    # Period
    payroll_date = fields.Date(string='Payroll Date', required=True, default=fields.Date.today)
    period_start = fields.Date(string='Period Start', required=True)
    period_end = fields.Date(string='Period End', required=True)
    
    # Salary Components
    base_salary = fields.Float(string='Base Salary', readonly=True)
    gross_salary = fields.Float(string='Gross Salary', compute='_compute_gross_salary', store=True)
    
    # Deductions
    tax_deduction = fields.Float(string='Income Tax', default=0.0)
    social_security_deduction = fields.Float(string='Social Security', default=0.0)
    health_insurance_deduction = fields.Float(string='Health Insurance', default=0.0)
    other_deductions = fields.Float(string='Other Deductions', default=0.0)
    
    total_deductions = fields.Float(string='Total Deductions', compute='_compute_deductions', store=True)
    
    # Additions
    bonus = fields.Float(string='Bonus', default=0.0)
    overtime_allowance = fields.Float(string='Overtime Allowance', default=0.0)
    transportation_allowance = fields.Float(string='Transportation Allowance', default=0.0)
    other_additions = fields.Float(string='Other Additions', default=0.0)
    
    total_additions = fields.Float(string='Total Additions', compute='_compute_additions', store=True)
    
    # Net Salary
    net_salary = fields.Float(string='Net Salary', compute='_compute_net_salary', store=True)
    
    # Status
    state = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('approved', 'Approved'),
        ('paid', 'Paid'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft')
    
    # Payment Method
    payment_method = fields.Selection([
        ('bank_transfer', 'Bank Transfer'),
        ('cash', 'Cash'),
        ('check', 'Check'),
    ], string='Payment Method', default='bank_transfer')
    
    payment_date = fields.Date(string='Payment Date')
    
    notes = fields.Text(string='Notes')

    @api.model
    def create(self, vals):
        if vals.get('payroll_number', 'Nouveau') == 'Nouveau':
            vals['payroll_number'] = self.env['ir.sequence'].next_by_code('pharma_rh.payroll') or 'Nouveau'
        
        # Set base salary from contract
        if vals.get('contract_id'):
            contract = self.env['pharma_rh.contract'].browse(vals['contract_id'])
            vals['base_salary'] = contract.gross_salary
        
        return super().create(vals)

    @api.depends('base_salary', 'total_additions')
    def _compute_gross_salary(self):
        for payroll in self:
            payroll.gross_salary = payroll.base_salary + payroll.total_additions

    @api.depends('tax_deduction', 'social_security_deduction', 'health_insurance_deduction', 'other_deductions')
    def _compute_deductions(self):
        for payroll in self:
            payroll.total_deductions = (
                payroll.tax_deduction + 
                payroll.social_security_deduction + 
                payroll.health_insurance_deduction + 
                payroll.other_deductions
            )

    @api.depends('bonus', 'overtime_allowance', 'transportation_allowance', 'other_additions')
    def _compute_additions(self):
        for payroll in self:
            payroll.total_additions = (
                payroll.bonus + 
                payroll.overtime_allowance + 
                payroll.transportation_allowance + 
                payroll.other_additions
            )

    @api.depends('gross_salary', 'total_deductions')
    def _compute_net_salary(self):
        for payroll in self:
            payroll.net_salary = payroll.gross_salary - payroll.total_deductions

    @api.constrains('period_start', 'period_end')
    def _check_dates(self):
        for payroll in self:
            if payroll.period_start > payroll.period_end:
                raise ValidationError("Period end date must be after start date.")

    def action_submit(self):
        """Submit payroll for approval"""
        self.state = 'submitted'

    def action_approve(self):
        """Approve the payroll"""
        self.state = 'approved'

    def action_pay(self):
        """Mark payroll as paid"""
        if not self.payment_date:
            self.payment_date = fields.Date.today()
        self.state = 'paid'

    def action_cancel(self):
        """Cancel the payroll"""
        if self.state == 'paid':
            raise ValidationError("Cannot cancel a paid payroll.")
        self.state = 'cancelled'

    def action_generate_payroll_report(self):
        """Generate payroll report (placeholder)"""
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'pharma_rh.payroll',
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
        }

from odoo import models, fields, api
from odoo.exceptions import ValidationError

class Contract(models.Model):
    _name = 'pharma_rh.contract'
    _description = 'Employment Contract'
    _rec_name = 'contract_number'

    contract_number = fields.Char(string='Contract Number', readonly=True, default='Nouveau')
    employee_id = fields.Many2one('pharma_rh.employee', string='Employee', required=True, ondelete='cascade')
    
    # Contract Details
    start_date = fields.Date(string='Start Date', required=True)
    end_date = fields.Date(string='End Date')
    
    contract_type = fields.Selection([
        ('cdi', 'CDI - Permanent'),
        ('cdd', 'CDD - Fixed Term'),
        ('stage', 'Internship'),
        ('alternance', 'Apprenticeship'),
    ], string='Contract Type', required=True, default='cdi')
    
    # Compensation
    gross_salary = fields.Float(string='Gross Salary', required=True)
    net_salary = fields.Float(string='Net Salary', compute='_compute_net_salary', store=True)
    payment_frequency = fields.Selection([
        ('monthly', 'Monthly'),
        ('bi_weekly', 'Bi-weekly'),
        ('weekly', 'Weekly'),
    ], string='Payment Frequency', default='monthly')
    
    # Working Hours
    working_hours_per_week = fields.Float(string='Working Hours per Week', default=35.0)
    
    # Leave
    annual_leave_days = fields.Float(string='Annual Leave Days', default=25.0)
    leave_balance = fields.Float(string='Leave Balance', compute='_compute_leave_balance', store=False)
    
    # Position & Department
    job_position_id = fields.Many2one('pharma_rh.job_position', string='Job Position', required=True)
    department = fields.Char(string='Department', related='employee_id.department')
    
    # Status
    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('suspended', 'Suspended'),
        ('terminated', 'Terminated'),
    ], string='Status', default='draft')
    
    # Terms & Conditions
    description = fields.Text(string='Terms & Conditions')
    
    # Attachments/Documents
    attachment_ids = fields.Many2many('ir.attachment', string='Documents')

    @api.model
    def create(self, vals):
        if vals.get('contract_number', 'Nouveau') == 'Nouveau':
            vals['contract_number'] = self.env['ir.sequence'].next_by_code('pharma_rh.contract') or 'Nouveau'
        return super().create(vals)

    @api.depends('gross_salary')
    def _compute_net_salary(self):
        # Simplified calculation (deduct 20% for taxes and contributions)
        for contract in self:
            contract.net_salary = contract.gross_salary * 0.8

    @api.depends('annual_leave_days')
    def _compute_leave_balance(self):
        today = fields.Date.today()
        for contract in self:
            # Calculate used leave
            used_leave = self.env['pharma_rh.leave_request'].search_count([
                ('employee_id', '=', contract.employee_id.id),
                ('contract_id', '=', contract.id),
                ('state', '=', 'approved'),
                ('start_date', '<=', today),
            ])
            contract.leave_balance = contract.annual_leave_days - used_leave

    @api.constrains('start_date', 'end_date')
    def _check_dates(self):
        for contract in self:
            if contract.end_date and contract.start_date > contract.end_date:
                raise ValidationError("End date must be after start date.")

    def action_activate(self):
        """Activate the contract"""
        self.state = 'active'
        self.employee_id.status = 'active'

    def action_suspend(self):
        """Suspend the contract"""
        self.state = 'suspended'
        self.employee_id.status = 'suspended'

    def action_terminate(self):
        """Terminate the contract"""
        if not self.end_date:
            self.end_date = fields.Date.today()
        self.state = 'terminated'
        self.employee_id.status = 'resigned'

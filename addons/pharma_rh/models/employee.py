from odoo import models, fields, api
from datetime import datetime, timedelta
from odoo.exceptions import ValidationError

class Employee(models.Model):
    _name = 'pharma_rh.employee'
    _description = 'Employee'
    _rec_name = 'name'

    # Personal Information
    name = fields.Char(string='Full Name', required=True)
    employee_number = fields.Char(string='Employee Number', readonly=True, default='Nouveau')
    email = fields.Char(string='Email', required=True)
    phone = fields.Char(string='Phone')
    
    # Address Information
    address = fields.Char(string='Address')
    city = fields.Char(string='City')
    postal_code = fields.Char(string='Postal Code')
    country = fields.Char(string='Country')
    
    # Personal Details
    date_of_birth = fields.Date(string='Date of Birth')
    gender = fields.Selection([
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
    ], string='Gender')
    
    national_id = fields.Char(string='National ID / Passport')
    marital_status = fields.Selection([
        ('single', 'Single'),
        ('married', 'Married'),
        ('divorced', 'Divorced'),
        ('widowed', 'Widowed'),
    ], string='Marital Status')
    
    # Employment Information
    job_position_id = fields.Many2one('pharma_rh.job_position', string='Job Position', required=True)
    department = fields.Selection([
        ('pharmacy', 'Pharmacy'),
        ('counter', 'Counter'),
        ('stock', 'Stock Management'),
        ('logistics', 'Logistics'),
        ('admin', 'Administration'),
        ('finance', 'Finance'),
    ], string='Department', required=True)
    
    hire_date = fields.Date(string='Hire Date', required=True, default=fields.Date.today)
    
    # Contact Information
    emergency_contact_name = fields.Char(string='Emergency Contact Name')
    emergency_contact_phone = fields.Char(string='Emergency Contact Phone')
    
    # Contracts
    contract_ids = fields.One2many('pharma_rh.contract', 'employee_id', string='Contracts')
    current_contract_id = fields.Many2one('pharma_rh.contract', string='Current Contract', compute='_compute_current_contract')
    
    # Leave Balance
    total_leave_balance = fields.Float(string='Total Leave Balance', compute='_compute_leave_balance')
    
    # Status
    status = fields.Selection([
        ('active', 'Active'),
        ('on_leave', 'On Leave'),
        ('suspended', 'Suspended'),
        ('resigned', 'Resigned'),
    ], string='Status', default='active')
    
    is_active = fields.Boolean(string='Active', default=True)

    @api.model
    def create(self, vals):
        if vals.get('employee_number', 'Nouveau') == 'Nouveau':
            vals['employee_number'] = self.env['ir.sequence'].next_by_code('pharma_rh.employee') or 'Nouveau'
        return super().create(vals)

    @api.depends('contract_ids')
    def _compute_current_contract(self):
        today = fields.Date.today()
        for employee in self:
            current_contract = employee.contract_ids.filtered(
                lambda c: c.start_date <= today and (not c.end_date or c.end_date >= today)
            )
            employee.current_contract_id = current_contract[0] if current_contract else None

    @api.depends('contract_ids.leave_balance')
    def _compute_leave_balance(self):
        for employee in self:
            if employee.current_contract_id:
                employee.total_leave_balance = employee.current_contract_id.leave_balance
            else:
                employee.total_leave_balance = 0.0

    def action_on_leave(self):
        """Mark employee as on leave"""
        self.status = 'on_leave'

    def action_return_to_work(self):
        """Mark employee as returned to work"""
        self.status = 'active'

    def action_suspend(self):
        """Suspend employee"""
        self.status = 'suspended'

    def action_resign(self):
        """Mark employee as resigned"""
        self.status = 'resigned'
        self.is_active = False

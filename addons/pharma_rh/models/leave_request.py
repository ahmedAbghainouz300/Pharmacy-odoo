from odoo import models, fields, api
from odoo.exceptions import ValidationError

class LeaveRequest(models.Model):
    _name = 'pharma_rh.leave_request'
    _description = 'Leave Request'
    _rec_name = 'reference'

    reference = fields.Char(string='Reference', readonly=True, default='Nouveau')
    employee_id = fields.Many2one('pharma_rh.employee', string='Employee', required=True, ondelete='cascade')
    contract_id = fields.Many2one('pharma_rh.contract', string='Contract', required=True)
    
    # Leave Details
    leave_type_id = fields.Many2one('pharma_rh.leave_type', string='Leave Type', required=True)
    start_date = fields.Date(string='Start Date', required=True)
    end_date = fields.Date(string='End Date', required=True)
    
    # Calculated Fields
    number_of_days = fields.Float(string='Number of Days', compute='_compute_number_of_days', store=True)
    is_half_day = fields.Boolean(string='Half Day Leave')
    
    # Reason
    reason = fields.Text(string='Reason for Leave')
    
    # Status & Approval
    state = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft')
    
    # Approval Information
    approver_id = fields.Many2one('pharma_rh.employee', string='Approved By', readonly=True)
    approval_date = fields.Date(string='Approval Date', readonly=True)
    rejection_reason = fields.Text(string='Rejection Reason')
    
    # Attachment
    attachment_ids = fields.Many2many('ir.attachment', string='Supporting Documents')

    @api.model
    def create(self, vals):
        if vals.get('reference', 'Nouveau') == 'Nouveau':
            vals['reference'] = self.env['ir.sequence'].next_by_code('pharma_rh.leave_request') or 'Nouveau'
        return super().create(vals)

    @api.depends('start_date', 'end_date', 'is_half_day')
    def _compute_number_of_days(self):
        for leave in self:
            if leave.start_date and leave.end_date:
                delta = (leave.end_date - leave.start_date).days + 1
                if leave.is_half_day:
                    leave.number_of_days = delta - 0.5
                else:
                    leave.number_of_days = delta
            else:
                leave.number_of_days = 0.0

    @api.constrains('start_date', 'end_date')
    def _check_dates(self):
        for leave in self:
            if leave.start_date > leave.end_date:
                raise ValidationError("End date must be after start date.")

    @api.constrains('number_of_days')
    def _check_leave_balance(self):
        for leave in self:
            if leave.state == 'approved':
                if leave.number_of_days > leave.contract_id.leave_balance:
                    raise ValidationError(
                        f"Insufficient leave balance. Available: {leave.contract_id.leave_balance} days"
                    )

    def action_submit(self):
        """Submit leave request for approval"""
        self.state = 'submitted'

    def action_approve(self):
        """Approve the leave request"""
        if self.number_of_days > self.contract_id.leave_balance:
            raise ValidationError(
                f"Insufficient leave balance. Available: {self.contract_id.leave_balance} days"
            )
        self.state = 'approved'
        self.approver_id = self.env.user.id
        self.approval_date = fields.Date.today()

    def action_reject(self):
        """Reject the leave request"""
        if not self.rejection_reason:
            raise ValidationError("Please provide a rejection reason.")
        self.state = 'rejected'

    def action_cancel(self):
        """Cancel the leave request"""
        self.state = 'cancelled'


class LeaveType(models.Model):
    _name = 'pharma_rh.leave_type'
    _description = 'Leave Type'
    _rec_name = 'name'

    name = fields.Char(string='Leave Type', required=True)
    code = fields.Char(string='Code', required=True)
    color = fields.Integer(string='Color Index')
    
    description = fields.Text(string='Description')
    
    is_paid = fields.Boolean(string='Is Paid Leave', default=True)
    requires_approval = fields.Boolean(string='Requires Manager Approval', default=True)
    
    _sql_constraints = [
        ('unique_code', 'UNIQUE(code)', 'Leave type code must be unique.')
    ]

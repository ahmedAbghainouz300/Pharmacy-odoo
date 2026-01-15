from odoo import models, fields, api

class JobPosition(models.Model):
    _name = 'pharma_rh.job_position'
    _description = 'Job Position'
    _rec_name = 'name'

    name = fields.Char(string='Job Title', required=True)
    code = fields.Char(string='Position Code')
    
    # Details
    department = fields.Char(string='Department')
    description = fields.Text(string='Job Description')
    
    # Compensation Range
    salary_range_min = fields.Float(string='Minimum Salary')
    salary_range_max = fields.Float(string='Maximum Salary')
    
    # Requirements
    required_qualifications = fields.Text(string='Required Qualifications')
    required_experience = fields.Char(string='Required Experience')
    
    # Status
    is_active = fields.Boolean(string='Active', default=True)
    number_of_positions = fields.Integer(string='Number of Positions Available', default=1)
    
    _sql_constraints = [
        ('unique_code', 'UNIQUE(code)', 'Position code must be unique.')
    ]

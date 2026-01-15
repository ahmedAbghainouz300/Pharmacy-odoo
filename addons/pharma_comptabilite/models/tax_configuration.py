from odoo import models, fields, api

class TaxConfiguration(models.Model):
    _name = 'pharma_comptabilite.tax_configuration'
    _description = 'Tax Configuration'
    _rec_name = 'name'

    name = fields.Char(string='Tax Name', required=True)
    tax_code = fields.Char(string='Tax Code', required=True, help='e.g., TVA, VAT')
    tax_rate = fields.Float(string='Tax Rate (%)', required=True, default=20.0)
    tax_type = fields.Selection([
        ('sales', 'Sales Tax'),
        ('purchase', 'Purchase Tax'),
        ('both', 'Both'),
    ], string='Tax Type', default='both')
    
    is_active = fields.Boolean(string='Active', default=True)
    description = fields.Text(string='Description')
    
    # Accounting account link (for future integration)
    account_id = fields.Char(string='Account Code', help='GL account for tax')

    _sql_constraints = [
        ('unique_tax_code', 'UNIQUE(tax_code)', 'Tax code must be unique.')
    ]

    @api.constrains('tax_rate')
    def _check_tax_rate(self):
        for record in self:
            if record.tax_rate < 0 or record.tax_rate > 100:
                raise ValueError("Tax rate must be between 0 and 100.")

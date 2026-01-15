from odoo import models, fields, api
from datetime import datetime

class Payment(models.Model):
    _name = 'pharma_comptabilite.payment'
    _description = 'Payment Record'
    _rec_name = 'reference'

    reference = fields.Char(string='Payment Reference', readonly=True, default='Nouveau')
    date = fields.Date(string='Payment Date', default=fields.Date.today, required=True)
    
    # Payment Type: Customer or Supplier
    payment_type = fields.Selection([
        ('customer', 'Customer Payment'),
        ('supplier', 'Supplier Payment'),
    ], string='Payment Type', required=True)
    
    # Links to transactions
    facture_id = fields.Many2one('pharma_vente.facture', string='Customer Invoice')
    invoice_supplier_id = fields.Many2one('pharma_comptabilite.invoice_supplier', string='Supplier Invoice')
    
    # Partner info
    partner_id = fields.Many2one('res.partner', string='Partner')
    
    # Payment details
    amount = fields.Float(string='Amount', required=True)
    payment_method = fields.Selection([
        ('cash', 'Cash'),
        ('card', 'Credit Card'),
        ('check', 'Check'),
        ('bank_transfer', 'Bank Transfer'),
    ], string='Payment Method', required=True, default='cash')
    
    # Status
    state = fields.Selection([
        ('draft', 'Draft'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft')
    
    # Optional fields
    notes = fields.Text(string='Notes')
    receipt_number = fields.Char(string='Receipt Number')

    @api.model
    def create(self, vals):
        if vals.get('reference', 'Nouveau') == 'Nouveau':
            vals['reference'] = self.env['ir.sequence'].next_by_code('pharma_comptabilite.payment') or 'Nouveau'
        return super().create(vals)

    def action_confirm(self):
        """Confirm the payment and update related document status"""
        for payment in self:
            # Update facture vente status if linked
            if payment.facture_id and payment.payment_type == 'customer':
                if payment.amount >= payment.facture_id.amount_total:
                    payment.facture_id.state = 'paye'
            
            # Update supplier invoice status if linked
            if payment.invoice_supplier_id and payment.payment_type == 'supplier':
                if payment.amount >= payment.invoice_supplier_id.amount_total:
                    payment.invoice_supplier_id.state = 'payee'
            
            payment.state = 'confirmed'

    def action_cancel(self):
        """Cancel the payment"""
        for payment in self:
            payment.state = 'cancelled'

from odoo import models, fields, api
from odoo.exceptions import ValidationError

class InvoiceSupplier(models.Model):
    _name = 'pharma_comptabilite.invoice_supplier'
    _description = 'Supplier Invoice'
    _rec_name = 'numero_facture'

    numero_facture = fields.Char(string='Invoice Number', readonly=True, default='Nouveau')
    date_facture = fields.Date(string='Invoice Date', default=fields.Date.today, required=True)
    date_echeance = fields.Date(string='Due Date', required=True)
    
    # Supplier link
    fournisseur_id = fields.Many2one('pharma_stock.fournisseur', string='Supplier', required=True)
    
    # Links to purchase order
    commande_achat_id = fields.Many2one('pharma_stock.commande_achat', string='Purchase Order')
    
    # Invoice lines
    ligne_ids = fields.One2many('pharma_comptabilite.ligne_facture_fournisseur', 'facture_id', string='Invoice Lines')
    
    # Financial details
    amount_untaxed = fields.Float(string='Untaxed Amount', compute='_compute_amounts', store=True)
    amount_tax = fields.Float(string='Tax Amount', compute='_compute_amounts', store=True)
    amount_total = fields.Float(string='Total Amount', compute='_compute_amounts', store=True)
    
    # Tax configuration
    tax_id = fields.Many2one('pharma_comptabilite.tax_configuration', string='Tax Type')
    
    # Status
    state = fields.Selection([
        ('brouillon', 'Draft'),
        ('validee', 'Validated'),
        ('payee', 'Paid'),
        ('annulee', 'Cancelled'),
    ], string='Status', default='brouillon')
    
    # Payment tracking
    payment_ids = fields.One2many('pharma_comptabilite.payment', 'invoice_supplier_id', string='Payments')
    amount_paid = fields.Float(string='Amount Paid', compute='_compute_amount_paid', store=False)
    amount_residual = fields.Float(string='Amount Due', compute='_compute_amount_residual', store=False)

    notes = fields.Text(string='Notes')

    @api.depends('ligne_ids.subtotal')
    def _compute_amounts(self):
        for record in self:
            record.amount_untaxed = sum(line.subtotal for line in record.ligne_ids)
            if record.tax_id:
                record.amount_tax = record.amount_untaxed * (record.tax_id.tax_rate / 100.0)
            else:
                record.amount_tax = 0.0
            record.amount_total = record.amount_untaxed + record.amount_tax

    @api.depends('payment_ids.amount', 'payment_ids.state')
    def _compute_amount_paid(self):
        for record in self:
            record.amount_paid = sum(
                payment.amount for payment in record.payment_ids 
                if payment.state == 'confirmed'
            )

    @api.depends('amount_total', 'amount_paid')
    def _compute_amount_residual(self):
        for record in self:
            record.amount_residual = record.amount_total - record.amount_paid

    @api.model
    def create(self, vals):
        if vals.get('numero_facture', 'Nouveau') == 'Nouveau':
            vals['numero_facture'] = self.env['ir.sequence'].next_by_code('pharma_comptabilite.invoice_supplier') or 'Nouveau'
        return super().create(vals)

    def action_valider(self):
        """Validate the supplier invoice"""
        for invoice in self:
            if not invoice.ligne_ids:
                raise ValidationError("Please add at least one invoice line before validating.")
            invoice.state = 'validee'

    def action_payer(self):
        """Mark invoice as paid"""
        for invoice in self:
            if invoice.amount_residual > 0:
                raise ValidationError(f"Cannot mark as paid. Amount due: {invoice.amount_residual}")
            invoice.state = 'payee'

    def action_annuler(self):
        """Cancel the invoice"""
        for invoice in self:
            if invoice.state == 'payee':
                raise ValidationError("Cannot cancel a paid invoice.")
            invoice.state = 'annulee'


class LigneFactureFournisseur(models.Model):
    _name = 'pharma_comptabilite.ligne_facture_fournisseur'
    _description = 'Supplier Invoice Line'

    facture_id = fields.Many2one(
        'pharma_comptabilite.invoice_supplier',
        string='Invoice',
        required=True,
        ondelete='cascade'
    )
    
    produit_id = fields.Many2one(
        'pharma_stock.produit',
        string='Product',
        required=True
    )
    
    description = fields.Char(string='Description')
    quantite = fields.Float(string='Quantity', required=True, default=1.0)
    prix_unitaire = fields.Float(string='Unit Price', required=True)
    subtotal = fields.Float(string='Subtotal', compute='_compute_subtotal', store=True)

    @api.depends('quantite', 'prix_unitaire')
    def _compute_subtotal(self):
        for line in self:
            line.subtotal = line.quantite * line.prix_unitaire

    @api.onchange('produit_id')
    def _onchange_produit(self):
        if self.produit_id:
            self.prix_unitaire = self.produit_id.prix_achat
            self.description = self.produit_id.name

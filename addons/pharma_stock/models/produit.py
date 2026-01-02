from odoo import models, fields, api

class Produit(models.Model):
    _name = 'pharma_stock.produit'
    _description = 'Produit Pharmacie'
    _rec_name = 'name'

    name = fields.Char(string='Nom du produit', required=True)
    prix_vente = fields.Float(string='Prix de vente')
    prix_achat = fields.Float(string='Prix d\'achat')
    date_expiration = fields.Date(string='Date d\'expiration')
    quantite_stock = fields.Float(
        string='Quantité en stock disponible',
        compute='_compute_quantite_stock',
        store=True
    )

    stock_id = fields.Many2one('pharma_stock.stock', string='Stock', readonly=True)

    @api.depends('stock_id.quantite_actuelle', 'stock_id.quantite_reserve')
    def _compute_quantite_stock(self):
        for record in self:
            if record.stock_id:
                record.quantite_stock = record.stock_id.quantite_actuelle - record.stock_id.quantite_reserve
            else:
                record.quantite_stock = 0.0
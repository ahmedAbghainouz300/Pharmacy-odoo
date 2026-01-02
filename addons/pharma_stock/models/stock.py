from odoo import models, fields

class Stock(models.Model):
    _name = 'pharma_stock.stock'
    _description = 'Gestion du Stock'

    produit_id = fields.Many2one(
        'pharma_stock.produit',
        string='Produit',
        required=True,
        ondelete='cascade'
    )
    quantite_actuelle = fields.Float(string='Quantité actuelle', default=0.0)
    quantite_reserve = fields.Float(string='Quantité réservée', default=0.0)

    _sql_constraints = [
        ('unique_produit', 'UNIQUE(produit_id)', 'Un produit ne peut avoir qu\'un seul enregistrement de stock.')
    ]
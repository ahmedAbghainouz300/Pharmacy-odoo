from odoo import models, fields, api

class LigneCommandeAchat(models.Model):
    _name = 'pharma_stock.ligne_achat'
    _description = 'Ligne de Commande d\'Achat'

    commande_id = fields.Many2one(
        'pharma_stock.commande_achat',
        string='Commande',
        required=True,
        ondelete='cascade'
    )
    produit_id = fields.Many2one(
        'pharma_stock.produit',
        string='Produit',
        required=True
    )
    quantite = fields.Float(string='Quantité', required=True, default=1.0)
    prix_unitaire = fields.Float(string='Prix unitaire')
    subtotal = fields.Float(string='Sous-total', compute='_compute_subtotal', store=True)

    @api.depends('quantite', 'prix_unitaire')
    def _compute_subtotal(self):
        for line in self:
            line.subtotal = line.quantite * line.prix_unitaire
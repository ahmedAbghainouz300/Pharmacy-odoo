from odoo import models, fields, api


class LigneCommandeVente(models.Model):
    _name = 'pharma_vente.ligne_commande'
    _description = 'Ligne de Commande de Vente'

    commande_id = fields.Many2one(
        'pharma_vente.commande',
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

    @api.onchange('produit_id')
    def _onchange_produit(self):
        if self.produit_id:
            self.prix_unitaire = self.produit_id.prix_vente

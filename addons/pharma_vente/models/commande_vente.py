from odoo import models, fields, api
from odoo.exceptions import ValidationError


class CommandeVente(models.Model):
    _name = 'pharma_vente.commande'
    _description = 'Commande de Vente'
    _rec_name = 'num_commande'

    num_commande = fields.Char(string='Numéro', readonly=True, default='Nouveau')
    date = fields.Date(string='Date', default=fields.Date.today)
    client_id = fields.Many2one('pharma_vente.client', string='Client', required=True)
    ligne_ids = fields.One2many('pharma_vente.ligne_commande', 'commande_id', string='Lignes de commande')
    amount_total = fields.Float(string='Total', compute='_compute_amount_total', store=True)
    state = fields.Selection([
        ('brouillon', 'Brouillon'),
        ('confirme', 'Confirmé'),
        ('facture', 'Facturé')
    ], string='État', default='brouillon')
    facture_id = fields.Many2one('pharma_vente.facture', string='Facture', readonly=True)

    @api.depends('ligne_ids.subtotal')
    def _compute_amount_total(self):
        for record in self:
            record.amount_total = sum(line.subtotal for line in record.ligne_ids)

    def action_confirmer(self):
        for order in self:
            if not order.ligne_ids:
                raise ValidationError("Ajoutez au moins une ligne de commande avant de confirmer.")

            for line in order.ligne_ids:
                stock = self.env['pharma_stock.stock'].search([('produit_id', '=', line.produit_id.id)], limit=1)
                if not stock:
                    raise ValidationError(f"Aucun stock trouvé pour le produit {line.produit_id.name}.")
                disponible = stock.quantite_actuelle - stock.quantite_reserve
                if line.quantite > disponible:
                    raise ValidationError(
                        f"Stock insuffisant pour {line.produit_id.name}. Disponible: {disponible}, demandé: {line.quantite}."
                    )

            for line in order.ligne_ids:
                stock = self.env['pharma_stock.stock'].search([('produit_id', '=', line.produit_id.id)], limit=1)
                stock.quantite_actuelle -= line.quantite

            order.state = 'confirme'

    def action_creer_facture(self):
        for order in self:
            if order.facture_id:
                continue
            if order.state != 'confirme':
                raise ValidationError("La commande doit être confirmée avant de générer une facture.")
            facture = self.env['pharma_vente.facture'].create({
                'commande_id': order.id,
                'client_id': order.client_id.id,
                'amount_total': order.amount_total,
            })
            order.facture_id = facture.id
            order.state = 'facture'
        return True

    @api.model
    def create(self, vals):
        if vals.get('num_commande', 'Nouveau') == 'Nouveau':
            vals['num_commande'] = self.env['ir.sequence'].next_by_code('pharma_vente.commande') or 'Nouveau'
        return super().create(vals)

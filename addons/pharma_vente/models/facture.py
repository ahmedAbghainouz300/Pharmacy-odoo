from odoo import models, fields, api


class Facture(models.Model):
    _name = 'pharma_vente.facture'
    _description = 'Facture de Vente'
    _rec_name = 'num_facture'

    num_facture = fields.Char(string='Numéro', readonly=True, default='Nouveau')
    date = fields.Date(string='Date', default=fields.Date.today)
    client_id = fields.Many2one('pharma_vente.client', string='Client', required=True)
    commande_id = fields.Many2one('pharma_vente.commande', string='Commande liée')
    amount_total = fields.Float(string='Montant total', default=0.0)
    state = fields.Selection([
        ('brouillon', 'Brouillon'),
        ('valide', 'Validée'),
        ('paye', 'Payée')
    ], string='État', default='brouillon')

    def action_valider(self):
        for invoice in self:
            invoice.state = 'valide'

    def action_payer(self):
        for invoice in self:
            invoice.state = 'paye'

    @api.model
    def create(self, vals):
        if vals.get('num_facture', 'Nouveau') == 'Nouveau':
            vals['num_facture'] = self.env['ir.sequence'].next_by_code('pharma_vente.facture') or 'Nouveau'
        return super().create(vals)

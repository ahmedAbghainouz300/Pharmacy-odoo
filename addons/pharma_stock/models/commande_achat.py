from odoo import models, fields, api

class CommandeAchat(models.Model):
    _name = 'pharma_stock.commande_achat'
    _description = 'Commande d\'Achat'
    _rec_name = 'num_commande'

    num_commande = fields.Char(string='Numéro', readonly=True, default='Nouveau')
    date = fields.Date(string='Date', default=fields.Date.today)
    fournisseur_id = fields.Many2one('pharma_stock.fournisseur', string='Fournisseur', required=True)
    ligne_ids = fields.One2many('pharma_stock.ligne_achat', 'commande_id', string='Lignes')
    total = fields.Float(string='Total', compute='_compute_total', store=True)
    state = fields.Selection([
        ('brouillon', 'Brouillon'),
        ('confirme', 'Confirmé'),
        ('receptionne', 'Réceptionné')
    ], string='État', default='brouillon')

    @api.depends('ligne_ids.subtotal')
    def _compute_total(self):
        for record in self:
            record.total = sum(line.subtotal for line in record.ligne_ids)

    def action_confirmer(self):
        self.state = 'confirme'

    def action_receptionner(self):
        self.state = 'receptionne'
        for ligne in self.ligne_ids:
            produit = ligne.produit_id
            stock = self.env['pharma_stock.stock'].search([('produit_id', '=', produit.id)], limit=1)
            if not stock:
                stock = self.env['pharma_stock.stock'].create({
                    'produit_id': produit.id,
                    'quantite_actuelle': ligne.quantite
                })
                produit.stock_id = stock.id
            else:
                stock.quantite_actuelle += ligne.quantite

    @api.model
    def create(self, vals):
        if vals.get('num_commande', 'Nouveau') == 'Nouveau':
            vals['num_commande'] = self.env['ir.sequence'].next_by_code('pharma_stock.commande_achat') or 'Nouveau'
        return super().create(vals)
from odoo import models, fields

class Fournisseur(models.Model):
    _name = 'pharma_stock.fournisseur'
    _description = 'Fournisseur Pharmacie'
    _rec_name = 'name'

    name = fields.Char(string='Nom', required=True)
    phone = fields.Char(string='Téléphone')
    email = fields.Char(string='Email')
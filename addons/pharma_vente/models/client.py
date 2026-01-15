from odoo import models, fields


class Client(models.Model):
    _name = 'pharma_vente.client'
    _description = 'Client Pharmacie'
    _rec_name = 'name'

    name = fields.Char(string='Nom', required=True)
    phone = fields.Char(string='Téléphone')
    email = fields.Char(string='Email')

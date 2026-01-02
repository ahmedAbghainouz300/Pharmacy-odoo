# -*- coding: utf-8 -*-
# from odoo import http


# class PharmaStock(http.Controller):
#     @http.route('/pharma_stock/pharma_stock', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/pharma_stock/pharma_stock/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('pharma_stock.listing', {
#             'root': '/pharma_stock/pharma_stock',
#             'objects': http.request.env['pharma_stock.pharma_stock'].search([]),
#         })

#     @http.route('/pharma_stock/pharma_stock/objects/<model("pharma_stock.pharma_stock"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('pharma_stock.object', {
#             'object': obj
#         })


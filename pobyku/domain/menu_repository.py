from __future__ import annotations

from typing import Sequence

from .interfaces import MenuItemCreator, MenuRepository
from .menu_item import MenuItem


class DefaultMenuRepository(MenuRepository):
    def __init__(self, item_creator: MenuItemCreator) -> None:
        self._item_creator = item_creator

    def get_items(self) -> Sequence[MenuItem]:
        data = [
            ("burger_klasyk", "Klasyk poByku", "Burgery", "32.00",
             "180g wołowiny, pikle, czerwona cebula, sos Byk, brioche.",
             "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=800&q=80&auto=format&fit=crop"),
            ("burger_serowy", "Serowy Rogacz", "Burgery", "36.00",
             "180g wołowiny, podwójny cheddar, krążek goudy, sos serowy.",
             "https://images.unsplash.com/photo-1550317138-10000687a72b?w=800&q=80&auto=format&fit=crop"),
            ("burger_bacon", "Bacon Monster", "Burgery", "38.00",
             "180g wołowiny, potrójny bekon, grillowana cebula, sos BBQ.",
             "https://images.unsplash.com/photo-1594212699903-ec8a3eca50f5?w=800&q=80&auto=format&fit=crop"),
            ("burger_ognisty", "Ognisty Byk", "Burgery", "37.00",
             "180g wołowiny, jalapeño, ser pepper jack, ostry sos sriracha.",
             "https://images.unsplash.com/photo-1606755962773-d324e0a13086?w=800&q=80&auto=format&fit=crop"),
            ("burger_wege", "Zielony Byczek (Wege)", "Burgery", "34.00",
             "Kotlet z ciecierzycy, rukola, awokado, sos czosnkowy.",
             "https://images.unsplash.com/photo-1520072959219-c595dc870360?w=800&q=80&auto=format&fit=crop"),
            ("side_frytki", "Frytki belgijskie grubo cięte", "Dodatki", "12.00",
             "Chrupiące frytki grubo krojone, podawane z solą morską.",
             "https://images.unsplash.com/photo-1573080496219-bb080dd4f877?w=800&q=80&auto=format&fit=crop"),
            ("side_loaded", "Loaded Fries poByku", "Dodatki", "21.00",
             "Frytki zapiekane z serem cheddar i chrupiącym boczkiem.",
             "https://images.unsplash.com/photo-1600891964599-f61ba0e24092?w=800&q=80&auto=format&fit=crop"),
            ("side_krazki", "Krążki cebulowe (8 szt.)", "Dodatki", "14.00",
             "Złociste krążki cebulowe w chrupiącej panierce.",
             "https://images.unsplash.com/photo-1639024471283-03518883512d?w=800&q=80&auto=format&fit=crop"),
            ("drink_lemoniada", "Domowa lemoniada cytrynowa (400 ml)", "Napoje", "12.00",
             "Orzeźwiająca lemoniada na bazie świeżych cytryn.",
             "https://images.unsplash.com/photo-1621263764928-df1444c5e859?w=800&q=80&auto=format&fit=crop"),
            ("drink_cola", "Cola rzemieślnicza (330 ml)", "Napoje", "10.00",
             "Rzemieślnicza cola serwowana na zimno.",
             "https://images.unsplash.com/photo-1629203851122-3726ecdf080e?w=800&q=80&auto=format&fit=crop"),
            ("drink_woda", "Woda mineralna (500 ml)", "Napoje", "7.00",
             "Woda mineralna niegazowana.",
             "https://images.unsplash.com/photo-1564419320461-6870880221ad?w=800&q=80&auto=format&fit=crop"),
            ("sauce_byk", "Sos Byk (50 ml)", "Sosy", "4.00",
             "Autorski sos Byk o kremowej, lekko pikantnej nucie.",
             "https://images.unsplash.com/photo-1472476443507-c7a5948772fc?w=800&q=80&auto=format&fit=crop"),
            ("sauce_bbq", "Sos Dymne BBQ (50 ml)", "Sosy", "4.00",
             "Dymny sos BBQ o słodko-pikantnym smaku.",
             "https://images.unsplash.com/photo-1528750717929-32abb73d3bd9?w=800&q=80&auto=format&fit=crop"),
            ("sauce_czosnek", "Sos Czosnkowy (50 ml)", "Sosy", "4.00",
             "Kremowy sos czosnkowy na bazie jogurtu.",
             "https://images.unsplash.com/photo-1563379926898-05f4575a45d8?w=800&q=80&auto=format&fit=crop"),
        ]
        return [
            self._item_creator.create(item_id, name, category, price, description, image_url)
            for item_id, name, category, price, description, image_url in data
        ]

"""Domain objects, validation and persistent representation."""
from datetime import date
import re

CATEGORIES = ('Electronics', 'ID Cards', 'Stationery', 'Bottles', 'Accessories', 'Books', 'Other')
LOCATIONS = ('Library', 'Academic Block', 'Hostel', 'Cafeteria', 'Laboratory', 'Sports Complex', 'Other')


def normalize(text):
    return ' '.join(re.findall(r'\w+', text.casefold()))


class Item:
    def __init__(self, item_id, name, category, colour, location, date_text,
                 description='', status='Active', linked_id=''):
        self.item_id = item_id
        self.name = name.strip()
        self.category = category
        self.colour = colour.strip()
        self.location = location
        self.date = date_text
        self.description = description.strip()
        self._status = status
        self.linked_id = linked_id

    @property
    def status(self):
        return self._status

    def mark_recovered(self, linked_id):
        if self.status != 'Active':
            raise ValueError('This record is already recovered.')
        self._status = 'Recovered'
        self.linked_id = linked_id

    def report_type(self):
        raise NotImplementedError

    def to_dict(self):
        return dict(item_id=self.item_id, name=self.name, category=self.category,
                    colour=self.colour, location=self.location, date_text=self.date,
                    description=self.description, status=self.status,
                    linked_id=self.linked_id, report_type=self.report_type())


class LostItem(Item):
    def report_type(self):
        return 'Lost'


class FoundItem(Item):
    def report_type(self):
        return 'Found'


def validate_input(name, category, colour, location, date_text):
    if not normalize(name) or not normalize(colour):
        raise ValueError('Item name and colour are required.')
    if category not in CATEGORIES or location not in LOCATIONS:
        raise ValueError('Select a valid category and location.')
    try:
        parsed = date.fromisoformat(date_text)
        if parsed.isoformat() != date_text:
            raise ValueError
    except ValueError:
        raise ValueError('Use a valid date in YYYY-MM-DD format.') from None
    if parsed > date.today():
        raise ValueError('Date cannot be in the future.')

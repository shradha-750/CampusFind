"""Item classes and input validation."""
from datetime import date
import re

CATEGORIES = ('Electronics', 'ID Cards', 'Stationery', 'Bottles',
              'Accessories', 'Books', 'Other')
LOCATIONS = ('Library', 'Academic Block', 'Hostel', 'Cafeteria',
             'Laboratory', 'Sports Complex', 'Other')


def normalize(text):
    # Convert to lowercase and ignore punctuation and extra spaces.
    words = re.findall(r'\w+', text.casefold())
    return ' '.join(words)


class Item:
    def __init__(self, item_id, name, category, colour, location,
                 date_text, description='', status='Active', linked_id=''):
        self.item_id = item_id
        self.name = name.strip()
        self.category = category
        self.colour = colour.strip()
        self.location = location
        self.date = date_text
        self.description = description.strip()
        self.status = status
        self.linked_id = linked_id

    def mark_recovered(self, linked_id):
        if self.status != 'Active':
            raise ValueError('This item is already recovered.')
        self.status = 'Recovered'
        self.linked_id = linked_id

    def report_type(self):
        raise NotImplementedError('Use LostItem or FoundItem.')

    def to_dict(self):
        # JSON stores dictionaries, not Python objects.
        return {
            'item_id': self.item_id, 'name': self.name,
            'category': self.category, 'colour': self.colour,
            'location': self.location, 'date_text': self.date,
            'description': self.description, 'status': self.status,
            'linked_id': self.linked_id, 'report_type': self.report_type()
        }


# Both child classes reuse the parent class and override one method.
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
        entered_date = date.fromisoformat(date_text)
    except ValueError:
        raise ValueError('Use a valid date in YYYY-MM-DD format.')
    if entered_date.isoformat() != date_text:
        raise ValueError('Use YYYY-MM-DD format.')
    if entered_date > date.today():
        raise ValueError('Date cannot be in the future.')

"""Save, load, search and recover item records."""
import json
from pathlib import Path
from models import LostItem, FoundItem, validate_input, normalize
from matching import find_matches, eligible

DATA_FILE = Path(__file__).resolve().parent / 'records.json'


def load_records(path):
    if not path.exists():
        return []
    with open(path, 'r', encoding='utf-8') as file:
        data = json.load(file)
    if not isinstance(data, list):
        raise ValueError('Records file must contain a list.')

    records = []
    ids = []
    for row in data:
        kind = row['report_type']
        if kind == 'Lost':
            item_class = LostItem
        elif kind == 'Found':
            item_class = FoundItem
        else:
            raise ValueError('Invalid report type.')
        item = item_class(row['item_id'], row['name'], row['category'],
                          row['colour'], row['location'], row['date_text'],
                          row['description'], row['status'], row['linked_id'])
        validate_input(item.name, item.category, item.colour, item.location, item.date)
        if item.status not in ('Active', 'Recovered'):
            raise ValueError('Invalid stored status.')
        prefix = 'L' if kind == 'Lost' else 'F'
        if not item.item_id.startswith(prefix) or not item.item_id[1:].isdigit():
            raise ValueError('Invalid record ID.')
        if item.item_id in ids:
            raise ValueError('Duplicate record ID.')
        ids.append(item.item_id)
        records.append(item)
    return records


def save_records(path, records):
    data = []
    for item in records:
        data.append(item.to_dict())
    # Write to a temporary file first to protect the existing records.
    temp = path.with_suffix('.tmp')
    with open(temp, 'w', encoding='utf-8') as file:
        json.dump(data, file, indent=2)
    temp.replace(path)


class LostFoundSystem:
    def __init__(self, path=DATA_FILE):
        self.path = Path(path)
        self.records = load_records(self.path)

    def generate_id(self, kind):
        prefix = 'L' if kind == 'Lost' else 'F'
        largest = 0
        for item in self.records:
            if item.item_id.startswith(prefix):
                number = int(item.item_id[1:])
                largest = max(largest, number)
        return prefix + str(largest + 1).zfill(3)

    def add_item(self, kind, name, category, colour, location, date_text, description=''):
        validate_input(name, category, colour, location, date_text)
        item_id = self.generate_id(kind)
        if kind == 'Lost':
            item = LostItem(item_id, name, category, colour, location, date_text, description)
        elif kind == 'Found':
            item = FoundItem(item_id, name, category, colour, location, date_text, description)
        else:
            raise ValueError('Invalid report type.')
        updated = self.records + [item]
        save_records(self.path, updated)
        self.records = updated
        return item

    def get(self, item_id):
        for item in self.records:
            if item.item_id == item_id:
                return item
        raise ValueError('Record ID not found.')

    def search_items(self, keyword='', kind='All', status='All', category='All',
                     location='All', colour='', date_text=''):
        results = []
        for item in self.records:
            text = ' '.join([item.item_id, item.name, item.category,
                             item.colour, item.location, item.description])
            if normalize(keyword) not in normalize(text):
                continue
            if kind != 'All' and item.report_type() != kind:
                continue
            if status != 'All' and item.status != status:
                continue
            if category != 'All' and item.category != category:
                continue
            if location != 'All' and item.location != location:
                continue
            if normalize(colour) not in normalize(item.colour):
                continue
            if date_text and item.date != date_text:
                continue
            results.append(item)
        return results

    def find_matches(self, lost_id):
        lost = self.get(lost_id)
        return find_matches(lost, self.records)

    def mark_recovered(self, lost_id, found_id, verified=False):
        if not verified:
            raise ValueError('Manual ownership verification is required.')
        lost = self.get(lost_id)
        found = self.get(found_id)
        if not eligible(lost, found):
            raise ValueError('Select compatible active lost and found records.')
        recommended = False
        for item, score, points in self.find_matches(lost_id):
            if item.item_id == found_id:
                recommended = True
                break
        if not recommended:
            raise ValueError('Select a recommended match.')
        lost.mark_recovered(found_id)
        found.mark_recovered(lost_id)
        try:
            save_records(self.path, self.records)
        except OSError:
            # Restore the previous state if saving fails.
            lost.status = found.status = 'Active'
            lost.linked_id = found.linked_id = ''
            raise

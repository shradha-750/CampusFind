"""JSON storage. A failed read never silently overwrites an existing file."""
import json
from pathlib import Path
from models import LostItem, FoundItem, validate_input, normalize
from matching import find_matches, eligible

DATA_FILE = Path(__file__).resolve().parent / 'records.json'


def load_records(path):
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(data, list):
        raise ValueError('Records file must contain a list.')
    records = []
    for raw in data:
        row = dict(raw)
        kind = row.pop('report_type')
        cls = {'Lost': LostItem, 'Found': FoundItem}[kind]
        item = cls(**row)
        validate_input(item.name, item.category, item.colour, item.location, item.date)
        if item.status not in ('Active', 'Recovered'):
            raise ValueError('Invalid stored status.')
        records.append(item)
    if len({r.item_id for r in records}) != len(records):
        raise ValueError('Duplicate record IDs in storage.')
    return records


def save_records(path, records):
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps([r.to_dict() for r in records], indent=2), encoding='utf-8')
    temporary.replace(path)


class LostFoundSystem:
    def __init__(self, path=DATA_FILE):
        self.path = Path(path)
        self.records = load_records(self.path)

    def generate_id(self, kind):
        prefix = 'L' if kind == 'Lost' else 'F'
        nums = [int(r.item_id[1:]) for r in self.records if r.item_id.startswith(prefix)]
        return prefix + str(max(nums, default=0) + 1).zfill(3)

    def add_item(self, kind, name, category, colour, location, date_text, description=''):
        validate_input(name, category, colour, location, date_text)
        cls = {'Lost': LostItem, 'Found': FoundItem}[kind]
        item = cls(self.generate_id(kind), name, category, colour, location, date_text, description)
        updated = self.records + [item]
        save_records(self.path, updated)
        self.records = updated
        return item

    def get(self, item_id):
        for item in self.records:
            if item.item_id == item_id:
                return item
        raise ValueError('Record ID not found.')

    def search_items(self, keyword='', kind='All', status='All', category='All', location='All', colour='', date_text=''):
        keyword = normalize(keyword)
        colour = normalize(colour)
        result = []
        for r in self.records:
            haystack = normalize(' '.join([r.item_id, r.name, r.category, r.colour, r.location, r.description]))
            if (keyword in haystack and (kind == 'All' or r.report_type() == kind)
                    and (status == 'All' or r.status == status)
                    and (category == 'All' or r.category == category)
                    and (location == 'All' or r.location == location)
                    and colour in normalize(r.colour) and (not date_text or r.date == date_text)):
                result.append(r)
        return result

    def find_matches(self, lost_id):
        return find_matches(self.get(lost_id), self.records)

    def mark_recovered(self, lost_id, found_id, verified=False):
        if not verified:
            raise ValueError('Manual ownership verification is required.')
        lost, found = self.get(lost_id), self.get(found_id)
        if not eligible(lost, found):
            raise ValueError('Select compatible active lost and found records.')
        if not any(r.item_id == found_id for r, _, _ in self.find_matches(lost_id)):
            raise ValueError('Select a recommended match with score of at least 60.')
        # Work on copies, so a failed save cannot leave half-updated records.
        updated = []
        for r in self.records:
            row = r.to_dict()
            cls = {'Lost': LostItem, 'Found': FoundItem}[row.pop('report_type')]
            copy = cls(**row)
            if copy.item_id == lost_id:
                copy.mark_recovered(found_id)
            elif copy.item_id == found_id:
                copy.mark_recovered(lost_id)
            updated.append(copy)
        save_records(self.path, updated)
        self.records = updated

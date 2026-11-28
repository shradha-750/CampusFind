"""Create 20 simulated reports without overwriting existing records."""
from pathlib import Path
from storage import LostFoundSystem, DATA_FILE


def seed(path=DATA_FILE):
    path = Path(path)
    if path.exists():
        raise ValueError('Records already exist. No data was changed.')
    system = LostFoundSystem(path)
    cases = [
        ('Scientific Calculator','Electronics','Black','Library'),
        ('Water Bottle','Bottles','Blue','Cafeteria'),
        ('ID Card','ID Cards','White','Academic Block'),
        ('Earphones','Electronics','White','Hostel'),
        ('Notebook','Stationery','Blue','Library'),
        ('Keys','Accessories','Silver','Hostel'),
        ('Charger','Electronics','Black','Laboratory'),
        ('Bottle','Bottles','Green','Sports Complex'),
        ('Pen','Stationery','Black','Academic Block'),
        ('Wallet','Accessories','Brown','Cafeteria'),
        ('Textbook','Books','Red','Library'),
        ('Calculator','Electronics','Grey','Academic Block'),
    ]
    lost = []
    found = []
    for name, category, colour, location in cases:
        item = system.add_item('Lost', name, category, colour, location,
                               '2026-09-22', 'Simulated demo report')
        lost.append(item)
    for name, category, colour, location in cases[:8]:
        item = system.add_item('Found', name, category, colour, location,
                               '2026-09-23', 'Simulated demo report')
        found.append(item)
    for i in (1, 2, 3, 5):
        system.mark_recovered(lost[i].item_id, found[i].item_id, verified=True)
    return system


if __name__ == '__main__':
    try:
        system = seed()
        print('Created', len(system.records), 'simulated records in', DATA_FILE.name)
    except (OSError, ValueError) as error:
        print(error)

"""Generate 20 simulated records. Never overwrite existing records."""
from storage import LostFoundSystem, DATA_FILE


def seed(path=DATA_FILE):
    if path.exists():
        raise ValueError('Records already exist. No data was changed. Rename the existing file first if desired.')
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
    lost = [system.add_item('Lost', *r, '2026-09-22', 'Simulated demo report') for r in cases]
    found = [system.add_item('Found', *r, '2026-09-23', 'Simulated demo report') for r in cases[:8]]
    # Close 4 known simulated pairs, leaving 4 available for live matching.
    for i in (1,2,3,5):
        system.mark_recovered(lost[i].item_id, found[i].item_id, verified=True)
    return system


if __name__ == '__main__':
    try:
        system = seed()
        print(f'Created {len(system.records)} simulated records in {DATA_FILE.name}.')
    except (OSError, ValueError) as exc:
        print(exc)

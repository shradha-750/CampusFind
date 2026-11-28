"""Count records and compare the two matching methods."""
from collections import Counter
from models import LostItem, FoundItem
from matching import exact_match, calculate_match_score


def generate_statistics(records):
    lost = found = recovered = active_lost = active_found = 0
    categories = Counter()
    locations = Counter()
    for item in records:
        if item.report_type() == 'Lost':
            lost += 1
            categories[item.category] += 1
            locations[item.location] += 1
            if item.status == 'Recovered':
                recovered += 1
            else:
                active_lost += 1
        elif item.report_type() == 'Found':
            found += 1
            if item.status == 'Active':
                active_found += 1
    rate = 0
    if lost > 0:
        rate = recovered / lost * 100
    return {'total': len(records), 'lost': lost, 'found': found,
            'recovered': recovered, 'active_lost': active_lost,
            'active_found': active_found, 'rate': rate,
            'categories': categories, 'locations': locations}


def comparison_results():
    lost = LostItem('LTEST', 'Scientific Calculator', 'Electronics',
                    'Black', 'Library', '2026-09-22')
    # Seven simulated examples, labelled with known true/false pairs.
    cases = [
        ('Exact same calculator', 'Scientific Calculator', 'Electronics', 'Black', 'Library', '2026-09-22', True),
        ('Shorter name, same item', 'Calculator', 'Electronics', 'Black', 'Library', '2026-09-23', True),
        ('Moved to academic block', 'Calculator', 'Electronics', 'Black', 'Academic Block', '2026-09-24', True),
        ('Different item, similar details', 'Calculator', 'Electronics', 'Black', 'Library', '2026-09-23', False),
        ('Unrelated bottle', 'Bottle', 'Bottles', 'Black', 'Library', '2026-09-23', False),
        ('Found before loss', 'Calculator', 'Electronics', 'Black', 'Library', '2026-09-21', False),
        ('Unrelated headphones', 'Headphones', 'Electronics', 'White', 'Hostel', '2026-10-05', False),
    ]
    rows = []
    for label, name, cat, colour, location, dt, truth in cases:
        found = FoundItem('FTEST', name, cat, colour, location, dt)
        exact = exact_match(lost, found)
        result = calculate_match_score(lost, found)
        score = None
        weighted = False
        if result is not None:
            score = result[0]
            if score >= 60:
                weighted = True
        rows.append((label, truth, exact, weighted, score))
    return rows


def comparison_counts(rows, column):
    tp = fp = fn = tn = 0
    for row in rows:
        truth = row[1]
        prediction = row[column]
        if truth and prediction:
            tp += 1
        elif not truth and prediction:
            fp += 1
        elif truth and not prediction:
            fn += 1
        else:
            tn += 1
    return tp, fp, fn, tn

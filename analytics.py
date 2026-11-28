"""Statistics and an algorithm comparison on explicitly labelled examples."""
from collections import Counter
from models import LostItem, FoundItem
from matching import exact_match, calculate_match_score


def generate_statistics(records):
    lost = [r for r in records if r.report_type() == 'Lost']
    found = [r for r in records if r.report_type() == 'Found']
    recovered = sum(r.status == 'Recovered' for r in lost)
    return dict(total=len(records), lost=len(lost), found=len(found), recovered=recovered,
                active_lost=sum(r.status == 'Active' for r in lost),
                active_found=sum(r.status == 'Active' for r in found),
                rate=100 * recovered / len(lost) if lost else 0,
                categories=Counter(r.category for r in lost),
                locations=Counter(r.location for r in lost))


def comparison_results():
    lost = LostItem('LTEST', 'Scientific Calculator', 'Electronics', 'Black', 'Library', '2026-09-22')
    # Labels are synthetic ground truth for this controlled demonstration.
    cases = [
        ('Exact same calculator', 'Scientific Calculator', 'Electronics', 'Black', 'Library', '2026-09-22', True),
        ('Shorter name, same item', 'Calculator', 'Electronics', 'Black', 'Library', '2026-09-23', True),
        ('Moved to academic block', 'Calculator', 'Electronics', 'Black', 'Academic Block', '2026-09-24', True),
        ('Different item, similar details', 'Calculator', 'Electronics', 'Black', 'Library', '2026-09-23', False),
        ('Unrelated bottle', 'Bottle', 'Bottles', 'Black', 'Library', '2026-09-23', False),
        ('Found before loss', 'Calculator', 'Electronics', 'Black', 'Library', '2026-09-21', False),
        ('Unrelated headphones', 'Headphones', 'Electronics', 'White', 'Hostel', '2026-10-05', False),
    ]
    output = []
    for i, (label, name, cat, colour, loc, dt, truth) in enumerate(cases):
        found = FoundItem('FTEST' + str(i), name, cat, colour, loc, dt)
        result = calculate_match_score(lost, found)
        score = result[0] if result else None
        output.append((label, truth, exact_match(lost, found), score is not None and score >= 60, score))
    return output

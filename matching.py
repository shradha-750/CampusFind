"""Rule-based matching. A score is not proof of ownership."""
from datetime import date
from models import normalize


def name_matches(a, b):
    first = set(normalize(a).split())
    second = set(normalize(b).split())
    if not first or not second:
        return False
    # Example: Calculator is a subset of Scientific Calculator.
    return first.issubset(second) or second.issubset(first)


def eligible(lost, found):
    if lost.report_type() != 'Lost' or found.report_type() != 'Found':
        return False
    if lost.status != 'Active' or found.status != 'Active':
        return False
    if lost.category != found.category:
        return False
    if found.date < lost.date:  # Valid ISO dates sort chronologically.
        return False
    return True


def calculate_match_score(lost, found):
    if not eligible(lost, found):
        return None

    points = {'Name': 0, 'Category': 25, 'Colour': 0,
              'Location': 0, 'Date': 0}
    if name_matches(lost.name, found.name):
        points['Name'] = 30
    if normalize(lost.colour) == normalize(found.colour):
        points['Colour'] = 20
    if lost.location == found.location:
        points['Location'] = 15

    days = (date.fromisoformat(found.date) - date.fromisoformat(lost.date)).days
    if days <= 7:
        points['Date'] = 10
    score = sum(points.values())
    return score, points


def classify_match(score):
    if score >= 80:
        return 'High potential match'
    elif score >= 60:
        return 'Possible match'
    else:
        return 'Low similarity'


def ranking_key(row):
    # Negative score means higher scores are placed first.
    return -row[1], row[0].item_id


def find_matches(lost, records):
    results = []
    for found in records:
        result = calculate_match_score(lost, found)
        if result is not None:
            score, points = result
            if score >= 60:
                results.append((found, score, points))
    results.sort(key=ranking_key)
    return results


def exact_match(lost, found):
    if not eligible(lost, found):
        return False
    return (normalize(lost.name) == normalize(found.name)
            and normalize(lost.colour) == normalize(found.colour)
            and lost.location == found.location and lost.date == found.date)

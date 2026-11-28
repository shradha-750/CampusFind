"""Explainable weighted matching; scores are not ownership probabilities."""
from datetime import date
from models import normalize


def name_matches(a, b):
    # A shorter name must be a subset of the longer name's words.
    first, second = set(normalize(a).split()), set(normalize(b).split())
    return bool(first and second and (first <= second or second <= first))


def eligible(lost, found):
    return (lost.report_type() == 'Lost' and found.report_type() == 'Found'
            and lost.status == found.status == 'Active'
            and lost.category == found.category
            and date.fromisoformat(found.date) >= date.fromisoformat(lost.date))


def calculate_match_score(lost, found):
    if not eligible(lost, found):
        return None
    days = (date.fromisoformat(found.date) - date.fromisoformat(lost.date)).days
    points = {
        'Name': 30 if name_matches(lost.name, found.name) else 0,
        'Category': 25,
        'Colour': 20 if normalize(lost.colour) == normalize(found.colour) else 0,
        'Location': 15 if lost.location == found.location else 0,
        'Date': 10 if days <= 7 else 0,
    }
    return sum(points.values()), points


def classify_match(score):
    if score >= 80:
        return 'High potential match'
    elif score >= 60:
        return 'Possible match'
    return 'Low similarity'


def find_matches(lost, records):
    results = []
    for found in records:
        result = calculate_match_score(lost, found)
        if result is not None:
            score, points = result
            if score >= 60:
                results.append((found, score, points))
    return sorted(results, key=lambda row: (-row[1], row[0].item_id))


def exact_match(lost, found):
    return (eligible(lost, found) and normalize(lost.name) == normalize(found.name)
            and normalize(lost.colour) == normalize(found.colour)
            and lost.location == found.location and lost.date == found.date)

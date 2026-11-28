"""17 automated backend tests. Run in IDLE with F5."""
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from storage import LostFoundSystem
from matching import calculate_match_score, classify_match
from analytics import generate_statistics, comparison_results, comparison_counts
from sample_data import seed


class CampusFindTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / 'records.json'
        self.system = LostFoundSystem(self.path)
        self.lost = self.add('Lost')

    def add(self, kind='Found', name='Scientific Calculator', category='Electronics',
            colour='Black', location='Library', dt='2026-09-22'):
        return self.system.add_item(kind, name, category, colour, location, dt, 'Test item')

    def test_01_registration(self):
        self.assertEqual(self.lost.item_id, 'L001')
        self.assertEqual(self.add().item_id, 'F001')
        self.assertEqual(self.add().item_id, 'F002')

    def test_02_search(self):
        self.assertEqual(self.system.search_items('CALCULATOR'), [self.lost])
        self.assertEqual(self.system.search_items('missingxyz'), [])
        self.assertEqual(self.system.search_items(category='Books'), [])

    def test_03_full_match(self):
        found = self.add(name='Calculator', dt='2026-09-23')
        self.assertEqual(calculate_match_score(self.lost, found)[0], 100)

    def test_04_different_location(self):
        found = self.add(location='Hostel')
        self.assertEqual(calculate_match_score(self.lost, found)[0], 85)

    def test_05_thresholds(self):
        self.assertEqual(classify_match(80), 'High potential match')
        self.assertEqual(classify_match(79), 'Possible match')
        self.assertEqual(classify_match(60), 'Possible match')
        self.assertEqual(classify_match(59), 'Low similarity')
        self.assertEqual(calculate_match_score(self.lost, self.add(colour='White'))[0], 80)
        self.assertEqual(calculate_match_score(self.lost, self.add(name='Headphones', dt='2026-10-01'))[0], 60)

    def test_06_empty_name(self):
        with self.assertRaises(ValueError):
            self.add(name='   ')

    def test_07_invalid_date(self):
        with self.assertRaises(ValueError):
            self.add(dt='2026-02-30')

    def test_08_category_mismatch(self):
        found = self.add(category='Bottles')
        self.assertIsNone(calculate_match_score(self.lost, found))

    def test_09_date_order(self):
        found = self.add(dt='2026-09-21')
        self.assertIsNone(calculate_match_score(self.lost, found))

    def test_10_date_boundary(self):
        self.assertEqual(calculate_match_score(self.lost, self.add(dt='2026-09-29'))[0], 100)
        self.assertEqual(calculate_match_score(self.lost, self.add(dt='2026-09-30'))[0], 90)

    def test_11_ranking(self):
        low = self.add(location='Hostel')
        high = self.add()
        ids = []
        for item, score, points in self.system.find_matches('L001'):
            ids.append(item.item_id)
        self.assertEqual(ids, [high.item_id, low.item_id])

    def test_12_recovery(self):
        found = self.add()
        with self.assertRaises(ValueError):
            self.system.mark_recovered('L001', found.item_id)
        self.system.mark_recovered('L001', found.item_id, True)
        self.assertEqual(self.system.get('L001').status, 'Recovered')
        self.assertEqual(self.system.get(found.item_id).linked_id, 'L001')
        self.assertEqual(self.system.find_matches('L001'), [])
        with self.assertRaises(ValueError):
            self.system.mark_recovered('L001', found.item_id, True)

    def test_13_persistence(self):
        self.add()
        self.system.mark_recovered('L001', 'F001', True)
        loaded = LostFoundSystem(self.path)
        self.assertEqual(len(loaded.records), 2)
        self.assertEqual(loaded.get('L001').linked_id, 'F001')
        self.assertEqual(loaded.get('F001').status, 'Recovered')

    def test_14_analytics(self):
        self.assertEqual(generate_statistics([])['rate'], 0)
        self.add()
        self.system.mark_recovered('L001', 'F001', True)
        self.assertEqual(generate_statistics(self.system.records)['rate'], 100)

    def test_15_seed(self):
        path = Path(self.temp.name) / 'demo.json'
        sample = seed(path)
        s = generate_statistics(sample.records)
        self.assertEqual((s['total'], s['lost'], s['found'], s['recovered'],
                          s['active_lost'], s['active_found']), (20, 12, 8, 4, 8, 4))
        with self.assertRaises(ValueError):
            seed(path)

    def test_16_comparison(self):
        rows = comparison_results()
        self.assertEqual(comparison_counts(rows, 2), (1, 0, 2, 4))
        self.assertEqual(comparison_counts(rows, 3), (3, 1, 0, 3))

    def test_17_corrupt_file(self):
        self.path.write_text('not JSON', encoding='utf-8')
        with self.assertRaises(ValueError):
            LostFoundSystem(self.path)
        self.assertEqual(self.path.read_text(), 'not JSON')


if __name__ == '__main__':
    unittest.main(verbosity=2, exit=False)

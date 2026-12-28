import io
import unittest

from bloom_events import DEMO, FIELDS, summarize


def run(data):
    return list(summarize(io.StringIO(data)))


class AnnualTests(unittest.TestCase):
    def test_products_stay_separate(self):
        fine, coarse = run(DEMO)
        self.assertEqual((fine["resolution"], coarse["resolution"]), ("300m", "4km"))
        self.assertEqual((fine["n_events"], coarse["n_events"]), (2, 1))
        self.assertEqual(fine["mean_duration_days"], 4)
        self.assertEqual(fine["median_duration_days"], 4)
        self.assertEqual(fine["total_area_days_km2"], 10)
        self.assertEqual(fine["mean_peak_chl"], 9)
        self.assertEqual(coarse["max_peak_chl"], 5)

    def test_distinct_tiles(self):
        fine = run(DEMO + "300m,2022,B,1,1,4,5\n")[0]
        self.assertEqual(fine["events_per_tile"], 1.5)
        self.assertEqual(fine["area_days_per_tile"], 7)

    def test_years_are_ordered(self):
        self.assertEqual(run(DEMO + "4km,2020,B,1,2,3,4\n")[0]["start_year"], 2020)

    def test_duplicate(self):
        with self.assertRaisesRegex(ValueError, "line 5: duplicate"):
            run(DEMO + "300m,2022,A,1,2,3,7\n")

    def test_invalid_input(self):
        for data in ["", FIELDS, DEMO.replace("300m", "1km"),
                     DEMO.replace(",3,7", ",nan,7"), DEMO.replace(",3,7", ",3,-1"),
                     DEMO.replace(",A,", ",,"), DEMO.replace(",2,3,7", ",0,3,7")]:
            with self.subTest(data=data), self.assertRaises(ValueError):
                run(data)

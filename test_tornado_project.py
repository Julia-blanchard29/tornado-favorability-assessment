"""
Unit tests for the Tornado Favorability Assessment project.

Before running:
1. Save your main project as tornado_project.py, or change the import below
   to match the name of your Python file (without .py).
2. Put start_server(...) inside an if __name__ == "__main__": block in
   the main project file so importing it does not start the website.
3. Run: python -m unittest test_tornado_project.py
"""

import unittest
from unittest.mock import patch

import tornado_project as app


def make_state():
    """Create a fresh state with one storm and default weather conditions."""
    storm = app.SRH(
        uv_upper=[20.0, 30.0],
        uv_lower=[10.0, 10.0],
        upper_alt=3,
        lower_alt=0,
        storm_u=5.0,
        storm_v=5.0,
    )
    weather = app.outside_conditions(
        humidity=70.0,
        location="South",
        temperature=20.0,
    )
    return app.State(
        srh_conditions=[storm],
        weather=weather,
        likelihood_scale="",
        tornado_risk="",
    )


class TestCalculationFunctions(unittest.TestCase):
    """Tests for the project's calculation and comparison functions."""

    def test_calculate_srh(self):
        state = make_state()
        # Average winds: u=15, v=20; changes: u=10, v=20.
        # (15-5)*20 - (20-5)*10 = 50.
        self.assertAlmostEqual(app.calculate_srh(state.srh_conditions[0]), 50.0)

    def test_calculate_srh_with_zero_wind_change(self):
        storm = app.SRH([5.0, 8.0], [5.0, 8.0], 3, 0, 2.0, 4.0)
        self.assertAlmostEqual(app.calculate_srh(storm), 0.0)

    def test_compare_srh_risk_boundaries(self):
        self.assertEqual(app.compare_srh_risk(50), "low risk")
        self.assertEqual(app.compare_srh_risk(50.1), "moderate risk")
        self.assertEqual(app.compare_srh_risk(70), "moderate risk")
        self.assertEqual(app.compare_srh_risk(70.1), "intermediate risk")
        self.assertEqual(app.compare_srh_risk(99.9), "intermediate risk")
        self.assertEqual(app.compare_srh_risk(100), "high risk")

    def test_calculate_dew_point(self):
        # 20°C and 70% humidity gives approximately 14.36°C.
        result = app.calculate_dew_point(20.0, 70.0)
        self.assertAlmostEqual(result, 14.36, places=2)

    def test_compare_dew_point_categories(self):
        self.assertEqual(
            app.compare_dew_point(13),
            "unfavorable and not likely",
        )
        self.assertEqual(
            app.compare_dew_point(15),
            "generally favorable and possibly likely",
        )
        self.assertEqual(
            app.compare_dew_point(17),
            "favorable and likely",
        )

    def test_compare_locations(self):
        self.assertEqual(app.compare_locations("North"), "unfavorable")
        self.assertEqual(
            app.compare_locations("East"),
            "potentially favorable if closer to the south",
        )
        self.assertEqual(
            app.compare_locations("West"),
            "potentially favorable if not far west",
        )
        self.assertEqual(app.compare_locations("South"), "favorable")
        self.assertEqual(app.compare_locations("Center"), "Not Valid")


class TestNavigationRoutes(unittest.TestCase):
    """Tests that navigation routes return Drafter pages."""

    def setUp(self):
        self.state = make_state()

    def assert_page_returned(self, result):
        self.assertIsInstance(result, app.Page)

    def test_index(self):
        self.assert_page_returned(app.index(self.state))

    def test_initial_storm(self):
        self.assert_page_returned(app.initial_storm(self.state))

    def test_initial_supercell(self):
        self.assert_page_returned(app.initial_supercell(self.state))

    def test_get_dew_point_measurements(self):
        self.assert_page_returned(app.get_dew_point_measurements(self.state))

    def test_enter_location(self):
        self.assert_page_returned(app.enter_location(self.state))


class TestStormInputRoutes(unittest.TestCase):
    """Tests that storm input routes save values in the current SRH object."""

    def setUp(self):
        self.state = make_state()

    def assert_page_returned(self, result):
        self.assertIsInstance(result, app.Page)

    def test_enter_lower(self):
        result = app.enter_lower(self.state, 1)
        self.assertEqual(self.state.srh_conditions[-1].lower_alt, 1)
        self.assert_page_returned(result)

    def test_enter_upper(self):
        result = app.enter_upper(self.state, 5)
        self.assertEqual(self.state.srh_conditions[-1].upper_alt, 5)
        self.assert_page_returned(result)

    def test_enter_upper_WEV(self):
        result = app.enter_upper_WEV(self.state, 25.5)
        self.assertEqual(self.state.srh_conditions[-1].uv_upper[0], 25.5)
        self.assert_page_returned(result)

    def test_enter_upper_NSV(self):
        result = app.enter_upper_NSV(self.state, 35.5)
        self.assertEqual(self.state.srh_conditions[-1].uv_upper[1], 35.5)
        self.assert_page_returned(result)

    def test_enter_lower_WEV(self):
        result = app.enter_lower_WEV(self.state, 12.5)
        self.assertEqual(self.state.srh_conditions[-1].uv_lower[0], 12.5)
        self.assert_page_returned(result)

    def test_enter_lower_NSV(self):
        result = app.enter_lower_NSV(self.state, 8.5)
        self.assertEqual(self.state.srh_conditions[-1].uv_lower[1], 8.5)
        self.assert_page_returned(result)

    def test_enter_west_east_motion(self):
        result = app.enter_west_east_motion(self.state, 6.5)
        self.assertEqual(self.state.srh_conditions[-1].storm_u, 6.5)
        self.assert_page_returned(result)

    def test_enter_north_south_motion(self):
        result = app.enter_north_south_motion(self.state, -3.5)
        self.assertEqual(self.state.srh_conditions[-1].storm_v, -3.5)
        self.assert_page_returned(result)


class TestCalculationAndResultsRoutes(unittest.TestCase):
    """Tests routes that calculate, compare, and display storm results."""

    def setUp(self):
        self.state = make_state()

    def assert_page_returned(self, result):
        self.assertIsInstance(result, app.Page)

    def test_calculate_SRH_updates_likelihood_scale(self):
        result = app.calculate_SRH(self.state)
        self.assertEqual(self.state.likelihood_scale, "low risk")
        self.assert_page_returned(result)

    @patch.object(app.plt, "bar")
    @patch.object(app.plt, "xlabel")
    @patch.object(app.plt, "ylabel")
    @patch.object(app.plt, "title")
    @patch.object(app.plt, "xticks")
    def test_compare_plot_data_includes_each_storm(
        self, mock_xticks, mock_title, mock_ylabel, mock_xlabel, mock_bar
    ):
        # Add a second storm so the route's loop has more than one item.
        self.state.srh_conditions.append(
            app.SRH([15.0, 25.0], [5.0, 5.0], 3, 0, 2.0, 3.0)
        )

        result = app.compare_plot_data(self.state)

        mock_bar.assert_called_once()
        labels, values = mock_bar.call_args.args
        self.assertEqual(
            labels,
            [
                "Butler County",
                "Moore",
                "Bridge Creek-Moore",
                "Storm 1",
                "Storm 2",
            ],
        )
        self.assertEqual(len(values), 5)
        self.assert_page_returned(result)

    def test_use_dew_point_updates_weather_and_risk(self):
        result = app.use_dew_point(self.state, 25.0, 80.0)
        self.assertEqual(self.state.weather.temperature, 25.0)
        self.assertEqual(self.state.weather.humidity, 80.0)
        self.assertEqual(self.state.tornado_risk, "favorable and likely")
        self.assert_page_returned(result)

    def test_get_location_updates_location(self):
        result = app.get_location(self.state, "North")
        self.assertEqual(self.state.weather.location, "North")
        self.assert_page_returned(result)

    def test_retrieve_overall_with_multiple_storms(self):
        self.state.srh_conditions.append(
            app.SRH([15.0, 25.0], [5.0, 5.0], 3, 0, 2.0, 3.0)
        )
        result = app.retrieve_overall(self.state)
        self.assert_page_returned(result)

    def test_add_storm_appends_new_srh_instance(self):
        original_count = len(self.state.srh_conditions)

        result = app.add_storm(self.state)

        self.assertEqual(len(self.state.srh_conditions), original_count + 1)
        new_storm = self.state.srh_conditions[-1]
        self.assertIsInstance(new_storm, app.SRH)
        self.assertEqual(new_storm.uv_upper, [0.0, 0.0])
        self.assertEqual(new_storm.uv_lower, [0.0, 0.0])
        self.assertEqual(new_storm.upper_alt, 0)
        self.assertEqual(new_storm.lower_alt, 0)
        self.assertEqual(new_storm.storm_u, 0.0)
        self.assertEqual(new_storm.storm_v, 0.0)
        self.assert_page_returned(result)


if __name__ == "__main__":
    unittest.main(exit=False, verbosity=2)

import unittest


class ReconstructionTests(unittest.TestCase):
    def setUp(self):
        try:
            import v21_reconstruction
        except ModuleNotFoundError:
            self.fail("The v21 reconstruction module is missing")
        self.model = v21_reconstruction

    def test_linear_fit_reconstructs_brine_operating_points(self):
        for voltage, reported_current in ((12.0, 2.30), (19.0, 3.06), (20.6, 3.19)):
            with self.subTest(voltage=voltage):
                current = self.model.solve_current_a(voltage)
                self.assertAlmostEqual(current, reported_current, delta=0.01)
                modeled_voltage, _ = self.model.cell_voltage_and_resistance(current)
                self.assertAlmostEqual(modeled_voltage, voltage, places=8)

    def test_resistance_increases_with_current_in_the_inherited_fit(self):
        voltage_12, resistance_12 = self.model.cell_voltage_and_resistance(2.30)
        voltage_19, resistance_19 = self.model.cell_voltage_and_resistance(3.06)
        self.assertAlmostEqual(voltage_12, 12.003, places=3)
        self.assertAlmostEqual(voltage_19, 19.033, places=3)
        self.assertAlmostEqual(resistance_12, 4.1013, places=4)
        self.assertAlmostEqual(resistance_19, 5.3802, places=4)

    def test_alternative_mixture_law_has_higher_resistance_and_lower_current(self):
        _, resistance = self.model.cell_voltage_and_resistance(3.06, exponent=1.5)
        self.assertAlmostEqual(resistance, 9.2920, delta=0.002)
        self.assertLess(self.model.solve_current_a(19.0, exponent=1.5), 3.06)

    def test_force_pressure_current_density_and_joule_heat(self):
        point = self.model.evaluate(3.06)
        self.assertAlmostEqual(point.force_n, 0.0591192, places=7)
        self.assertAlmostEqual(point.ideal_shutoff_pressure_pa, 105.57, places=2)
        self.assertAlmostEqual(point.current_density_a_cm2, 0.18214, places=5)
        self.assertAlmostEqual(point.joule_heat_w, 50.3781, places=4)

    def test_model_threshold_and_invalid_calculation_inputs(self):
        self.assertEqual(self.model.solve_current_a(0.0), 0.0)
        self.assertEqual(self.model.solve_current_a(2.57), 0.0)
        with self.assertRaises(ValueError):
            self.model.solve_current_a(-0.1)
        with self.assertRaises(ValueError):
            self.model.cell_voltage_and_resistance(-0.1)
        with self.assertRaises(ValueError):
            self.model.cell_voltage_and_resistance(1.0, exponent=0.0)


if __name__ == "__main__":
    unittest.main()

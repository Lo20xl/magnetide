import re
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def run_model(filename):
    return subprocess.run(
        [sys.executable, "-B", str(ROOT / "model" / filename)],
        check=True,
        capture_output=True,
        text=True,
    ).stdout


class ModelCliTests(unittest.TestCase):
    def test_bruggeman_flow_per_watt_uses_the_bruggeman_cell_power(self):
        output = run_model("magnetide_predict.py")
        row = re.search(
            r"Bruggeman .* rail current=\s*([\d.]+) A .* Q=\s*([\d.]+) ml/s .* Q/W=\s*([\d.]+)",
            output,
        )
        self.assertIsNotNone(row)
        current, flow, printed_flow_per_watt = map(float, row.groups())
        self.assertAlmostEqual(printed_flow_per_watt, flow / (12.0 * current), delta=0.015)

    def test_geometry_sweep_identifies_total_cost_and_ineligible_baseline(self):
        output = run_model("magnetide_sweep_geom2.py")
        self.assertIn("magnet budget Rp350k", output)
        self.assertIn("magnets + plates", output)
        self.assertIn("Baseline rejected: 16 mm width is not tileable", output)


if __name__ == "__main__":
    unittest.main()

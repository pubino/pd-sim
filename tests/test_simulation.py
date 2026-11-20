import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from web.simulation import create
from web.truss import PRESETS

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "pd_animate"


class SimplexTest(unittest.TestCase):
    def test_every_java_pivot_and_render_on_all_trusses(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            subprocess.run(
                [
                    "javac",
                    "--release",
                    "25",
                    "-d",
                    directory,
                    *sorted((ROOT / "myutil").glob("*.java")),
                    ROOT / PACKAGE / "Simplex.java",
                    ROOT / "tests/SimplexReference.java",
                ],
                check=True,
                timeout=45,
            )
            cases = [
                *((preset, 42) for preset in PRESETS),
                ("house", 524),
                ("bridge3", 524),
            ]
            for preset, seed in cases:
                with self.subTest(preset=preset, seed=seed):
                    data = (ROOT / PACKAGE / f"{preset}.data").read_text()
                    model = create(str(seed), data)
                    result = subprocess.check_output(
                        [
                            "java",
                            "--add-opens",
                            "java.base/java.lang=ALL-UNNAMED",
                            "-Djava.awt.headless=true",
                            "-cp",
                            directory + os.pathsep + str(ROOT),
                            f"{PACKAGE}.SimplexReference",
                            preset,
                            str(seed),
                        ],
                        text=True,
                        timeout=70,
                    )
                    previous = -1
                    for line in result.splitlines():
                        if line.startswith("BASIS,"):
                            _, number, refactored, *basic = line.split(",")
                            model.advance(1)
                            self.assertEqual(model.iteration, int(number))
                            self.assertEqual(model.phase, "Perturbation")
                            self.assertEqual(model.basic, list(map(int, basic)))
                            self.assertEqual(
                                model.last_refactored, refactored == "true"
                            )
                        elif line.startswith("FRAME,"):
                            _, number, weight, metric, *forces = line.split(",")
                            iteration = int(number)
                            if iteration == previous:
                                model.advance(1)
                                self.assertEqual(model.phase, "Optimal")
                            else:
                                self.assertEqual(model.weight, float(weight))
                            self.assertEqual(model.iteration, iteration)
                            self.assertEqual(model.display, list(map(float, forces)))
                            self.assertEqual(model.metric, float(metric))
                            previous = iteration
                        elif line.startswith("FINAL,"):
                            self.assertEqual(model.weight, float(line.split(",")[1]))
                    self.assertTrue(model.done)
                    self.assertGreater(model.iteration, 1)
                    self.assertLess(model.frame()[3], 1e-6)

    def test_seed_data_and_batch_validation(self) -> None:
        data = (ROOT / PACKAGE / "house.data").read_text()
        for seed in ("-1", "true", "1.5", "4294967296"):
            with self.subTest(seed=seed), self.assertRaisesRegex(ValueError, "seed"):
                create(seed, data)
        with self.assertRaisesRegex(ValueError, "structure"):
            create("42", data + " 2")
        model = create("42", data)
        with self.assertRaisesRegex(ValueError, "pivots"):
            model.advance(401)
        self.assertEqual(model.iteration, 0)
        for _ in range(80):
            model.advance(1)
            if model.done:
                break
        self.assertEqual(model.phase, "Optimal")
        self.assertAlmostEqual(model.weight, 5.0)

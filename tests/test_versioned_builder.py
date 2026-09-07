from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
BUILDER = ROOT / "scripts" / "build_site.py"


class VersionedBuilderTests(unittest.TestCase):
    def test_clean_checkout_builds_without_existing_output(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            checkout = Path(temp_dir) / "renamed-project"
            shutil.copytree(ROOT / "scripts", checkout / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
            shutil.copytree(ROOT / "sources", checkout / "sources")
            environment = {key: value for key, value in os.environ.items()
                           if key not in ("TPC_EIA_SOURCE_DIR", "TPC_EIA_OUT_DIR", "TPC_EIA_AUX_OUT_DIR")}
            result = subprocess.run([sys.executable, str(checkout / "scripts/build_site.py")],
                                    cwd=temp_dir, env=environment, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            for name in ("index.html", "hsingta/index.html", "tunghsiao/index.html"):
                self.assertEqual((checkout / name).read_bytes(), (ROOT / name).read_bytes())

    def test_missing_legacy_sources_are_reported_before_writing(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "site"
            environment = {**os.environ, "TPC_EIA_SOURCE_DIR": temp_dir,
                           "TPC_EIA_OUT_DIR": str(output)}
            result = subprocess.run([sys.executable, str(BUILDER)], env=environment,
                                    capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            for name in ("台中", "協和", "大林", "興達", "通霄"):
                self.assertIn(name, result.stderr)
            self.assertFalse(output.exists())

    def test_versioned_builder_reproduces_committed_site(self):
        self.assertTrue(BUILDER.is_file(), "專案內缺少可版本控管的建置器")

        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            output_dir = temp / "site"
            auxiliary_dir = temp / "source-pages"
            environment = os.environ.copy()
            environment.pop("TPC_EIA_SOURCE_DIR", None)
            environment.update(
                {
                    "TPC_EIA_OUT_DIR": str(output_dir),
                    "TPC_EIA_AUX_OUT_DIR": str(auxiliary_dir),
                }
            )

            subprocess.run(
                [sys.executable, str(BUILDER)],
                check=True,
                cwd=ROOT,
                env=environment,
                capture_output=True,
                text=True,
            )

            for relative_path in (
                Path("index.html"),
                Path("hsingta/index.html"),
                Path("tunghsiao/index.html"),
            ):
                with self.subTest(relative_path=relative_path):
                    self.assertEqual(
                        (output_dir / relative_path).read_bytes(),
                        (ROOT / relative_path).read_bytes(),
                    )


if __name__ == "__main__":
    unittest.main()

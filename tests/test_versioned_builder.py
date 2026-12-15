from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SOURCE_ROOT = ROOT.parent
BUILDER = ROOT / "scripts" / "build_site.py"


class VersionedBuilderTests(unittest.TestCase):
    def test_versioned_builder_reproduces_committed_site(self):
        self.assertTrue(BUILDER.is_file(), "專案內缺少可版本控管的建置器")

        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            output_dir = temp / "site"
            auxiliary_dir = temp / "source-pages"
            environment = os.environ.copy()
            environment.update(
                {
                    "TPC_EIA_SOURCE_DIR": str(SOURCE_ROOT),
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
                Path("hsingta2/index.html"),
                Path("tunghsiao/index.html"),
            ):
                with self.subTest(relative_path=relative_path):
                    self.assertEqual(
                        (output_dir / relative_path).read_bytes(),
                        (ROOT / relative_path).read_bytes(),
                    )


if __name__ == "__main__":
    unittest.main()

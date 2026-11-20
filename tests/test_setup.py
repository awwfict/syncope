import importlib.util
import unittest
from pathlib import Path


SETUP_PATH = Path(__file__).resolve().parents[1] / "src" / "syncope" / "setup.py"
SPEC = importlib.util.spec_from_file_location("syncope_setup_under_test", SETUP_PATH)

if SPEC is None or SPEC.loader is None:
    raise RuntimeError("Could not load src/syncope/setup.py")

setup = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(setup)


class SyntaxTransformerTests(unittest.TestCase):
    def test_assign_statement_is_transformed(self):
        source = "assign caller on router"
        self.assertEqual(setup.apply(source), "assign(caller, router)")

    def test_sign_statement_is_transformed(self):
        source = "sign at target"
        self.assertEqual(setup.apply(source), "sign(target)")

    def test_trailing_comment_is_preserved(self):
        source = "assign caller on router  # route this call"
        self.assertEqual(
            setup.apply(source),
            "assign(caller, router)  # route this call",
        )

    def test_unrelated_python_code_is_unchanged(self):
        source = "value = caller + router\n"
        self.assertEqual(setup.apply(source), source)


if __name__ == "__main__":
    unittest.main()

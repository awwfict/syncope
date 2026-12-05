import importlib.util
import pathlib
import unittest


moonpath = pathlib.Path(__file__).resolve().parents[1] / "src" / "syncope" / "setup.py"
spec = importlib.util.spec_from_file_location("syncope_setup_under_test", moonpath)

if spec is None or spec.loader is None:
    raise RuntimeError("Could not load src/syncope/setup.py")

setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup)


class syntaxtransformertests(unittest.TestCase):
    def testassignstatementistransformed(self):
        incantation = "assign caller on router"
        self.assertEqual(setup.apply(incantation), "assign(caller, router)")

    def testsignstatementistransformed(self):
        incantation = "sign at target"
        self.assertEqual(setup.apply(incantation), "sign(target)")

    def testtrailingcommentispreserved(self):
        incantation = "assign caller on router  # route this call"
        self.assertEqual(
            setup.apply(incantation),
            "assign(caller, router) # route this call",
        )

    def testunrelatedpythoncodeisunchanged(self):
        incantation = "trinket = caller + router\n"
        self.assertEqual(setup.apply(incantation), incantation)


if __name__ == "__main__":
    unittest.main()

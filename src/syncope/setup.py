import importlib.abc
import importlib.util
import re
import sys

#  ⠁⠂⠄⠄⠂⠁୨ৎ ⠁⠂⠄⠄⠂⠁
seepython = re.compile(
    r"^(?P<indent>[ \t]*)assign[ \t]+"
    r"(?P<caller>[A-Za-z_]\w*)[ \t]+on[ \t]+"
    r"(?P<target>[A-Za-z_]\w*)[ \t]*(?P<tail>\#.*)?$",
    re.MULTILINE,
)
seesign = re.compile(
    r"^(?P<indent>[ \t]*)sign(?:[ \t]+at)?[ \t]+"
    r"(?P<target>[A-Za-z_]\w*)[ \t]*(?P<tail>\#.*)?$",
    re.MULTILINE,
)


def rename(match: re.Match) -> str:
    indent, caller, target, tail = match.groups()
    return f"{indent}assign({caller}, {target}){(' ' + tail) if tail else ''}"


def rename_sign(match: re.Match) -> str:
    indent, target, tail = match.groups()
    return f"{indent}sign({target}){(' ' + tail) if tail else ''}"


def apply(source: str) -> str:
    source = seepython.sub(rename, source)
    return seesign.sub(rename_sign, source)


#  ⠁⠂⠄⠄⠂⠁ ୨ৎ ⠁⠂⠄⠄⠂⠁
class SyncLoader(importlib.abc.Loader):
    def __init__(self, fullname, path):
        self.fullname = fullname
        self.path = path

    def create_module(self, spec):
        return None

    def exec_module(self, module):
        with open(self.path, "r", encoding="utf-8") as source_file:
            source = source_file.read()
        transformed = apply(source)
        code = compile(transformed, self.path, "exec")
        exec(code, module.__dict__)


class SyncopeFinder(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path, target=None):
        if fullname == "syncope" or fullname.startswith("syncope."):
            return None

        spec = importlib.util.PathFinder.find_spec(fullname, path, target)
        if spec and spec.origin and spec.origin.endswith(".py"):
            spec.loader = SyncLoader(fullname, spec.origin)
            return spec
        return None


def activate():
    if not any(isinstance(finder, SyncopeFinder) for finder in sys.meta_path):
        sys.meta_path.insert(0, SyncopeFinder())

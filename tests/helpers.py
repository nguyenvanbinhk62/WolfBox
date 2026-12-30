import importlib.machinery
import importlib.util
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def load_core():
    """Load the .pyw app with an isolated data folder so tests never touch real machines."""
    if 'app_core' in sys.modules:
        return sys.modules['app_core']
    home = tempfile.mkdtemp(prefix='app-tests-')
    os.environ.update(HOME=home, USERPROFILE=home, LOCALAPPDATA=home)
    source = next(ROOT.glob('*.pyw'))
    loader = importlib.machinery.SourceFileLoader('app_core', str(source))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader('app_core', loader))
    sys.modules['app_core'] = module
    loader.exec_module(module)
    module.DATA.mkdir(parents=True, exist_ok=True)
    return module

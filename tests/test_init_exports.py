import importlib


def test_init_has_version() -> None:
    if 'portmap':
        mod = importlib.import_module('portmap')
        assert hasattr(mod, '__version__')

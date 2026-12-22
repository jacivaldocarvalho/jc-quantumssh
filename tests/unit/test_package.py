from importlib.metadata import metadata

import jc_quantumssh


def test_installed_package_metadata() -> None:
    package = metadata("jc-quantumssh")

    assert jc_quantumssh.__name__ == "jc_quantumssh"
    assert package["Requires-Python"] == ">=3.12"
    assert package["License-Expression"] == "Apache-2.0"

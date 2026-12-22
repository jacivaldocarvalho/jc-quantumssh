from importlib.metadata import distribution

import jc_quantumssh


def test_installed_package_metadata() -> None:
    installed = distribution("jc-quantumssh")
    package = installed.metadata

    assert jc_quantumssh.__name__ == "jc_quantumssh"
    assert package["Requires-Python"] == ">=3.12"
    assert package["License-Expression"] == "MIT"
    scripts = installed.entry_points.select(group="console_scripts", name="qssh")
    assert [entry.value for entry in scripts] == ["jc_quantumssh.cli.app:main"]

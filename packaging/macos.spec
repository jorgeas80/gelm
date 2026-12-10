from pathlib import Path
import tomllib

from packaging.version import Version
from PyInstaller.utils.hooks import collect_data_files

root = Path(SPECPATH).parent
with (root / "pyproject.toml").open("rb") as source:
    version = Version(tomllib.load(source)["project"]["version"])

app = Analysis(
    [str(root / "packaging" / "desktop_launcher.py")],
    pathex=[str(root)],
    datas=collect_data_files("gelm"),
)
program = EXE(
    PYZ(app.pure), app.scripts, [], exclude_binaries=True, name="GELM", console=False,
)
files = COLLECT(program, app.binaries, app.datas, name="GELM")
bundle = BUNDLE(
    files,
    name="GELM.app",
    icon=str(root / "packaging" / "gelm.icns"),
    bundle_identifier="com.jorgeas80.gelm",
    version=version.base_version,
    info_plist={"CFBundleVersion": str(version.pre[1]) if version.pre else version.base_version},
)

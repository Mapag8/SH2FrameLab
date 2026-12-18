"""Genera ZIP con nombres relativos, fecha fija y sin datos del equipo."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

root = Path(__file__).resolve().parents[1]
runtime = ("SH2FrameLab/enabled.txt", "SH2FrameLab/Scripts/main.lua", "shared/ModMenu/ModMenu.lua", "shared/ModMenu/LICENSE.txt")
source = runtime + (
    ".gitattributes", ".gitignore", "README.md",
    "benchmarks/frames.csv", "benchmarks/blocks.csv", "benchmarks/shaders.csv",
    "benchmarks/fps.svg", "docs/mediciones.md", "docs/shaders.md", "docs/ue5.md",
    "tests/simulate.lua", "tools/build_shaders.py", "tools/package.py", "tools/verify.py",
)
dest = root / "dist"
dest.mkdir(exist_ok=True)
for label, files, prefix in (("mod", runtime, ""), ("source", source, "SH2FrameLab/")):
    output = dest / f"SH2FrameLab-{label}.zip"
    with ZipFile(output, "w") as archive:
        for name in sorted(files):
            path = root / name
            if path.resolve() != path or not path.is_file():
                raise ValueError(name)
            data = path.read_bytes()
            data.decode("utf-8")
            entry = ZipInfo(prefix + name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data, compress_type=ZIP_DEFLATED)
    with ZipFile(output) as archive:
        if archive.testzip() or archive.namelist() != sorted(prefix + f for f in files):
            raise ValueError(label)
    print(output.name, len(files))

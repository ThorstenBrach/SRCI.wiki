"""Compile the C++ examples of the wiki against the headers of the C++ client (Windows, Visual Studio 2022).

    python _build/check_cpp.py --client ../SRCI_CLIENT_CPP          # folder with include/srci

Takes every ```cpp block of _src, puts it into a function of its own and lets the compiler check the
syntax and the types (cl /Zs, nothing is linked or executed). Blocks with a main() or with definitions
of functions are compiled as they are, each in a namespace. Names that an example takes from the
application (taught positions, prepared motion blocks) are declared in CONTEXT.
A block can be left out with the comment <!-- cpp: no check --> in the line above it.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PRELUDE = """
#include <chrono>
#include <cmath>
#include <cstdio>
#include <ctime>
#include <functional>
#include <iostream>
#include <memory>
#include <string>
#include <thread>
#include <vector>
#include "srci/api.hpp"
#include "srci/fb.hpp"
#include "srci/functions/Convert/TO_STRING/ALARM_MESSAGE_TO_STRING.hpp"
#include "srci/functions/Convert/TO_STRING/ABORTING_MODE_TO_STRING.hpp"
#include "srci/functions/Convert/TO_STRING/SEVERITY_TO_STRING.hpp"
#include "srci/functions/Convert/TO_STRING/BLENDING_MODE_TO_STRING.hpp"
using namespace srci;
"""

# declarations of the application, used by an example without declaring them
CARTESIAN = (
    "taught target pick place middle end centre next_pos place_pos pick_pos glue_end tray_corner left_pos "
    "below_surface p0 p1 p2 corner1 corner2"
).split()
JOINT = "joints home_joints measure_pose".split()
CONTEXT = {name: f"extern RobotCartesianPosition {name};" for name in CARTESIAN}
CONTEXT |= {name: f"extern RobotJointPosition {name};" for name in JOINT}
CONTEXT |= {name: f"extern MC_MoveLinearAbsoluteFB& {name};" for name in
            "search_motion pass_sensor path_motion search lift move move_to_station move_on move_to_pick move_away".split()}  # fmt: skip
CONTEXT |= {
    "client": "extern SrciClient& client;",
    "transport": "extern TcpTransport& transport;",
    "probe": "extern MC_MeasuringInputFB& probe;",
    "points": "extern std::vector<RobotCartesianPosition> points;",
    "first_points": "extern std::vector<RobotCartesianPosition> first_points;",
    "targets": "extern std::vector<RobotCartesianPosition> targets;",
    "positions": "extern std::vector<RobotJointPosition> positions;",
    "corrections": "extern std::vector<REAL> corrections;",
    "log_id": "extern INT log_id;",
    "my_parameter": "extern UINT my_parameter;",
    "my_parameter_id": "extern UINT my_parameter_id;",
    "password": "extern const char* password;",
}
# the same name with another type on single pages
PAGE_CONTEXT = {
    "MC_CalculateToolFB": {"taught": "extern std::vector<RobotCartesianPosition> taught;"},
    "MC_SearchHardStopJFB": {"target": "extern RobotJointPosition target;"},
}


def blocks(path: Path) -> list[tuple[int, str]]:
    found = []
    lines = path.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        if lines[i].strip() == "```cpp":
            indent = len(lines[i]) - len(lines[i].lstrip())
            skip = i > 0 and "cpp: no check" in lines[i - 1]
            start = i + 1
            i = start
            while lines[i].strip() != "```":
                i += 1
            if not skip:
                found.append((start + 1, "\n".join(line[indent:] for line in lines[start:i])))
        i += 1
    return found


def wrap(no: int, page: str, path: Path, line: int, code: str) -> str:
    """One example as function, or as namespace if it defines functions or classes itself."""
    names = CONTEXT | PAGE_CONTEXT.get(page, {})
    body = re.sub(r"^#include.*$|^using namespace srci;$", "", code, flags=re.M)
    plain = re.sub(r"//.*", "", body)
    definitions = re.search(r"^(int main\(|class |struct |(?:static )?[\w:<>&]+ \w+\([^;=]*\) \{)", plain, re.M)
    marker = f'#line {line} "{path.as_posix()}"\n'
    declared = {m for m in names if re.search(rf"(?:[\w>]&?|\*) {m}(?:;|\(|\{{| = | :)", plain) and not re.search(rf"return {m}", plain)}
    context = "\n".join(names[n] for n in names if n not in declared and re.search(rf"(?<![\w.]){n}\b", plain))
    if definitions:
        return f"namespace example_{no} {{\n{context}\n{marker}{body}\n}}\n"
    return f"namespace example_{no} {{\n{context}\nvoid run() {{\n{marker}{body}\n}}\n}}\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--client", type=Path, required=True, help="folder of SRCI_CLIENT_CPP")
    args = ap.parse_args()
    source = [PRELUDE]
    count = 0
    for path in sorted((ROOT / "_src").rglob("*.md.tpl")):
        for line, code in blocks(path):
            count += 1
            source.append(wrap(count, path.name.removesuffix(".md.tpl"), path, line, code))
    vswhere = Path("C:/Program Files (x86)/Microsoft Visual Studio/Installer/vswhere.exe")
    vs = subprocess.run([str(vswhere), "-latest", "-property", "installationPath"], capture_output=True, text=True).stdout.strip()
    with tempfile.TemporaryDirectory() as tmp:
        cpp = Path(tmp) / "examples.cpp"
        cpp.write_text("\n".join(source), encoding="utf-8")
        bat = Path(tmp) / "run.bat"
        bat.write_text(
            f'@call "{vs}\\VC\\Auxiliary\\Build\\vcvars64.bat" >nul\n'
            f'@cl /nologo /std:c++17 /utf-8 /permissive- /EHsc /W3 /wd4101 /wd4189 /Zs /I "{(args.client / "include").resolve()}" "{cpp}"\n',
            encoding="utf-8",
        )
        result = subprocess.run(["cmd", "/c", str(bat)], capture_output=True, text=True, errors="replace")
    output = [line for line in result.stdout.splitlines() if re.search(r"error|warning", line)]
    print("\n".join(output))
    print(f"{count} C++ examples, {len(output)} messages")
    return 1 if output or result.returncode else 0


if __name__ == "__main__":
    sys.exit(main())

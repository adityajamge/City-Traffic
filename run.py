"""Build the road network and open the animation in sumo-gui."""
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def find_tool(name):
    """Find a SUMO program: pip package, then SUMO_HOME, then PATH."""
    homes = []
    try:
        import sumo  # installed by: pip install -r requirements.txt
        homes.append(sumo.SUMO_HOME)
    except ImportError:
        pass
    if os.environ.get("SUMO_HOME"):
        homes.append(os.environ["SUMO_HOME"])

    for home in homes:
        found = shutil.which(name, path=os.path.join(home, "bin"))
        if found:
            os.environ["SUMO_HOME"] = home
            return found

    found = shutil.which(name)
    if found:
        return found
    sys.exit(f"Cannot find '{name}'. Run: python -m pip install -r requirements.txt")


def build_network():
    subprocess.run(
        [
            find_tool("netconvert"),
            "--node-files", "city.nod.xml",
            "--edge-files", "city.edg.xml",
            "--lefthand",
            "--offset.disable-normalization",
            "--output-file", "city.net.xml",
        ],
        cwd=HERE,
        check=True,
    )


def main():
    build_network()
    command = [find_tool("sumo-gui"), "-c", "city.sumocfg", "--start", *sys.argv[1:]]
    sys.exit(subprocess.run(command, cwd=HERE).returncode)


if __name__ == "__main__":
    main()

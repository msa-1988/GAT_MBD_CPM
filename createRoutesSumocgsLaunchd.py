import argparse
import glob
import itertools
import os
import random
import subprocess
from datetime import datetime
from pathlib import Path

print("Running file:", __file__)

# ================= CONFIGURATION =================
ROOT_DIR = Path(__file__).resolve().parent
VEINS_DIR = ROOT_DIR / "examples" / "scenario_vehs_peds"
NET_FILE = VEINS_DIR / "osm.net.xml"

SUMO_HOME = os.environ.get("SUMO_HOME")
if not SUMO_HOME:
    raise EnvironmentError(
        "SUMO_HOME is not set. Export SUMO_HOME to your SUMO installation "
        "directory before running this script."
    )

SUMO_HOME = Path(SUMO_HOME).expanduser().resolve()
DUAROUTER = SUMO_HOME / "bin" / "duarouter"
RANDOM_TRIPS = SUMO_HOME / "tools" / "randomTrips.py"

# =================================================


def clean_generated_files():
    patterns = [
        "route*.rou.xml",
        "route*.rou.alt.xml",
        "pedestrian*.rou.xml",
        "pedestrian*.rou.alt.xml",
        "osm*.sumocfg",
        "scenario*.launchd.xml",
        "veh*.trips.xml"
    ]

    print("\nCleaning previously generated files...")

    for pattern in patterns:
        files = glob.glob(str(VEINS_DIR / pattern))
        for file_path in files:
            try:
                os.remove(file_path)
                print(f"Removed: {os.path.basename(file_path)}")
            except Exception as e:
                print(f"Failed to remove {file_path}: {e}")

    print("Cleanup completed.\n")

def generate_files(iteration, veh_period, ped_period):

    seed = random.randint(1, 100000)
    veh_period = veh_period
    ped_period = ped_period
    

    veh_trips = VEINS_DIR / f"veh{iteration}.trips.xml"
    veh_route = VEINS_DIR / f"route{iteration}.rou.xml"
    ped_route = VEINS_DIR / f"pedestrian{iteration}.rou.xml"

    env = os.environ.copy()
    env["SUMO_HOME"] = str(SUMO_HOME)
    env["PATH"] = str(SUMO_HOME / "bin") + ":" + env["PATH"]

    print(f"\n=== Iteration {iteration} ===")
    print(f"Vehicle period: {veh_period}")

    # 1️⃣ Generate vehicle trips
    subprocess.run([
        "python3", RANDOM_TRIPS,
        "-n", NET_FILE,
        "-o", veh_trips,
        "--seed", str(seed),
        "-p", str(veh_period),
        "-e", "3600"
    ], check=True, env=env)

    # 2️⃣ Route vehicles
    subprocess.run([
        str(DUAROUTER),
        "-n", NET_FILE,
        "-r", veh_trips,
        "-o", veh_route,
        "--ignore-errors"
    ], check=True, env=env)

    # 3️⃣ Generate pedestrians (separate file)
    subprocess.run([
        "python3", RANDOM_TRIPS,
        "-n", NET_FILE,
        "-e", "3600",
        "-p", str(ped_period),
        "--pedestrians",
        "--max-distance", "500",
        "-o", ped_route
    ], check=True, env=env)

    print(f"Created vehicle file: {veh_route}")
    print(f"Created pedestrian file: {ped_route}")

def generate_config_files(iteration):

    sumocfg_file = VEINS_DIR / f"osm{iteration}.sumocfg"
    launchd_file = VEINS_DIR / f"scenario{iteration}.launchd.xml"

    route_file = f"route{iteration}.rou.xml"
    ped_file = f"pedestrian{iteration}.rou.xml"

    # ---------- SUMOCFG ----------
    sumocfg_content = f"""<?xml version="1.0" encoding="UTF-8"?>

<!-- auto-generated -->

<configuration xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
    xsi:noNamespaceSchemaLocation="http://sumo.dlr.de/xsd/sumoConfiguration.xsd">

    <input>
        <net-file value="osm.net.xml"/>
        <route-files value="{route_file},{ped_file}"/>
        <additional-files value="parking2.xml"/>
    </input>

    <processing>
        <ignore-route-errors value="true"/>
    </processing>

    <routing>
        <device.rerouting.adaptation-steps value="180"/>
    </routing>

    <report>
        <verbose value="true"/>
        <duration-log.statistics value="true"/>
        <no-step-log value="true"/>
    </report>

    <gui_only>
        <gui-settings-file value="osm.view.xml"/>
    </gui_only>

    <time>
        <step-length value="0.04"/>
    </time>

</configuration>
"""

    with open(sumocfg_file, "w", encoding="utf-8") as f:
        f.write(sumocfg_content)

    # ---------- LAUNCHD ----------
    launchd_content = f"""<?xml version="1.0"?>
<!-- auto-generated -->
<launch>
    <copy file="osm.net.xml"/>
    <copy file="{route_file}"/>
    <copy file="{ped_file}"/>
    <copy file="osm_bbox.osm.xml"/>
    <copy file="osm.poly.xml"/>
    <copy file="parking2.xml"/>
    <copy file="osm.polycfg"/>
    <copy file="osm.view.xml"/>
    <copy file="osm{iteration}.sumocfg" type="config"/>
</launch>
"""

    with open(launchd_file, "w", encoding="utf-8") as f:
        f.write(launchd_content)

    print(f"Created {sumocfg_file}")
    print(f"Created {launchd_file}")


if __name__ == "__main__":
    clean_generated_files()

    # -----------------------------
    # Argument Parsing
    # -----------------------------
    parser = argparse.ArgumentParser(description="Generate SUMO scenarios.")

    parser.add_argument(
        "--veh_period",
        type=float,
        nargs="+",
        required=True,
        help="Vehicle insertion period(s), e.g. --veh_period 3.5 1.8 0.9",
    )

    parser.add_argument(
        "--ped_period",
        type=float,
        nargs="+",
        required=True,
        help="Pedestrian insertion period(s), e.g. --ped_period 12 6",
    )

    args = parser.parse_args()

    veh_periods = args.veh_period
    ped_periods = args.ped_period

    # -----------------------------
    # Fixed Seed for Reproducibility
    # -----------------------------
    DEFAULT_SEED = 42
    random.seed(DEFAULT_SEED)

    # -----------------------------
    # Metadata File Setup
    # -----------------------------
    metadata_file = ROOT_DIR / "scenario_metadata.txt"

    with open(metadata_file, "a", encoding="utf-8") as f:
        f.write("\n")
        f.write("=================================================\n")
        f.write(f"Generation Timestamp : {datetime.now()}\n")
        f.write(f"Global Seed          : {DEFAULT_SEED}\n")
        f.write("=================================================\n\n")

    # -----------------------------
    # Generate Scenario Combinations
    # -----------------------------
    scenario_id = 0

    for veh_p, ped_p in itertools.product(veh_periods, ped_periods):
        generate_files(scenario_id, veh_p, ped_p)
        generate_config_files(scenario_id)

        scenario_id += 1

        scenario_name = f"scenario_v{veh_p}_p{ped_p}_seed{DEFAULT_SEED}"

        # Print to terminal
        print("========================================")
        print(f"Scenario Name : {scenario_name}")
        print(f"veh_period    : {veh_p} s")
        print(f"ped_period    : {ped_p} s")
        print(f"seed          : {DEFAULT_SEED}")
        print("========================================\n")

        # Log to file
        with open(metadata_file, "a", encoding="utf-8") as f:
            f.write(f"Scenario ID        : {scenario_id}\n")
            f.write(f"Scenario Name      : {scenario_name}\n")
            f.write(f"veh_period         : {veh_p}\n")
            f.write(f"ped_period         : {ped_p}\n")
            f.write(f"seed               : {DEFAULT_SEED}\n")
            f.write("-------------------------------------------------\n")

        # -----------------------------
        # Call your route generation here
        
        
        # -----------------------------
    
    print(f"Total number of route scnearios  : {scenario_id}")

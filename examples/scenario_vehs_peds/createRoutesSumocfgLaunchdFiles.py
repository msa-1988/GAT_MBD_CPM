import os
import subprocess
from pathlib import Path
import xml.etree.ElementTree as ET
from datetime import datetime

# =========================
# USER PARAMETERS
# =========================
N = 5
NET_FILE = "osm.net.xml"
ADDITIONAL_FILE = "parking2.xml"
VIEW_FILE = "osm.view.xml"
BBOX_FILE = "osm_bbox.osm.xml"
POLY_FILE = "osm.poly.xml"
POLYCFG_FILE = "osm.polycfg"
SIMULATION_TIME = 600
STEP_LENGTH = 0.04

SUMO_HOME = os.environ.get("SUMO_HOME")
if SUMO_HOME is None:
    raise EnvironmentError("SUMO_HOME not set.")

randomTrips = os.path.join(SUMO_HOME, "tools", "randomTrips.py")

BASE_DIR = Path(".")

for i in range(N):

    print(f"\n=== Generating scenario {i} ===")

    veh_file = BASE_DIR / f"veh{i}.rou.xml"
    ped_file = BASE_DIR / f"ped{i}.rou.xml"
    merged_file = BASE_DIR / f"route{i}.rou.xml"
    sumocfg_file = BASE_DIR / f"osm{i}.sumocfg"
    launch_file = BASE_DIR / f"Scenario{i}.launchd.xml"

    seed_vehicle = 1000 + i
    seed_ped = 5000 + i

    # ---------------------------------
    # VEHICLE ROUTES
    # ---------------------------------
    cmd_vehicle = [
        "python3", randomTrips,
        "-n", NET_FILE,
        "-r", str(veh_file),
        "--seed", str(seed_vehicle),
        "--end", str(SIMULATION_TIME),
        "--period", "2",
        "--validate"
    ]
    subprocess.run(cmd_vehicle, check=True)

    # ---------------------------------
    # PEDESTRIAN ROUTES
    # ---------------------------------
    cmd_ped = [
        "python3", randomTrips,
        "-n", NET_FILE,
        "-r", str(ped_file),
        "--seed", str(seed_ped),
        "--end", str(SIMULATION_TIME),
        "--period", "5",
        "--pedestrians",
        "--validate"
    ]
    subprocess.run(cmd_ped, check=True)

    # ---------------------------------
    # MERGE FILES
    # ---------------------------------
    veh_tree = ET.parse(veh_file)
    ped_tree = ET.parse(ped_file)

    veh_root = veh_tree.getroot()
    ped_root = ped_tree.getroot()

    for element in ped_root:
        veh_root.append(element)

    veh_tree.write(merged_file, encoding="utf-8", xml_declaration=True)

    # ---------------------------------
    # SUMOCFG
    # ---------------------------------
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(sumocfg_file, "w") as f:
        f.write(f'''<?xml version="1.0" encoding="UTF-8"?>

<configuration xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
               xsi:noNamespaceSchemaLocation="http://sumo.dlr.de/xsd/sumoConfiguration.xsd">

    <input>
        <net-file value="{NET_FILE}"/>
        <route-files value="{merged_file.name}"/>
        <additional-files value="{ADDITIONAL_FILE}"/>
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
        <gui-settings-file value="{VIEW_FILE}"/>
    </gui_only>

    <time>
        <step-length value="{STEP_LENGTH}"/>
    </time>

</configuration>
''')

    # ---------------------------------
    # LAUNCHD
    # ---------------------------------
    with open(launch_file, "w") as f:
        f.write(f'''<?xml version="1.0"?>
<launch>
    <copy file="{NET_FILE}"/>
    <copy file="{merged_file.name}"/>
    <copy file="{BBOX_FILE}"/>
    <copy file="{POLY_FILE}"/>
    <copy file="{ADDITIONAL_FILE}"/>
    <copy file="{POLYCFG_FILE}"/>
    <copy file="{VIEW_FILE}"/>
    <copy file="{sumocfg_file.name}" type="config"/>
</launch>
''')

    print(f"Scenario {i} generated successfully.")

print("\nAll scenarios generated.")

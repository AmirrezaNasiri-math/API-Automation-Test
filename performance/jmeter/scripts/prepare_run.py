"""Copy the saved GUI plan and record the actual settings used for this run."""

import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def prepare_run(plan_path, output, arguments):
    plan = ET.parse(plan_path)
    overrides = dict(argument[2:].split("=", 1) for argument in arguments)
    fields = {
        "users": "ThreadGroup.num_threads",
        "ramp": "ThreadGroup.ramp_time",
        "seconds": "ThreadGroup.duration",
    }
    phases = []
    for group in plan.findall(".//ThreadGroup"):
        name = group.get("testname").split(" | ")[-1]
        values = {"name": name}
        for field, property_name in fields.items():
            element = group.find(f"*[@name='{property_name}']")
            value = int(overrides.get(f"phase.{name}.{field}", element.text))
            if value < (0 if field == "ramp" else 1):
                raise ValueError("Invalid phase setting: " + field)
            element.text = str(value)
            values[field] = value
        if values["ramp"] > values["seconds"]:
            raise ValueError("Ramp time must not exceed the phase duration.")
        phases.append(values)

    plan.write(output / "executed-plan.jmx", encoding="UTF-8", xml_declaration=True)
    (output / "run-config.json").write_text(json.dumps({
        "profile": plan_path.stem,
        "phases": phases,
        "overrides": overrides,
    }, indent=2) + "\n")


if __name__ == "__main__":
    plan_path, output, *arguments = sys.argv[1:]
    prepare_run(Path(plan_path), Path(output), arguments)

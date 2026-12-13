#!/usr/bin/env python3
"""Smart Home Simulator - rooms, devices, scenes and energy estimates.

Stdlib only. Run plainly for a demo of scenes and energy usage.
"""
import sys

POWER_WATTS = {"light": 12, "fan": 60, "ac": 1500, "tv": 120,
               "lock": 2, "heater": 1800, "fridge": 150}
TARIFF_PER_KWH = 7.0  # INR, typical residential estimate


class Device:
    def __init__(self, name, kind, room):
        if kind not in POWER_WATTS:
            raise ValueError(f"Unknown device type: {kind}")
        self.name, self.kind, self.room = name, kind, room
        self.on = False
        self.level = 100  # brightness / speed / temperature setting %

    def turn_on(self, level=100):
        self.on = True
        self.level = max(1, min(100, level))

    def turn_off(self):
        self.on = False

    def watts(self):
        return POWER_WATTS[self.kind] * self.level / 100 if self.on else 0

    def status(self):
        state = f"ON ({self.level}%)" if self.on else "OFF"
        return f"{self.room:<12} {self.name:<18} {state:<10} {self.watts():6.0f} W"


class SmartHome:
    def __init__(self):
        self.devices = []

    def add(self, name, kind, room):
        d = Device(name, kind, room)
        self.devices.append(d)
        return d

    def find(self, name):
        for d in self.devices:
            if d.name.lower() == name.lower():
                return d
        raise KeyError(f"No device named '{name}'")

    def room_devices(self, room):
        return [d for d in self.devices if d.room.lower() == room.lower()]

    def all_off(self):
        for d in self.devices:
            d.turn_off()

    def total_watts(self):
        return sum(d.watts() for d in self.devices)

    def energy_estimate(self, hours):
        kwh = self.total_watts() / 1000 * hours
        return {"kwh": round(kwh, 2), "cost_inr": round(kwh * TARIFF_PER_KWH, 2)}

    def apply_scene(self, scene):
        scene = scene.lower()
        self.all_off()
        if scene == "movie":
            self.find("Living TV").turn_on()
            self.find("Living Light").turn_on(20)
            self.find("Living AC").turn_on(70)
        elif scene == "sleep":
            self.find("Bedroom Fan").turn_on(60)
            self.find("Bedroom AC").turn_on(50)
            self.find("Main Lock").turn_on()
        elif scene == "away":
            self.find("Main Lock").turn_on()
            self.find("Kitchen Fridge").turn_on()
        elif scene == "morning":
            self.find("Bedroom Light").turn_on()
            self.find("Kitchen Light").turn_on()
            self.find("Kitchen Fridge").turn_on()
            self.find("Living Fan").turn_on(80)
        elif scene == "party":
            for d in self.devices:
                if d.kind in ("light", "tv", "fan"):
                    d.turn_on()
        else:
            raise ValueError(f"Unknown scene '{scene}'. "
                             "Try: movie, sleep, away, morning, party")
        return scene

    def report(self, title):
        print(f"\n--- {title} ---")
        for d in self.devices:
            print(" ", d.status())
        est = self.energy_estimate(5)
        print(f"  Total now: {self.total_watts():.0f} W | "
              f"5h use = {est['kwh']} kWh (~Rs {est['cost_inr']})")


def build_home():
    home = SmartHome()
    home.add("Living Light", "light", "Living Room")
    home.add("Living Fan", "fan", "Living Room")
    home.add("Living AC", "ac", "Living Room")
    home.add("Living TV", "tv", "Living Room")
    home.add("Bedroom Light", "light", "Bedroom")
    home.add("Bedroom Fan", "fan", "Bedroom")
    home.add("Bedroom AC", "ac", "Bedroom")
    home.add("Kitchen Light", "light", "Kitchen")
    home.add("Kitchen Fridge", "fridge", "Kitchen")
    home.add("Main Lock", "lock", "Entrance")
    return home


def main(argv):
    home = build_home()
    print("Smart Home Simulator - Demo")
    print(f"{len(home.devices)} devices in "
          f"{len({d.room for d in home.devices})} rooms")
    scenes = argv[1:] or ["morning", "movie", "sleep", "away"]
    for scene in scenes:
        try:
            home.apply_scene(scene)
        except (ValueError, KeyError) as e:
            print(f"\nScene error: {e}")
            return 1
        home.report(f"Scene: {scene.title()}")
    print("\nEnergy tip: AC is the biggest load - even 70% setting "
          "saves noticeably over a month.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

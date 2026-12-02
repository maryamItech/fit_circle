"""Generate responses for the FitCircle application."""

import json

with open("data/availability.json", "r", encoding="utf-8") as file:
    data = json.load(file)

print("Number of venues:", len(data["venues"]))

for venue in data["venues"]:
    print(venue["name"], venue["area"])

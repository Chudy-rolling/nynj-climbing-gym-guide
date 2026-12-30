"""What each gym has, for the gym pages (gyms/*.html), from cities/<city>/facilities.json. Prices and addresses are in gyms.json.

Only what the gym's own website says. "checked" in the file is the date shown on every gym page.
1 = the gym's website says so. 0 = its website does not mention it (shown with a dashed outline, it may still exist).
null = the website rules it out (no ropes at a bouldering-only gym), so the page leaves it out.
included: does the day pass / monthly membership include yoga and fitness classes (2 = one class per day pass).
climbing_class: [offered, free for members, included in the day pass].
transit: [station, lines, minutes on foot by Google Maps, the Google Maps starting point]. At most three, nearest first.
"""
from citydata import load
_f = load("facilities.json")
CHECKED, GYMS = _f["checked"], _f["gyms"]

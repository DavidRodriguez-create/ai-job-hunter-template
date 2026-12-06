"""Where can you work without a visa? Worked out from your citizenship (preferences.toml → [visa]).

    citizenship = ["Germany"]      # every country whose passport you hold
    also_allowed = []              # extra places you can already work (a green card, a permanent residence…)

A citizen of an EU/EEA country or Switzerland can work in all of them, and in "Remote-Europe" jobs.
Everywhere else needs a sponsored visa. "Remote-Global" jobs never need one (you work from home).
Older profiles without `citizenship` keep using their work_without_visa / needs_sponsorship lists.

    python scripts/visa.py         # check the rules
"""
import tomllib
from pathlib import Path

# EU + EEA (Iceland, Liechtenstein, Norway) + Switzerland: free movement for each other's citizens
FREE_MOVEMENT_AREA = {
    "Austria", "Belgium", "Bulgaria", "Croatia", "Cyprus", "Czechia", "Denmark", "Estonia", "Finland", "France",
    "Germany", "Greece", "Hungary", "Ireland", "Italy", "Latvia", "Lithuania", "Luxembourg", "Malta", "Netherlands",
    "Poland", "Portugal", "Romania", "Slovakia", "Slovenia", "Spain", "Sweden",
    "Iceland", "Liechtenstein", "Norway", "Switzerland",
}


def rules(visa_prefs: dict) -> tuple[set[str], set[str] | None]:
    """(countries you can work in, countries that need a visa). None as the second = every other country."""
    citizenship = set(visa_prefs.get("citizenship", []))
    if not citizenship:   # older profile: the hand-written lists
        return set(visa_prefs.get("work_without_visa", [])), set(visa_prefs.get("needs_sponsorship", []))
    free = citizenship | set(visa_prefs.get("also_allowed", [])) | {"Remote-Global"}
    if citizenship & FREE_MOVEMENT_AREA:
        free |= FREE_MOVEMENT_AREA | {"Remote-Europe"}
    return free, None


ROOT = Path(__file__).resolve().parent.parent
_prefs = ROOT / "profile" / "preferences.toml"
FREE, _NEEDS = rules(tomllib.loads(_prefs.read_text(encoding="utf-8")).get("visa", {})) if _prefs.exists() else (set(), set())


def needs_visa(country: str | None) -> bool:
    """True when a job in this country would need a sponsored visa. Unknown country: False (we can't tell)."""
    if not country:
        return False
    return country not in FREE if _NEEDS is None else country in _NEEDS


def can_work(country: str | None) -> bool:
    return bool(country) and country in FREE


if __name__ == "__main__":
    de, n = rules({"citizenship": ["Germany"]})
    assert n is None and {"France", "Switzerland", "Remote-Europe", "Germany"} <= de and "United States" not in de
    other, _ = rules({"citizenship": ["India"]})
    assert "India" in other and "Germany" not in other and "Remote-Europe" not in other and "Remote-Global" in other
    gc, _ = rules({"citizenship": ["India"], "also_allowed": ["United States"]})
    assert "United States" in gc
    old = rules({"work_without_visa": ["France"], "needs_sponsorship": ["Japan"]})
    assert old == ({"France"}, {"Japan"})
    print("visa rules OK. You can work without a visa in:", ", ".join(sorted(FREE)) or "(nothing set)")

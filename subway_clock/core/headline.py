"""What the newer clocks say about a train: a headline and a line of detail under it.

They head each train with its direction as announced ("Downtown & Brooklyn")
over its terminal, rather than the terminal alone, which may mean nothing to
riders at the other end of the line. The MTA's own table of these isn't
public, so this works them out from the platform's direction label and the
boroughs the train has left to visit, with the short names below for the
terminals seen shortened on real screens (docs/references.md).
"""

BOROUGH_NAMES = {"M": "Manhattan", "Bk": "Brooklyn", "Q": "Queens", "Bx": "The Bronx", "SI": "Staten Island"}

# Terminals the screens shorten: the name as the headline, the rest of it, which
# goes under it then, and the name as the detail under a direction.
SHORT_TERMINALS = {
    "Coney Island-Stillwell Av": ("Coney Island", "Stillwell Av", "Coney Island"),
    "Bay Ridge-95 St": ("Bay Ridge", "95 St", "Bay Ridge-95 St"),
    "Brooklyn Bridge-City Hall": ("Brooklyn Bridge", "City Hall", "Brooklyn Bridge"),
    "Whitehall St-South Ferry": ("Whitehall St", "South Ferry", "Whitehall St"),
}


def headline(label, here, ahead, destination):
    """(headline, detail) for a train.

    label: the platform's direction label, e.g. "Uptown & The Bronx", or ""
    here: the station's borough code, or "" if unknown
    ahead: borough codes of the stops the train has left to visit, in order, ending with its
        terminal's; empty if they aren't known
    destination: the terminal's name
    """
    short, rest, detail = SHORT_TERMINALS.get(destination, (destination, "", destination))
    if not here or not ahead:
        # Not enough to go on: the platform's label if it has one
        return (label, detail) if label else (short, rest)

    crossing = list(dict.fromkeys(b for b in ahead if b != here))  # other boroughs it will enter, in order
    ends = ahead[-1]
    base = label.split(" ")[0]
    if base in ("Uptown", "Downtown"):
        # Within Manhattan: the direction, and the borough it goes on to, if any
        return (f"{base} & {BOROUGH_NAMES[crossing[0]]}" if crossing else base, detail)
    if "M" in crossing:
        # Heading into Manhattan, and perhaps out the other side. From Brooklyn the
        # screens say only "Manhattan", wherever the train goes after.
        if ends == "M" or here == "Bk":
            return ("Manhattan", detail)
        return (f"Manhattan & {BOROUGH_NAMES[ends]}", detail)
    # Past Manhattan, or never going there: the terminal is what tells trains apart
    return (short, rest or BOROUGH_NAMES[ends])

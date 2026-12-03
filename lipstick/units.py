import re
import typing

SI_MULTIPLIERS = {
    "": 1,
    "k": 1000**1,
    "Ki": 1024**1,
    "M": 1000**2,
    "Mi": 1024**2,
    "G": 1000**3,
    "Gi": 1024**3,
    "T": 1000**4,
    "Ti": 1024**4,
}


def si_multiplier(s: str) -> int:
    try:
        return SI_MULTIPLIERS[s]
    except KeyError:
        raise ValueError('Unknown unit prefix "%s"' % s) from None


def parse_size(val: typing.Any):
    if not isinstance(val, str):
        return val
    pat = r"(\d+(?:\.\d+)?) ?(|k|Ki|M|Mi|G|Gi|T|Ti)(b|B)"
    if m := re.fullmatch(pat, val):
        v, s, b = m.groups()

        iv = int(float(v) * si_multiplier(s))

        if b == "b":
            return (iv + 7) // 8
        else:
            return iv
    else:
        raise ValueError('Cannot parse "%s" as size' % val)


def parse_bandwidth(val: typing.Any):
    if not isinstance(val, str):
        return val
    pat = r"(\d+(?:\.\d+)?) ?(|k|Ki|M|Mi|G|Gi|T|Ti)(b|B)(?:/s|ps)"
    if m := re.fullmatch(pat, val):
        v, s, b = m.groups()

        iv = int(float(v) * si_multiplier(s))

        if b == "b":
            return (iv + 7) // 8
        else:
            return iv
    else:
        raise ValueError('Cannot parse "%s" as bandwidth' % val)

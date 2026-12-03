import re
import typing


def si_multiplier(s: str) -> int:
    if s == "":
        sm = 1
    elif s == "k":
        sm = 1000**1
    elif s == "Ki":
        sm = 1024**1
    elif s == "M":
        sm = 1000**2
    elif s == "Mi":
        sm = 1024**2
    elif s == "G":
        sm = 1000**3
    elif s == "Gi":
        sm = 1024**3
    elif s == "T":
        sm = 1000**4
    elif s == "Ti":
        sm = 1024**4
    return sm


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

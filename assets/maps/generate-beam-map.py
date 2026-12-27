"""Generate a transparent north-up SVG Beam Map from Natural Earth 1:110m data."""

import argparse
import gzip
import json
import math
from pathlib import Path
from xml.sax.saxutils import escape


MAPS = Path(__file__).resolve().parent
NATURAL_EARTH = MAPS / "natural-earth"
RADIUS = 152
EARTH_RADIUS_KM = 6371.0088
# Representative amateur prefixes. See the Natural Earth directory README.
PREFIX = dict(item.split(":") for item in """
AE:A6 AF:YA AL:ZA AM:EK AO:D2 AR:LU AT:OE AU:VK AZ:4J BA:E7 BD:S2 BE:ON
BF:XT BG:LZ BI:9U BJ:TY BN:V8 BO:CP BR:PY BT:A5 BW:A2 BY:EU BZ:V3 CA:VE
CD:9Q CF:TL CG:TN CH:HB9 CI:TU CL:CE CM:TJ CN:BY CO:HK CR:TI CU:CO CY:5B
CZ:OK DE:DL DJ:J2 DK:OZ DO:HI DZ:7X EC:HC EE:ES EG:SU ER:E3 ES:EA ET:ET
FI:OH FJ:3D2 FK:VP8 FR:F GA:TR GB:G GE:4L GH:9G GL:OX GM:C5 GN:3X GQ:3C
GR:SV GT:TG GW:J5 GY:8R HN:HR HR:9A HT:HH HU:HA ID:YB IE:EI IL:4X IN:VU
IQ:YI IR:EP IS:TF IT:I JM:6Y JO:JY JP:JA KE:5Z KG:EX KH:XU KP:P5 KR:HL
KW:9K KZ:UN LA:XW LB:OD LK:4S LR:EL LS:7P LT:LY LU:LX LV:YL LY:5A MA:CN
MD:ER ME:4O MG:5R MK:Z3 ML:TZ MM:XZ MN:JT MR:5T MW:7Q MX:XE MY:9M
MZ:C9 NA:V5 NC:FK NE:5U NG:5N NI:YN NL:PA NO:LA NP:9N NZ:ZL OM:A4 PA:HP
PE:OA PG:P2 PH:DU PK:AP PL:SP PR:KP4 PS:E4 PT:CT PY:ZP QA:A7 RO:YO
RS:YT RU:UA RW:9X SA:HZ SB:H4 SD:ST SE:SM SI:S5 SK:OM SL:9L SN:6W SO:T5
SR:PZ SS:Z8 SV:YS SY:YK SZ:3DA TD:TT TG:5V TH:HS TJ:EY TL:4W TM:EZ
TN:3V TR:TA TT:9Y TW:BV TZ:5H UA:UR UG:5X US:K UY:CX UZ:UK VE:YV VN:XV
VU:YJ YE:7O ZA:ZS ZM:9J ZW:Z2
""".split())


def project_from(latitude, longitude):
    sin0 = math.sin(math.radians(latitude))
    cos0 = math.cos(math.radians(latitude))

    def project(lon, lat):
        phi = math.radians(lat)
        delta = math.radians(lon - longitude)
        east = math.cos(phi) * math.sin(delta)
        north = cos0 * math.sin(phi) - sin0 * math.cos(phi) * math.cos(delta)
        dot = sin0 * math.sin(phi) + cos0 * math.cos(phi) * math.cos(delta)
        transverse = math.hypot(east, north)
        if transverse < 1e-12:
            return (0, 0) if dot >= 0 else None  # The antipode has no unique bearing.
        scale = RADIUS * math.atan2(transverse, dot) / (math.pi * transverse)
        return east * scale, -north * scale

    return project


def projected_line(line, project, *, coastline=False):
    # Natural Earth contains straight longitude/latitude segments.
    # Sample those before projection and break any discontinuity at the antipode.
    points = []
    for (lon, lat, *_), (next_lon, next_lat, *_) in zip(line, line[1:]):
        if coastline and abs(lon) == 180 and lon == next_lon:
            # The polygon is closed at the source's date-line cut, including Antarctica.
            points.extend((project(lon, lat), None))
            continue
        dlon = next_lon - lon
        if abs(dlon) > 180:
            dlon -= math.copysign(360, dlon)
        dlat = next_lat - lat
        steps = max(1, math.ceil(max(abs(dlon), abs(dlat)) / 0.75))
        points.extend(project(lon + dlon*i/steps, lat + dlat*i/steps) for i in range(steps))
    points.append(project(*line[-1][:2]))

    path = []
    previous = None
    for point in points:
        if point is None:
            previous = None
            continue
        command = "M" if previous is None or math.dist(previous, point) > 14 else "L"
        xy = f"{point[0]:.1f} {point[1]:.1f}"
        if path and command == "L" and path[-1][1:] == xy:
            continue
        path.append(command + xy)
        previous = point
    return "".join(path)


def features(name):
    source = NATURAL_EARTH / f"ne_110m_{name}.geojson.gz"
    return json.loads(gzip.decompress(source.read_bytes()))["features"]


def generate(latitude, longitude, example, theme="auto"):
    project = project_from(latitude, longitude)
    coastlines = []
    for feature in features("land"):
        geometry = feature["geometry"]
        polygons = [geometry["coordinates"]] if geometry["type"] == "Polygon" else geometry["coordinates"]
        for polygon in polygons:
            path = "".join(projected_line(ring, project, coastline=True) for ring in polygon)
            coastlines.append(f'<path d="{path}"/>')

    borders = []
    for feature in features("admin_0_boundary_lines_land"):
        geometry = feature["geometry"]
        lines = [geometry["coordinates"]] if geometry["type"] == "LineString" else geometry["coordinates"]
        path = "".join(projected_line(line, project) for line in lines)
        borders.append(f'<path d="{path}"/>')

    labels = []
    for feature in features("admin_0_countries"):
        properties = feature["properties"]
        prefix = PREFIX.get(properties["ISO_A2_EH"])
        if prefix:
            xy = project(properties["LABEL_X"], properties["LABEL_Y"])
            if xy is not None and math.hypot(*xy) < RADIUS - 3:
                labels.append((properties["LABELRANK"], prefix, *xy))

    # Keep a deterministic subset of representative labels legible at Full HD.
    occupied = []
    texts = []
    for _, prefix, x, y in sorted(labels):
        width = 2.4 * len(prefix) + 2.0
        if any(abs(x - tx) < (width + tw) / 2 and abs(y - ty) < 4.7 for tx, ty, tw in occupied):
            continue
        occupied.append((x, y, width))
        texts.append(f'<text x="{x:.2f}" y="{y:.2f}">{escape(prefix)}</text>')

    rings = []
    for distance in (5000, 10000, 15000, 20000):
        radius = distance * RADIUS / (math.pi * EARTH_RADIUS_KM)
        rings.append(f'<circle r="{radius:.3f}" cx="0" cy="0" fill="none"/>')
        angle = math.radians(140)
        label_radius = radius - (8 if distance == 20000 else 2)
        rings.append(f'<text x="{math.sin(angle)*label_radius:.2f}" y="{-math.cos(angle)*label_radius:.2f}" stroke="none">{distance} km</text>')

    palette = {
        "light": ("#25575f", "#597a82", "#52747b", "#253b41"),
        "dark": ("#a9d8db", "#83aeb5", "#9ac0c5", "#e7f3f5"),
    }
    coast, border, ring, text = palette["dark" if theme == "dark" else "light"]
    dark_style = []
    if theme == "auto":
        coast_dark, border_dark, ring_dark, text_dark = palette["dark"]
        dark_style.append(
            '<style>@media(prefers-color-scheme:dark){'
            f'#coastlines{{stroke:{coast_dark}}}#countries{{stroke:{border_dark}}}'
            f'#rings circle{{stroke:{ring_dark}}}#rings text,#prefixes{{fill:{text_dark}}}'
            '}</style>'
        )
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-152 -152 304 304" data-map="{"example" if example else "local"}">',
        '<title>Natural Earth azimuthal equidistant beam map</title>',
        *dark_style,
        f'<g id="coastlines" fill="none" stroke="{coast}" stroke-width=".5">',
        *coastlines, '</g>',
        f'<g id="countries" fill="none" stroke="{border}" stroke-width=".4">',
        *borders, '</g>',
        f'<g id="rings" fill="{text}" stroke="{ring}" stroke-width=".3" font-size="4" text-anchor="middle">',
        *rings, '</g>',
        f'<g id="prefixes" fill="{text}" font-size="4" text-anchor="middle">',
        *texts, '</g>', '</svg>', '',
    ])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    location = parser.add_mutually_exclusive_group(required=True)
    location.add_argument("--example", action="store_true", help="use the public example centered on 0°, 0°")
    location.add_argument("--qth", type=Path, help="private JSON file with latitude and longitude")
    parser.add_argument("--output", type=Path, help="custom destination inside assets/maps/private")
    parser.add_argument("--theme", choices=("auto", "dark", "light"), default="auto", help="standalone SVG palette")
    parser.add_argument("--verify", action="store_true", help="verify the existing private SVG without modifying it")
    args = parser.parse_args()
    if args.example:
        if args.verify:
            parser.error("--verify requires a private --qth input")
        if args.output:
            parser.error("--example always writes beam-map-example.svg")
        latitude, longitude = 0, 0
        output = MAPS / "beam-map-example.svg"
    else:
        private_dir = MAPS / "private"
        if private_dir.resolve() != private_dir:
            parser.error("assets/maps/private must be a local directory")
        output = (args.output or private_dir / "beam-map.svg").resolve()
        if not output.is_relative_to(private_dir.resolve()) or output.suffix != ".svg":
            parser.error("private output must be an SVG inside assets/maps/private")
        try:
            qth = json.loads(args.qth.read_text(encoding="utf-8-sig"))
            latitude, longitude = float(qth["latitude"]), float(qth["longitude"])
        except (OSError, KeyError, TypeError, ValueError):
            parser.error("provide a readable private QTH JSON file with latitude and longitude")
        if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
            parser.error("latitude must be between −90 and 90 and longitude between −180 and 180")
    image = generate(latitude, longitude, args.example, args.theme).encode("utf-8")
    if args.verify:
        if not output.is_file() or output.read_bytes() != image:
            parser.error("regenerate the private SVG from the confirmed QTH with --qth before building")
        return
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(image)


if __name__ == "__main__":
    main()

# Rotor-Knob Beam Map

## v0.1.25 Natural Earth SVG

The private firmware embeds the station SVG as gzip and serves it as `GET /beam-map.svg`. Both the station map and the separate public example use a north-up azimuthal equidistant projection and a transparent background. [Source data and attribution](natural-earth/README.md)

To generate a station map, create `assets/maps/private/qth.json` with numerical `latitude` and `longitude` fields in signed decimal degrees. Run the generator from the project root.

```powershell
python assets/maps/generate-beam-map.py --qth assets/maps/private/qth.json
```

The output is `assets/maps/private/beam-map.svg`. Firmware configuration uses `--verify` to compare it with a fresh projection from the private QTH before embedding it. The generator supports Python 3.10+ and uses only the standard library. Run it with `--example` to regenerate the public SVG from the checked-in land and boundary data. The embedded SVG shares one geometry between both dashboard themes. A standalone SVG uses the system theme by default. For fixed-theme local copies, pass `--theme dark` or `--theme light` with `--output` and a filename within `assets/maps/private/`.

Keep the operator kit, coordinates, SVG, firmware and screenshots local. Save private source under the ignored `assets/maps/private/` directory and private test outputs under an ignored `build_*/` directory. The SVG's shape reveals its center even if the coordinates are removed from its metadata. The public example is a standalone SVG asset. ORDER #039.2 reserves installation packaging for the private station map.

Map options control prefixes, 5,000 km rings, short and long directions, and a 10°–180° illustrative sector. The short direction follows the selected TARGET bearing. The long direction is its reciprocal. The illustrative sector has a 60° default. These options change only the drawing.

Use `-DROTOR_BEAM_MAP=OFF` for a compass-only diagnostic build. The dashboard keeps Compass accessible and explains when its firmware has no map. This diagnostic build is ineligible for an installation package.

## Historical v0.1.24 PNG

For builds with the Beam Map, place the operator's unmodified transparent PNG here as `DK1AJ-NS6T-Beam-Map-transparent.png`. The repository-relative path is `assets/maps/DK1AJ-NS6T-Beam-Map-transparent.png`. Reconfigure ESP-IDF after adding or removing the PNG in an existing build.

A build without the PNG keeps the Compass view and explains the missing map when Map is selected. The CMake option `-DROTOR_BEAM_MAP=OFF` also builds without a map when the PNG is present. Builds with the PNG embed it in primary application flash. Installation from a signed package with the map requires no additional files on the device.

Map courtesy of Tom (NS6T). Git ignores both the original and the transparent PNG while public redistribution rights for the files and embedded firmware remain unresolved. [NS6T Azimuthal Map generator](https://ns6t.net/azimuth/azimuth.html)

"""Verify the checked-in Natural Earth inputs and the standalone SVG palettes."""

import gzip
import hashlib
import math
import runpy
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path


MAPS = Path(__file__).resolve().parents[2] / "assets/maps"
GENERATOR = runpy.run_path(str(MAPS / "generate-beam-map.py"))
NS = {"svg": "http://www.w3.org/2000/svg"}
SOURCE_HASHES = {
    "ne_110m_land.geojson": "9e0729ee253ca7d7a5c4ae9395fb1902264c5377c52e224d13dd85010e2835d9",
    "ne_110m_admin_0_boundary_lines_land.geojson": "d42479fd79552cca4eec7f85fcdca717a790d29ff06be7676f1af0568c6d3f7c",
    "ne_110m_admin_0_countries.geojson": "6866c877d39cba9c357620878839b336d569f8c662d3cfab4cb1dbe2d39c977f",
}


class BeamMapTests(unittest.TestCase):
    def test_upstream_bytes_and_reproduction(self):
        for name, expected in SOURCE_HASHES.items():
            path = MAPS / "natural-earth" / (name + ".gz")
            source = gzip.decompress(path.read_bytes())
            self.assertEqual(hashlib.sha256(source).hexdigest(), expected, name)
        svg = GENERATOR["generate"](0, 0, True)
        self.assertEqual(svg.encode(), (MAPS / "beam-map-example.svg").read_bytes())

    def test_projection_cardinals_and_date_line(self):
        project = GENERATOR["project_from"](0, 0)
        for (lon, lat), expected in [
            ((0, 45), (0, -38)), ((90, 0), (76, 0)),
            ((0, -45), (0, 38)), ((-90, 0), (-76, 0)),
        ]:
            self.assertLess(math.dist(project(lon, lat), expected), 1e-8)
        project = GENERATOR["project_from"](20, 179)
        self.assertEqual(project(179, 20), (0, 0))
        self.assertGreater(project(-179, 20)[0], 0)
        self.assertIsNone(project(-1, -20))

    def test_transparent_theme_variants_share_geometry(self):
        def render(theme):
            return ET.fromstring(GENERATOR["generate"](20, 179, False, theme))

        light, dark = render("light"), render("dark")
        for document in (light, dark):
            self.assertEqual(document.attrib["viewBox"], "-152 -152 304 304")
            self.assertEqual(document.attrib["data-map"], "local")
            self.assertIsNone(document.find(".//svg:rect", NS))
        for name, count in (("coastlines", 127), ("countries", 331)):
            layers = [doc.find(f"svg:g[@id='{name}']", NS) for doc in (light, dark)]
            self.assertNotEqual(layers[0].attrib["stroke"], layers[1].attrib["stroke"])
            paths = [[path.attrib["d"] for path in layer.findall("svg:path", NS)] for layer in layers]
            self.assertEqual(len(paths[0]), count)
            self.assertEqual(paths[0], paths[1])
        self.assertEqual(len(light.findall("svg:g[@id='rings']/svg:circle", NS)), 4)
        self.assertTrue(light.findall("svg:g[@id='prefixes']/svg:text", NS))

"""Verify the actual linked and signed Rotor-Knob web resources offline.

Run with the pinned ESP-IDF Python environment (pyelftools).
"""
import gzip
import json
import re
from pathlib import Path

from elftools.elf.elffile import ELFFile


def main():
    root = Path(__file__).resolve().parents[2]
    build = root / 'build_rotorknob'
    web = root / 'components/webcfg/www'
    commands = json.loads((build / 'compile_commands.json').read_text(encoding='utf-8'))
    command = next(entry['command'] for entry in commands
                   if entry['file'].replace('\\', '/').endswith('/components/webcfg/webcfg.c'))
    assert '-DVFO_RADIO_ROTORKNOB=1' in command, 'wrong production web variant'
    cache = (build / 'CMakeCache.txt').read_text(encoding='utf-8')
    assert re.search(r'^VFO_RADIO:STRING=rotorknob$', cache, re.M)
    assert re.search(r'^IDF_TARGET:STRING=esp32s3$', cache, re.M)

    packed = (build / 'esp-idf/webcfg/dashboard.html.gz').read_bytes()
    assert gzip.decompress(packed) == (web / 'dashboard.html').read_bytes()
    rotor_html = (web / 'rotor.html').read_bytes() + b'\0'
    portal_html = (web / 'portal.html').read_bytes() + b'\0'
    binary = (build / 'vfo-knob-rotorknob.bin').read_bytes()

    with (build / 'vfo-knob-rotorknob.elf').open('rb') as stream:
        elf = ELFFile(stream)
        table = elf.get_section_by_name('.symtab')

        def symbols(name):
            return table.get_symbol_by_name(name) or []

        def linked_resource(name):
            begin, = symbols('_binary_' + name + '_start')
            end, = symbols('_binary_' + name + '_end')
            section = elf.get_section(begin['st_shndx'])
            offset = begin['st_value'] - section['sh_addr']
            size = end['st_value'] - begin['st_value']
            return section.data()[offset:offset + size]

        for name, expected in [('dashboard_html_gz', packed), ('rotor_html', rotor_html), ('portal_html', portal_html)]:
            linked = linked_resource(name)
            assert linked == expected, f'{name} ELF/source mismatch'
            assert binary.count(linked) == 1, f'{name} missing or duplicated in image'
            print(f'PASS linked and signed {name}: {len(linked)} bytes')

        for name in ('radio_html', 'index_html'):
            assert not symbols('_binary_' + name + '_start')
            assert not symbols('_binary_' + name + '_end')
            assert (web / (name.removesuffix('_html') + '.html')).read_bytes() not in binary
        for name in ('root_get', 'config_page', 'rotor_get', 'rotor_post'):
            assert symbols(name), f'missing production handler {name}'
        for name in ('radio_page', 'radio_get', 'radio_set'):
            assert not symbols(name), f'legacy endpoint remains linked: {name}'
        print('PASS rotorknob ESP32-S3 build flags, production routes and complete absence of legacy radio/index page resources')


if __name__ == '__main__':
    main()

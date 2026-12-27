"""Compile and execute the real Rotor HTTP handlers with host substitutes."""
import os
import gzip
import re
import subprocess
from pathlib import Path


def main():
    root = Path(__file__).resolve().parents[2]
    build = Path(os.environ.get('ROTOR_BUILD_DIR', root / 'build_rotorknob')).resolve()
    build.mkdir(exist_ok=True)
    source = (root / 'components/webcfg/webcfg.c').read_text(encoding='utf-8')

    def part(start, end):
        at = source.index(start)
        return source[at:source.index(end, at)]

    handlers = part('static bool authorized(', '/* --------------------------------------------------------------- helpers */')
    handlers += part('static esp_err_t send_json(', '/* Address of a netif')
    handlers += part('static bool pw_forced(httpd_req_t *r)\n{', '/* A receiver')
    handlers += part('static esp_err_t rotor_json(', '\n#endif')
    handlers += part('static void json_esc(', '/* ---------------------------------------------------------------- config */')
    (build / 'web_handlers.inc').write_text(handlers, encoding='utf-8')

    # Verify the original entry guard for each administrative route. Execute
    # that guard in the mock, with the hardware/NVS operation body omitted.
    protected = ('config_get', 'config_post', 'ota_get', 'ota_post',
                 'reboot_post', 'coredump_get', 'report_get', 'screenshot_get',
                 'bt_get_h', 'bt_post_h', 'bt_update_h', 'wifi_get_h',
                 'wifi_post_h', 'radios_get_h', 'radios_post_h', 'radios_switch_h',
                 'ota_upload_run')
    guards = []
    for name in protected:
        guard = re.search(rf'static esp_err_t {name}\(httpd_req_t \*r\)\s*\{{\s*REQUIRE_AUTH\(r\);', source)
        assert guard, f'missing administrative entry guard: {name}'
        guards.append(guard.group() + '\n    return ESP_OK;\n}')
    guard = re.search(r'static esp_err_t tz_get\(httpd_req_t \*r\)\s*\{\s*#if !VFO_RADIO_ROTORKNOB\s+REQUIRE_AUTH\(r\);\s+#endif', source)
    assert guard, 'missing public read policy: tz_get'
    guards.append(guard.group() + '\n    return ESP_OK;\n}')
    assert 'ota_upload_run(r)' in part('static esp_err_t ota_upload_post(', '\n}')
    guards.append('static esp_err_t ota_upload_post(httpd_req_t *r) { return ota_upload_run(r); }')
    for name in ('scan_get', 'join_post', 'join_get'):
        assert re.search(rf'static esp_err_t {name}\(httpd_req_t \*r\)\s*\{{\s*if \(!net_prov_ap_active\(\)\) return httpd_resp_send_404\(r\);', source)
    (build / 'web_guard_routes.inc').write_text('\n'.join(guards), encoding='utf-8')

    # Compile the actual page selection and registration, including the
    # production variant predicate. The v0.1.5 API-only test omitted these.
    routes = part('#define RADIO_PAGE ', '\n\n') + '\n'
    routes += part('static esp_err_t send_page(', '/* The time zones')
    routes += part('static esp_err_t config_page(', '\n#if VFO_RADIO_ROTORKNOB\nstatic esp_err_t rotor_json')
    routes += part('static esp_err_t portal_404(', '/* ------------------------------------------------------------ the WiFi list */')
    routes += part('#if RADIO_PAGE\n#define RADIO_URIS', 'static void json_str(')
    routes += part('#else\n#define RADIO_URIS 0', '\n\nstatic esp_err_t root_get') + '\n'
    routes += source[source.index('static esp_err_t root_get('):]
    (build / 'web_routes.inc').write_text(routes, encoding='utf-8')

    # Use the actual build's gzip bytes and retained embedded text files.
    # Test-only sentinels detect the removed legacy page fallback.
    www = root / 'components/webcfg/www'
    packed = (build / 'esp-idf/webcfg/dashboard.html.gz').read_bytes()
    assert gzip.decompress(packed) == (www / 'dashboard.html').read_bytes()
    assets = {'dashboard_html_gz': packed}
    for name in ('rotor', 'portal'):
        assets[name + '_html'] = (www / (name + '.html')).read_bytes() + b'\0'
    assets['radio_html'] = b'LEGACY RADIO PAGE\0'
    assets['index_html'] = b'LEGACY INDEX PAGE\0'
    version = re.search(r'set\(PROJECT_VER "(v[0-9.]+)"\)', (root / 'CMakeLists.txt').read_text()).group(1)
    default_map = build / 'esp-idf/webcfg/beam-map.svg.gz'
    map_path = Path(os.environ.get('ROTOR_HTTP_BEAM_MAP_FILE', default_map))
    resources = [f'#define ROTOR_TEST_VERSION "{version}"']
    if map_path.is_file():
        assets['beam_map_svg_gz'] = map_path.read_bytes()
        assert b'xmlns="http://www.w3.org/2000/svg"' in gzip.decompress(assets['beam_map_svg_gz'])
        resources.append('#define ROTOR_BEAM_MAP_AVAILABLE 1')
    rotor_uris = part('#ifdef ROTOR_BEAM_MAP_AVAILABLE\nextern const char beam_map_svg_gz_start',
                      'static uint32_t rotor_web_session;')
    rotor_counts = '\n'.join(line for line in rotor_uris.splitlines() if not line.startswith('extern '))
    resources.append(rotor_counts)
    for name, data in assets.items():
        resources.append(f'static const unsigned char asset_{name}[] = {{')
        for offset in range(0, len(data), 24):
            resources.append(','.join(f'0x{byte:02x}' for byte in data[offset:offset+24]) + ',')
        resources.extend(['};', f'#define {name}_start ((const char *)asset_{name})',
                          f'#define {name}_end ({name}_start + sizeof asset_{name})'])
    (build / 'web_resources.inc').write_text('\n'.join(resources), encoding='utf-8')
    idf = Path(os.environ.get('IDF_PATH', r'D:\Tools\Espressif\v5.5.5\esp-idf'))
    cjson = idf / 'components/json/cJSON'
    if not (cjson / 'cJSON.c').is_file():
        raise FileNotFoundError(f'Pinned ESP-IDF cJSON source missing: {cjson}')
    output = build / 'web-api-offline.exe'
    subprocess.run([
        'gcc', '-std=c11', '-O1', '-DVFO_RADIO_ROTORKNOB=1',
        f'-I{build}', '-Itools/rotorhost/stub',
        '-Icomponents/net_prov/include', '-Icomponents/vfo_core/include',
        '-Icomponents/rotor_client/include', f'-I{cjson}',
        '-Icomponents/audio/include', '-Icomponents/radio/include', '-Icomponents/kvstore/include',
        'tools/rotorhost/web_api_offline.c', 'components/net_prov/rotor_settings.c',
        'components/vfo_core/src/rotor_config.c', 'components/vfo_core/src/rotor.c',
        'components/rotor_client/rotor_client.c', str(cjson / 'cJSON.c'),
        '-o', str(output),
    ], cwd=root, check=True)
    subprocess.run([str(output)], cwd=root, check=True)
    subprocess.run([str(output), 'park'], cwd=root, check=True)
    subprocess.run([str(output), 'connectivity'], cwd=root, check=True)
    subprocess.run([str(output), 'external-target'], cwd=root, check=True)


if __name__ == '__main__':
    main()

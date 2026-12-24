// SPDX-License-Identifier: Apache-2.0
// Run with node; exercise the actual embedded page without a device or network.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const page = fs.readFileSync(path.join(__dirname, '../../components/webcfg/www/rotor.html'), 'utf8');
const script = page.split('<script>')[1].split('</script>')[0];
const fields = {
    host: '192.0.2.10', command_port: '12000', local_port: '12001', encoder_step: '5',
    brightness: '80', rotation: '180', saver: '1', idle_minutes: '5', ring: '1', opacity: '40',
    callsign: 'DK1AJ', locator: 'JO31AB', long_path: '0',
    ssid: 'Simulated network', dhcp: '1', ip: '', mask: '', gateway: '', dns: '',
    demo: '1', haptic: '1'
};

function fixture(pwforce) {
    const element = () => ({
        hidden: true, value: '', children: [], style: {},
        append(child) { this.children.push(child); },
        scrollIntoView() {}
    });
    const elements = new Map(Array.from(page.matchAll(/id="([^"]+)"/g), match => [match[1], element()]));
    const byId = id => elements.get(id);
    const calls = [];
    let data = {
        fields: {...fields}, generation: 1, version: 'v0.1.3', ip: '192.0.2.50',
        wifi_connected: true, wifi_password_set: true, simulated: true, position_valid: true,
        position_tenths: 720, queries: 0, replies: 0, invalid_replies: 0
    };
    let poll, reloaded = false;
    const context = vm.createContext({
        document: {getElementById: byId, createElement: element, addEventListener() {}},
        URLSearchParams, TextEncoder, AbortController, btoa, console,
        location: {reload() { reloaded = true; }},
        setInterval(fn) { poll = fn; },
        setTimeout() {},
        clearTimeout() {},
        fetch: async (url, opts = {}) => {
            calls.push([url, opts]);
            assert.equal(opts.credentials, 'omit');
            if (opts.method === 'POST') assert.equal(opts.headers['X-Rotor-Request'], '1');
            if (url === '/api/config') {
                if (opts.headers.Authorization !== 'Basic '+btoa('operator:fixture-pass'))
                    return {ok: false, text: async () => 'Valid administrator credentials required.'};
                return {ok: true, text: async () => 'ok', json: async () => ({user: 'operator', pwforce})};
            }
            assert.equal(url, '/api/rotor');
            assert.equal(opts.headers.Authorization, undefined);
            if (opts.method === 'POST') {
                const request = JSON.parse(opts.body);
                assert.equal(request.action, 'save');
                assert.equal(request.generation, data.generation);
                assert.deepEqual(Object.keys(request.fields), ['locator']);
                data = {...data, generation: data.generation + 1,
                    fields: {...data.fields, ...request.fields, locator: request.fields.locator.toUpperCase()}};
            }
            return {ok: true, json: async () => data};
        }
    });
    vm.runInContext(script, context);
    const controls = () => Object.fromEntries([...elements.values()].flatMap(e => e.children)
        .flatMap(e => e.children).filter(e => e.name).map(e => [e.name, e]));
    return {byId, calls, controls, poll: () => poll(), reloaded: () => reloaded,
        update: values => { data = {...data, generation: data.generation + 1, fields: {...data.fields, ...values}}; }};
}

const tick = () => new Promise(resolve => setImmediate(resolve));
const event = {preventDefault() {}};

(async () => {
    const first = fixture(true);
    await tick();
    assert.equal(first.byId('administration').hidden, true);
    assert.equal(first.byId('config').hidden, false);
    assert.equal(first.calls.length, 1);
    assert.equal(first.calls[0][0], '/api/rotor');
    const signedIn = fixture(true);
    await tick();
    signedIn.byId('openAdmin').onclick(event);
    assert.equal(signedIn.byId('passwordForm').hidden, true);
    assert.equal(signedIn.calls.length, 1);
    signedIn.byId('adminUser').value = 'operator';
    signedIn.byId('adminPass').value = 'wrong';
    await signedIn.byId('adminForm').onsubmit(event);
    assert.match(signedIn.byId('message').textContent, /Valid administrator credentials/);
    signedIn.byId('adminPass').value = 'fixture-pass';
    await signedIn.byId('adminForm').onsubmit(event);
    assert.equal(signedIn.byId('passwordForm').hidden, false);
    assert.equal(signedIn.byId('config').hidden, false);
    assert.equal(signedIn.byId('webuser').value, 'operator');
    signedIn.byId('webpass').value = 'simulated-new-password';
    await signedIn.byId('passwordForm').onsubmit(event);
    assert.equal(signedIn.calls.at(-1)[0], '/api/config');
    assert.equal(signedIn.calls.at(-1)[1].body.get('webpass'), 'simulated-new-password');
    assert.equal(signedIn.byId('administration').hidden, true);
    assert(!signedIn.reloaded());

    const web = fixture(false);
    await tick();
    assert.equal(web.byId('config').hidden, false);
    assert.deepEqual(web.calls.map(([url]) => url), ['/api/rotor']);
    const inputs = web.controls();
    for (const [key, value] of Object.entries(fields)) assert.equal(inputs[key].value, value, key);
    for (const name of ['rotor', 'display', 'station', 'network', 'system']) {
        assert(web.byId(name).children.length > 0, name);
    }
    const locator = new RegExp('^(?:' + inputs.locator.pattern + ')$');
    for (const valid of ['jo42', 'JO42WQ', 'JO42WQ12']) assert(locator.test(valid));
    for (const invalid of ['JO4', 'ZZ99', 'JO42YZ', 'JO42WQ1']) assert(!locator.test(invalid));
    web.update({locator: 'JO42WQ', encoder_step: '1'});
    web.poll(); await tick();
    assert.equal(inputs.locator.value, 'JO42WQ'); // touchscreen update reaches web
    assert.equal(inputs.encoder_step.value, '1');
    inputs.locator.value = 'jo42wq12';
    web.byId('config').oninput();
    web.byId('config').onsubmit(event);
    await tick();
    assert.equal(inputs.locator.value, 'JO42WQ12');
    assert.equal(web.calls.at(-1)[1].method, 'POST');
    web.update({locator: 'JO31'});
    inputs.locator.value = 'JO99'; web.byId('config').oninput();
    web.poll(); await tick();
    assert.equal(inputs.locator.value, 'JO99');
    assert.match(web.byId('message').textContent, /Reload/);
    await web.byId('reload').onclick();
    assert.equal(inputs.locator.value, 'JO31');
    const before = web.calls.length;
    await web.byId('changePassword').onclick();
    assert.equal(web.byId('administration').hidden, false);
    assert.equal(web.byId('passwordForm').hidden, true);
    assert.equal(web.calls.length, before);
    web.byId('closeAdmin').onclick();
    assert.equal(web.byId('administration').hidden, true);
    console.log('PASS embedded configuration: anonymous defaults, explicit administration and password change without reload, changed fields only, locator validation, generation sync, password omission');
})().catch(err => { console.error(err); process.exitCode = 1; });

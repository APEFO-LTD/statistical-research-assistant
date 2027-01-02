// The priority that Windows gives to the processes of Firefox behind three pages: 4 is the lowest, 8 is the usual one.
const pw = require('playwright'), cp = require('child_process');
const all = () => JSON.parse(cp.execFileSync('powershell', ['-NoProfile', '-Command', "@(Get-CimInstance Win32_Process -Filter \"name='firefox.exe'\" | Select-Object ProcessId,Priority,CommandLine) | ConvertTo-Json -Compress"]).toString());
(async () => {
  for (const [name, firefoxUserPrefs] of [['as Playwright starts it', {}], ['with the setting of Mozilla for automated runs', { 'dom.ipc.processPriorityManager.enabled': false }]]) {
    const b = await pw.firefox.launch({ firefoxUserPrefs }), seen = [];
    for (let n = 0; n < 3; n++) { const p = await (await b.newContext()).newPage(); await p.goto('data:text/html,<title>page</title><p>' + n); }
    for (let n = 0; n < 3; n++) { await new Promise((done) => setTimeout(done, 1500)); seen.push([].concat(all()).map((one) => `${one.Priority}${/-contentproc/.test(one.CommandLine ?? '') ? ':' + String(one.CommandLine).trim().split(/\s+/).pop() : ':parent'}`).sort().join(' ')); }
    console.log(`PRIORITY ${name}: ${seen.join(' || ')}`); await b.close();
  }
})().catch((error) => { console.log('PRIORITY failed', String(error).slice(0, 400)); process.exit(1); });

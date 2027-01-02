// Who is who among the processes of Firefox, their priority, and their time on the processor.
const pw = require('playwright'), cp = require('child_process');
const all = () => JSON.parse(cp.execFileSync('powershell', ['-NoProfile', '-Command', "@(Get-CimInstance Win32_Process -Filter \"name='firefox.exe' or name='node.exe' or name like '%chrom%' or name='crashhelper.exe'\" | Select-Object ProcessId,ParentProcessId,Name,Priority,ThreadCount,KernelModeTime,UserModeTime,WorkingSetSize,CommandLine) | ConvertTo-Json -Compress"]).toString());
const tell = (name) => { for (const one of [].concat(all())) console.log(`PRIORITY ${name} | ${one.Name} pid ${one.ProcessId} of ${one.ParentProcessId} priority ${one.Priority} threads ${one.ThreadCount} cpu ${Math.round((Number(one.KernelModeTime) + Number(one.UserModeTime)) / 1e5) / 100} s ${Math.round(one.WorkingSetSize / 1048576)} MB | ${String(one.CommandLine).replace(/.*\.exe"?\s*/i, '').slice(0, 60)} … ${String(one.CommandLine).trim().split(/\s+/).pop().slice(-30)}`); };
(async () => {
  const b = await pw.firefox.launch(), c = await b.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true }), p = await c.newPage(); await p.goto('data:text/html,<title>page</title><p>one');
  await new Promise((done) => setTimeout(done, 3000)); tell('Firefox, one page');
  const d = await pw.chromium.launch(), q = await d.newPage(); await q.goto('data:text/html,<p>two'); await new Promise((done) => setTimeout(done, 2000)); tell('and Chromium');
  await b.close(); await d.close();
})().catch((error) => { console.log('PRIORITY failed', String(error).slice(0, 400)); process.exit(1); });

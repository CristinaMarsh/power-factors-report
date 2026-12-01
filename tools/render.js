const katex = require('/tmp/kx/node_modules/katex');
const fs = require('fs');
const items = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const out = items.map(([tex, disp]) => katex.renderToString(tex, {displayMode: disp, output: 'mathml', throwOnError: true, strict: 'ignore'}));
fs.writeFileSync(process.argv[3], JSON.stringify(out));

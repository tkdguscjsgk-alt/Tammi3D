// Only needed to refresh the vendored renderer. No network calls in the viewer.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
const repo = fileURLToPath(new URL('../', import.meta.url));
const deps = path.resolve(process.argv[2] || path.join(repo, 'node_modules'));
const read = rel => fs.readFileSync(path.join(deps, rel), 'utf8');
const {rolldown} = await import(pathToFileURL(path.join(deps,'rolldown/dist/index.mjs')));
const version = JSON.parse(read('three/package.json')).version;
if(version !== '0.187.0') throw Error('Expected three@0.187.0');
const bundle = await rolldown({input:path.join(repo,'tools/three.mjs'),resolve:{modules:[deps]}});
await bundle.write({file:path.join(repo,'tammi3d/vendor/three.js'),format:'esm',minify:true,banner:'/*! three.js r187 | MIT | see three.LICENSE.txt */'});
await bundle.close();
fs.writeFileSync(path.join(repo,'tammi3d/vendor/three.LICENSE.txt'), read('three/LICENSE'));

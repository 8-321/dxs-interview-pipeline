#!/usr/bin/env node
// Fetch theme textures, plates and icons for all 7 themes from the upstream MIT project.
// Usage: node scripts/fetch-upstream-assets.mjs
import {execFileSync} from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const repoRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const target = path.join(repoRoot, 'remotion', 'public');
const upstream = 'https://github.com/howoneai/xiaolin-explainer-packaging.git';
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'xep-upstream-'));

try {
  console.log('cloning upstream (depth 1)...');
  execFileSync('git', ['clone', '--depth', '1', upstream, tmp], {stdio: 'inherit'});
  const src = path.join(tmp, 'xiaolin-explainer-packaging', 'templates', 'engine', 'public');
  const dirs = ['fonts', 'plates', 'styles7', 'icons', 'fx', 'tex'];
  for (const d of dirs) {
    const from = path.join(src, d);
    if (!fs.existsSync(from)) continue;
    const to = path.join(target, d);
    fs.mkdirSync(to, {recursive: true});
    fs.cpSync(from, to, {recursive: true, force: true});
    console.log('copied', d, '->', path.relative(repoRoot, to));
  }
  console.log('done. You can delete assets you do not need before committing.');
} finally {
  fs.rmSync(tmp, {recursive: true, force: true});
}

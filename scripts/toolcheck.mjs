#!/usr/bin/env node
// 开工前工具体检：30 秒跑完，缺的当场报。
// 用法：node scripts/toolcheck.mjs
import { spawnSync } from 'node:child_process';

const rows = [];
const ok = (area, name, hint = '') => rows.push({ s: 'PASS', area, name, hint });
const no = (area, name, hint) => rows.push({ s: 'FAIL', area, name, hint });
const warn = (area, name, hint) => rows.push({ s: 'WARN', area, name, hint });

const run = (cmd, args) => spawnSync(cmd, args, { encoding: 'utf8', shell: process.platform === 'win32' });
const has = (cmd, args = ['-version']) => {
  const r = run(cmd, args);
  return r.status === 0 ? (r.stdout || r.stderr || '').split('\n')[0].trim() : null;
};

// 1. 媒体工具链
has('ffmpeg') ? ok('媒体', 'ffmpeg', has('ffmpeg')) : no('媒体', 'ffmpeg', '装 ffmpeg 并进 PATH');
has('ffprobe') ? ok('媒体', 'ffprobe') : no('媒体', 'ffprobe', '随 ffmpeg 一起装');

// 2. ffmpeg 三大滤镜（门禁依赖）
if (has('ffmpeg')) {
  const fr = run('ffmpeg', ['-hide_banner', '-filters']);
  const filters = (fr.stdout || '') + (fr.stderr || '');
  const need = [
    ['ebur128', 'M04 响度'],
    ['silencedetect', 'M03 零帧起声'],
    ['blackdetect', 'M06 黑帧'],
  ];
  for (const [f, why] of need) {
    filters.includes(f) ? ok('滤镜', f, why) : no('滤镜', f, `${why} 依赖此滤镜，换完整版 ffmpeg`);
  }
}

// 3. Python（qc_gates.py）
{
  const py = has('python3', ['-V']) ? 'python3' : has('python', ['-V']) ? 'python' : null;
  py ? ok('运行时', py, has(py, ['-V'])) : no('运行时', 'python', 'qc_gates.py 需要 Python 3.8+');
}

// 4. Node
{
  const n = has('node', ['-v']);
  n ? ok('运行时', 'node', n) : no('运行时', 'node', 'toolcheck 自身需要 Node 18+');
}

// 5. 可选：Blender（只在做 3D 白模时需要）
{
  const b = process.platform === 'win32'
    ? has('blender.exe') || has('blender')
    : has('blender');
  b ? ok('可选', 'blender', b) : warn('可选', 'blender', '做 3D 素材才需要，可忽略');
}

// 输出
const pad = (s, n) => (s + ' '.repeat(n)).slice(0, n);
console.log('\n开工前体检\n' + '─'.repeat(58));
for (const r of rows) console.log(`${r.s.padEnd(5)}${pad(r.area, 8)}${pad(r.name, 14)}${r.hint || ''}`);
const fails = rows.filter((r) => r.s === 'FAIL').length;
console.log('─'.repeat(58));
console.log(fails === 0 ? `全过（${rows.length} 项，WARN 不影响开工）` : `${fails} 项 FAIL，先补齐再开工`);
process.exit(fails === 0 ? 0 : 1);

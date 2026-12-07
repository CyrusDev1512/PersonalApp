// Dựng video từ mot-ngay.html: node render.mjs stills 3,15,24 | node render.mjs video
import { chromium } from 'playwright-core';
import { spawn, execFileSync } from 'node:child_process';
import { pathToFileURL, fileURLToPath } from 'node:url';
import path from 'node:path';
import fs from 'node:fs';

const CHROME = 'C:/Users/PC/AppData/Local/ms-playwright/chromium-1255/chrome-win64/chrome.exe';
const FFMPEG = execFileSync('python', ['-I', '-c', 'import imageio_ffmpeg as f;print(f.get_ffmpeg_exe())']).toString().trim();
const here = path.dirname(fileURLToPath(import.meta.url));
const page_url = pathToFileURL(path.join(here, 'mot-ngay.html')).href;
const [mode, arg] = process.argv.slice(2);

const browser = await chromium.launch({ executablePath: CHROME });
const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
await page.goto(page_url, { waitUntil: 'networkidle' });
await page.evaluate(() => document.fonts.ready);

if (mode === 'stills') {
  fs.mkdirSync(path.join(here, 'stills'), { recursive: true });
  for (const t of arg.split(',').map(Number)) {
    await page.evaluate(t => window.render(t), t);
    await page.screenshot({ path: path.join(here, 'stills', `t${String(t).padStart(5, '0')}.png`) });
  }
} else {
  const fps = 30, dur = await page.evaluate(() => window.DURATION);
  const out = path.join(here, 'THN-demo-mot-ngay-tu-dong-hoa.mp4');
  const ff = spawn(FFMPEG, ['-y', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'slow', '-crf', '18', '-movflags', '+faststart', out],
    { stdio: ['pipe', 'ignore', 'inherit'] });
  const n = Math.round(dur * fps);
  for (let i = 0; i < n; i++) {
    await page.evaluate(t => window.render(t), i / fps);
    const buf = await page.screenshot({ type: 'jpeg', quality: 95 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 300 === 0) console.log(`frame ${i}/${n}`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  console.log('done', out);
}
await browser.close();

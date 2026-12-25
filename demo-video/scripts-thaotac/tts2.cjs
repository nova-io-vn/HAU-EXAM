// Synthesizes each narration line to vo/<key>.mp3 and writes vo/durations.json.
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const { MsEdgeTTS, OUTPUT_FORMAT } = require('../ttsdep/node_modules/msedge-tts');
const lines = require(process.env.LINES || './narration.cjs');
const OUT = path.join(__dirname, process.env.VODIR || 'vo');
fs.mkdirSync(OUT, { recursive: true });
const VOICE = process.env.VOICE || 'vi-VN-HoaiMyNeural';
const only = process.argv.slice(2);

(async () => {
  const durations = fs.existsSync(path.join(OUT, 'durations.json')) ? JSON.parse(fs.readFileSync(path.join(OUT, 'durations.json'), 'utf8')) : {};
  for (const [key, text] of Object.entries(lines)) {
    if (only.length ? !only.includes(key) : durations[key]) continue;
    let ok = false;
    for (let attempt = 1; attempt <= 8 && !ok; attempt++) {
      try {
        const tts = new MsEdgeTTS();
        await tts.setMetadata(VOICE, OUTPUT_FORMAT.AUDIO_24KHZ_96KBITRATE_MONO_MP3);
        const tmp = path.join(OUT, 'tmp-' + key);
        fs.mkdirSync(tmp, { recursive: true });
        const { audioFilePath } = await tts.toFile(tmp, text, { rate: '+6%' });
        const dest = path.join(OUT, key + '.mp3');
        fs.copyFileSync(audioFilePath, dest);
        fs.rmSync(tmp, { recursive: true, force: true });
        tts.close();
        const d = parseFloat(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', dest]).toString());
        if (!(d > 0.5)) throw new Error('empty audio');
        durations[key] = d; ok = true;
        console.log(key, d.toFixed(2) + 's');
      } catch (e) { console.log('retry', key, attempt, e.message.slice(0,40)); await new Promise((r) => setTimeout(r, 2500 * attempt)); }
    }
    if (!ok) { console.log('FAILED', key); process.exitCode = 1; }
  }
  fs.writeFileSync(path.join(OUT, 'durations.json'), JSON.stringify(durations, null, 2));
})();

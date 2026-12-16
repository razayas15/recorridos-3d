// Graba el video vertical (9:16) del recorrido 3D a partir de web/tour.html.
// Requiere el sitio servido en http://127.0.0.1:8765 (python3 -m http.server 8765 dentro de web/) y ffmpeg.
// Uso: node scripts/grabar-reel.js  → web/media/reel-recorrido.mp4 y .jpg
const { chromium } = require("playwright");
const { execFileSync } = require("child_process");
const fs = require("fs");
const path = require("path");

const FPS = 15, SEG_CAPA = 4;
const tmp = fs.mkdtempSync("/tmp/reel-");
const salida = path.join(__dirname, "..", "web", "media");

(async () => {
  const b = await chromium.launch({ args: ["--use-gl=swiftshader", "--enable-unsafe-swiftshader"] });
  const p = await b.newPage({ viewport: { width: 540, height: 960 } });
  await p.goto("http://127.0.0.1:8765/tour.html");
  await p.addStyleTag({ content: ".hint,.marca,.rooms{display:none!important}" });
  await p.waitForTimeout(2500);
  let n = 0;
  for (const capa of ["hoy", "plano", "fin"]) {
    await p.click(`[data-capa="${capa}"]`);
    await p.waitForTimeout(900);
    await p.mouse.move(270, 520);
    await p.mouse.down();
    for (let i = 0; i < FPS * SEG_CAPA; i++) {
      await p.mouse.move(270 - (i + 1) * 2.2, 520, { steps: 1 });
      await p.waitForTimeout(30);
      await p.screenshot({ path: path.join(tmp, `f${String(n++).padStart(4, "0")}.jpg`), type: "jpeg", quality: 90 });
    }
    await p.mouse.up();
  }
  await b.close();
  execFileSync("ffmpeg", ["-y", "-loglevel", "error", "-framerate", String(FPS), "-i", path.join(tmp, "f%04d.jpg"),
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "26", "-preset", "slow", "-movflags", "+faststart",
    path.join(salida, "reel-recorrido.mp4")]);
  fs.copyFileSync(path.join(tmp, "f0150.jpg"), path.join(salida, "reel-recorrido.jpg"));
  console.log("frames", n);
})();

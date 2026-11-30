import assert from "node:assert/strict";
import { mkdir } from "node:fs/promises";

const { chromium } = await import(process.env.PLAYWRIGHT_MODULE || "playwright");
const base = process.env.MEIAN_URL || "http://127.0.0.1:5187";
const record = process.argv.includes("--record");
const browser = await chromium.launch({
  executablePath: process.env.MEIAN_BROWSER_PATH,
  args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"],
});

async function stage(page) {
  await page.locator(".avatar-stage-3d[data-status=ready]").waitFor();
  const canvas = page.locator("canvas");
  const image = await canvas.screenshot();
  assert.ok(image.length > 8000, `Expected a rendered model, got ${image.length} bytes`);
  return canvas;
}

function testAudio() {
  const samples = 8000 * 3;
  const wav = Buffer.alloc(44 + samples * 2);
  wav.write("RIFF", 0);
  wav.writeUInt32LE(wav.length - 8, 4);
  wav.write("WAVEfmt ", 8);
  wav.writeUInt32LE(16, 16);
  wav.writeUInt16LE(1, 20);
  wav.writeUInt16LE(1, 22);
  wav.writeUInt32LE(8000, 24);
  wav.writeUInt32LE(16000, 28);
  wav.writeUInt16LE(2, 32);
  wav.writeUInt16LE(16, 34);
  wav.write("data", 36);
  wav.writeUInt32LE(samples * 2, 40);
  return wav;
}

try {
  await mkdir("test-results", { recursive: true });
  const context = await browser.newContext({
    viewport: { width: 1280, height: 760 },
    ...(record ? { recordVideo: { dir: "test-results", size: { width: 1280, height: 760 } } } : {}),
  });
  const page = await context.newPage();
  const errors = [];
  page.on("pageerror", (error) => errors.push(error.message));
  await page.goto(base);
  await stage(page);
  await page.getByRole("button", { name: "你和梅庵有什么关系？" }).click();
  await page.locator("summary").click();
  await page.getByText("梅庵与团二大", { exact: true }).waitFor();
  await page.screenshot({ path: "test-results/studio.png" });
  if (record) await page.waitForTimeout(1600);
  await page.getByLabel("输入问题").fill("具体说说");
  await page.getByRole("button", { name: "发送问题" }).click();
  await page.locator(".message.assistant").nth(1).waitFor();
  await page.selectOption("#character", "echo");
  await stage(page);
  assert.equal(await page.locator(".message").count(), 0);
  await page.getByRole("button", { name: "What do you study?" }).click();
  await page.locator("summary").click();
  await page.getByText("Echo's field notes", { exact: true }).waitFor();
  assert.match(await page.locator(".message.assistant").innerText(), /North Ridge/);
  const canvas = page.locator("canvas");
  const idle = await canvas.screenshot();
  await page.route("**/api/speech/", (route) => route.fulfill({ contentType: "audio/wav", body: testAudio() }), { times: 1 });
  await page.getByRole("button", { name: "播放语音" }).click();
  await page.locator("[data-speaking=true]").waitFor();
  assert.notDeepEqual(await canvas.screenshot(), idle, "Playback should move the face");
  await page.locator("[data-speaking=false]").waitFor();
  const video = page.video();
  await page.route("**/api/speech/", (route) => route.fulfill({ status: 502, json: {} }));
  await page.getByRole("button", { name: "播放语音" }).click();
  await page.getByText("语音播放失败，仍可查看文字回答。").waitFor();
  assert.equal(await page.locator(".message.assistant").count(), 1);
  assert.deepEqual(errors, []);
  await context.close();
  if (video) await video.saveAs("test-results/demo.webm");

  const mobile = await browser.newPage({ viewport: { width: 390, height: 844 }, isMobile: true, deviceScaleFactor: 1 });
  await mobile.goto(base);
  await stage(mobile);
  const layout = await mobile.evaluate(() => ({ width: document.documentElement.scrollWidth, viewport: innerWidth }));
  assert.ok(layout.width <= layout.viewport, `Mobile layout overflows: ${JSON.stringify(layout)}`);
  await mobile.screenshot({ path: "test-results/mobile.png", fullPage: true });
  await mobile.getByRole("link", { name: "寻迹梅庵" }).click();
  await mobile.waitForURL("**/project");
  await mobile.goto(`${base}/archive`);
  await mobile.getByText("追寻团二大代表的红色足迹", { exact: true }).first().waitFor();
  console.log("Desktop and mobile GLB, role switching, sources, follow-up, speech fallback, and project routes passed.");
} finally {
  await browser.close();
}

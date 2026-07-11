const { chromium } = require("playwright-core");
const path = require("path");

const EDGE_PATH = "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe";
const BASE = "http://localhost:5173";
const OUT = path.join(__dirname, "screenshots");

async function login(page, email, password) {
  await page.goto(BASE + "/login", { waitUntil: "networkidle" });
  await page.fill('input[type="email"]', email);
  await page.fill('input[type="password"]', password);
  await page.click('button[type="submit"]');
  await page.waitForTimeout(1200);
}

async function shot(page, name) {
  await page.screenshot({ path: path.join(OUT, name) });
  console.log("saved", name);
}

(async () => {
  const browser = await chromium.launch({ executablePath: EDGE_PATH, headless: true });
  const context = await browser.newContext({ viewport: { width: 1280, height: 900 } });
  const page = await context.newPage();

  // Patient -- open the ACCEPTED appointment with Dr. Paul Nkeng to show video/payment panel
  await login(page, "amara@cliniq.test", "Patient123!");
  await page.goto(BASE + "/appointments", { waitUntil: "networkidle" });
  await page.waitForTimeout(800);
  const links = await page.$$("main a");
  for (const link of links) {
    const text = await link.textContent();
    if (text && text.includes("Nkeng")) {
      await link.click();
      break;
    }
  }
  await page.waitForTimeout(1000);
  await shot(page, "appointment_detail_video_payment.png");
  await page.evaluate(() => localStorage.clear());

  // Doctor -- open a diagnosis record to show SHAP contributing factors
  await login(page, "doctor@cliniq.test", "Doctor123!");
  await page.goto(BASE + "/patients", { waitUntil: "networkidle" });
  await page.waitForTimeout(600);
  const pLink = await page.$("main a");
  if (pLink) {
    await pLink.click();
    await page.waitForTimeout(800);
  }
  const recordLinks = await page.$$("main a, main button, main [role=button]");
  // Try clicking the first record row (often the whole card is clickable / a link)
  const allLinks = await page.$$("main a");
  if (allLinks.length > 1) {
    await allLinks[1].click(); // index 0 is "New consultation" typically first; try second
    await page.waitForTimeout(1000);
    await shot(page, "doctor_diagnosis_shap.png");
  }

  await browser.close();
})().catch((err) => {
  console.error(err);
  process.exit(1);
});

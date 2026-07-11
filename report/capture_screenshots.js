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

  // 1. Admin -- staff management
  await login(page, "admin@cliniq.test", "Admin123!");
  await page.goto(BASE + "/admin/staff", { waitUntil: "networkidle" });
  await page.waitForTimeout(500);
  await shot(page, "admin_staff_management.png");
  await page.evaluate(() => localStorage.clear());

  // 2. Doctor -- patients list
  await login(page, "doctor@cliniq.test", "Doctor123!");
  await page.goto(BASE + "/patients", { waitUntil: "networkidle" });
  await page.waitForTimeout(500);
  await shot(page, "doctor_patients_list.png");

  // Doctor -- open a patient and create a consultation to reach the diagnosis/SHAP result
  const patientLink = await page.$('main a');
  if (patientLink) {
    await patientLink.click();
    await page.waitForTimeout(800);
    await shot(page, "doctor_patient_detail.png");
  }
  await page.evaluate(() => localStorage.clear());

  // 3. Patient -- self-check symptom form
  await login(page, "amara@cliniq.test", "Patient123!");
  await page.goto(BASE + "/self-check", { waitUntil: "networkidle" });
  await page.waitForTimeout(500);
  await shot(page, "patient_selfcheck.png");

  // 4. Patient -- pharmacy finder
  await page.goto(BASE + "/pharmacies", { waitUntil: "networkidle" });
  await page.waitForTimeout(2000);
  await shot(page, "pharmacy_finder.png");

  // 5. Patient -- appointments list, then detail
  await page.goto(BASE + "/appointments", { waitUntil: "networkidle" });
  await page.waitForTimeout(800);
  await shot(page, "patient_appointments.png");
  const apptLink = await page.$('main a');
  if (apptLink) {
    await apptLink.click();
    await page.waitForTimeout(800);
    await shot(page, "appointment_detail.png");
  }

  await browser.close();
})().catch((err) => {
  console.error(err);
  process.exit(1);
});

const { chromium } = require("playwright");
const path = require("path");

const BASE = "http://localhost:5173";
const TOKEN =
  "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJlZGYwYzg0MC0xNWU2LTQ5OWQtOTJlMS0xNjY4ZDNlNWY1MjgiLCJlbWFpbCI6ImRlbW9AbXlncHQuY29tIiwiZXhwIjoxNzc1NzYwMDM0fQ.Ui1xtBUMnpY8J_KWxzUqVOS-JCABfFHE6UgHS4uo2oo";
const EMAIL = "demo@mygpt.com";
const OUT = path.join(__dirname, "screenshots");

async function sleep(ms) {
  return new Promise((r) => setTimeout(r, ms));
}

(async () => {
  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({
    viewport: { width: 1280, height: 884 },
    deviceScaleFactor: 2,
  });

  const page = await context.newPage();

  // Inject auth token and email into localStorage before navigating
  await page.goto(BASE, { waitUntil: "domcontentloaded" });
  await page.evaluate(
    ({ token, email }) => {
      localStorage.setItem("mygpt_access_token", token);
      localStorage.setItem("mygpt_user_email", email);
    },
    { token: TOKEN, email: EMAIL }
  );

  // --- Fig 8.1: Home Page (Landing) ---
  console.log("Taking Fig 8.1: Home Page...");
  await page.goto(BASE + "/", { waitUntil: "networkidle" });
  await sleep(1500);
  await page.screenshot({
    path: path.join(OUT, "fig_8_1_home_page.png"),
    fullPage: false,
  });

  // --- Fig 8.2: Dashboard ---
  console.log("Taking Fig 8.2: Dashboard...");
  await page.goto(BASE + "/dashboard", { waitUntil: "networkidle" });
  await sleep(2000);
  await page.screenshot({
    path: path.join(OUT, "fig_8_2_dashboard.png"),
    fullPage: false,
  });

  // --- Fig 8.3: Upload Documents Page ---
  console.log("Taking Fig 8.3: Upload Documents Page...");
  await page.goto(BASE + "/upload-documents", { waitUntil: "networkidle" });
  await sleep(2000);
  await page.screenshot({
    path: path.join(OUT, "fig_8_3_upload_documents.png"),
    fullPage: false,
  });

  // --- Fig 8.4: Upload Progress State ---
  console.log("Taking Fig 8.4: Upload Progress State...");
  // Trigger upload to capture progress bar
  await page.goto(BASE + "/upload-documents", { waitUntil: "networkidle" });
  await sleep(1000);
  // Inject a simulated progress state by manipulating the DOM
  await page.evaluate(() => {
    // Find the upload section and simulate the progress bar being visible
    const uploadSection = document.querySelector("main");
    if (uploadSection) {
      // Create a fake progress section
      const progressDiv = document.createElement("div");
      progressDiv.className =
        "bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-4 shadow-sm";
      progressDiv.innerHTML = `
        <div class="flex items-center justify-between mb-2">
          <div class="flex items-center gap-2">
            <span class="material-symbols-outlined text-primary text-sm">upload_file</span>
            <span class="text-sm font-medium">quarterly_report_2024.pdf</span>
          </div>
          <span class="text-xs font-bold text-primary">65%</span>
        </div>
        <div class="w-full bg-slate-100 dark:bg-slate-800 rounded-full h-1.5 overflow-hidden">
          <div class="bg-primary h-full rounded-full transition-all duration-500" style="width: 65%"></div>
        </div>
      `;
      // Insert after the upload dropzone
      const dropzone = uploadSection.querySelector(".relative.group");
      if (dropzone) {
        dropzone.after(progressDiv);
      }
    }
  });
  await sleep(500);
  await page.screenshot({
    path: path.join(OUT, "fig_8_4_upload_progress.png"),
    fullPage: false,
  });

  // --- Fig 8.5: Recent Uploads Table ---
  console.log("Taking Fig 8.5: Recent Uploads Table...");
  await page.goto(BASE + "/upload-documents", { waitUntil: "networkidle" });
  await sleep(2000);
  // Scroll to the table section
  await page.evaluate(() => {
    const table = document.querySelector("table");
    if (table) table.scrollIntoView({ behavior: "instant", block: "center" });
  });
  await sleep(500);
  await page.screenshot({
    path: path.join(OUT, "fig_8_5_recent_uploads.png"),
    fullPage: false,
  });

  // --- Fig 8.6: Chat Interface ---
  console.log("Taking Fig 8.6: Chat Interface...");
  await page.goto(BASE + "/chat-interface", { waitUntil: "networkidle" });
  await sleep(2000);
  await page.screenshot({
    path: path.join(OUT, "fig_8_6_chat_interface.png"),
    fullPage: false,
  });

  // --- Fig 8.7: Source Chunks View ---
  console.log("Taking Fig 8.7: Source Chunks View...");
  // Ask a question to get source chunks
  await page.goto(BASE + "/chat-interface", { waitUntil: "networkidle" });
  await sleep(2000);
  // Type a question and submit
  const textarea = await page.$("textarea, input[type='text']");
  if (textarea) {
    await textarea.fill("What is this document about?");
    await sleep(500);
    // Click the send button
    const sendBtn = await page.$(
      'button:has(span.material-symbols-outlined:text("send")), button:has(span.material-symbols-outlined:text("arrow_upward"))'
    );
    if (sendBtn) {
      await sendBtn.click();
      // Wait for response
      await sleep(8000);
      // Try to expand source chunks if there's an expand button
      const expandBtns = await page.$$("button");
      for (const btn of expandBtns) {
        const text = await btn.textContent();
        if (
          text.toLowerCase().includes("source") ||
          text.toLowerCase().includes("chunk") ||
          text.toLowerCase().includes("expand")
        ) {
          await btn.click();
          await sleep(500);
          break;
        }
      }
      await sleep(1000);
    }
  }
  await page.screenshot({
    path: path.join(OUT, "fig_8_7_source_chunks.png"),
    fullPage: false,
  });

  // --- Fig 8.8: Settings Page ---
  console.log("Taking Fig 8.8: Settings Page...");
  await page.goto(BASE + "/settings", { waitUntil: "networkidle" });
  await sleep(1500);
  await page.screenshot({
    path: path.join(OUT, "fig_8_8_settings.png"),
    fullPage: false,
  });

  console.log("All screenshots saved to:", OUT);
  await browser.close();
})();

(async () => {
  const fs = await import("node:fs/promises");

  const OUT_PATH = "./raw_crawl/mingmei_detail_galleries.json";
  const task = await taskSpace("mingmei-gallery-crawler");
  const page = task.page("p1");

  const normalizeImg = (u) =>
    (u || "")
      .split("?")[0]
      .replace(/\.jpg_\.webp$/i, ".jpg")
      .replace(/\.(?:310x310|220x220|400x400|460x460|summ|search|sum)\.(jpe?g|png|webp)$/i, ".$1")
      .replace(/_(?:310x310|220x220|400x400|sum)\.(jpe?g|png|webp)$/i, ".$1");

  const TARGET_KWS = [
    "飞机盒",
    "化妆品",
    "冻干粉",
    "盲盒",
    "扑克",
    "蜡烛",
    "保健品",
    "茶叶",
    "蜂窝",
    "开窗",
    "抽屉盒",
    "落地式展示架",
    "红酒",
    "巧克力",
    "红包",
    "台历",
  ];

  await page.goto("https://paperpackage.1688.com/page/offerlist.htm", { timeout: 25_000 });
  await page.waitForTimeout(2500);

  const pickedOffers = [];
  const pickedIds = new Set();
  const coveredKws = new Set();

  for (let p = 1; p <= 5; p++) {
    await page.evaluate(async () => {
      window.__urls = [];
      window.open = function (u) {
        window.__urls.push(u);
        return null;
      };
      for (let y = 0; y <= document.body.scrollHeight; y += 500) {
        window.scrollTo(0, y);
        await new Promise((r) => setTimeout(r, 100));
      }
    });
    await page.waitForTimeout(1000);

    const blocked = await page.evaluate(() => /验证码|滑块|punish|login/i.test(document.title + " " + location.href));
    if (blocked) {
      console.log("[OFFERLIST] CAPTCHA on page", p);
      break;
    }

    for (const kw of TARGET_KWS) {
      if (coveredKws.has(kw)) continue;
      const hit = await page.evaluate((k) => {
        window.__urls = [];
        const el = Array.from(document.querySelectorAll("div, span, p")).find(
          (e) => (e.innerText || "").includes(k) && (e.innerText || "").length >= 10 && (e.innerText || "").length < 100
        );
        if (!el) return null;
        const txt = el.innerText.trim();
        el.click();
        return { title: txt, urls: window.__urls.slice() };
      }, kw);
      await page.waitForTimeout(450);
      const latestUrl = await page.evaluate(() => window.__urls[window.__urls.length - 1] || "");
      const url = (hit && hit.urls[0]) || latestUrl;
      if (hit && url && /detail\.1688\.com\/offer\/\d+/.test(url)) {
        const oid = url.match(/offer\/(\d+)/)[1];
        if (!pickedIds.has(oid)) {
          pickedIds.add(oid);
          coveredKws.add(kw);
          pickedOffers.push({ kw, offerId: oid, title: hit.title, url: `https://detail.1688.com/offer/${oid}.html` });
          console.log(`[PICK] ${kw} -> ${oid} (${hit.title.slice(0, 28)})`);
        }
      }
    }

    if (coveredKws.size >= TARGET_KWS.length || p === 5) break;
    const moved = await page.evaluate(() => {
      const b = Array.from(document.querySelectorAll("a, button, span")).find((el) => (el.innerText || "").includes("下一页"));
      if (b) { b.click(); return true; }
      return false;
    });
    if (!moved) break;
    await page.waitForTimeout(2200);
  }

  console.log(`[GALLERY] Visiting ${pickedOffers.length} Mingmei detail pages...`);
  const galleries = [];
  for (const item of pickedOffers) {
    try {
      await page.goto(item.url, { timeout: 25_000 });
      await page.waitForTimeout(2200);
      const res = await page.evaluate(() => {
        const blocked = /验证码|滑块|punish|login/i.test(document.title + " " + location.href);
        if (blocked) return { blocked: true, imgs: [] };
        const imgs = Array.from(document.querySelectorAll("img"))
          .map((i) => (i.getAttribute("data-src") || i.getAttribute("data-lazyload-src") || i.src || "").split("?")[0])
          .filter((s) => s.includes("ibank") && !s.includes("tps-") && !s.includes("avatar") && /\.(jpe?g|png|webp)$/i.test(s));
        return { blocked: false, imgs: Array.from(new Set(imgs)) };
      });
      if (res.blocked) {
        console.log("[DETAIL] CAPTCHA on", item.url);
        break;
      }
      const normImgs = Array.from(new Set(res.imgs.map(normalizeImg))).filter((u) => !u.endsWith(".webp"));
      galleries.push({ ...item, imgs: normImgs });
      console.log(`[DETAIL] ${item.kw} (${item.offerId}) -> ${normImgs.length} unique ibank images`);
    } catch (e) {
      console.log("[DETAIL ERR]", item.url, e.message);
    }
  }

  await fs.writeFile(OUT_PATH, JSON.stringify({ total: galleries.length, galleries }, null, 2), "utf-8");
  await task.finish({ keep: [] });
  console.log("Saved", OUT_PATH);
})();

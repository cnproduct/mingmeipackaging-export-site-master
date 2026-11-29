(async () => {
  const fs = await import("node:fs/promises");
  const path = await import("node:path");

  const YITIAN_OUT = "./raw_crawl/yitian_raw_offers.json";
  const MINGMEI_PHOTOS_OUT = "./raw_crawl/mingmei_photo_urls.json";

  const task = await taskSpace(598);
  let page = (await task.pages())[0];
  if (!page) {
    const tabs = await task.tabs();
    page = tabs.length ? await task.adopt(tabs[0].page) : await task.newPage();
  }

  const normalizeImg = (raw) => {
    if (!raw) return "";
    let u = raw.split("?")[0];
    // Strip 1688 resize suffixes like .310x310.jpg, .220x220.jpg, _310x310.jpg, .summ.jpg
    u = u.replace(/\.(?:310x310|220x220|400x400|460x460|summ|search)\.(jpe?g|png|webp)$/i, ".$1");
    u = u.replace(/_(?:310x310|220x220|400x400)\.(jpe?g|png|webp)$/i, ".$1");
    return u;
  };

  const crawlStore = async (startUrl, maxPagesLimit, label) => {
    await page.goto(startUrl, { timeout: 30_000 });
    await page.waitForTimeout(2500);

    const offers = [];
    const seen = new Set();
    let maxPages = maxPagesLimit;
    let captchaHit = false;

    for (let p = 1; p <= maxPages; p++) {
      // Scroll slowly to ensure lazy images in 1688 cards load their real src/data-src
      await page.evaluate(async () => {
        for (let y = 0; y <= document.body.scrollHeight; y += 350) {
          window.scrollTo(0, y);
          await new Promise((r) => setTimeout(r, 150));
        }
        window.scrollTo(0, 0);
      });
      await page.waitForTimeout(1500);

      const pageRes = await page.evaluate((pNum) => {
        const bodyText = document.body?.innerText || "";
        const blocked = /验证码|滑块|punish|baxia/i.test(document.title + " " + location.href);
        if (blocked) return { blocked: true, url: location.href, cards: [] };

        const cards = [];
        const anchors = Array.from(document.querySelectorAll('a[href*="offer/"], a[href*="offerId="]'));
        const roots = new Set();
        for (const a of anchors) {
          let cur = a;
          for (let i = 0; i < 6 && cur; i++) {
            const txt = (cur.innerText || "").trim();
            const hasIbank = !!cur.querySelector('img[src*="ibank"], img[data-src*="ibank"], img[data-lazyload-src*="ibank"]');
            if ((txt.includes("¥") || txt.includes("￥")) && txt.length >= 12 && txt.length <= 550 && hasIbank) {
              roots.add(cur);
              break;
            }
            cur = cur.parentElement;
          }
        }
        // Fallback: check product card containers directly
        if (roots.size === 0) {
          for (const el of document.querySelectorAll("li, div")) {
            const txt = (el.innerText || "").trim();
            if ((txt.includes("¥") || txt.includes("￥")) && txt.length >= 15 && txt.length <= 400) {
              const hasIbank = !!el.querySelector('img[src*="ibank"], img[data-src*="ibank"]');
              const childHas = Array.from(el.children).some((c) => (c.innerText || "").includes("¥") && c.querySelector('img[src*="ibank"]'));
              if (hasIbank && !childHas) roots.add(el);
            }
          }
        }

        for (const root of roots) {
          const lines = (root.innerText || "").split("\n").map((s) => s.trim()).filter(Boolean);
          const title = lines.find(
            (l) =>
              l.length > 7 &&
              !l.startsWith("¥") &&
              !l.startsWith("￥") &&
              !/^[\d.]+$/.test(l) &&
              !l.includes("已售") &&
              !l.includes("本店收藏") &&
              !l.includes("人评价") &&
              !l.includes("混批") &&
              !l.includes("限时价")
          ) || "";

          const linkEl = root.querySelector('a[href*="offer/"]') || root.querySelector('a[href*="1688.com"]');
          const href = linkEl ? linkEl.href : "";

          // Strictly select real product photo from ibank (exclude tps- icon badges)
          const imgs = Array.from(root.querySelectorAll("img"));
          let rawImg = "";
          for (const imgEl of imgs) {
            const cand = imgEl.getAttribute("data-src") || imgEl.getAttribute("data-lazyload-src") || imgEl.src || "";
            if (cand.includes("ibank") && !cand.includes("tps-") && !cand.startsWith("data:image")) {
              rawImg = cand;
              break;
            }
          }

          const priceLine = lines.find((l) => l.startsWith("¥") || l.startsWith("￥")) || "";
          const priceIdx = lines.indexOf(priceLine);
          let price = priceLine;
          if (priceLine === "¥" && priceIdx >= 0 && lines[priceIdx + 1]) {
            price = "¥" + lines[priceIdx + 1] + (lines[priceIdx + 2] && lines[priceIdx + 2].startsWith(".") ? lines[priceIdx + 2] : "");
          }
          const sales = lines.find((l) => l.includes("已售")) || "";

          if (title && rawImg) {
            cards.push({ page: pNum, title, price, sales, href, thumb_img: rawImg });
          }
        }

        const pageMatch = bodyText.match(/(\d+)\/(\d+)到页/);
        return {
          blocked: false,
          url: location.href,
          totalPagesHint: pageMatch ? Number(pageMatch[2]) : 1,
          cards,
        };
      }, p);

      if (pageRes.blocked) {
        console.log(`[${label}] CAPTCHA_BLOCKED on page ${p}`);
        captchaHit = true;
        break;
      }

      if (pageRes.totalPagesHint && pageRes.totalPagesHint > 0) {
        maxPages = Math.min(pageRes.totalPagesHint, maxPagesLimit);
      }

      let added = 0;
      for (const c of pageRes.cards) {
        if (!seen.has(c.title)) {
          seen.add(c.title);
          c.img = normalizeImg(c.thumb_img);
          offers.push(c);
          added++;
        }
      }
      console.log(`[${label}] Page ${p}/${maxPages}: extracted ${pageRes.cards.length} cards with ibank photos, added ${added} (total: ${offers.length})`);

      if (p >= maxPages) break;

      const clicked = await page.evaluate((nextP) => {
        const candidates = Array.from(document.querySelectorAll("a, button, span, li"));
        const nextBtn = candidates.find((el) => {
          const t = (el.innerText || "").trim();
          return t === "下一页 >" || t === "下一页" || t.includes("下一页");
        });
        if (nextBtn) { nextBtn.click(); return true; }
        const numBtn = candidates.find((el) => (el.innerText || "").trim() === String(nextP));
        if (numBtn) { numBtn.click(); return true; }
        return false;
      }, p + 1);
      if (!clicked) break;
      await page.waitForTimeout(2500);
    }

    return { offers, captchaHit };
  };

  // 1. Crawl Zhejiang Yitian (all 3 pages)
  const yitian = await crawlStore("https://zjyitian.1688.com/page/offerlist.htm", 5, "YITIAN");
  if (yitian.captchaHit && yitian.offers.length === 0) {
    await task.handOff();
    console.log("YITIAN_CAPTCHA_HANDOFF");
    return;
  }

  await fs.mkdir(path.dirname(YITIAN_OUT), { recursive: true });
  await fs.writeFile(YITIAN_OUT, JSON.stringify({
    source_url: "https://zjyitian.1688.com/page/offerlist.htm",
    company: "浙江倚天包装科技有限公司",
    crawled_at: new Date().toISOString(),
    total_offers: yitian.offers.length,
    offers: yitian.offers,
  }, null, 2), "utf-8");
  console.log(`[YITIAN] Saved ${yitian.offers.length} offers with real ibank URLs -> ${YITIAN_OUT}`);

  // 2. Supplement missing Mingmei ibank URLs (stop immediately if CAPTCHA appears)
  const mingmei = await crawlStore("https://paperpackage.1688.com/page/offerlist.htm", 10, "MINGMEI");
  if (!mingmei.captchaHit && mingmei.offers.length > 0) {
    await fs.writeFile(MINGMEI_PHOTOS_OUT, JSON.stringify({
      source_url: "https://paperpackage.1688.com/page/offerlist.htm",
      crawled_at: new Date().toISOString(),
      total_offers: mingmei.offers.length,
      offers: mingmei.offers,
    }, null, 2), "utf-8");
    console.log(`[MINGMEI] Saved ${mingmei.offers.length} offers with real ibank URLs -> ${MINGMEI_PHOTOS_OUT}`);
  } else {
    console.log(`[MINGMEI] Stopped supplementary crawl cleanly (captchaHit=${mingmei.captchaHit}, count=${mingmei.offers.length}); using existing 133 ibank URLs.`);
  }

  await task.finish({ keep: [] });
  console.log("[CRAWL] TaskSpace 598 closed cleanly.");
})();

(async () => {
  const fs = await import("node:fs/promises");
  const path = await import("node:path");

  const OUT_PATH = "./raw_crawl/mingmei_raw_offers.json";
  const BASE_URL = "https://paperpackage.1688.com/page/offerlist.htm?spm=a261y.7663282.shopNavigation.3.5f9736a6iX2hSb&offerId=659347301775&td_page_id=PC-PROCESSING-2026";

  let task;
  try {
    const spaces = await listTaskSpaces();
    const existing = spaces.find((s) => s.id === 527);
    if (existing) {
      if (existing.ownership === "user") task = await claimTaskSpace(527);
      else if (existing.ownership === "agentDelegatedToUser") task = await takeOverTaskSpace(527);
      else task = await taskSpace(527);
    } else {
      task = await taskSpace("crawl paperpackage 1688 offers");
    }
  } catch (e) {
    task = await taskSpace("crawl paperpackage 1688 offers");
  }

  let page = (await task.pages())[0];
  if (!page) {
    const tabs = await task.tabs();
    page = tabs.length ? await task.adopt(tabs[0].page) : await task.newPage();
  }

  console.log("[CRAWL] Using taskSpace:", task.spaceId, "page:", page.label);
  await page.goto(BASE_URL, { timeout: 30_000 });
  await page.waitForTimeout(3000);

  const allOffers = [];
  const seenTitles = new Set();

  const extractCurrentPage = async (pageNum) => {
    await page.evaluate(async () => {
      for (let y = 0; y <= document.body.scrollHeight; y += 600) {
        window.scrollTo(0, y);
        await new Promise((r) => setTimeout(r, 120));
      }
      window.scrollTo(0, 0);
    });
    await page.waitForTimeout(1200);

    const status = await page.evaluate((pNum) => {
      const bodyText = document.body?.innerText || "";
      const blocked = /login|验证码|安全验证|滑块|baxia|punish/i.test(document.title + " " + location.href);
      const cards = [];
      // 1688 offer cards usually have an <a> pointing to detail.1688.com/offer/ or offerId
      const anchors = Array.from(document.querySelectorAll('a[href*="offer/"], a[href*="offerId="]'));
      const cardRoots = new Set();
      for (const a of anchors) {
        let cur = a;
        for (let i = 0; i < 5 && cur; i++) {
          const txt = (cur.innerText || "").trim();
          if ((txt.includes("¥") || txt.includes("￥")) && txt.length >= 12 && txt.length <= 500) {
            cardRoots.add(cur);
            break;
          }
          cur = cur.parentElement;
        }
      }
      // Fallback: scan li / div blocks with ¥ and offer links
      if (cardRoots.size === 0) {
        const allEls = document.querySelectorAll("li, div");
        for (const el of allEls) {
          const txt = (el.innerText || "").trim();
          if ((txt.includes("¥") || txt.includes("￥")) && txt.length >= 15 && txt.length <= 350 && el.querySelector("img")) {
            const hasChildMatch = Array.from(el.children).some((c) => {
              const ct = (c.innerText || "").trim();
              return (ct.includes("¥") || ct.includes("￥")) && ct.length >= 15;
            });
            if (!hasChildMatch) cardRoots.add(el);
          }
        }
      }

      for (const root of cardRoots) {
        const text = (root.innerText || "").trim();
        const lines = text.split("\n").map((s) => s.trim()).filter(Boolean);
        const title = lines.find(
          (l) =>
            l.length > 8 &&
            !l.startsWith("¥") &&
            !l.startsWith("￥") &&
            !/^[\d.]+$/.test(l) &&
            !l.includes("已售") &&
            !l.includes("本店收藏") &&
            !l.includes("人评价") &&
            !l.includes("48小时") &&
            !l.includes("款式上新") &&
            !l.includes("工艺上新") &&
            !l.includes("功能上新")
        ) || "";

        let href = "";
        const linkEl = root.querySelector('a[href*="offer/"]') || root.querySelector('a[href*="1688.com"]');
        if (linkEl) href = linkEl.href;

        let img = "";
        const imgEl = root.querySelector("img");
        if (imgEl) {
          img = imgEl.src || imgEl.getAttribute("data-src") || imgEl.getAttribute("data-lazyload-src") || "";
          if (img.startsWith("data:image")) {
            img = imgEl.getAttribute("data-src") || imgEl.getAttribute("data-lazyload-src") || "";
          }
        }

        const priceLine = lines.find((l) => l.startsWith("¥") || l.startsWith("￥")) || "";
        const priceIdx = lines.indexOf(priceLine);
        let price = priceLine;
        if (priceLine === "¥" && priceIdx >= 0 && lines[priceIdx + 1]) {
          price = "¥" + lines[priceIdx + 1] + (lines[priceIdx + 2] && lines[priceIdx + 2].startsWith(".") ? lines[priceIdx + 2] : "");
        }
        const sales = lines.find((l) => l.includes("已售")) || "";
        const badges = lines.filter((l) => l.includes("48小时") || l.includes("上新") || l.includes("评价") || l.includes("排行"));

        if (title) {
          cards.push({ page: pNum, title, price, sales, badges, href, img });
        }
      }

      const pageMatch = bodyText.match(/(\d+)\/(\d+)到页/);
      return {
        blocked,
        url: location.href,
        totalPagesHint: pageMatch ? Number(pageMatch[2]) : 9,
        currentPageHint: pageMatch ? Number(pageMatch[1]) : pNum,
        cards,
      };
    }, pageNum);

    return status;
  };

  let maxPages = 9;
  for (let p = 1; p <= maxPages; p++) {
    const res = await extractCurrentPage(p);
    if (res.blocked) {
      console.log(JSON.stringify({ status: "BLOCKED", page: p, url: res.url }));
      break;
    }
    if (res.totalPagesHint && res.totalPagesHint > 0) {
      maxPages = Math.min(res.totalPagesHint, 12);
    }
    let added = 0;
    for (const c of res.cards) {
      if (!seenTitles.has(c.title)) {
        seenTitles.add(c.title);
        allOffers.push(c);
        added++;
      }
    }
    console.log(`[CRAWL] Page ${p}/${maxPages}: found ${res.cards.length} cards, added ${added} unique (total: ${allOffers.length})`);

    if (p >= maxPages) break;

    // Click next page button politely
    const moved = await page.evaluate((nextP) => {
      // Try exact page number button or 下一页
      const candidates = Array.from(document.querySelectorAll("a, button, span, li"));
      const nextBtn = candidates.find((el) => {
        const t = (el.innerText || "").trim();
        return t === "下一页 >" || t === "下一页" || t.includes("下一页");
      });
      if (nextBtn) {
        nextBtn.click();
        return "clicked_next";
      }
      const numBtn = candidates.find((el) => (el.innerText || "").trim() === String(nextP));
      if (numBtn) {
        numBtn.click();
        return "clicked_num";
      }
      return "not_found";
    }, p + 1);

    if (moved === "not_found") {
      console.log(`[CRAWL] No pagination button found after page ${p}, stopping.`);
      break;
    }
    await page.waitForTimeout(2500);
  }

  await fs.mkdir(path.dirname(OUT_PATH), { recursive: true });
  await fs.writeFile(OUT_PATH, JSON.stringify({
    source_url: BASE_URL,
    company: "东莞市明美印刷制品有限公司",
    crawled_at: new Date().toISOString(),
    total_offers: allOffers.length,
    offers: allOffers,
  }, null, 2), "utf-8");

  console.log(`[CRAWL] Saved ${allOffers.length} offers to ${OUT_PATH}`);
  await task.finish({ keep: [] });
  console.log("[CRAWL] TaskSpace closed cleanly.");
})();

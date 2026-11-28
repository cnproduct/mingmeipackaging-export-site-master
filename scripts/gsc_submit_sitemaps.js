(async () => {
  const DOMAIN = process.env.SITE_DOMAIN || "paperpackageoem.com";
  const propertyUrl = `https://${DOMAIN}/`;
  const sitemapsUrl = "https://search.google.com/search-console/sitemaps?resource_id=" + encodeURIComponent(propertyUrl);

  const task = await taskSpace("mingmei-gsc-submit");
  const page = task.page("p1");
  console.log("[GSC] Opening:", sitemapsUrl);
  await page.goto(sitemapsUrl, { timeout: 25_000 });
  await page.waitForTimeout(3500);

  const hasInput = await page.evaluate(() => !!document.querySelector('input[aria-label*="sitemap" i], input[placeholder*="sitemap" i]'));
  if (!hasInput) {
    console.log("[GSC] Sitemap input not detected (check Google Search Console property ownership or login state).");
    await task.finish({ keep: [] });
    return;
  }

  for (const sm of ["sitemap.xml", "sitemap-dpp.xml"]) {
    await page.fill('css:input[aria-label*="sitemap" i], input[placeholder*="sitemap" i]', sm);
    await page.waitForTimeout(600);
    await page.click('role:button[name="SUBMIT"]', { label: `Submit ${sm}` });
    await page.waitForTimeout(3500);
    try { await page.click('role:button[name="Got it"]'); } catch (_) {}
    console.log("[GSC] Submitted:", sm);
  }
  await task.finish({ keep: [] });
})();

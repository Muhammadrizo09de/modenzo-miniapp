/* The support bot's "Open" button may open this main window. When Telegram signed this window with the support bot
   and the person is the owner, go straight to the HQ. The bot answers only yes or no (GET /api/hq/check, office.py). */
(function () {
  try {
    var tg = window.Telegram && window.Telegram.WebApp, d = tg && tg.initData, hash = location.hash || ''; /* the main window clears it later */
    if (!d) return;
    var c = window.AbortController ? new AbortController() : null;
    if (c) setTimeout(function () { c.abort(); }, 4000);
    fetch('https://bot.modenzo.app/api/hq/check', { headers: { 'X-Init-Data': d }, signal: c ? c.signal : undefined })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (j) { if (j && j.hq === true) location.replace('/office/?api=https://bot.modenzo.app' + hash); })
      .catch(function () {});
  } catch (e) {}
})();

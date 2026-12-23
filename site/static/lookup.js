// The lookup on data.html: reads api/coverage/<ISO3>.json and states the answer.
// Every number shown comes from that file; the page works without this script.
// The chosen country and quarter are kept in the address (#SDN/2024-Q1), so an answer
// can be shared or bookmarked.
(function () {
  "use strict";
  var form = document.getElementById("lookup");
  if (!form) return;
  var country = document.getElementById("lk-country");
  var period = document.getElementById("lk-period");
  var answer = document.getElementById("lk-answer");
  var cache = {};
  var latest = 0; // ignore replies to an earlier choice that arrive late

  // "0%" only when no land was under 3 passes; a small share keeps one decimal.
  function pct(x) {
    var p = 100 * x;
    return (p > 0 && p < 1 ? p.toFixed(1) : Math.round(p)) + "%";
  }

  // The page asks "Was free radar watching?", so the answer starts with that yes or no.
  function sentence(r) {
    if (typeof r.sentinel1_share_under_3_passes !== "number") {
      return "No number for free Sentinel-1 radar over " + r.name + " in " + r.period + ".";
    }
    var share = pct(r.sentinel1_share_under_3_passes);
    var head = r.sentinel1_dark
      ? "Not well. Free Sentinel-1 radar was dark over " + r.name + " in " + r.period
      : "Yes. Free Sentinel-1 radar could see " + r.name + " in " + r.period;
    var text = head + ": " + share + " of its land got fewer than 3 passes (the ledger calls a" +
      " country dark at 25% or more).";
    if (r.nisar_passes !== null && r.nisar_passes !== undefined) {
      text += " NISAR made " + r.nisar_passes + " passes, leaving " +
        pct(r.nisar_share_under_3_passes) + " of the land under 3.";
    }
    return text;
  }

  function load(code) {
    if (cache[code]) return Promise.resolve(cache[code]);
    return fetch("api/coverage/" + encodeURIComponent(code) + ".json")
      .then(function (res) { if (!res.ok) throw new Error(String(res.status)); return res.json(); })
      .then(function (data) { cache[code] = data; return data; });
  }

  function hashChoice() {
    var text = location.hash.replace(/^#/, "");
    try { text = decodeURIComponent(text); } catch (err) { text = ""; }  // a badly copied address
    var parts = text.split("/");
    return { country: (parts[0] || "").toUpperCase(), period: (parts[1] || "").replace("-", " ") };
  }

  function remember() {
    var h = "#" + country.value + "/" + period.value.replace(" ", "-");
    if (location.hash !== h) history.replaceState(null, "", h);
  }

  function show(data) {
    var row = data.quarters.filter(function (q) { return q.period === period.value; })[0];
    answer.textContent = row ? sentence(row) : "No ledger row for that quarter.";
    remember();
  }

  function fillPeriods(wanted) {
    var token = ++latest;
    period.disabled = true;
    answer.textContent = "Reading the ledger for " + country.options[country.selectedIndex].text + ".";
    return load(country.value).then(function (data) {
      if (token !== latest) return;
      var keep = wanted || period.value;
      period.innerHTML = "";
      data.quarters.forEach(function (q) {
        var o = document.createElement("option");
        o.value = q.period; o.textContent = q.period;
        period.appendChild(o);
      });
      var values = data.quarters.map(function (q) { return q.period; });
      period.value = values.indexOf(keep) >= 0 ? keep : values[values.length - 1];
      period.disabled = false;
      show(data);
    }).catch(function () {
      if (token === latest) answer.textContent = "The coverage file for this country could not be read.";
    });
  }

  function answerNow() {
    var token = latest;
    load(country.value).then(function (data) { if (token === latest) show(data); })
      .catch(function () { answer.textContent = "The coverage file for this country could not be read."; });
  }

  country.addEventListener("change", function () { fillPeriods(); });
  period.addEventListener("change", answerNow);
  form.addEventListener("submit", function (ev) { ev.preventDefault(); answerNow(); });

  function start() {
    var want = hashChoice();
    var code = want.country.replace(/[^A-Z]/g, "");
    var known = code && country.querySelector('option[value="' + code + '"]');
    if (known) country.value = code;
    else if (country.querySelector('option[value="SDN"]')) country.value = "SDN";
    fillPeriods(known ? want.period : "");
  }
  window.addEventListener("hashchange", start);
  start();
})();

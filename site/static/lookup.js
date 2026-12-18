// The lookup on data.html: reads api/coverage/<ISO3>.json and states the answer.
// Every number shown comes from that file; the page works without this script.
(function () {
  "use strict";
  var form = document.getElementById("lookup");
  if (!form) return;
  var country = document.getElementById("lk-country");
  var period = document.getElementById("lk-period");
  var answer = document.getElementById("lk-answer");
  var cache = {};

  function pct(x) { return Math.round(100 * x) + "%"; }

  function sentence(r) {
    var head = r.sentinel1_dark
      ? "Yes. Free Sentinel-1 radar was dark over " + r.name + " in " + r.period
      : "No. Free Sentinel-1 radar could see " + r.name + " in " + r.period;
    var text = head + ": " + pct(r.sentinel1_share_under_3_passes) +
      " of its land got fewer than 3 passes (the ledger calls a country dark at 25% or more).";
    if (r.nisar_passes !== null && r.nisar_passes !== undefined) {
      text += " NISAR made " + r.nisar_passes + " passes, leaving " +
        pct(r.nisar_share_under_3_passes) + " under 3.";
    }
    return text;
  }

  function load(code) {
    if (cache[code]) return Promise.resolve(cache[code]);
    return fetch("api/coverage/" + encodeURIComponent(code) + ".json")
      .then(function (res) { if (!res.ok) throw new Error(res.status); return res.json(); })
      .then(function (data) { cache[code] = data; return data; });
  }

  function fillPeriods() {
    period.disabled = true;
    load(country.value).then(function (data) {
      var keep = period.value;
      period.innerHTML = "";
      data.quarters.forEach(function (q) {
        var o = document.createElement("option");
        o.value = q.period; o.textContent = q.period;
        period.appendChild(o);
      });
      var values = data.quarters.map(function (q) { return q.period; });
      period.value = values.indexOf(keep) >= 0 ? keep : values[values.length - 1];
      period.disabled = false;
    }).catch(function () {
      answer.textContent = "The coverage file for this country could not be read.";
    });
  }

  country.addEventListener("change", fillPeriods);
  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    load(country.value).then(function (data) {
      var row = data.quarters.filter(function (q) { return q.period === period.value; })[0];
      answer.textContent = row ? sentence(row) : "No ledger row for that quarter.";
    });
  });
  var sudan = country.querySelector('option[value="SDN"]');
  if (sudan) country.value = "SDN";
  fillPeriods();
})();

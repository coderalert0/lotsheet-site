// Car flip profit calculator. The page explains the formula and a worked example without JavaScript; this only makes
// the form live.
(function () {
  var form = document.getElementById('calc'), out = document.getElementById('result');
  if (!form || !out) return;
  function num(name) { var v = parseFloat((form.elements[name].value || '').replace(/[$,\s]/g, '')); return isNaN(v) ? 0 : v; }
  function money(v) { return (v < 0 ? '-$' : '$') + Math.abs(v).toLocaleString('en-US', { maximumFractionDigits: 0 }); }
  function update() {
    var basis = num('buy') + num('fees') + num('recon');
    var holding = num('days') * num('perday');
    var profit = num('sale') - num('salecosts') - basis - holding;
    var roi = basis > 0 ? Math.round(profit / basis * 100) : 0;
    out.textContent = 'Cost basis ' + money(basis) + ', holding cost ' + money(holding) + ', profit ' + money(profit) +
      ', return on cost ' + roi + '%, break-even ' + money(basis + holding) + '.';
  }
  form.addEventListener('input', update);
  update();
})();

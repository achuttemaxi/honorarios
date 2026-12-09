# Arma la app instalable (GitHub Pages) a partir del Index.html de Apps Script.
import sys
src=open(sys.argv[1]).read()
api=sys.argv[2] if len(sys.argv)>2 else ''
def rep(a,b):
    global src
    assert src.count(a)==1,(a[:60],src.count(a)); src=src.replace(a,b)
rep('<base target="_top">\n','')
rep('<script>window.INICIAL = <?!= inicial ?>;</script>\n','')
head='''<link rel="manifest" href="manifest.json">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="icon" href="icon-192.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="apple-mobile-web-app-title" content="Honorarios">
<style>
  #claveBox{position:fixed;inset:0;background:var(--bg);z-index:99;padding:calc(60px + env(safe-area-inset-top)) 24px 24px}
  #claveBox[hidden]{display:none}
  #claveBox h2{margin:0 0 8px;font-size:26px}
  #claveBox p{color:var(--sec);font-size:15px;line-height:1.45;margin:0 0 16px}
  #claveBox input{width:100%;box-sizing:border-box;padding:13px 12px;border:none;border-radius:12px;font-size:18px;background:var(--fill);color:var(--fg);font-family:inherit;margin-bottom:10px}
  #claveInput{letter-spacing:2px;text-transform:uppercase;font-size:20px!important}
  #claveMsg{color:var(--red);font-size:14px;min-height:1em;margin:4px 0 12px}
</style>
'''
i=src.index('</head>'); src=src[:i]+head+src[i:]
box='''<div id="claveBox" hidden>
  <h2>Honorarios</h2>
  <p>Escribí la clave de la app (te la da el script de Google con <b>fijarClave</b>). Se pide una sola vez en este celular.</p>
  <input id="urlInput" placeholder="Dirección del script (…/exec)" autocomplete="off" hidden>
  <input id="claveInput" placeholder="CLAVE" autocomplete="off" autocapitalize="characters">
  <div id="claveMsg"></div>
  <button class="btn" id="claveOk">Entrar</button>
</div>
'''
i=src.index('<script>'); 
shim='''<script>
/* App instalable: vive en el celular (sw.js) y le habla al script de Google por internet con la clave de este teléfono.
   Donde la app decía google.script.run, ahora esto lo manda a la API (Api.gs). */
window.INICIAL = null;
var API_URL = %s;
function lsG(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
function lsS(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
function claveApp() { return lsG('hon_clave') || ''; }
function urlApi() { return lsG('hon_api') || API_URL; }
function pedirClave(msg) {
  document.getElementById('claveMsg').textContent = msg || '';
  document.getElementById('claveInput').value = claveApp();
  var u = document.getElementById('urlInput'); u.hidden = !!API_URL; u.value = urlApi();
  document.getElementById('claveBox').hidden = false;
}
function llamarApi(fn, args, ok, fail) {
  var falla = function (m) { if (fail) fail(new Error(m)); };
  if (!claveApp() || !urlApi()) { pedirClave(); return falla('Falta la clave de la app.'); }
  fetch(urlApi(), { method: 'POST', body: JSON.stringify({ clave: claveApp(), fn: fn, args: args }), redirect: 'follow' })
    .then(function (r) { return r.text(); })
    .then(function (t) {
      var d; try { d = JSON.parse(t); } catch (e) { return falla('Google no respondió bien (¿falta implementar la nueva versión del script?).'); }
      if (d.ok) { if (ok) ok(d.r); return; }
      if (d.error === 'CLAVE_INVALIDA') { pedirClave('La clave no es correcta.'); return falla('Clave incorrecta: cargala de nuevo.'); }
      falla(d.error);
    })
    .catch(function (e) { falla('Sin conexión. ' + ((e && e.message) || '')); });
}
window.google = { script: { run: (function mk(ok, fail) {
  return new Proxy({}, { get: function (_, n) {
    if (n === 'withSuccessHandler') return function (f) { return mk(f, fail); };
    if (n === 'withFailureHandler') return function (f) { return mk(ok, f); };
    return function () { llamarApi(String(n), Array.prototype.slice.call(arguments), ok, fail); };
  } });
})(null, null) } };
document.addEventListener('DOMContentLoaded', function () {
  document.getElementById('claveOk').onclick = function () {
    var v = document.getElementById('claveInput').value.trim().toUpperCase();
    var u = document.getElementById('urlInput').value.trim();
    if (!API_URL) { if (!/^https:\\/\\/script\\.google\\.com\\/.+\\/exec$/.test(u)) { document.getElementById('claveMsg').textContent = 'Pegá la dirección del script (termina en /exec).'; return; } lsS('hon_api', u); }
    if (!v) { document.getElementById('claveMsg').textContent = 'Escribí la clave.'; return; }
    lsS('hon_clave', v); location.reload();
  };
});
if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(function () {});
</script>
''' % (repr(api) if api else "''")
src=src[:i]+box+shim+src[i:]
open(sys.argv[3] if len(sys.argv)>3 else 'index.html','w').write(src)
print('ok')

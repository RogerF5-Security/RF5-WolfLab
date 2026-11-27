'use strict';
const $ = id => document.getElementById(id);
const key = new URLSearchParams(location.search).get('key');
let signature = '';

function card(item) {
  const el = document.createElement('article');
  el.className = 'sheep' + (item.source === 'sniff' ? ' sniffed' : '');
  const icon = document.createElement('div');
  icon.className = 'animal';
  const img = document.createElement('img');
  img.src = 'sheep.svg'; img.alt = 'Oveja'; img.width = 48; img.height = 38;
  icon.append(img);
  const name = document.createElement('b'); name.textContent = item.alias;
  el.append(icon, name);

  const tag = document.createElement('span');
  tag.className = 'src-tag';
  tag.textContent = item.source === 'sniff' ? 'SNIFFED · HTTP' : 'PORTAL';
  el.append(tag);

  const cred = document.createElement('div'); cred.className = 'cred';
  const user = document.createElement('span'); user.className = 'cred-user';
  user.textContent = item.username || '(sin usuario)';
  const pass = document.createElement('span'); pass.className = 'cred-pass';
  pass.textContent = item.secret || '••••';
  cred.append(user, pass); el.append(cred);

  const where = item.source === 'sniff' ? (item.site || 'un sitio') : (item.ssid || item.site || 'la red');
  const action = document.createElement('span'); action.className = 'cred-action';
  action.textContent = (item.source === 'sniff' ? 'envió credenciales a ' : 'inició sesión en ') + where + ' · HTTP sin cifrar';
  el.append(action);

  if (item.device) {
    const dev = document.createElement('span'); dev.className = 'cred-device';
    dev.textContent = item.device + (item.hostname ? ' · ' + item.hostname : '');
    el.append(dev);
  }
  return el;
}

async function refresh() {
  try {
    const r = await fetch('api.php' + (key ? '?key=' + encodeURIComponent(key) : ''), { cache: 'no-store' });
    if (!r.ok) throw new Error('HTTP ' + r.status);
    const d = await r.json();
    $('dot').className = 'dot online';
    $('connection').textContent = (d.total || 0) + ' capturas';
    const recent = d.recent || [];
    $('m-total').textContent = d.total || 0;
    $('m-portal').textContent = recent.filter(i => i.source !== 'sniff').length;
    $('m-sniff').textContent = recent.filter(i => i.source === 'sniff').length;
    const sig = JSON.stringify(recent);
    if (sig !== signature) {
      signature = sig;
      const flock = $('flock'); flock.replaceChildren();
      if (!recent.length) {
        const e = document.createElement('div'); e.className = 'wall-empty';
        e.textContent = 'El rebaño todavía está tranquilo. 🐑'; flock.append(e);
      }
      for (const item of recent) flock.append(card(item));
    }
  } catch (e) {
    $('connection').textContent = 'Mural sin actualización';
    $('dot').className = 'dot';
  }
}
refresh();
setInterval(refresh, 2000);

'use strict';
const $=id=>document.getElementById(id),key=new URLSearchParams(location.search).get('key');let signature='';
function sheepCard(item){
  const card=document.createElement('article');card.className='sheep';
  const icon=document.createElement('div');icon.className='animal';
  const sheep=document.createElement('img');sheep.src='/assets/sheep.svg';sheep.alt='Oveja';sheep.width=48;sheep.height=38;icon.append(sheep);
  const name=document.createElement('b');name.textContent=item.alias;card.append(icon,name);
  if(item.mode==='login'&&item.username){
    const cred=document.createElement('div');cred.className='cred';
    const user=document.createElement('span');user.className='cred-user';user.textContent=item.username;
    const pass=document.createElement('span');pass.className='cred-pass';pass.textContent=item.secret||'••••';
    cred.append(user,pass);card.append(cred);
    const action=document.createElement('span');action.className='cred-action';action.textContent='inició sesión en '+(item.ssid||'la red')+' · HTTP sin cifrar';card.append(action);
    if(item.device){const dev=document.createElement('span');dev.className='cred-device';dev.textContent=item.device;card.append(dev);}
  }else{
    const action=document.createElement('span');action.textContent='Formulario recibido';card.append(action);
  }
  return card;
}
async function refresh(){
  try{
    const r=await fetch('/api/public'+(key?'?key='+encodeURIComponent(key):''));if(!r.ok)throw Error('Sin acceso');
    const d=await r.json(),s=d.status||{};
    $('dot').className='dot'+(d.connected?' online':'');
    $('connection').textContent=d.demo?'DEMO · DATOS FICTICIOS':!d.connected?'Sin conexión · última lectura':s.active?'Campaña activa':'Campaña pausada';
    $('campaign').textContent=d.config.campaign+' / '+d.config.location;
    for(const f of ['associations','portalSessions','submissions'])$(f).textContent=s[f]||0;
    const login=(d.config.portalMode||'login')==='login';
    $('submissions-label').textContent=login?'Credenciales capturadas':'Formularios recibidos';
    const next=JSON.stringify(d.recent);
    if(next!==signature){
      signature=next;const flock=$('flock');flock.replaceChildren();
      if(!d.recent.length){const e=document.createElement('div');e.className='wall-empty';e.textContent='El rebaño todavía está tranquilo. 🐑';flock.append(e)}
      for(const item of d.recent)flock.append(sheepCard(item));
    }
  }catch(e){$('connection').textContent='Mural sin actualización';$('dot').className='dot'}
}
refresh();setInterval(refresh,2500);

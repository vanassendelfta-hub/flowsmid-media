/* MTF Socials: ontvangt de melding dat de post van vandaag klaarstaat en opent de app bij aantikken.
   Bewust zonder cache: de app haalt altijd de nieuwste post op. */
self.addEventListener('install',()=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));

self.addEventListener('push',e=>{
 let m={};
 try{m=e.data?e.data.json():{};}catch{try{m={body:e.data.text()};}catch{}}
 const icoon=new URL('icon-192.png',self.registration.scope).href;
 /* Elke push moet een zichtbare melding geven; anders trekt iOS de toestemming in. */
 e.waitUntil(self.registration.showNotification(m.title||'MTF Socials',{body:m.body||'',tag:m.tag||undefined,renotify:!!m.tag,icon:icoon,badge:icoon}));
});

self.addEventListener('notificationclick',e=>{
 e.notification.close();
 const doel=self.registration.scope;
 e.waitUntil((async()=>{
  const open=await self.clients.matchAll({type:'window',includeUncontrolled:true});
  const zelfde=open.find(c=>c.url.startsWith(doel));
  if(zelfde)return zelfde.focus();
  return self.clients.openWindow(doel);
 })());
});

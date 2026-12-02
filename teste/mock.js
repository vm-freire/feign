(function(){
 const bc=new BroadcastChannel('mockpeer'); const reg={}; const conns={};
 class E{constructor(){this.h={}} on(e,f){(this.h[e]=this.h[e]||[]).push(f)} once(e,f){const g=(...a)=>{this.h[e]=this.h[e].filter(x=>x!==g);f(...a)};this.on(e,g)} emit(e,...a){(this.h[e]||[]).slice().forEach(f=>f(...a))}}
 class Conn extends E{constructor(cid,side,peer){super();this.cid=cid;this.side=side;this.peer=peer;this.open=false}
  send(d){bc.postMessage({type:'data',cid:this.cid,to:this.side==='a'?'b':'a',p:JSON.parse(JSON.stringify(d))})} close(){}}
 class Peer extends E{constructor(id){super(); if(typeof id!=='string') id='anon'+Math.random().toString(36).slice(2); this.id=id;this.open=false;this.disconnected=false;this.destroyed=false;reg[id]=this;setTimeout(()=>{this.open=true;this.emit('open',id)},30)}
  connect(to){const cid=Math.random().toString(36).slice(2);const c=new Conn(cid,'a',to);conns[cid+'a']=c;bc.postMessage({type:'connect',to,cid,from:this.id});return c}
  destroy(){this.destroyed=true;delete reg[this.id]} reconnect(){}}
 bc.onmessage=e=>{const m=e.data;
  if(m.type==='connect'&&reg[m.to]){const c=new Conn(m.cid,'b',m.from);conns[m.cid+'b']=c;c.open=true;reg[m.to].emit('connection',c);setTimeout(()=>c.emit('open'),5);bc.postMessage({type:'accept',cid:m.cid})}
  else if(m.type==='accept'&&conns[m.cid+'a']){const c=conns[m.cid+'a'];c.open=true;c.emit('open')}
  else if(m.type==='data'&&conns[m.cid+m.to]){conns[m.cid+m.to].emit('data',m.p)}};
 window.Peer=Peer;
})();

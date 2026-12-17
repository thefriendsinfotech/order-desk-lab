(()=>{
const {id,brand,items,cats,offset,stem,guide,signature}=shopConfig
const page=document.body.dataset.view||'home',key='studio.'+stem
const read=()=>{try{return JSON.parse(sessionStorage.getItem(key)||'{}')}catch{return {}}}
let state=read(), liked=new Set(state.liked||[]), bag=new Map(state.bag||[]),ship=state.ship||0,group=-1,saved=false
const $=x=>document.querySelector(x),D=$('dialog'),usd=n=>'$'+n.toLocaleString('en-US'),food=id>=19,menu=[21,22].includes(id)
const path=(type,query='')=>stem+(type==='home'?'':'-'+type)+'.html'+query
const persist=()=>{try{sessionStorage.setItem(key,JSON.stringify({...state,ship,bag:[...bag],liked:[...liked]}))}catch{}}
const heart='<svg width="19" height="19" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.6" fill="none"><path d="M12 21 3 12C-3 4 7 0 12 6 17 0 27 4 21 12Z"/></svg>'
const photo=i=>{let j=i<8?i+offset:i-8;return '<span class="pic" role="img" aria-label="'+items[i][0]+'" style="'+(i>=8?'background-image:var(--more);':'')+'background-position:'+((j%4*105+2.5)/3.2)+'% '+((Math.floor(j/4)*105+2.5)/3.2)+'%"></span>'}
const pic=i=>i===24?'<span class="pair">'+photo(0)+photo(1)+'</span>':photo(i)
function variants(i){if(id===3&&!items[i][2].includes('one size'))return ['XS','S','M','L','XL'];if(id===5)return ['UK 5','UK 6','UK 7','UK 8','UK 9','UK 10','UK 11'];if(id===6&&cats[items[i][3]]==='Rings')return ['US 5','US 6','US 7','US 8','US 9'];if(id===20&&cats[items[i][3]]==='Coffee')return ['Whole bean','Espresso','Filter'];if(id===21&&i<4)return ['Mild','Medium','Hot'];return []}
function counts(){$('#qty').textContent=[...bag.values()].reduce((a,x)=>a+x.q,0);$('#likes').textContent=liked.size;$('#saved').classList.toggle('saved',saved);$('#saved').setAttribute('aria-pressed',saved);persist()}
function cards(list){return list.map(i=>{let [name,price,spec]=items[i];return '<article class="card"><a class="view" href="'+path('item','?id='+i)+'"><span class="frame">'+pic(i)+'</span><span class="caption"><b>'+name+'</b><span>'+usd(price)+'</span></span><span class="spec">'+spec+'</span></a><button class="heart" aria-label="Save '+name+'" aria-pressed="'+liked.has(i)+'" data-like="'+i+'">'+heart+'</button><button class="add" data-'+(variants(i).length?'open':'add')+'="'+i+'">'+(variants(i).length?'Choose options ↗':'Add to bag +')+'</button></article>'}).join('')}
function draw(){
 if(!$('#grid'))return
 const query=$('#search').value.trim().toLowerCase(),order=$('#sort').value
 let list=items.map((a,i)=>i).filter(i=>(!saved||liked.has(i))&&(group<0||items[i][3]===group)&&[items[i][0],items[i][2],cats[items[i][3]]].join(' ').toLowerCase().includes(query))
 if(order!=='0')list.sort((a,b)=>Number(order)*(items[a][1]-items[b][1]))
 $('#amount').textContent=list.length+' / '+items.length;$('#empty').hidden=!!list.length
 $('#grid').innerHTML=cards(list)
 document.querySelectorAll('.cats button').forEach((b,i)=>b.setAttribute('aria-pressed',!saved&&group===i-1));counts()
}
function reset(){group=-1;saved=false;$('#search').value='';$('#sort').value='0';draw()}
function openBox(html){D.className='drawer';D.innerHTML='<button class="close" aria-label="Close">×</button>'+html;$('.close').onclick=()=>D.close();if(!D.open)D.showModal();D.scrollTop=0}
function add(i,v){let code=i+'-'+v;let item=bag.get(code)||{i,v,q:0};item.q=Math.min(99,item.q+1);bag.set(code,item);counts();basket()}
function basket(){
 let sum=0,lines='',summary=[]
 for(let [k,{i,v,q}] of bag){let [n,p]=items[i],opt=variants(i)[v]||'';sum+=q*p;summary.push(q+' × '+n+' '+opt+'   '+usd(q*p))
 lines+='<div class="cartrow"><a class="thumb" href="'+path('item','?id='+i)+'">'+pic(i)+'</a><div><b>'+n+'</b><div class="spec">'+opt+'</div><div class="step"><button data-d="-1" aria-label="Decrease '+n+'" data-k="'+k+'">−</button>'+q+'<button data-d="1" aria-label="Increase '+n+'" data-k="'+k+'" '+(q>=99?'disabled':'')+'>+</button></div><button class="remove" data-k="'+k+'" data-d="-99">Remove</button></div><b>'+usd(q*p)+'</b></div>'}
 let choices=menu?['Dine in','Takeaway']:food?['Store pickup','Local delivery +$5']:['Standard delivery','Express delivery +$15'],fee=ship*(menu?0:food?5:15)
 let full=page==='checkout',html='<div class="tag">'+brand+' / Demo</div><h2>'+(full?'Review order':'Your bag')+'</h2>'+(!bag.size?'<p>Your bag is empty.</p>':lines+'<label>Fulfilment<select id="ship">'+choices.map((a,i)=>'<option '+(i===ship?'selected':'')+'>'+a+'</option>').join('')+'</select></label><div class="row"><span>Subtotal</span>'+usd(sum)+'</div><div class="row"><span>Delivery</span>'+usd(fee)+'</div><div class="row"><b>Total</b><strong>'+usd(sum+fee)+'</strong></div><button id="next" class="cta">'+(full?'Confirm demo order →':'Review order →')+'</button><small>Saved to the local demo server. No payments.</small>')+'<button class="outline" id="back">Continue browsing</button>'
 if(full)$('#summary').innerHTML=html;else openBox(html)
 if($('#ship'))$('#ship').onchange=e=>{ship=e.target.selectedIndex;persist();basket()}
 if($('#next'))$('#next').onclick=async e=>{if(!full){location.href=path('checkout');return}
 let b=e.currentTarget;b.disabled=true;let rec
 try{let res=await fetch('endpoint.php',{method:'POST',headers:{'Content-Type':'application/json','X-Studio':'demo'},body:JSON.stringify({shop:stem,lines:[...bag.values()],ship})});if(!res.ok)throw Error();rec=await res.json()}catch{b.textContent='Could not save. Try again';b.disabled=false;return}
 state.order={lines:summary,total:rec.total,method:choices[ship],status:0,ref:rec.ref};bag.clear();ship=0;persist();location.href=path('order')}
 $('#back').onclick=()=>{if(full)location.href=path('home','#catalog');else D.close()}
 document.querySelectorAll('[data-k]').forEach(b=>b.onclick=()=>{let k=b.dataset.k,r=bag.get(k);r.q+=Number(b.dataset.d);if(r.q<=0)bag.delete(k);counts();basket()})
}
function order(){let o=state.order,steps=menu?['Received','In the kitchen','Ready to serve']:['Received','Preparing',o?.method==='Store pickup'?'Ready for pickup':'Dispatched']
 $('#summary').innerHTML='<div class="tag">Order tracking · Simulation</div>'+(o?'<h2>'+steps[o.status]+'</h2><p>Sample #'+o.ref+' · '+o.method+'</p><progress max="3" value="'+(o.status+1)+'"></progress><pre>'+o.lines.join('\n')+'</pre><h3>Total '+usd(o.total)+'</h3>'+(o.status<2?'<button class="cta" id="advance">Simulate next step →</button>':'')+'<button class="outline" id="receipt">Save summary ↓</button>':'<p>No sample order in this tab.</p>')+'<p><a href="'+path('home','#catalog')+'">Return to collection ↗</a></p>'
 if($('#advance'))$('#advance').onclick=()=>{o.status++;persist();order()}
 if($('#receipt'))$('#receipt').onclick=()=>{let a=document.createElement('a');a.href='data:text/plain;charset=utf-8,'+encodeURIComponent(brand+' · DEMO ONLY\n'+$('#summary').innerText);a.download=brand+'-sample.txt';a.click()}
}
if(page==='item'){
 let i=Number(new URLSearchParams(location.search).get('id'));if(!Number.isInteger(i)||!items[i])i=0
 let [n,p,s,c]=items[i],v=variants(i),extra=items.map((a,j)=>j).filter(j=>j!==i).sort((a,b)=>Number(items[b][3]===c)-Number(items[a][3]===c)).slice(0,4)
 document.title=n+' · '+brand
 $('main').innerHTML='<a href="'+path('home','#catalog')+'">← Collection</a><div class="product"><div class="art">'+pic(i)+'</div><div><div class="tag">'+brand+' / '+cats[c]+'</div><h1>'+n+'</h1><h3>'+usd(p)+'</h3><p>'+s+'</p>'+(v.length?'<label>'+(id===20?'Grind':id===21?'Heat':'Size')+'<select id="opt">'+v.map(x=>'<option>'+x+'</option>').join('')+'</select></label>':'')+'<button class="cta" id="add">Add to bag <span>+</span></button><button class="outline" data-like="'+i+'">'+(liked.has(i)?'Saved ♥':'Save ♡')+'</button><details open><summary>Selection notes</summary>'+signature+'</details><details><summary>Delivery &amp; collection</summary>'+(menu?'Choose dine in or takeaway.':food?'Collect in store or select local delivery for $5.':'Standard delivery is included. Express adds $15 per order.')+' This store uses simulated orders.</details></div></div><h2>Explore more</h2><div class="grid">'+cards(extra)+'</div>'
 $('#add').onclick=()=>add(i,$('#opt')?.selectedIndex||0)
}else if(page==='checkout')basket()
else if(page==='order')order()
else{
 $('#reset').onclick=reset;$('#search').oninput=draw;$('#sort').onchange=draw
 document.querySelectorAll('.cats button').forEach((b,i)=>b.onclick=()=>{group=i-1;saved=false;draw()})
 $('#art').innerHTML=pic(5);saved=location.hash==='#saved';draw();if(saved)$('#catalog').scrollIntoView()
}
$('#saved').onclick=()=>{if(!$('#grid')){location.href=path('home','#saved');return}let next=!saved;reset();saved=next;draw();$('#catalog').scrollIntoView()}
document.addEventListener('click',e=>{let b=e.target.closest('button');if(!b)return
 if(b.hasAttribute('data-like')){let i=+b.dataset.like;liked.has(i)?liked.delete(i):liked.add(i);if($('#grid'))draw();else{if(!b.classList.contains('heart'))b.textContent=liked.has(i)?'Saved ♥':'Save ♡';b.setAttribute('aria-pressed',liked.has(i));counts()}}
 else if(b.hasAttribute('data-open'))location.href=path('item','?id='+b.dataset.open)
 else if(b.hasAttribute('data-add'))add(+b.dataset.add,0)})
$('#bag').onclick=()=>{if(page==='order')location.href=path('checkout');else basket()};counts()
window.addEventListener('pageshow',e=>{if(e.persisted)location.reload()})
})()

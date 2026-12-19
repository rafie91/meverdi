(() => {
'use strict';
const localeScript=document.querySelector('#locale-interface');
const locale=localeScript ? JSON.parse(localeScript.textContent) : null;
const text=s=>locale?.messages?.[s] || s;
const edition=locale?.index || window.edition;
const $=(s,o=document)=>o.querySelector(s), all=(s,o=document)=>[...o.querySelectorAll(s)];
const normalize=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/\bturkey\b/g,'turkiye').replace(/[’']/g,'').trim();
function matches(text,query) {
  const content=normalize(text);
  return normalize(query).split(/\s+/).every(q=>content.includes(q));
}
const menu=$('#toggle'), nav=$('#nav');
function closeMenu(){nav.classList.remove('open');menu.setAttribute('aria-expanded','false');}
menu.addEventListener('click',()=>menu.setAttribute('aria-expanded',nav.classList.toggle('open')?'true':'false'));
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&nav.classList.contains('open')){closeMenu();menu.focus()}});
const dialog=$('#search'), field=$('input',dialog), list=$('.qresults');
function showResults(){
  const q=field.value.trim();
  const rows=q ? edition.filter(r=>matches(r.join(' '),q)).sort((a,b)=>Number(matches(b[0],q))-Number(matches(a[0],q))) :
      (locale?.defaults || ['/news/','/articles/','/trade/','/markets/','/products/']).map(u=>edition.find(r=>r[1]===u)).filter(Boolean);
  list.replaceChildren();
  if(!rows.length||!q){
    const msg=document.createElement('p');
    msg.textContent=text(q?'No results. Try a country, market or product.':'Explore the edition');
    list.append(msg);
  }
  rows.forEach(([heading,url,kind])=>{
    const a=document.createElement('a'), t=document.createElement('small');
    a.href=url;t.textContent=kind;
    a.append(t,heading);a.addEventListener('click',()=>dialog.close());
    list.append(a);
  });
  dialog.scrollTop=0;
}
all('.openq').forEach(el=>el.addEventListener('click',()=>{
  closeMenu();field.value='';showResults();dialog.showModal();field.focus();
}));
$('button',dialog).addEventListener('click',()=>dialog.close());
dialog.addEventListener('click',e=>{
  const b=dialog.getBoundingClientRect();
  if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom) dialog.close();
});
field.addEventListener('input',showResults);
field.addEventListener('keydown',e=>{if(e.key==='Enter')$('a',list)?.click()});
all('[data-filterable]').forEach(panel=>{
  const q=$('[data-query]',panel), group=$('[data-group]',panel), topic=$('[data-topic]',panel), tables=panel.hasAttribute('data-tables'), pairs=panel.hasAttribute('data-pairs');
  const items=all(tables||pairs?'tbody tr':'[data-item]',panel);
  function update(){
    let count=0;
    items.forEach(el=>{
      const text=pairs ? el.cells[0].textContent+' '+el.cells[1].textContent : tables ? el.cells[0].textContent : el.textContent+' '+(el.dataset.words||'');
      el.hidden=!matches(text,q.value)||(!!group?.value&&(pairs ? el.cells[0].textContent : el.dataset.key)!==(pairs && locale ? group.selectedOptions[0].textContent : group.value))||(!!topic?.value && el.dataset.topicKey!==topic.value);
      if(!el.hidden)count++;
    });
    if(pairs) $('.scroll',panel).hidden=!count;
    if(tables)all('section.datablock',panel).forEach(el=>el.hidden=!$('tbody tr:not([hidden])',el));
    $('[data-count]',panel).textContent=count+' '+(locale?.messages?.[count===1?'result':'results'] || (count===1?'result':'results'));
    $('[data-empty]',panel).hidden=!!count;
  }
  group?.addEventListener('change',update);
  topic?.addEventListener('change',update);
  q.addEventListener('input',update);update();
});
const harvestSort=$('[data-harvest-sort]'), harvestGrid=$('[data-harvest-grid]');
if(harvestSort && harvestGrid){
  const cards=all('[data-item]',harvestGrid);
  function sortHarvest(){
    const field=harvestSort.value==='area'?'area':'production';
    const language=document.documentElement.lang;
    const value=(card)=>Number(card.dataset[field]);
    cards.slice().sort((a,b)=>value(b)-value(a)||$('h2',a).textContent.localeCompare($('h2',b).textContent,language))
      .forEach(card=>harvestGrid.append(card));
  }
  harvestSort.addEventListener('change',sortHarvest);
  if(harvestSort.value==='area')sortHarvest();
}
const copy=$('.copy');
copy?.addEventListener('click',async()=>{
  try{
    await navigator.clipboard.writeText(location.href);
    const prev=copy.innerHTML;
    copy.disabled=true;copy.textContent=text('Link copied');
    setTimeout(()=>{copy.innerHTML=prev;copy.disabled=false},2100);
  }catch{
    const link=document.createElement('input');
    link.readOnly=true;link.value=location.href;link.setAttribute('aria-label',text('Page link'));
    copy.replaceWith(link);link.focus();link.select();
  }
});
const calculator=$('.convert');
if(calculator){
  function convert(){
    const amount=$('#amount').valueAsNumber/Number($('#weight').value);
    const fmt=new Intl.NumberFormat(locale ? document.documentElement.lang : 'en-US',{minimumFractionDigits:2,maximumFractionDigits:3});
    $('#result').textContent=Number.isFinite(amount*1000)&&amount>=0 ?
       $('#currency').value+'   '+fmt.format(amount)+'/kg  ·  '+fmt.format(amount*0.45359237)+'/lb  ·  '+fmt.format(amount*1000)+'/t' :
       text('Enter a valid price of zero or more.');
  }
  calculator.addEventListener('input',convert);
  convert();
}
const marketCards = Array.from(document.querySelectorAll('.market-cards > a[data-market]'))
  .map(link => {
    const template = document.querySelector('template[data-market-options="' + link.dataset.market + '"]');
    return {link, options: template ? Array.from(template.content.children) : [], active: -1};
  }).filter(card => card.options.length > 1);
if (marketCards.length) {
  const period = 10 * 60 * 1000;
  let timer;
  function rotateMarketCards() {
    clearTimeout(timer);
    const now = Date.now(), slot = Math.floor(now / period);
    for (const card of marketCards) {
      const i = slot % card.options.length;
      if (card.active === i || document.activeElement === card.link) continue;
      const next = card.options[i].cloneNode(true);
      card.link.setAttribute('href', next.getAttribute('href'));
      card.link.replaceChildren(...next.childNodes);
      card.active = i;
    }
    timer = setTimeout(rotateMarketCards, Math.max(1, (slot + 1) * period - Date.now()));
  }
  for (const card of marketCards) card.link.addEventListener('blur', rotateMarketCards);
  document.addEventListener('visibilitychange', () => {
    if (!document.hidden) rotateMarketCards();
  });
  window.addEventListener('pageshow', rotateMarketCards);
  rotateMarketCards();
}
})();

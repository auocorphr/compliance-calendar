import re,sys
src=open(sys.argv[1],encoding='utf-8').read()
helmet=re.search(r'<helmet>(.*?)</helmet>',src,re.S).group(1)
body=re.search(r'</helmet>(.*?)</x-dc>',src,re.S).group(1)
logic=re.search(r'<script type="text/x-dc"[^>]*>(.*?)</script>',src,re.S).group(1)
runtime=r'''
{
class DCLogic{constructor(p){this.props=p||{};this.state={}}setState(s){Object.assign(this.state,s);render()}}
const get=(scope,expr)=>{expr=expr.trim();if(expr==='true')return true;if(expr==='false')return false;
  let v=scope;for(const k of expr.split('.')){if(v==null)return undefined;v=v[k]}return v};
const ONE=/^\s*\{\{([^}]+)\}\}\s*$/,ANY=/\{\{([^}]+)\}\}/g,BOOL=['checked','disabled','selected'];
const proc=(node,scope)=>{
  for(const c of [...node.childNodes]){
    if(c.nodeType===3){if(c.data.includes('{{'))c.data=c.data.replace(ANY,(_,e)=>{const v=get(scope,e);return v==null?'':v});continue}
    if(c.nodeType!==1)continue;
    const tag=c.tagName.toLowerCase();
    if(tag==='sc-for'){const list=get(scope,c.getAttribute('list').replace(/[{}]/g,''))||[],as=c.getAttribute('as');
      const frag=document.createDocumentFragment();
      for(const it of list){const w=document.createElement('div');for(const k of c.childNodes)w.appendChild(k.cloneNode(true));proc(w,Object.assign(Object.create(scope),{[as]:it}));while(w.firstChild)frag.appendChild(w.firstChild)}
      c.replaceWith(frag);continue}
    if(tag==='sc-if'){if(get(scope,c.getAttribute('value').replace(/[{}]/g,''))){proc(c,scope);c.replaceWith(...c.childNodes)}else c.remove();continue}
    for(const a of [...c.attributes]){
      if(a.name.startsWith('hint-')){c.removeAttribute(a.name);continue}
      if(!a.value.includes('{{'))continue;
      const m=a.value.match(ONE);
      if(a.name.startsWith('on')){c.removeAttribute(a.name);const fn=m&&get(scope,m[1]);if(typeof fn==='function')c.addEventListener(a.name.slice(2),fn);continue}
      if(BOOL.includes(a.name)){const v=m&&get(scope,m[1]);c.removeAttribute(a.name);c[a.name]=!!v;if(v)c.setAttribute(a.name,'');continue}
      c.setAttribute(a.name,a.value.replace(ANY,(_,e)=>{const v=get(scope,e);return v==null?'':v}))
    }
    proc(c,scope)
  }
};
const tpl=document.getElementById('tpl'),root=document.getElementById('app');
'''+logic+r'''
const comp=new Component({});
function render(){const n0=root.querySelector('nav'),sl=n0?n0.scrollLeft:0;const f=tpl.content.cloneNode(true);proc(f,comp.renderVals());root.replaceChildren(f);const n=root.querySelector('nav');if(n){n.scrollLeft=sl;const a=n.querySelector('[aria-pressed="true"]');if(a&&n.scrollWidth>n.clientWidth){const r=a.getBoundingClientRect(),nr=n.getBoundingClientRect();if(r.left<nr.left||r.right>nr.right)n.scrollLeft+=r.left-nr.left-(nr.width-r.width)/2}}}
render();
}
'''
extras=r'''
<style>
html.dark{color-scheme:dark}
html.dark body{background:#0E1116}
html.dark #app,html.dark #foot{filter:invert(1) hue-rotate(180deg) contrast(.9)}
html.dark #app header{filter:invert(1) hue-rotate(180deg) contrast(1.11)}
html.dark #foot{background:#F4F5F7}
[data-theme-toggle]:hover,[data-tour-open]:hover{background:#1E293B!important}
[data-theme-toggle]:focus-visible,[data-tour-open]:focus-visible,.tour-card button:focus-visible{outline:2px solid #FDBA74;outline-offset:2px}
html.dark [data-theme-toggle]{background:#1E293B!important;color:#FDE68A!important}
.tour-ov{position:fixed;inset:0;z-index:1000}
.tour-spot{position:fixed;border-radius:12px;box-shadow:0 0 0 9999px rgba(15,23,42,.62);transition:all .25s ease;pointer-events:none}
.tour-spot.none{left:50%!important;top:40%!important;width:0!important;height:0!important}
.tour-card{position:fixed;width:min(340px,calc(100vw - 24px));box-sizing:border-box;background:#fff;color:#111827;border-radius:14px;padding:18px 18px 14px;box-shadow:0 12px 40px rgba(0,0,0,.28);font:14px/1.6 'Noto Sans TC',system-ui,sans-serif;transition:top .25s ease,left .25s ease}
.tour-card:focus{outline:none}
.tour-card h2{margin:0 28px 6px 0;font-size:16px;font-weight:700}
.tour-card p{margin:0 0 14px;color:#374151}
.tour-x{position:absolute;top:8px;right:8px;width:36px;height:36px;border:0;background:transparent;color:#6B7280;border-radius:8px;font-size:20px;line-height:1;cursor:pointer}
.tour-x:hover{background:#F1F5F9}
.tour-row{display:flex;align-items:center;gap:8px}
.tour-dots{flex:1;display:flex;gap:5px}
.tour-dots i{width:7px;height:7px;border-radius:50%;background:#CBD5E1}
.tour-dots i.on{background:#EA580C;width:18px;border-radius:4px}
.tour-btn{min-height:40px;padding:0 14px;border-radius:999px;font:500 14px 'Noto Sans TC',system-ui,sans-serif;cursor:pointer;border:1px solid #CBD5E1;background:#fff;color:#374151}
.tour-btn.pri{background:#0F172A;border-color:#0F172A;color:#fff}
.tour-skip{border:0;background:transparent;color:#6B7280;text-decoration:underline;padding:0 6px}
html.dark .tour-card{background:#1A1F27;color:#F3F4F6}
html.dark .tour-card p{color:#CBD5E1}
html.dark .tour-x:hover{background:#2A313C}
html.dark .tour-btn{background:#1A1F27;color:#E5E7EB;border-color:#475569}
html.dark .tour-btn.pri{background:#FDBA74;border-color:#FDBA74;color:#0F172A}
html.dark .tour-skip{background:transparent;color:#9CA3AF}
html.dark .tour-dots i{background:#475569}
.task-ov{position:fixed;inset:0;z-index:1001;background:rgba(15,23,42,.62);display:flex;align-items:center;justify-content:center;padding:12px}
.task-box{width:min(460px,100%);max-height:100%;overflow:auto;box-sizing:border-box;background:#fff;color:#111827;border-radius:14px;padding:20px;font:14px/1.6 'Noto Sans TC',system-ui,sans-serif}
.task-box h2{margin:0 0 6px;font-size:17px}.task-box p{margin:0 0 12px;color:#374151}.task-box label{font-weight:500}
.task-box input{width:100%;box-sizing:border-box;min-height:44px;margin:4px 0 8px;padding:0 12px;border:1px solid #94A3B8;border-radius:8px;font:16px system-ui,sans-serif;background:#fff;color:#111827}
.task-box .task-msg{min-height:22px;color:#047857}.task-box .task-msg.bad{color:#B91C1C}
.task-row{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center;margin-top:8px}.task-box .tour-btn{min-height:44px}
html.dark .task-box{background:#1A1F27;color:#F3F4F6}html.dark .task-box p{color:#CBD5E1}html.dark .task-box a{color:#93C5FD}
html.dark .task-box input{background:#0E1116;color:#F3F4F6;border-color:#475569}html.dark .task-box .task-msg{color:#6EE7B7}html.dark .task-box .task-msg.bad{color:#FCA5A5}
@media (max-width:760px){.tour-card{left:12px!important;right:12px;width:auto;bottom:max(12px,env(safe-area-inset-bottom));top:auto!important}}
@media (prefers-reduced-motion:reduce){.tour-spot,.tour-card{transition:none}}
</style>
<script>try{var t=localStorage.getItem('cc-theme');if(t==='dark'||(!t&&matchMedia('(prefers-color-scheme: dark)').matches))document.documentElement.classList.add('dark')}catch(e){}</script>
'''
task=r'''
// 一鍵建立 Planner 任務。流程網址只存在使用者自己的瀏覽器，不可寫進網站或 repo。
window.ccTask=(function(){
var KEY_U='cc-task-url',KEY_S='cc-task-sent',HELP='https://github.com/auocorphr/compliance-calendar/blob/main/docs/planner-setup.md';
function read(k){try{return localStorage.getItem(k)||''}catch(e){return ''}}
function write(k,v){try{v?localStorage.setItem(k,v):localStorage.removeItem(k);return true}catch(e){return false}}
function sent(){try{return JSON.parse(read(KEY_S))||{}}catch(e){return {}}}
function valid(u){try{var x=new URL(u);return x.protocol==='https:'&&/\.(logic\.azure\.com|powerplatform\.com)$/.test(x.hostname)}catch(e){return false}}
function cut(s,n){return s.length>n?s.slice(0,n-1)+'…':s}
function payload(t){
  var notes=[t.summary,'分類：'+t.category,'階段：'+t.stage,'影響範圍：'+t.scope,'官方來源：\n'+t.sources.map(function(s){return s.label+' '+s.url}).join('\n')].filter(Boolean).join('\n\n');
  return {type:'message',attachments:[{contentType:'application/vnd.microsoft.card.adaptive',contentUrl:null,content:{
    $schema:'http://adaptivecards.io/schemas/adaptive-card.json',type:'AdaptiveCard',version:'1.2',body:[{type:'TextBlock',text:t.title,wrap:true}],
    task:{id:t.id,title:cut('【法遵】'+t.title,250),category:t.category,due:t.due?t.due+'T10:00:00Z':null,notes:notes,
      checklist:t.todo.slice(0,20).map(function(x,i){return {id:String(i+1),title:cut(x,100),isChecked:false}})}}}]}}
function post(t){
  var c=new AbortController(),timer=setTimeout(function(){c.abort()},20000);
  return fetch(read(KEY_U),{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload(t)),signal:c.signal,referrerPolicy:'no-referrer'})
    .then(function(r){if(!r.ok)throw new Error('流程沒有接受（代碼 '+r.status+'），任務沒有建立。請檢查 Planner 連線設定。')},
      function(){throw new Error('無法確認是否送達。請先到 Planner 查看，沒有任務再重試。')})
    .finally(function(){clearTimeout(timer)})}
var box=null,last=null;
function close(){if(!box)return;box.remove();box=null;document.removeEventListener('keydown',key);if(last&&last.isConnected)last.focus()}
function key(e){if(e.key==='Escape')return close();if(e.key!=='Tab')return;var f=box.querySelectorAll('input,button,a'),a=f[0],z=f[f.length-1];
  if(e.shiftKey&&document.activeElement===a){e.preventDefault();z.focus()}else if(!e.shiftKey&&document.activeElement===z){e.preventDefault();a.focus()}}
function open(html){close();last=document.activeElement;box=document.createElement('div');box.className='task-ov';
  box.innerHTML='<div class="task-box" role="dialog" aria-modal="true" aria-labelledby="task-h">'+html+'</div>';
  document.body.appendChild(box);document.addEventListener('keydown',key);
  box.addEventListener('click',function(e){if(e.target===box||e.target.closest('[data-x]'))close()});return box}
function setup(done){
  var b=open('<h2 id="task-h">Planner 連線設定</h2><p>貼上 Power Automate 流程的網址，只需設定一次。網址只存在這個裝置的瀏覽器，不會上傳到網站。請勿把網址分享給別人。</p>'+
   '<label for="task-u">流程網址</label><input id="task-u" type="password" autocomplete="off" spellcheck="false" placeholder="https://…"><p class="task-msg" role="status"></p>'+
   '<div class="task-row"><button type="button" class="tour-btn pri" data-save>儲存</button><button type="button" class="tour-btn" data-test>儲存並送測試任務</button><button type="button" class="tour-btn" data-x>關閉</button></div>'+
   '<div class="task-row"><a href="'+HELP+'" target="_blank" rel="noopener">怎麼取得網址</a><button type="button" class="tour-btn tour-skip" data-clear>清除這個裝置的設定</button></div>');
  var i=b.querySelector('input'),m=b.querySelector('.task-msg'),say=function(t,bad){m.textContent=t;m.classList.toggle('bad',!!bad)};
  i.value=read(KEY_U);i.focus();
  function save(){var u=i.value.trim();if(!valid(u)){say('網址不對，請貼上 Power Automate 觸發程序產生的完整網址。',true);return false}
    if(!write(KEY_U,u)){say('這個瀏覽器不允許儲存設定，可能是無痕模式。',true);return false}return true}
  b.querySelector('[data-save]').onclick=function(){if(save()){close();if(done)done()}};
  b.querySelector('[data-test]').onclick=function(){if(!save())return;var t=this;t.disabled=true;say('送出中…');
    post({id:'test',title:'連線測試，可以刪除',category:'測試',due:'',stage:'測試',scope:'測試',summary:'由法遵行事曆網站送出的測試任務。',todo:['確認負責人是自己','確認後刪除這筆任務'],sources:[{label:'法遵行事曆',url:'https://auocorphr.github.io/compliance-calendar/'}]})
     .then(function(){say('流程已收到，請到 Planner 確認有一筆「連線測試」任務。')},function(e){say(e.message,true)}).then(function(){t.disabled=false})};
  b.querySelector('[data-clear]').onclick=function(){write(KEY_U,'');i.value='';say('已清除。')}}
function again(at,yes){var b=open('<h2 id="task-h">這則已經送出過</h2><p>這個裝置在 '+at+' 送出過這則任務，再送一次可能會多出一筆。</p><div class="task-row"><button type="button" class="tour-btn pri" data-x>不用了</button><button type="button" class="tour-btn" data-yes>再送一次</button></div>');
  b.querySelector('[data-x]').focus();b.querySelector('[data-yes]').onclick=function(){close();yes()}}
var busy={};
function send(t,on){
  if(busy[t.id])return;
  function go(){if(busy[t.id])return;busy[t.id]=1;on({busy:true});
    post(t).then(function(){var s=sent(),d=new Date();s[t.id]=(d.getMonth()+1)+'/'+d.getDate()+' '+String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0');write(KEY_S,JSON.stringify(s));delete busy[t.id];on({})},
      function(e){delete busy[t.id];on({error:e.message})})}
  if(!valid(read(KEY_U)))return setup(go);
  var at=sent()[t.id];at?again(at,go):go()}
return {send:send,setup:function(){setup()},sentAt:function(id){return String(sent()[id]||'').replace(/[^0-9\/: ]/g,'')}};
})();
'''
ui=r'''
(function(){
var root=document.documentElement,KEY_T='cc-theme',KEY_G='cc-tour-done';
function store(k,v){try{localStorage.setItem(k,v)}catch(e){}}
function read(k){try{return localStorage.getItem(k)}catch(e){return null}}
function syncTheme(){var d=root.classList.contains('dark');document.querySelectorAll('[data-theme-toggle]').forEach(function(b){b.setAttribute('aria-pressed',d);b.title=d?'切換為日間模式':'切換為夜間模式';b.setAttribute('aria-label',b.title)})}
document.addEventListener('click',function(e){
  if(e.target.closest('[data-theme-toggle]')){var d=root.classList.toggle('dark');store(KEY_T,d?'dark':'light');syncTheme()}
  else if(e.target.closest('[data-tour-open]'))start();
});
new MutationObserver(syncTheme).observe(document.getElementById('app'),{childList:true});syncTheme();

var STEPS=[
 {t:'歡迎使用法遵行事曆',d:'這裡整理政府官方公布的勞工法令異動，並提醒你在計薪週前完成薪資或福利調整。跟著幾個步驟認識畫面，可以隨時按「略過」或 × 關閉。'},
 {s:'nav',t:'功能頁簽',d:'分成「總覽」「法令追蹤」「設定」三區。電腦版在左側；手機版在頂部，可以左右滑動切換。'},
 {s:'main',t:'內容區',d:'顯示目前頁簽的內容，例如行事曆、法令異動提醒、法案進度。每則都附政府官方來源連結。'},
 {s:'alerts',t:'新提醒',d:'有新的法令異動時會顯示在這裡，點一下直接看提醒內容與需要調整的項目。'},
 {s:'theme',sel:'[data-theme-toggle]',t:'夜間模式',d:'點太陽圖示切換日間與夜間模式，網站會記住你的選擇。'},
 {s:'help',sel:'[data-tour-open]',t:'隨時再看一次',d:'引導關閉後不會再自動出現。之後想再看，點這個問號就可以重新開始。'}
];
var ov,spot,card,i=0,last=null;
function target(st){if(!st.s)return null;var el=document.querySelector(st.sel||'[data-tour="'+st.s+'"]');if(!el)return null;var r=el.getBoundingClientRect();return r.width&&r.height?el:null}
function start(){if(ov)return;last=document.activeElement;i=0;
  ov=document.createElement('div');ov.className='tour-ov';ov.innerHTML='<div class="tour-spot"></div><div class="tour-card" role="dialog" aria-modal="true" aria-labelledby="tour-h" tabindex="-1"></div>';
  document.body.appendChild(ov);spot=ov.firstChild;card=ov.lastChild;
  ov.addEventListener('click',function(e){if(e.target===ov)close()});
  document.addEventListener('keydown',key);addEventListener('resize',place);addEventListener('scroll',place,true);show()}
function close(){if(!ov)return;store(KEY_G,'1');ov.remove();ov=null;document.removeEventListener('keydown',key);removeEventListener('resize',place);removeEventListener('scroll',place,true);if(last&&last.focus)try{last.focus()}catch(e){}}
function key(e){if(e.key==='Escape')close();else if(e.key==='ArrowRight')go(1);else if(e.key==='ArrowLeft')go(-1);else if(e.key==='Tab'){var f=card.querySelectorAll('button');if(!f.length)return;var a=f[0],z=f[f.length-1];if(document.activeElement===card||!card.contains(document.activeElement)){e.preventDefault();(e.shiftKey?f[f.length-1]:f[0]).focus();return}if(e.shiftKey&&document.activeElement===a){e.preventDefault();z.focus()}else if(!e.shiftKey&&document.activeElement===z){e.preventDefault();a.focus()}}}
function go(n){var j=i+n;if(j<0)return;if(j>=STEPS.length)return close();i=j;show()}
function show(){var st=STEPS[i],n=STEPS.length,dots='';for(var k=0;k<n;k++)dots+='<i class="'+(k===i?'on':'')+'"></i>';
  card.innerHTML='<button type="button" class="tour-x" aria-label="關閉引導">×</button><h2 id="tour-h">'+st.t+'</h2><p>'+st.d+'</p><div class="tour-row"><div class="tour-dots" aria-label="第 '+(i+1)+' 步，共 '+n+' 步">'+dots+'</div>'+
   (i===0?'<button type="button" class="tour-btn tour-skip" data-a="x">略過</button>':'<button type="button" class="tour-btn" data-a="-1">上一步</button>')+
   '<button type="button" class="tour-btn pri" data-a="1">'+(i===n-1?'完成':'下一步')+'</button></div>';
  card.querySelector('.tour-x').onclick=close;
  card.querySelectorAll('[data-a]').forEach(function(b){b.onclick=function(){var a=b.getAttribute('data-a');a==='x'?close():go(+a)}});
  var el=target(st);if(el&&el.scrollIntoView){var r=el.getBoundingClientRect();if(r.top<0||r.bottom>innerHeight&&r.height<innerHeight)el.scrollIntoView({block:'center'})}
  place();card.focus({preventScroll:true})}
function place(){if(!ov)return;var st=STEPS[i],el=target(st),W=innerWidth,H=innerHeight,mob=W<=760,cw=card.offsetWidth,ch=card.offsetHeight,g=12;
  if(!el){spot.classList.add('none');if(!mob){card.style.left=(W-cw)/2+'px';card.style.top=Math.max(g,(H-ch)/2)+'px'}return}
  spot.classList.remove('none');var r=el.getBoundingClientRect(),p=6,
   L=Math.max(4,r.left-p),T=Math.max(4,r.top-p),R=Math.min(W-4,r.right+p),B=Math.min(mob?H-ch-28:H-4,r.bottom+p);if(B<T+40)B=Math.min(H-4,T+40);
  spot.style.left=L+'px';spot.style.top=T+'px';spot.style.width=(R-L)+'px';spot.style.height=(B-T)+'px';
  if(mob)return;
  var x,y;
  if(W-R>=cw+g*2){x=R+g;y=Math.min(Math.max(g,T),H-ch-g)}
  else if(H-B>=ch+g*2){y=B+g;x=Math.min(Math.max(g,R-cw),W-cw-g)}
  else if(T>=ch+g*2){y=T-ch-g;x=Math.min(Math.max(g,R-cw),W-cw-g)}
  else if(L>=cw+g*2){x=L-cw-g;y=Math.min(Math.max(g,T),H-ch-g)}
  else{x=(W-cw)/2;y=H-ch-g*2}
  card.style.left=x+'px';card.style.top=y+'px'}
window.ccTour=start;
if(!read(KEY_G))setTimeout(start,400);
})();
'''
out=f'''<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>法遵行事曆</title>
<meta name="description" content="政府法令異動 → 薪資與福利調整提醒。追蹤最低工資、勞健保、替代役、法案進度，每則附官方連結。">
<meta name="theme-color" content="#0F172A">
<link rel="icon" href="assets/icon.svg?v=2" type="image/svg+xml">
<link rel="icon" href="assets/icon-32.png?v=2" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" sizes="180x180" href="assets/apple-touch-icon.png?v=2">
<link rel="manifest" href="manifest.webmanifest">
<meta name="apple-mobile-web-app-title" content="法遵行事曆">
<meta property="og:type" content="website">
<meta property="og:site_name" content="法遵行事曆">
<meta property="og:title" content="法遵行事曆">
<meta property="og:description" content="政府法令異動 → 薪資與福利調整提醒。追蹤最低工資、勞健保、替代役、法案進度，每則附官方連結。">
<meta property="og:url" content="https://auocorphr.github.io/compliance-calendar/">
<meta property="og:image" content="https://auocorphr.github.io/compliance-calendar/assets/og-image.png?v=2">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="zh_TW">
<meta name="twitter:card" content="summary_large_image">
<meta name="claude:search" content="法遵行事曆：整理近六個月勞工權益相關的官方法令異動（最低工資、勞健保分級表、性平法新制、替代役薪俸等）。左側選單分成總覽、法令追蹤、設定三區，可切換行事曆、法令異動提醒、法案立法追蹤、通知對象與爬取監控需求頁面；手機上選單改為頂部可橫向滑動的頁簽。類似人資法遵提醒儀表板。">
{helmet.strip()}
{extras}
</head>
<body>
<template id="tpl">{body}</template>
<div id="app"></div>
<p id="foot" style="margin:0;padding:12px 24px;font:12px 'Noto Sans TC',system-ui,sans-serif;color:#6B7280;background:#F4F5F7">資料整理自政府官方網站（勞動部、勞保局、職安署、衛福部、財政部、內政部役政司、全國法規資料庫、總統府公報），最後更新 2026/12/18。每則均附官方連結。</p>
<script>{task}</script>
<script>{runtime}</script>
<script>{ui}</script>
</body>
</html>
'''
open(sys.argv[2],'w',encoding='utf-8').write(out)

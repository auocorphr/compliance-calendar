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
[data-theme-toggle]:hover,[data-tour-open]:hover,[data-feedback]:hover{background:#1E293B!important}
[data-theme-toggle]:focus-visible,[data-tour-open]:focus-visible,[data-feedback]:focus-visible,.tour-card button:focus-visible{outline:2px solid #FDBA74;outline-offset:2px}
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
.task-box:has([data-cats]){width:min(780px,100%)}
.task-box h3{margin:18px 0 4px;font-size:15px}.task-box select{min-height:44px;min-width:0;box-sizing:border-box;border:1px solid #94A3B8;border-radius:8px;padding:0 8px;font:16px 'Noto Sans TC',system-ui,sans-serif;background:#fff;color:#111827}
.task-plan,.task-cat{display:grid;gap:4px 8px;align-items:center;margin-bottom:8px}.task-plan{grid-template-columns:1fr 1.6fr auto}.task-cat{grid-template-columns:1.1fr 1.2fr 1.5fr auto}[data-cats]:not(.multi) select{display:none}[data-cats].multi .task-cat{grid-template-columns:1fr 1fr 1fr 1.2fr auto}
.task-plan input,.task-cat input{margin:0;min-width:0}.task-cat b{font-weight:500}
.task-guide{border:1px solid #CBD5E1;border-radius:10px;padding:0 14px;margin:4px 0 0!important}.task-guide[open]{padding-bottom:14px}
.task-guide ol{margin:0 0 12px;padding-left:22px}.task-guide li{margin:0 0 8px}.task-guide ul{list-style:none;margin:8px 0 0;padding:0}
.task-tip{background:#FFF7ED;border-radius:8px;padding:8px 12px}.task-guide code{font:12px/1.5 ui-monospace,Consolas,monospace;background:#F1F5F9;border-radius:6px;padding:2px 6px;overflow-wrap:anywhere}
.task-f{display:grid;grid-template-columns:1fr auto;gap:4px 10px;align-items:center;border-top:1px solid #E3E6EA;padding-top:8px}.task-f>b,.task-f>span{grid-column:1/-1}.task-f>span{font-size:13px}.task-f>code{padding:8px}
html.dark .task-guide,html.dark .task-f{border-color:#475569}html.dark .task-tip{background:#2A313C}html.dark .task-guide code{background:#0E1116}
.task-foot{position:sticky;bottom:-20px;background:inherit;padding:10px 0 12px;border-top:1px solid #E3E6EA;margin-top:12px}.task-box .task-foot p{margin:0}
.task-box details{margin-top:4px}.task-box summary{min-height:44px;line-height:44px;cursor:pointer}
@media (max-width:760px){.task-plan{grid-template-columns:1fr auto}.task-plan [data-l]{grid-column:1/-1;grid-row:2}.task-cat,[data-cats].multi .task-cat{grid-template-columns:1fr auto;border-bottom:1px solid #E3E6EA;padding-bottom:10px}.task-cat select,.task-cat input{grid-column:1/-1}.task-cat button{grid-column:2;grid-row:1}}
html.dark .task-box select{background:#0E1116;color:#F3F4F6;border-color:#475569}
.task-row{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center;margin-top:8px}.task-box .tour-btn{min-height:44px}
html.dark .task-box{background:#1A1F27;color:#F3F4F6}html.dark .task-box p{color:#CBD5E1}html.dark .task-box a{color:#93C5FD}
html.dark .task-box input{background:#0E1116;color:#F3F4F6;border-color:#475569}html.dark .task-box .task-msg{color:#6EE7B7}html.dark .task-box .task-msg.bad{color:#FCA5A5}
.fb-kinds{display:grid;gap:8px;margin-bottom:14px}.fb-kinds a{display:block;padding:10px 14px;border:1px solid #CBD5E1;border-radius:10px;text-decoration:none;color:#111827}.fb-kinds a:hover{border-color:#EA580C;background:#FFF7ED}
.fb-kinds a:focus-visible{outline:2px solid #EA580C;outline-offset:2px}.fb-kinds b{display:block;font-size:15px}.fb-kinds span{font-size:13px;color:#4B5563}.task-box .fb-to{margin:0;overflow-wrap:anywhere}
html.dark .task-box .fb-kinds a{color:#F3F4F6;border-color:#475569}html.dark .fb-kinds a:hover{background:#2A313C}html.dark .fb-kinds span{color:#CBD5E1}
@media (max-width:760px){.tour-card{left:12px!important;right:12px;width:auto;bottom:max(12px,env(safe-area-inset-bottom));top:auto!important}}
@media (prefers-reduced-motion:reduce){.tour-spot,.tour-card{transition:none}}
</style>
<script>try{var t=localStorage.getItem('cc-theme');if(t==='dark'||(!t&&matchMedia('(prefers-color-scheme: dark)').matches))document.documentElement.classList.add('dark')}catch(e){}</script>
'''
task=r'''
// 一鍵建立 Planner 任務。流程網址只存在使用者自己的瀏覽器，不可寫進網站或 repo。
window.ccTask=(function(){
var KEY_U='cc-task-url',KEY_S='cc-task-sent',KEY_M='cc-task-map',HELP='https://github.com/auocorphr/compliance-calendar/blob/main/docs/planner-setup.md';
function read(k){try{return localStorage.getItem(k)||''}catch(e){return ''}}
function write(k,v){try{v?localStorage.setItem(k,v):localStorage.removeItem(k);return true}catch(e){return false}}
function sent(){try{return JSON.parse(read(KEY_S))||{}}catch(e){return {}}}
function valid(u){try{var x=new URL(u);return x.protocol==='https:'&&/\.(logic\.azure\.com|powerplatform\.com)$/.test(x.hostname)}catch(e){return false}}
// 計畫、窗口信箱與流程網址一樣，只存在使用者的瀏覽器
var CATS=['工資與薪酬','工時與假勤','社會保險','退休與年金','稅務與扣繳','福利與獎酬','職業安全衛生','招募與特定人員進用','兵役與替代役','職場平權與申訴'];
function map(){var m;try{m=JSON.parse(read(KEY_M))}catch(e){}m=m||{};return {plans:Array.isArray(m.plans)?m.plans:[],cats:m.cats||{}}}
function planId(v){v=v.trim();var m=v.match(/(?:\/plan\/|\/PlanViews\/|planId(?:=|%3D))([\w-]{28})(?![\w-])/i)||v.match(/^([\w-]{28})$/);return m?m[1]:''}
function mails(v){var bad=[],out=[];v.split(/[;；,，、\n]+/).forEach(function(x){x=x.trim();if(!x)return;var m=x.match(/<([^<>]+)>/),a=(m?m[1]:x).trim();
  if(!/^[^@\s<>]+@[^@\s<>]+\.[^@\s<>]+$/.test(a))bad.push(x);else if(out.indexOf(a)<0)out.push(a)});return {to:out.join(';'),bad:bad}}
// 沒設定任何計畫時 plan 為 null（計畫固定在流程裡）；有多個計畫但這個分類沒選時回傳 null
// 貯體沒填就用分類名稱，流程找不到同名貯體時任務會放在「沒有貯體」
function route(cat){var m=map(),c=m.cats[cat]||{},id=c.plan||(m.plans.length===1?m.plans[0].id:'');
  if(m.plans.length&&!id)return null;return {plan:id||null,to:c.to||null,bucket:c.bucket||cat}}
function cut(s,n){return s.length>n?s.slice(0,n-1)+'…':s}
function payload(t){
  var notes=[t.summary,'分類：'+t.category,'階段：'+t.stage,'影響範圍：'+t.scope,'官方來源：\n'+t.sources.map(function(s){return s.label+' '+s.url}).join('\n')].filter(Boolean).join('\n\n');
  return {type:'message',attachments:[{contentType:'application/vnd.microsoft.card.adaptive',contentUrl:null,content:{
    $schema:'http://adaptivecards.io/schemas/adaptive-card.json',type:'AdaptiveCard',version:'1.2',body:[{type:'TextBlock',text:t.title,wrap:true}],
    task:{id:t.id,title:cut('【法遵】'+t.title,250),category:t.category,plan:t.plan||null,assignees:t.to||null,bucket:t.bucket||null,due:t.due?t.due+'T10:00:00Z':null,notes:notes,
      checklist:t.todo.slice(0,20).map(function(x,i){return {id:String(i+1),title:cut(x,100),isChecked:false}})}}}]}}
function post(t){
  var c=new AbortController(),timer=setTimeout(function(){c.abort()},20000);
  return fetch(read(KEY_U),{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload(t)),signal:c.signal,referrerPolicy:'no-referrer'})
    .then(function(r){if(!r.ok)throw new Error('流程沒有接受（代碼 '+r.status+'），任務沒有建立。請檢查 Planner 連線設定。')},
      function(){throw new Error('無法確認是否送達。請等幾分鐘再到 Planner 查看，沒有任務再重試。')})
    .finally(function(){clearTimeout(timer)})}
var box=null,last=null;
function close(){if(!box)return;box.remove();box=null;document.removeEventListener('keydown',key);if(last&&last.isConnected)last.focus()}
function key(e){if(e.key==='Escape')return close();if(e.key!=='Tab')return;var f=box.querySelectorAll('input,select,summary,button,a'),a=f[0],z=f[f.length-1];
  if(e.shiftKey&&document.activeElement===a){e.preventDefault();z.focus()}else if(!e.shiftKey&&document.activeElement===z){e.preventDefault();a.focus()}}
function open(html){close();last=document.activeElement;box=document.createElement('div');box.className='task-ov';
  box.innerHTML='<div class="task-box" role="dialog" aria-modal="true" aria-labelledby="task-h">'+html+'</div>';
  document.body.appendChild(box);document.addEventListener('keydown',key);
  box.addEventListener('click',function(e){if(e.target===box||e.target.closest('[data-x]'))close()});return box}
// 設定步驟，內容要和 docs/planner-setup.md 一致
function T(k){return "triggerBody()?['attachments']?[0]?['content']?['task']?['"+k+"']"}
function field(name,how,expr,star){return '<li class="task-f"><b>'+(star?'★ ':'')+name+'</b><span>'+how+'</span>'+(expr?'<code>'+expr+'</code><button type="button" class="tour-btn" data-c aria-label="複製 '+name+' 的運算式">複製</button>':'')+'</li>'}
function guide(){var CUSTOM='點開選單，選 <b>Enter custom value</b>，再按 <b>fx</b> 貼上';
  return '<details class="task-guide"'+(read(KEY_U)?'':' open')+'><summary>怎麼建立流程、取得網址</summary>'+
   '<p class="task-tip"><b>已經有流程的人：</b>只要補上標 ★ 的項目：多加 List buckets、Filter array 兩個動作，再改 Create a task 的兩格，然後按 Save。原本的 Plan Id 可以不動。</p>'+
   '<ol><li>用電腦開 <a href="https://make.powerautomate.com" target="_blank" rel="noopener">Power Automate</a>，選 <b>Create</b> → <b>Automated cloud flow</b>，按 <b>Skip</b>。</li>'+
   '<li>新增觸發程序，搜尋 <code>webhook</code>，選 Microsoft Teams 的 <b>When a Teams webhook request is received</b>。找不到時，從 Teams 的「工作流程」新增，開始條件選「收到 Webhook 要求時」，再選「使用 Power Automate 建置以查看更多動作」。</li>'+
   '<li><b>Who can trigger the flow?</b> 改成 <b>Anyone</b>（任何人）。</li>'+
   '<li>★ 在 Create a task <b>前面</b>按 ＋ 新增動作，搜尋 Planner，選 <b>List buckets</b>，用來找出計畫裡的貯體。<ul>'+field('Group Id、Plan Id','和下面的 Create a task 填一樣的內容')+'</ul></li>'+
   '<li>★ 接著新增動作 <b>Filter array</b>，用貯體名稱找出對應的那一個。<ul>'+field('From','按 <b>fx</b> 貼上',"body('List_buckets')?['value']")+field('Filter Query 左邊','按 <b>fx</b> 貼上。中間選 <b>is equal to</b>',"item()?['name']")+field('Filter Query 右邊','按 <b>fx</b> 貼上',T('bucket'))+'</ul></li>'+
   '<li>按 ＋ 新增動作，搜尋 Planner，選 <b>Create a task</b>，填這些欄位。看不到的欄位在 <b>Advanced parameters</b> 勾選。<ul>'+
     field('Group Id','從選單選任一個你所屬的團隊')+field('Plan Id','只用一個計畫：直接從選單選。要分到不同計畫：'+CUSTOM,T('plan'))+field('Title','按 <b>fx</b> 貼上',T('title'))+field('Due Date Time','按 <b>fx</b> 貼上',T('due'))+field('Bucket Id',CUSTOM+'。原本有內容的話先清掉',"first(body('Filter_array'))?['id']",true)+field('Assigned User Ids','按 <b>fx</b> 貼上',T('assignees'),true)+'</ul></li>'+
   '<li>再新增動作 <b>Update task details</b>，填這些欄位。<ul>'+
     field('Task Id','把選單捲到最底，選 <b>Enter custom value</b>，再按 <b>fx</b> 貼上。不要選清單裡的名稱',"outputs('Create_a_task')?['body/id']")+field('Description','按 <b>fx</b> 貼上',T('notes'))+field('Checklist','先按欄位右側圖示切換成輸入整個陣列，再按 <b>fx</b> 貼上',T('checklist'))+'</ul></li>'+
   '<li>按 <b>Save</b>，點開第一格觸發程序，複製網址，貼到上面的「流程網址」。</li></ol>'+
   '<p>貼到 fx 後要按 <b>Add</b>，欄位會變成一個小方塊。不要直接貼在欄位裡，也不用加 @{ }。</p><a href="'+HELP+'" target="_blank" rel="noopener">完整說明與疑難排解</a></details>'}
function setup(done,note){
  var b=open('<h2 id="task-h">Planner 連線設定</h2><p>每個裝置設定一次，之後每則法令都直接按按鈕。這些設定只存在這個瀏覽器，不會放到公開網站。</p>'+
   '<h3>1. 流程網址</h3><input id="task-u" type="password" autocomplete="off" spellcheck="false" aria-label="流程網址" placeholder="https://…">'+guide()+
   '<h3>2. Planner 計畫（選填）</h3><p>所有任務都放同一個計畫，而且已經在流程的 Plan Id 選好的話，這裡留空。要分到不同計畫時才填：在計畫名稱旁按「⋯」，選「複製計畫的連結」貼上。</p><div data-plans></div><button type="button" class="tour-btn" data-add>＋ 新增計畫</button>'+
   '<h3>3. 各分類的貯體和窗口</h3><p>貯體名稱要和 Planner 上的完全一樣，留空就找和分類同名的貯體。信箱填 Teams 登入帳號，多人用分號分開。「測試」會建立一筆沒有負責人的任務，不會通知窗口。</p><div data-cats></div>'+
   '<div class="task-foot"><p class="task-msg" role="status"></p><div class="task-row"><button type="button" class="tour-btn pri" data-save>儲存</button><button type="button" class="tour-btn" data-x>關閉</button></div></div>'+
   '<details><summary>搬到其他裝置，或清除設定</summary><p>設定碼包含流程網址和窗口信箱，請只傳給自己或負責的同事。</p><div class="task-row"><button type="button" class="tour-btn" data-copy>複製設定碼</button><button type="button" class="tour-btn" data-clear>清除這個裝置的設定</button></div>'+
   '<input data-code autocomplete="off" spellcheck="false" aria-label="設定碼" placeholder="在這裡貼上設定碼"><button type="button" class="tour-btn" data-load>套用設定碼</button></details>');
  var $=function(q){return b.querySelector(q)},u=$('#task-u'),msg=$('.task-msg'),plans=$('[data-plans]'),cats=$('[data-cats]');
  function say(t,bad){msg.textContent=t;msg.classList.toggle('bad',!!bad)}
  function addPlan(p){var d=document.createElement('div');d.className='task-plan';
    d.innerHTML='<input data-n aria-label="計畫名稱" placeholder="名稱，例如頻道名稱"><input data-l aria-label="計畫連結" autocomplete="off" spellcheck="false" placeholder="貼上計畫連結"><button type="button" class="tour-btn" aria-label="移除這個計畫">移除</button>';
    d.querySelector('[data-n]').value=p?p.name:'';d.querySelector('[data-l]').value=p?p.id:'';
    d.oninput=options;d.querySelector('button').onclick=function(){d.remove();options()};plans.appendChild(d);return d}
  function readPlans(){return [].map.call(plans.children,function(d){return {name:d.querySelector('[data-n]').value.trim(),raw:d.querySelector('[data-l]').value.trim(),id:planId(d.querySelector('[data-l]').value)}}).filter(function(p){return p.name||p.raw})}
  function options(){var ps=readPlans().filter(function(p){return p.id});cats.classList.toggle('multi',ps.length>1);cats.querySelectorAll('select').forEach(function(s){var v=s.value||s.dataset.v;s.textContent='';
    s.add(new Option(ps.length===1?(ps[0].name||'唯一的計畫'):'選擇計畫',''));if(ps.length>1)ps.forEach(function(p,i){s.add(new Option(p.name||'計畫 '+(i+1),p.id))});s.value=v;if(s.selectedIndex<0)s.value='';s.dataset.v=v})}
  function fill(){var m=map();u.value=read(KEY_U);plans.textContent='';cats.textContent='';m.plans.forEach(addPlan);if(!m.plans.length)addPlan();
    CATS.forEach(function(c){var x=m.cats[c]||{},d=document.createElement('div');d.className='task-cat';d.dataset.c=c;
      d.innerHTML='<b></b><select></select><input data-b autocomplete="off" spellcheck="false"><input data-m autocomplete="off" spellcheck="false" placeholder="窗口信箱"><button type="button" class="tour-btn">測試</button>';
      d.querySelector('b').textContent=c;var s=d.querySelector('select');s.setAttribute('aria-label',c+'的計畫');s.dataset.v=x.plan||'';s.onchange=function(){s.dataset.v=s.value};
      var i=d.querySelector('[data-m]'),k=d.querySelector('[data-b]');i.setAttribute('aria-label',c+'的窗口信箱');i.value=x.to||'';k.setAttribute('aria-label',c+'的貯體名稱');k.placeholder='貯體：'+c;k.value=x.bucket||'';
      var t=d.querySelector('button');t.setAttribute('aria-label','測試'+c);t.onclick=function(){test(c,t)};cats.appendChild(d)});options()}
  function save(){
    if(!valid(u.value.trim())){say('流程網址不對，請貼上 Power Automate 觸發程序產生的完整網址。',true);return false}
    var ps=readPlans(),wrong=ps.filter(function(p){return !p.id})[0],m={plans:[],cats:{}},err='';
    if(wrong){say('「'+(wrong.name||'未命名')+'」的計畫連結認不出來，請重新複製計畫連結。',true);return false}
    m.plans=ps.map(function(p,i){return {name:p.name||'計畫 '+(i+1),id:p.id}});
    cats.querySelectorAll('.task-cat').forEach(function(d){var e=mails(d.querySelector('[data-m]').value);if(e.bad.length&&!err)err='「'+d.dataset.c+'」的信箱格式不對：'+e.bad.join('、');
      m.cats[d.dataset.c]={plan:d.querySelector('select').value,to:e.to,bucket:d.querySelector('[data-b]').value.trim()}});
    if(err){say(err,true);return false}
    if(!write(KEY_U,u.value.trim())||!write(KEY_M,JSON.stringify(m))){say('這個瀏覽器不允許儲存設定，可能是無痕模式。',true);return false}
    say('已儲存在這個裝置。');return true}
  function test(c,t){if(!save())return;var to=route(c);if(!to)return say('請先幫「'+c+'」選擇計畫。',true);
    t.disabled=true;say('送出中…');
    post({id:'test',title:'連線測試（'+c+'），可以刪除',category:'測試',plan:to.plan,bucket:to.bucket,due:'',stage:'測試',scope:'測試',summary:'由法遵行事曆網站送出的測試任務。',todo:['確認任務出現在正確的計畫和貯體','確認後刪除這筆任務'],sources:[{label:'法遵行事曆',url:'https://auocorphr.github.io/compliance-calendar/'}]})
     .then(function(){say('流程已收到，請到 Planner 的「'+to.bucket+'」貯體確認。Teams 可能要幾分鐘才會顯示，請先不要重按。')},function(e){say(e.message,true)}).then(function(){t.disabled=false})}
  b.querySelectorAll('[data-c].tour-btn').forEach(function(x){x.onclick=function(){var code=x.previousElementSibling;
    (navigator.clipboard?navigator.clipboard.writeText(code.textContent):Promise.reject()).then(function(){x.textContent='已複製';setTimeout(function(){x.textContent='複製'},1500)},function(){getSelection().selectAllChildren(code);say('無法自動複製，已幫你選取文字，請手動複製。',true)})}});
  $('[data-add]').onclick=function(){addPlan().querySelector('input').focus()};
  $('[data-save]').onclick=function(){if(save()&&done){close();done()}};
  $('[data-copy]').onclick=function(){if(!save())return;var c=btoa(unescape(encodeURIComponent(JSON.stringify({u:read(KEY_U),m:map()}))));
    (navigator.clipboard?navigator.clipboard.writeText(c):Promise.reject()).then(function(){say('已複製設定碼，到另一個裝置貼上並套用。')},function(){$('[data-code]').value=c;$('[data-code]').select();say('無法自動複製，請手動複製下方的設定碼。',true)})};
  $('[data-load]').onclick=function(){var o;try{o=JSON.parse(decodeURIComponent(escape(atob($('[data-code]').value.trim()))))}catch(e){}
    if(!o||!valid(o.u)||!o.m||!Array.isArray(o.m.plans)||!o.m.plans.every(function(p){return p&&planId(String(p.id))}))return say('設定碼不完整，請重新複製。',true);
    write(KEY_U,o.u);write(KEY_M,JSON.stringify(o.m));$('[data-code]').value='';fill();say('已套用設定。')};
  $('[data-clear]').onclick=function(){write(KEY_U,'');write(KEY_M,'');fill();say('已清除這個裝置的設定。')};
  fill();if(note)say(note,true);u.focus()}
function again(at,yes){var b=open('<h2 id="task-h">這則已經送出過</h2><p>這個裝置在 '+at+' 送出過這則任務，再送一次可能會多出一筆。</p><div class="task-row"><button type="button" class="tour-btn pri" data-x>不用了</button><button type="button" class="tour-btn" data-yes>再送一次</button></div>');
  b.querySelector('[data-x]').focus();b.querySelector('[data-yes]').onclick=function(){close();yes()}}
window.ccDialog=open;
var busy={};
function send(t,on){
  if(busy[t.id])return;
  function go(){if(busy[t.id])return;busy[t.id]=1;on({busy:true});
    post(t).then(function(){var s=sent(),d=new Date();s[t.id]=(d.getMonth()+1)+'/'+d.getDate()+' '+String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0');write(KEY_S,JSON.stringify(s));delete busy[t.id];on({})},
      function(e){delete busy[t.id];on({error:e.message})})}
  var to;function ready(){to=route(t.category);if(!to)return setup(ready,'「'+t.category+'」還沒選計畫，請在第 3 項選擇後儲存。');t.plan=to.plan;t.to=to.to;t.bucket=to.bucket;var at=sent()[t.id];at?again(at,go):go()}
  if(!valid(read(KEY_U)))return setup(ready);
  ready()}
// 還沒做好的功能：按鈕加上 data-soon 就會跳出這個視窗
function soon(){open('<h2 id="task-h">創作者還要想一下，晚點更新</h2><div class="task-row"><button type="button" class="tour-btn pri" data-x>知道了</button></div>').querySelector('[data-x]').focus()}
return {send:send,soon:soon,setup:function(){setup()},sentAt:function(id){return String(sent()[id]||'').replace(/[^0-9\/: ]/g,'')}};
})();
'''
feedback=r'''
// 燈泡：用使用者自己的 email 程式寄意見給平台 Owner。信箱來自 site/feedback-email.txt。
window.ccFeedback=(function(){
var EDIT='https://github.com/auocorphr/compliance-calendar/edit/main/site/feedback-email.txt',SITE='https://auocorphr.github.io/compliance-calendar/';
// Windows 的 mailto 網址太長會打不開（約 2,000 字元），中文編碼後一個字佔 9 字元，範本要保持簡短
var KINDS=[
 ['新需求','我想要一個新功能或新法令',['我想要：','用在什麼情況：','希望什麼時候有：']],
 ['問題回報','資料有誤或畫面不正常',['遇到的問題：','正確應該是：']],
 ['其他建議','任何想法都可以',['我的想法：']]];
function mail(k,page){return {subject:'【法遵行事曆】'+k[0]+'：',body:k[2].map(function(l){return l+'\r\n\r\n'}).join('')+'---\r\n頁面：'+page+'\r\n'+SITE}}
return function(fb,page){
  if(!fb.to){
    var bad=fb.status==='error';
    window.ccDialog('<h2 id="task-h">'+(bad?'暫時讀不到收件信箱':'還沒設定收件人')+'</h2><p>'+(bad?'請重新整理頁面後再試一次。':'平台 Owner 的信箱設定好之後，就可以從這裡寄出需求和意見。')+'</p><div class="task-row"><button type="button" class="tour-btn pri" data-x>知道了</button>'+
      (bad?'':'<a href="'+EDIT+'" target="_blank" rel="noopener">我是管理者，前往設定</a>')+'</div>').querySelector('[data-x]').focus();return}
  var b=window.ccDialog('<h2 id="task-h">有需求或想法嗎？</h2><p>選一種類型，會開啟你的 email 並帶好收件人和格式，填完寄出即可。</p><div class="fb-kinds">'+
    KINDS.map(function(k){var m=mail(k,page);return '<a href="mailto:'+fb.to+'?subject='+encodeURIComponent(m.subject)+'&amp;body='+encodeURIComponent(m.body)+'"><b>'+k[0]+'</b><span>'+k[1]+'</span></a>'}).join('')+
    '</div><p class="fb-to">email 沒有開啟的話，請直接寄到：<br><b>'+fb.to+'</b></p><p class="task-msg" role="status"></p><div class="task-row"><button type="button" class="tour-btn" data-copy>複製信箱</button><button type="button" class="tour-btn" data-x>關閉</button></div>');
  b.querySelector('[data-copy]').onclick=function(){var msg=b.querySelector('.task-msg');
    (navigator.clipboard?navigator.clipboard.writeText(fb.to):Promise.reject()).then(function(){msg.textContent='已複製信箱。'},function(){getSelection().selectAllChildren(b.querySelector('.fb-to b'));msg.textContent='無法自動複製，已幫你選取信箱，請手動複製。'})};
  b.querySelector('.fb-kinds a').focus()};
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
  else if(e.target.closest('[data-soon]'))window.ccTask.soon();
});
new MutationObserver(syncTheme).observe(document.getElementById('app'),{childList:true});syncTheme();

var STEPS=[
 {t:'歡迎使用法遵行事曆',d:'這裡整理政府官方公布的勞工法令異動，並提醒你在計薪週前完成薪資或福利調整。跟著幾個步驟認識畫面，可以隨時按「略過」或 × 關閉。'},
 {s:'nav',t:'功能頁簽',d:'分成「總覽」「法令追蹤」「設定」三區。電腦版在左側；手機版在頂部，可以左右滑動切換。'},
 {s:'main',t:'內容區',d:'顯示目前頁簽的內容，例如行事曆、法令異動提醒、法案進度。每則都附政府官方來源連結。'},
 {s:'alerts',t:'新提醒',d:'有新的法令異動時會顯示在這裡，點一下直接看提醒內容與需要調整的項目。'},
 {s:'feedback',sel:'[data-feedback]',t:'提出需求或意見',d:'有想要的功能、想追蹤的法令，或發現資料有誤，點燈泡就能寄 email 給平台 Owner。'},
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
<p id="foot" style="margin:0;padding:12px 24px;font:12px 'Noto Sans TC',system-ui,sans-serif;color:#6B7280;background:#F4F5F7">資料整理自政府官方網站（勞動部、勞保局、職安署、衛福部、財政部、內政部役政司、全國法規資料庫、總統府公報），最後更新 2026/12/24。每則均附官方連結。</p>
<script>{task}</script>
<script>{feedback}</script>
<script>{runtime}</script>
<script>{ui}</script>
</body>
</html>
'''
open(sys.argv[2],'w',encoding='utf-8').write(out)

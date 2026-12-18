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
out=f'''<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>法遵行事曆</title>
<meta name="claude:search" content="法遵行事曆：整理近六個月勞工權益相關的官方法令異動（最低工資、勞健保分級表、性平法新制、替代役薪俸等）。左側選單分成總覽、法令追蹤、設定三區，可切換行事曆、法令異動提醒、法案立法追蹤、通知對象與爬取監控需求頁面；手機上選單改為頂部可橫向滑動的頁簽。類似人資法遵提醒儀表板。">
{helmet.strip()}
</head>
<body>
<template id="tpl">{body}</template>
<div id="app"></div>
<p style="margin:0;padding:12px 24px;font:12px 'Noto Sans TC',system-ui,sans-serif;color:#6B7280;background:#F4F5F7">資料整理自政府官方網站（勞動部、勞保局、職安署、衛福部、財政部、內政部役政司、全國法規資料庫、總統府公報），最後更新 2026/12/18。每則均附官方連結。</p>
<script>{runtime}</script>
</body>
</html>
'''
open(sys.argv[2],'w',encoding='utf-8').write(out)

// 產生網站 icon 與社群分享預覽圖：node tools/make-share-images.js
// 來源：site/assets/icon.svg；輸出到 site/assets/
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const dir=path.join(__dirname,'..','site','assets');
const svg=fs.readFileSync(path.join(dir,'icon.svg'),'utf8');
const og=`<!DOCTYPE html><html><head><link href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@500;700&display=swap" rel="stylesheet"><style>
body{margin:0;width:1200px;height:630px;background:#0F172A;font-family:'Noto Sans TC',sans-serif;color:#fff;display:flex;align-items:center;padding:0 90px;box-sizing:border-box;gap:64px;position:relative;overflow:hidden}
.i{width:240px;height:240px;flex:none;border-radius:52px;box-shadow:0 0 0 2px #1E293B,0 24px 60px rgba(0,0,0,.45)}.i svg{width:100%;height:100%}
h1{font-size:92px;margin:0 0 18px;letter-spacing:4px}
p{font-size:34px;margin:0 0 30px;color:#CBD5E1;font-weight:500;line-height:1.5}
.tags{display:flex;gap:14px;flex-wrap:wrap}.tags span{font-size:24px;padding:8px 20px;border-radius:999px;background:#1E293B;color:#FDBA74;font-weight:500}
.bar{position:absolute;left:0;right:0;bottom:0;height:12px;background:#EA580C}
</style></head><body><div class="i">${svg}</div><div><h1>法遵行事曆</h1><p>政府法令異動 → 薪資與福利調整提醒</p><div class="tags"><span>最低工資</span><span>勞健保</span><span>替代役</span><span>法案追蹤</span></div></div><div class="bar"></div></body></html>`;
(async()=>{const b=await chromium.launch();
 const pg=await b.newPage({viewport:{width:1200,height:630}});
 await pg.setContent(og,{waitUntil:'networkidle'});await pg.evaluate(()=>document.fonts.ready);
 await pg.screenshot({path:path.join(dir,'og-image.png')});
 for(const s of [180,192,512,32]){const p=await b.newPage({viewport:{width:s,height:s}});
  await p.setContent(`<style>body{margin:0}svg{display:block;width:${s}px;height:${s}px}</style>`+(s===180?svg.replace(' clip-path="url(#r)"',''):svg));
  await p.screenshot({path:path.join(dir,s===180?'apple-touch-icon.png':`icon-${s}.png`),omitBackground:true});}
 await b.close();})();

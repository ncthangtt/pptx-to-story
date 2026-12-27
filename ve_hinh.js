// ve_hinh.js <danh sách JSON [{svg,png,rong,cao}]> <độ phóng>: chụp từng file SVG thành PNG nền trong suốt
const {chromium}=require(process.env.PLAYWRIGHT||'playwright');const fs=require('fs');
(async()=>{const L=JSON.parse(fs.readFileSync(process.argv[2],'utf8')),z=+process.argv[3]||3;
const b=await chromium.launch({args:['--allow-file-access-from-files'],executablePath:process.env.CHROME||undefined});
const c=await b.newContext({deviceScaleFactor:z}),p=await c.newPage();let hong=0;
for(const h of L){const f=h.png+'.html';fs.writeFileSync(f,'<!doctype html><meta charset="utf-8"><style>html,body{margin:0;background:transparent}svg{display:block}</style>'+fs.readFileSync(h.svg,'utf8'));
await p.setViewportSize({width:Math.ceil(h.rong),height:Math.ceil(h.cao)});await p.goto(require('url').pathToFileURL(f).href);await p.evaluate(()=>document.fonts.ready);
const xau=await p.evaluate(()=>[...document.fonts].filter(x=>x.status=='error').map(x=>x.family));if(xau.length){console.error('Không nạp được font '+xau);hong=1}
await p.screenshot({path:h.png,omitBackground:true});fs.unlinkSync(f)}
await b.close();process.exit(hong)})().catch(e=>{console.error(e.message);process.exit(1)})

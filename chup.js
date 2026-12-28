// chup.js <thư mục gói đã giải nén> <thư mục ảnh> : mở gói trong Chrome với API SCORM giả, chụp từng slide ở cuối timeline, thử điều hướng
const {chromium}=require(process.env.PLAYWRIGHT||'playwright');const [,,D,O]=process.argv;const fs=require('fs');
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files','--autoplay-policy=no-user-gesture-required'],executablePath:process.env.CHROME||undefined});
const p=await b.newPage({viewport:{width:1112,height:724}});const E=[];p.on('pageerror',e=>E.push('JS '+e.message));p.on('requestfailed',r=>{if(!/ABORTED/.test(r.failure()?.errorText||''))E.push('HỎNG '+r.url().slice(-60))});
await p.addInitScript(()=>{window.LOG={};window.API={LMSInitialize:()=>'true',LMSGetValue:k=>LOG[k]||'',LMSSetValue:(k,v)=>{LOG[k]=v;return'true'},LMSCommit:()=>'true',LMSFinish:()=>'true',LMSGetLastError:()=>'0'}});
await p.goto(require('url').pathToFileURL(D+'/index.html').href);await p.waitForTimeout(500);fs.mkdirSync(O,{recursive:true});const n=await p.evaluate(()=>BAI.slides.length);
for(let i=0;i<n;i++){await p.evaluate(i=>{XEM.di(i);XEM.cuoi()},i);await p.waitForTimeout(250);await p.locator('#san').screenshot({path:`${O}/${String(i+1).padStart(2,'0')}.png`})}
const of=await p.evaluate(()=>{const o=[];BAI.slides.forEach((s,i)=>{XEM.di(i);XEM.cuoi();document.querySelectorAll('#san .t').forEach(e=>{if(e.scrollHeight>e.clientHeight+3||e.scrollWidth>e.clientWidth+2)o.push([i+1,e.scrollHeight-e.clientHeight,e.textContent.slice(0,50)])})});return o});
// đi hết bài bằng nút bấm
await p.evaluate(()=>XEM.di(0));const di=[];for(let k=0;k<n+3;k++){await p.evaluate(()=>XEM.cuoi());const a=await p.evaluate(()=>({t:document.querySelector('#muc a.on')?.textContent,lui:!lui.hidden,tiep:!tiep.hidden,lan:document.querySelectorAll('.o.bam').length}));di.push(a);const mt=a.tiep?null:await p.evaluate(()=>{const s=document.querySelector('#san').getBoundingClientRect();for(const e of document.querySelectorAll('.o.bam>*')){const r=e.getBoundingClientRect(),x=(r.left+r.width/2-s.left)/s.width,y=(r.top+r.height/2-s.top)/s.height;if(x>.93&&y>.35&&y<.65&&r.width)return[r.left+r.width/2,r.top+r.height/2]}return null});   // template chuyển trang bằng mũi tên đặt trên slide
if(a.tiep)await p.click('#tiep');else if(mt&&k)await p.mouse.click(...mt);else if(a.lan&&k<1){const o=p.locator('.o.bam>*').last();await o.hover();await p.waitForTimeout(150);await p.screenshot({path:O+'/hover.png'});await o.click()}else break}
await p.evaluate(()=>{XEM.di(4);XEM.dat(1100)});await p.screenshot({path:O+'/giua.png'});await p.click('#bmuc');await p.screenshot({path:O+'/muc.png'});
// mở lần lượt từng lớp của từng slide, chụp lại
const lop=await p.evaluate(()=>BAI.slides.flatMap((s,i)=>(s.lop||[]).map((l,k)=>[i,k,l.n])));
for(const[a,k]of lop){await p.evaluate(([a,k])=>{XEM.di(a);XEM.cuoi();moLop(BAI.slides[a].lop[k].id);XEM.cuoi()},[a,k]);await p.waitForTimeout(80);await p.locator('#san').screenshot({path:`${O}/lop_${String(a+1).padStart(2,'0')}_${k+1}.png`})}
console.log(JSON.stringify({loi:E,n,tran:of,lop:lop.length,di,scorm:await p.evaluate(()=>LOG)},null,0));await b.close()})()

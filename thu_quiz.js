// thu_quiz.js <thư mục gói đã giải nén> <ke_hoach.json>: bấm thật vào từng câu trắc nghiệm và từng nút mở bảng nổi, so với đáp án trong kế hoạch
const {chromium}=require(process.env.PLAYWRIGHT||'playwright');const [,,D,KH]=process.argv;
const K=JSON.parse(require('fs').readFileSync(KH,'utf8').replace(/^\uFEFF/,'')).slide;
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files','--autoplay-policy=no-user-gesture-required'],executablePath:process.env.CHROME||undefined});const p=await b.newPage({viewport:{width:1112,height:724}});const E=[];let n=0;
p.on('pageerror',e=>E.push('JS '+e.message));await p.goto('file://'+D+'/index.html');await p.waitForTimeout(300);
const vao=async i=>{await p.evaluate(i=>{XEM.di(i);XEM.cuoi()},i);await p.waitForTimeout(40)};
const lop=()=>p.evaluate(()=>XEM.lop());
const bam=async c=>{const o=p.locator('.o.bam').filter({hasText:c}).last();await o.locator(':scope>*').first().click({timeout:3000});await p.waitForTimeout(40)};
const da=x=>new RegExp('^\\s*'+x+'\\.');
const dong=async(i,ten)=>{const nut=p.locator('.man').last().locator('.o.bam').last();await nut.locator(':scope>*').first().click({timeout:3000});await p.waitForTimeout(40);if((await lop()).length)E.push(`slide ${i+1}: nút trong lớp "${ten}" không đóng được lớp`)};
for(let i=0;i<K.length;i++){const s=K[i];
 try{
 if(s.kieu==='trac_nghiem'){const dung=[].concat(s.dung),A='ABCDEF'.slice(0,s.dap_an.length).split('');
  if(dung.length===1&&!s.nhieu){for(const x of A){await vao(i);await bam(da(x));const l=(await lop()).join();n++;const mong=dung.includes(x)?'dung':'Sai';if(l!==mong)E.push(`slide ${i+1}: bấm ${x} ra lớp "${l}", đáng lẽ "${mong}"`);await dong(i,l)}}
  else{const thu=[[dung,'dung'],[dung.slice(1),'Sai'],[A,dung.length===A.length?'dung':'Sai'],[[],'Sai']];
   for(const[c,mong]of thu){await vao(i);for(const x of c)await bam(da(x));await bam('Kiểm tra');const l=(await lop()).join();n++;if(l!==mong)E.push(`slide ${i+1}: chọn ${c.join('')||'không gì'} ra lớp "${l}", đáng lẽ "${mong}"`);await dong(i,l)}}}
 for(const l of s.lop||[]){await vao(i);await bam(l.nut);n++;const c=(await lop()).join();if(c!==l.nut)E.push(`slide ${i+1}: nút "${l.nut}" mở lớp "${c}"`);else await dong(i,c)}
 }catch(e){E.push(`slide ${i+1}: không bấm được (${e.message.split('\n')[0]})`)}}
await b.close();console.log(E.length?'LỖI:\n  '+E.join('\n  '):n?`Đã bấm thử ${n} lượt trắc nghiệm và bảng nổi: đúng hết`:'Bài không có trắc nghiệm hay bảng nổi');process.exit(E.length?1:0)})()

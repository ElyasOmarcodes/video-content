// node ovl.js look "t,t" out  |  node ovl.js run k n first last dir
const {chromium}=require('playwright'),fs=require('fs');(async()=>{const a=process.argv.slice(2),b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>m.type()==='error'&&console.log(m.text()));await p.goto('http://127.0.0.1:8123/over.html');await p.waitForFunction('window.ok',null,{timeout:30000});
if(a[0]==='look')for(const t of a[1].split(',')){await p.evaluate(`draw(${t})`);await p.screenshot({path:`${a[2]}/${(+t).toFixed(2).padStart(6,'0')}.png`});}
else if(a[0]==='pngs')for(const t of a[1].split(','))fs.writeFileSync(`${a[2]}/${(+t).toFixed(2).padStart(5,'0')}.png`,Buffer.from(await p.evaluate(`png(${t})`),'base64'));
else{const[,k,n,f,l,d]=a;let c=0;for(let i=+f+ +k;i<+l;i+=+n){fs.writeFileSync(`${d}/${String(i).padStart(5,'0')}.png`,Buffer.from(await p.evaluate(`png(${i}/30)`),'base64'));if(+k===0&&++c%60===0)console.log(Math.round(100*(i-f)/(l-f))+'%');}}
await b.close();})().catch(e=>{console.log('FAIL',e.message.slice(0,400));process.exit(1)});

const {chromium}=require('playwright-core');
(async()=>{const b=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe'});
let p=await b.newPage({viewport:{width:1600,height:900}});await p.goto('file:///G:/EMT/design-preview/brand.html');await p.waitForTimeout(2050);await p.screenshot({path:'G:/EMT/design-preview/brand.png',fullPage:true});await p.close();
p=await b.newPage({viewport:{width:1440,height:1000}});await p.goto('file:///G:/EMT/design-preview/v2.html');await p.waitForTimeout(1900);await p.screenshot({path:'G:/EMT/design-preview/v2-splash.png'});await p.waitForTimeout(2900);await p.screenshot({path:'G:/EMT/design-preview/v2-a.png'});
await b.close();console.log('ok')})().catch(e=>{console.error(e.message);process.exit(1)});
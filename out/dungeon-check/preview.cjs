const {chromium}=require('C:/Users/User/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const url=require('url').pathToFileURL(require('path').resolve('dungeon-divers/index.html')).href;
(async()=>{
const browser=await chromium.launch({channel:'msedge',headless:true});
try{
const page=await browser.newPage();
page.on('pageerror',e=>{console.error(e);process.exitCode=1});page.on('console',m=>console.log(m.text()));
await page.goto(url);
await page.evaluate(()=>document.fonts.ready);
for(const [width,height] of [[1440,900],[1366,768],[1024,768],[820,1180],[768,1024],[390,844],[320,640]]){
await page.setViewportSize({width,height});
await page.waitForTimeout(220);
console.log(width,await page.evaluate(()=>[document.body.scrollWidth,document.body.scrollHeight,$('.map').offsetHeight,$('#board').offsetHeight]));
await page.screenshot({path:__dirname+'/'+width+'.png',fullPage:true});
}
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});

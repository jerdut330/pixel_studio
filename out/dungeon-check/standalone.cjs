const {chromium}=require('C:/Users/User/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const url=require('url').pathToFileURL(require('path').resolve('out/Dungeon Divers.html')).href;
(async()=>{
const browser=await chromium.launch({channel:'msedge',headless:true});
try{
const page=await browser.newPage();
page.on('pageerror',e=>{console.error(e);process.exitCode=1});page.on('console',m=>console.log(m.text()));
await page.goto(url);
await page.evaluate(()=>document.fonts.ready);
const assert=require("node:assert/strict");
const key=k=>page.keyboard.press(k);
const snap=()=>page.evaluate(()=>({hero,foes,things,turn,floor,ended,msg:log.lastChild.textContent,dialog:dialog.open?$('#heading').textContent:null}));
const board=await page.locator('#board').boundingBox();
async function click(x,y){
  await page.mouse.click(board.x+board.width*(x+.5)/15,board.y+board.height*(y*28+24)/318);
  await page.waitForTimeout(190);
}
await page.waitForTimeout(300);
await page.screenshot({path:__dirname+'/final.png'});
await page.click('#sound');
await page.click('#help');
assert.equal((await snap()).dialog,'How to play');
await key('Escape');
await key('3');await key('2');assert.equal((await snap()).turn,1);
await click(7,4);
assert.equal((await snap()).hero.y,4);
await key('ArrowDown');
assert.equal((await snap()).hero.y,5);
await page.click('#restart');await page.locator('#choices button').last().click();
assert.equal((await snap()).turn,1);
await page.click('#attack');assert.equal((await snap()).turn,2);
await page.click('#restart');await page.locator('#choices button').last().click();
console.log('UI smoke passed');
await page.evaluate(()=>{
for (const [i,room] of rooms.entries()){
  enter(i);
  for (const row of room.plan)if(row.length!==15)throw Error(row);
  foes=[];
  for (const p of [...things,...(i===2?[]:[{x:7,y:0}])])if(!path(hero,p).length)throw Error('unreachable '+i+' '+JSON.stringify(p));
}
newRun();
});
console.log('Reachability passed');
let usedPotion=false;
for(let i=0;i<300;i++){
  const state=await snap(),{hero:h,foes:m,things,turn,floor,ended,dialog}=state;
  if(ended){console.log(dialog,turn); break}
  if(dialog){await page.locator('#choices button').first().click();continue}
  const d=p=>Math.abs(h.x-p.x)+Math.abs(h.y-p.y);
  const nearest=Math.min(...m.map(d));
  let k;
  if(h.hp<=h.hpMax-14&&h.potions>0){k='3';usedPotion=true}
  else if(nearest<=2&&!h.cool)k='2';
  else if(nearest===1||floor===2||m.length&&nearest<=3)k='1';
  else k=await page.evaluate(()=>{
    const goals=[...things.filter(p=>p.type==='chest'||p.type==='key'),{x:7,y:0}];
    const p=goals.map(g=>path(hero,g)[0]).find(Boolean);
    return p?['d','s','a','w'][directions.findIndex(([dx,dy])=>hero.x+dx===p.x&&hero.y+dy===p.y)]:'1';
  });
  if(i%15===0)console.log(i,floor,h.x,h.y,h.hp,h.atk,h.def,k,m.length);
  await key(k);
}
assert.equal((await snap()).dialog,'Dungeon cleared!');
console.log('Victory passed, healed:',usedPotion);
await page.locator('#choices button').click();
for(let i=0;i<50&&!(await snap()).ended;i++){
  await key(['d','s','a','w'][i%4]);
}
assert.equal((await snap()).dialog,'You fell in battle');
await page.locator('#choices button').click();
assert.equal((await snap()).hero.hp,30);
console.log('Defeat and restart passed');
await page.setViewportSize({width:320,height:740});
await page.evaluate(()=>enter(2));
await page.waitForTimeout(300);
await page.screenshot({path:__dirname+'/boss.png'});
await page.evaluate(()=>newRun());
let rect=await page.locator('#board').boundingBox();
await page.mouse.click(rect.x+rect.width*7.5/15,rect.y+rect.height*52/318);
await page.waitForTimeout(940);
console.log('mobile auto-walk stops at', (await snap()).hero.y, (await snap()).turn);
assert.equal((await snap()).hero.y,2);

}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});

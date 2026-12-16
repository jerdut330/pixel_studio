const directions=[[1,0],[0,1],[-1,0],[0,-1]];
const enemies={
  s:['slime',9,3,4],b:['bat',5,4,4],z:['skeleton',12,5,6],W:['warden',48,9,20]
};
const items={C:'chest',k:'key',p:'potion',g:'gold'};
const dist=(a,b)=>Math.abs(a.x-b.x)+Math.abs(a.y-b.y);
const same=(a,b)=>a.x===b.x&&a.y===b.y;
const clamp=(x,min,max)=>Math.min(Math.max(x,min),max);
const label=s=>s[0].toUpperCase()+s.slice(1);
const dialog=$('dialog'),log=$('#log');
const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
let hero,foes,things,floor,turn,ended,auto,hover,fx,firstFrame;
let sound=true,audio;
function tone(start,end,duration=.1,type='square',delay=0){
  if(!sound||!window.AudioContext)return;
  audio??=new AudioContext();
  if(audio.state==='suspended')audio.resume();
  const osc=audio.createOscillator(),amp=audio.createGain(),at=audio.currentTime+delay;
  osc.type=type;osc.frequency.setValueAtTime(start,at);
  osc.frequency.exponentialRampToValueAtTime(end,at+duration);
  amp.gain.setValueAtTime(.033,at);amp.gain.exponentialRampToValueAtTime(.0001,at+duration);
  osc.connect(amp);amp.connect(audio.destination);osc.start(at);osc.stop(at+duration);
}
function chime(){[523,659,784].forEach((n,i)=>tone(n,n,.24,'square',i*.079))}
function note(text,kind=''){
  const li=document.createElement('li');
  li.textContent=text;li.className=kind;log.appendChild(li);
  if(log.children.length>60)log.firstChild.remove();
  log.scrollTop=log.scrollHeight;
}
function feedback(at,text,color='#ffdf79'){
  fx.push({x:X(at.x),y:Y(at.y)-12,text,color,start:performance.now()});
}
function update(){
  $('#floor').textContent='Floor '+(floor+1);
  $('#room').textContent=rooms[floor].name;
  $('#key').textContent=floor===2?'Boss':(hero.key?1:0)+' / 1';
  $('.key canvas').style.display=floor===2?'none':'block';
  $('#turn').textContent=turn;
  $('#level').textContent='Lv.'+hero.level;
  ['hp','xp'].forEach(k=>{
    const max=hero[k+'Max'];
    $('.'+k+' div').style.width=(hero[k]/max*100)+'%';
    $('.'+k+' b').textContent=hero[k]+' / '+max+' '+k.toUpperCase();
  });
  for(const k of ['atk','def','gold'])$('#'+k).textContent=hero[k];
  $('#heal small').textContent='×'+hero.potions;
  $('#spin small').textContent=hero.cool?hero.cool+'t':'';
  $('#spin').title=hero.cool?'Ready in '+hero.cool+' turns':'Hit all foes within two tiles for double damage';
  $('#attack').title=foes.some(m=>dist(m,hero)===1)?'Strike an adjacent enemy':'Approach the nearest enemy';
}
function stop(){clearTimeout(auto);auto=null}
function hideTip(){hover=null;$('#tip').hidden=true}
function modal(title,paragraphs,choices,cancel=true){
  stop();hideTip();
  $('#heading').textContent=title;
  $('#description').replaceChildren(...paragraphs.map(text=>{
    const p=document.createElement('p');p.textContent=text;return p;
  }));
  $('#choices').replaceChildren(...choices.map(([name,action],i)=>{
    const button=document.createElement('button');
    button.textContent=name;if(!i)button.className='primary';
    button.onclick=()=>{dialog.close();action?.();update()};
    return button;
  }));
  dialog.oncancel=e=>{if(!cancel)e.preventDefault()};
  dialog.showModal();
}
function newRun(){
  stop();hideTip();log.replaceChildren();ended=false;turn=1;
  hero={hp:30,hpMax:30,xp:0,xpMax:10,level:1,atk:5,def:1,gold:0,potions:2,cool:0};
  enter(0);
}
function enter(n){
  floor=n;fx=[];foes=[];things=[];hero.key=false;hero.cool=0;
  const room=rooms[n];
  room.plan.forEach((row,y)=>[...row].forEach((k,x)=>{
    if(k==='@')Object.assign(hero,{x,y,flip:false,from:null});
    if(items[k])things.push({x,y,type:items[k]});
    if(enemies[k]){
      const [type,hp,atk,xp]=enemies[k],max=hp+n*3;
      foes.push({type,x,y,hp:max,max,atk:atk+n,xp,awake:false});
    }
  }));
  buildMap(n);
  if(n){hero.hp=Math.min(hero.hpMax,hero.hp+8);hero.potions++;chime()}
  note('You enter '+room.name+'.');
  if(n)note('You rest and find a potion.','good');
  note(n===2?'Defeat the Hollow Warden!':'Find the key to unlock the gate.','loot');
  update();
}
function finish(won){
  ended=true;
  if(won)chime();else tone(200,38,.95,'triangle');
  modal(won?'Dungeon cleared!':'You fell in battle',[
    won?'The Hollow Warden falls. You escape the keep with '+hero.gold+' gold.':
      'You reached floor '+(floor+1)+' with '+hero.gold+' gold. Try using Whirlwind before enemies surround you.',
    'Level '+hero.level+' knight · '+turn+' turns'
  ],[['Play again',newRun]],false);
}
function tileAt(p){return rooms[floor].plan[p.y]?.[p.x]||'#'}
const foeAt=p=>foes.find(m=>same(p,m));
const itemAt=p=>things.find(i=>same(i,p));
function clear(p){return !'#B'.includes(tileAt(p))}
// Breadth-first search gives one turn of movement. Recompute after every enemy turn.
function path(start,goal){
  const seen=new Set([start.y*15+start.x]),q=[{...start,steps:[]}];
  for(const p of q){
    if(same(p,goal))return p.steps;
    for(const [dx,dy] of directions){
      const next={x:p.x+dx,y:p.y+dy},id=next.y*15+next.x;
      if(!clear(next)||seen.has(id))continue;
      if(!same(next,goal)&&(foeAt(next)||tileAt(next)==='D'))continue;
      if(start!==hero&&(itemAt(next)||tileAt(next)==='D'))continue;
      seen.add(id);q.push({...next,steps:[...p.steps,next]});
    }
  }
  return [];
}
function move(unit,p){
  unit.from={x:unit.x,y:unit.y,at:performance.now()};
  if(p.x!==unit.x)unit.flip=p.x<unit.x;
  unit.x=p.x;unit.y=p.y;
}
function collect(item){
  things.splice(things.indexOf(item),1);
  chime();
  switch(item.type){
    case 'key':
      hero.key=true;note('The gate is open! Head north.','loot');feedback(hero,'Key!');break;
    case 'potion':
      hero.potions++;note('Picked up a potion.','good');feedback(hero,'+1 potion');break;
    case 'gold':
      hero.gold+=12;note('You found 12 gold.','loot');feedback(hero,'+12 G');break;
    case 'chest':
      hero.gold+=10;
      note('Chest opened! +10 gold.','loot');
      modal('Treasure chest',['Choose a permanent upgrade for this run.'],[
        ['Keen blade  +2 ATK',()=>{hero.atk+=2;note('Attack increased by 2.','good')}],
        ['Iron mail  +1 DEF',()=>{hero.def++;note('Defense increased by 1.','good')}],
        ['Life gem  +8 max HP',()=>{hero.hpMax+=8;hero.hp+=8;note('Max health increased by 8.','good')}]
      ],false);
  }
}
function hit(m,damage){
  m.hp-=damage;m.hurt=performance.now();m.awake=true;
  feedback(m,'−'+damage,'#fff4ca');
  if(m.hp>0){note(label(m.type)+' takes '+damage+' damage.');return}
  foes.splice(foes.indexOf(m),1);
  hero.gold+=m.xp;hero.xp+=m.xp;
  note(label(m.type)+' slain! +'+m.xp+' XP, +'+m.xp+' gold.','good');
  while(hero.xp>=hero.xpMax){
    hero.level++;hero.xp-=hero.xpMax;hero.xpMax+=4;
    hero.hpMax+=4;hero.hp=Math.min(hero.hp+8,hero.hpMax);hero.atk++;
    note('Level up! +1 ATK, +4 max HP.','loot');chime();
  }
  if(m.type==='warden')finish(true);
}
function monsters(){
  let total=0;
  for(const m of foes){
    const d=dist(m,hero);
    if(!m.awake&&d>(m.type==='warden'?6:3))continue;
    m.awake=true;
    if(d===1){
      total+=Math.max(1,m.atk-hero.def);
      m.swing=performance.now();
    }else{
      const steps=path(m,hero);
      if(steps.length)move(m,steps[0]);
    }
  }
  if(total){
    hero.hp=Math.max(0,hero.hp-total);hero.hurt=performance.now();
    note('You take '+total+' damage.','hurt');feedback(hero,'−'+total,'#ff797e');
    tone(155,52,.22,'sawtooth',.07);
    if(!hero.hp)finish(false);
  }
}
function advance(){
  if(!ended){
    turn++;
    if(hero.cool)hero.cool--;
    monsters();
  }
  update();
}
function step(p){
  if(!clear(p)){tone(92,75);return false}
  if(tileAt(p)==='D'){
    if(!hero.key){note('The gate needs a golden key.','loot');return false}
    turn++;enter(floor+1);return false;
  }
  const target=foeAt(p);
  if(target){
    if(hero.x!==p.x)hero.flip=p.x<hero.x;
    hero.swing=performance.now();tone(430,90,.14,'triangle');
    hit(target,hero.atk);
  }else{
    move(hero,p);tone(99,52,.065,'triangle');
  }
  const item=itemAt(hero);
  // Resolve incoming damage before opening a chest so dialogs cannot overlap.
  if(item&&item.type!=='chest')collect(item);
  advance();
  if(!ended&&item?.type==='chest')collect(item);
  update();
  return !target&&!item;
}
function walkTo(goal){
  if(dialog.open||ended||same(goal,hero))return;
  const steps=path(hero,goal);
  if(!steps.length){note('That path is blocked.');return}
  const cont=step(steps[0]);
  if(cont&&steps.length>1&&!ended&&!foes.some(m=>dist(m,hero)===1))
    auto=setTimeout(()=>walkTo(goal),170);
}
function action(name){
  if(dialog.open||ended)return;
  stop();hideTip();
  const el=$('#'+name);
  el.classList.add('pressed');setTimeout(()=>el.classList.remove('pressed'),110);
  if(name==='attack'){
    const routes=foes.map(m=>path(hero,m)).filter(r=>r.length).sort((a,b)=>a.length-b.length);
    if(routes.length)step(routes[0][0]);
    else note(foes.length?'Move closer to an enemy.':'No enemies remain.','good');
    return;
  }
  if(name==='heal'){
    if(!hero.potions)return note('No potions left.');
    if(hero.hp===hero.hpMax)return note('Already at full health.','good');
    const amount=Math.min(14,hero.hpMax-hero.hp);
    hero.hp+=amount;hero.potions--;feedback(hero,'+'+amount,'#66ffc1');
    note('Potion restored '+amount+' HP.','good');tone(350,750,.35,'sine');
  }
  if(name==='spin'){
    if(hero.cool)return note('Whirlwind needs '+hero.cool+' more turn'+(hero.cool===1?'':'s')+'.');
    const near=foes.filter(m=>dist(m,hero)<=2);
    if(!near.length)return note('Move within 2 tiles to spin.','skill');
    hero.cool=5;hero.spin=performance.now();tone(160,980,.28,'triangle');
    for(const m of near){hit(m,hero.atk*2);if(ended)break}
  }
  advance();
}
for(const name of ['attack','spin','heal'])$('#'+name).onclick=()=>action(name);
$('#help').onclick=()=>modal('How to play',[
  'Find the golden key and enter the gate at the top. Defeat the Warden on floor 3.',
  'Move with WASD or arrow keys. Click or tap to walk. You stop near danger or loot. Enemies act after you.',
  'Walk into a foe to strike. Attack (1 or Space) hits a neighbor or steps toward the nearest foe.',
  'Whirlwind (2) deals double damage within two steps. It recharges in four turns. Potion (3) heals up to 14 HP.',
  'Chests grant upgrades. Kills earn XP and gold. Level up to get stronger and recover health.'
],[['Resume']]);
$('#restart').onclick=()=>modal('Restart run?',['Your current progress will be lost.'],[['Keep playing'],['Restart',newRun]]);
$('#sound').onclick=()=>{
  sound=!sound;const title=sound?'Mute sound':'Enable sound';
  $('#sound').setAttribute('aria-label',title);$('#sound').title=title;
  drawIcon($('#sound canvas'),sound?'sound':'mute');tone(530,760);
};
const keys={arrowright:0,d:0,arrowdown:1,s:1,arrowleft:2,a:2,arrowup:3,w:3};
let lastKey=0;
window.addEventListener('keydown',e=>{
  if(dialog.open||ended||e.altKey||e.metaKey||e.ctrlKey)return;
  const k=e.key.toLowerCase();
  if(k==='escape'){stop();return}
  if(k===' '&&e.target.tagName==='BUTTON')return;
  const dir=directions[keys[k]],act={'1':'attack','2':'spin','3':'heal',' ':'attack'}[k];
  if(!dir&&!act)return;
  e.preventDefault();stop();hideTip();
  if(e.repeat&&(act||performance.now()-lastKey<145))return;
  lastKey=performance.now();
  if(dir)step({x:hero.x+dir[0],y:hero.y+dir[1]});else action(act);
});
function point(e){
  const rect=board.getBoundingClientRect();
  return {x:Math.floor((e.clientX-rect.left)/rect.width*15),
    y:clamp(Math.floor(((e.clientY-rect.top)/rect.height*318-pad)/28),0,10)};
}
board.addEventListener('click',e=>{
  stop();hideTip();const p=point(e);
  if(clear(p))walkTo(p);
});
board.addEventListener('pointerleave',hideTip);
board.addEventListener('pointermove',e=>{
  if(e.pointerType==='touch'||dialog.open)return;
  const p=point(e),m=foeAt(p),item=itemAt(p);
  hover=clear(p)?p:null;
  board.style.cursor=hover?'pointer':'default';
  const tip=$('#tip');
  tip.textContent=m?label(m.type)+' · '+m.hp+'/'+m.max+' HP · '+m.atk+' ATK':
    item?label(item.type):tileAt(p)==='D'?(hero.key?'Descend':'Locked gate'):same(p,hero)?'Knight':'';
  tip.hidden=!tip.textContent;
  tip.style.left=clamp(X(p.x)/420*100,20,80)+'%';
  tip.style.top=(p.y<2?Y(p.y)+17:Y(p.y)-40)/318*100+'%';
});

function shadow(x,y){
  box(x-11,y-2,22,4,'#06071492');
  box(x-8,y-3,16,6,'#0607146b');
}
function drawUnit(m,t,now){
  const player=m===hero;
  let x=X(m.x),y=Y(m.y);
  if(m.from&&!reduced){
    const part=Math.min(1,(now-m.from.at)/115);
    x-=(1-part)*(m.x-m.from.x)*tile;
    y-=(1-part)*(m.y-m.from.y)*tile+Math.sin(Math.PI*part)*3;
  }
  if(!player&&!reduced&&now-m.swing<140){
    const push=6*Math.sin(Math.PI*(now-m.swing)/140);
    x+=(hero.x-m.x)*push;y+=(hero.y-m.y)*push;
  }
  x=Math.round(x);y=Math.round(y);
  shadow(x,y+10);
  if(now-m.hurt<140)ctx.filter='brightness(2.2)';
  if(player){
    glow(x,y,46,'#ffe28642');
    knight(x,y,t,m.flip);
    const dy=y-30+Math.round(Math.sin(t*4));
    sprite(['#########','#lyyyyyg#','.#yyyyg#.','..#yyg#..','...#g#...','....#....'],x-5,dy);
  }else{
    monster(m.type,x,y+10,t+x,m.x>hero.x);
    const w=m.type==='warden'?30:18;
    const top=y-({bat:15,slime:10,skeleton:17,warden:32}[m.type]);
    box(x-w/2-1,top,w+2,4,ink);
    box(x-w/2,top+1,w,2,'#592036');
    box(x-w/2,top+1,Math.ceil(w*m.hp/m.max),2,'#f05660');
  }
  ctx.filter='none';
}
function paint(now){
  surface(board);
  const t=reduced||dialog.open?0:now/1000;
  ctx.drawImage(background,0,0);
  if(hero.key)gate(true);
  for(const [x,y] of rooms[floor].torches)torch(x,y,t);
  if(!dialog.open&&!hero.cool&&$('#spin').matches(':hover,:focus-visible')){
    for(let dy=-2;dy<=2;dy++)for(let dx=-2;dx<=2;dx++){
      const p={x:hero.x+dx,y:hero.y+dy};
      if(clear(p)&&dist(p,hero)<=2)
        box(X(p.x)-13,Y(p.y)-13,26,26,foeAt(p)?'#48e9ff61':'#48e9ff21');
    }
  }
  if(hover){
    const x=X(hover.x)-14,y=Y(hover.y)-14;
    box(x,y,28,28,'#ffffef16');
    for(const i of [0,1])for(const j of [0,1]){
      box(x+i*22,y+j*27,6,1,colors.y);box(x+i*27,y+j*22,1,6,colors.y);
    }
  }
  for(const item of things){
    const x=X(item.x),y=Y(item.y)+8;
    shadow(x,y);loot(item.type,x,y,t);
  }
  [...foes,hero].sort((a,b)=>a.y-b.y).forEach(m=>drawUnit(m,t,now));
  for(const spin of [false,true]){
    const p=(now-(spin?hero.spin:hero.swing))/(spin?400:190);
    if(!(p>=0&&p<1))continue;
    const a=p*Math.PI*(spin?3:1.1)-1;
    const radius=spin?50:21;
    for(let i=0;i<30;i++){
      const r=radius-i/6;
      box(X(hero.x)+(hero.flip?-1:1)*r*Math.cos(a-i*.08),Y(hero.y)+r*Math.sin(a-i*.08),2,2,i<9?colors.w:spin?colors.c:colors.y);
    }
  }
  fx=fx.filter(f=>now-f.start<690);
  for(const f of fx){
    const top=Math.max(10,f.y-Math.floor((now-f.start)/32));
    ctx.font='8px Press, monospace';ctx.textAlign='center';ctx.lineWidth=2;
    ctx.strokeStyle=ink;ctx.strokeText(f.text,f.x,top);
    ctx.fillStyle=f.color;ctx.fillText(f.text,f.x,top);
  }
}
function loop(now){
  if(!firstFrame||now-firstFrame>=1000/35){
    paint(now);firstFrame=now;
  }
  requestAnimationFrame(loop);
}
newRun();
requestAnimationFrame(loop);

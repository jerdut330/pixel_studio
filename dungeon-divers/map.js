const tile=28, pad=10, board=$('#board');
const rooms=[
  {
    name:'The Old Keep',
    plan:[
      '#######D#######',
      '#..C.......B..#',
      '#....b......k.#',
      '###..#...#..###',
      '#....#...#....#',
      '#..s...@...z..#',
      '#............B#',
      '###.##...##.###',
      '#.....z....s..#',
      '#.p.B...g...C.#',
      '###############'
    ],
    torches:[[2,0],[12,0],[1,3],[13,3],[4,7],[10,7]],
  },{
    name:'The Catacombs',
    plan:[
      '#######D#######',
      '#k..#.....#..C#',
      '#.z.#..z..#.b.#',
      '#...##...##...#',
      '##....g......##',
      '#..b..###..z..#',
      '#..##.....##..#',
      '#...#..s..#...#',
      '#.p...B.B...z.#',
      '#..C...@....g.#',
      '###############'
    ],
    torches:[[2,0],[12,0],[4,3],[10,3],[7,5],[3,6],[11,6]],
  },{
    name:'The Hollow Throne',
    plan:[
      '###############',
      '#B....#.#....B#',
      '#..#...W...#..#',
      '#..#.......#..#',
      '#....z...z....#',
      '#b..#.....#..b#',
      '##..##...##..##',
      '#......g......#',
      '#.C...s.....p.#',
      '#...B..@..B...#',
      '###############'
    ],
    torches:[[2,0],[5,0],[9,0],[12,0],[3,3],[11,3],[4,6],[10,6]],
  }
];
const background=document.createElement('canvas');
background.width=420;background.height=318;
const X=x=>x*tile+14,Y=y=>y*tile+pad+14;
let seed;
function rand(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return Math.floor(seed/4294967296*n)}
function pick(array){return array[rand(array.length)]}

function flag(x,y){
  box(x-8,y,16,23,ink);box(x-7,y,14,23,'#681d37');box(x-5,y,10,23,'#a42b40');
  box(x-4,y+1,1,20,'#d74348');box(x+4,y+1,1,20,'#7a1c39');
  for(let i=0;i<6;i++)box(x-7+i,y+23+i,14-2*i,1,'#8f2638');
  line(x,y+6,x+3,y+11,colors.g);line(x,y+6,x-3,y+11,colors.g);
  line(x,y+16,x+3,y+11,colors.g);line(x,y+16,x-3,y+11,colors.g);
  box(x-1,y+10,2,3,colors.y);box(x-10,y-1,20,2,'#391f2c');box(x-10,y-1,20,1,'#b87545');
}
function gate(open){
  let x=210;
  box(x-24,0,48,39,'#080b17');
  for(let i=0;i<2;i++){
    const u=x+(i?15:-24);
    for(let j=0;j<4;j++)brick(u,7+j*8,9,8,1);
    brick(u-1,34,11,6,2);
    brick(u-2,5,13,6,2);
  }
  for(let i=0;i<5;i++)brick(x-20+i*8,Math.abs(i-2)*2,8,9,1);
  brick(x-5,0,10,12,2);
  if(open){
    for(let i=0;i<5;i++){
      box(x-12-i,19+i*4,24+2*i,4,'#333f5a');
      box(x-12-i,19+i*4,24+2*i,1,'#7c94a7');
    }
    glow(x,26,30,'#6dffde99');
  }else{
    box(x-14,11,28,27,'#201622');
    for(let i=-2;i<=2;i++){
      box(x+i*6-2,11,4,27,'#855039');box(x+i*6-2,11,1,27,'#bd7443');
    }
    for(let y of [14,31]){
      box(x-14,y,28,4,ink);box(x-14,y,28,2,'#42435b');
      for(let i=-1;i<2;i++)box(x+i*10,y,2,2,'#8991a1');
    }
    sprite(['....#####....','...#yyyyg#...','..#lg###go#..','..#yg#.#go#..','..#yg#.#go#..','.###########.','#lyyyyyyyyyg#','#lyyy###yyyg#','#yyyg###yygg#','#yyggg#ggggg#','#ggggg#ggggo#','#ooooooooooo#','.###########.'],x-6,16);
  }
}
function ground(x,y,f){
  const base=pick([
    ['#33394f','#363e55','#32394e','#394157','#30384e'],
    ['#2a404b','#2d4351','#2d3e48','#304656'],
    ['#44344a','#40354b','#45364b','#463950']
  ][f]);
  box(x,y,28,28,base);
  box(x,y,28,1,'#ffffff0c');box(x,y+1,1,25,'#ffffff09');
  box(x+27,y,1,28,'#11172866');box(x,y+27,28,1,'#11172880');
  for(let n=0;n<15;n++)box(x+rand(24),y+rand(26),rand(4)+1,rand(2)+1,pick(['#ffffff06','#06071912','#06071909']));
  for(let i=0;i<4;i++){
    const px=x+rand(25),py=y+rand(25);
    box(px,py,rand(3)+1,1,'#1a203641');box(px,py+1,2,1,'#ffffff0d');
  }
  const r=rand(7);
  if(r<3){
    let dx=x+(r?27:0),dy=y+rand(19)+4;
    for(let i=0;i<3+rand(3);i++){
      const u=dx+(r?-1:1)*(1+rand(3)),v=dy+rand(7)-3;
      line(dx,dy+1,u,v+1,'#ffffff0c');line(dx,dy,u,v,'#20243a');
      dx=u;dy=v;
    }
  }
  if(!rand(6))rubble(x+14,y+15);
}
function rubble(x,y){
  for(let n=0;n<6;n++){
    const px=x-9+rand(18),py=y-6+rand(13),w=2+rand(4);
    box(px,py,w,2,'#1a1e31');box(px+1,py-1,w-1,2,'#484e64');box(px+1,py-1,w-2,1,'#686c81');
  }
}
function moss(x,y){
  for(let i=0;i<13;i++){
    const a=x-8+rand(16),b=y-3+rand(6);
    box(a,b,rand(5)+1,rand(3)+1,pick(['#193440','#22514d','#2b6257']));
    if(!rand(3))line(a,b,a-2+rand(5),b-rand(6),pick(['#469575','#326e62']),2)
  }
}
function brick(x,y,w,h,light=0){
  const c=light===2?['#576782','#8290a7','#34405d']:light?['#465471','#637491','#293451']:['#333d57','#485774','#202943'];
  box(x,y,w,h,'#101628');box(x,y,w-1,h-1,c[2]);
  box(x+1,y,w-2,h-3,c[0]);box(x+1,y,w-3,1,c[1]);
  box(x+1,y+1,1,h-5,'#ffffff12');
  if(rand(2))box(x+2,y+1,rand(w-4),1,'#ffffff0f');
  for(let i=0;i<3;i++)box(x+1+rand(w-4),y+1+rand(h-4),2,1,pick(['#ffffff0c','#1c243c42']));
  if(!rand(4))box(x+w-3,y,2,2,c[2]);
}
function masonry(a,b,plan){
  const x=a*28,y=b*28+pad-9;
  const front=plan[b+1]?.[a]!=='#';
  const post=a===0||a===14||(!b&&[1,4,10,13].includes(a));
  if(front){
    box(x,y+14,28,22,'#111529');
    brick(x,y+14,14,10);brick(x+14,y+14,14,10);
    brick(x,y+24,8,10);brick(x+8,y+24,20,10);
    if(post){
      brick(x+3,y+12,22,8,1);brick(x+6,y+20,16,11,1);
      brick(x+2,y+30,24,7,2);
    }
  }
  if(post){
    brick(x,y,28,front?15:16,2);
    if(!front)brick(x,y+15,28,13,1);
  }else{
    brick(x,y,28,front?16:18,1);
    if(!front)brick(x,y+17,28,11,1);
  }
  if(front && rand(2))moss(x+rand(18)+5,y+34);
  if(!rand(4)){
    const px=x+5+rand(18);
    moss(px,y+7);
    for(let i=0;i<4;i++){
      const xx=px-5+rand(10);
      box(xx,y+8,2,rand(15)+3,'#1d4342');box(xx,y+9,1,rand(9)+2,'#367363');
    }
  }
}
function barrel(x,y){
  box(x-10,y-9,20,22,ink);box(x-8,y-12,16,26,ink);
  box(x-9,y-6,18,15,'#542c28');
  for(let i=0;i<5;i++)box(x-8+i*3,y-6,2,17,pick(['#88412c','#a35530']));
  for(let j of [0,8]){
    box(x-9,y+j,18,3,'#25243a');box(x-9,y+j,17,1,'#818197');
  }
  box(x-9,y-9,18,6,'#97522f');box(x-7,y-11,14,10,'#a65b32');box(x-6,y-10,12,7,'#512927');
  for(let j=0;j<3;j++)box(x-6,y-10+j*2,12,1,'#794431');
  box(x-7,y-11,13,1,'#da8746');
}
function buildMap(f){
  seed=840+f;
  surface(background);
  const plan=rooms[f].plan;
  const each=fn=>plan.forEach((row,b)=>[...row].forEach((char,a)=>fn(a,b,char)));
  box(0,0,420,318,'#121628');
  each((a,b)=>ground(a*28,b*28+pad,f));
  each((a,b,k)=>{
    const x=X(a)-14,y=Y(b)-14;
    if(k==='#'||k==='D'){
      box(x-3,y-4,34,40,'#080d2066');box(x-5,y-2,38,42,'#090e202d');box(x-1,y,30,35,'#06081870');
    }else if(plan[b+1]?.[a]==='#')box(x,y+12,28,16,'#0d112652');
  });
  each((a,b,k)=>{
    if(k==='#')masonry(a,b,plan);
    if(k==='B')barrel(X(a),Y(b));
    if(k==='.'&&(a===1||a===13||b===9)&&rand(3))moss(X(a)+rand(10),Y(b)+6);
  });
  flag(149,10);flag(271,10);
  if(f===2)flag(210,10);
  for(const [x,y] of [[3,2],[12,6],[6,9],[1,5],[9,2]]){
    if(plan[y][x]!=='.')continue;
    const u=X(x),v=Y(y);
    rubble(u,v);line(u-7,v+3,u+1,v-1,'#9392a1',2);box(u-8,v+2,2,4,'#b9b0ac');
    sprite(['.ssssa.','sssssaa','s##s##a','a##a##b','.aabaa.','..a.a..'],u+3,v-5);
  }
  const shade=ctx.createRadialGradient(210,152,68,210,152,247);
  shade.addColorStop(0,'#090e1900');shade.addColorStop(.73,'#080e1f34');shade.addColorStop(1,'#070918a6');
  box(0,0,420,318,shade);
  if(f<2)gate(false);
}
function torch(a,b,t){
  const x=X(a),y=Y(b)-2;
  t+=x*4;
  const f=Math.sin(9*t)+Math.sin(17*t);
  ctx.globalCompositeOperation='lighter';
  glow(x,y-3,69,'#ff781241');glow(x,y-3,Math.round(36+f),'#ff6a0077');
  ctx.globalCompositeOperation='source-over';
  box(x-4,y+3,9,8,ink);box(x-1,y,3,12,'#643222');box(x-3,y+4,7,3,'#27243a');
  box(x-4,y+3,9,2,'#a76436');
  const h=10+Math.round(f);
  for(let i=0;i<h;i++){
    const n=Math.ceil((h-i)/3),dx=Math.round(Math.sin(t*9+i*.5)*i/6);
    box(x+dx-n,y+2-i,n*2+1,1,i<4?'#ff981b':'#ff6312');
    if(i<h-2)box(x+dx-n+1,y+2-i,n*2-1,1,'#ffde43');
    if(i<5)box(x-1,y+2-i,3,1,'#fffad5');
  }
  for(let i=0;i<3;i++)box(x+Math.sin(t*3+i)*3,y-9-(t*14+i*5)%13,1,1,'#ffab2e');
  glow(x,y,15,'#ffad0038');
}

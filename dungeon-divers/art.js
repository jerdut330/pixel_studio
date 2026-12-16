// Pixel art is drawn at native resolution, then enlarged by the browser.
const $ = selector => document.querySelector(selector);
const ink = '#090b18';
let ctx;
function surface(canvas) {
  ctx=canvas.getContext('2d');
  ctx.imageSmoothingEnabled=false;
}
function box(x,y,w,h,c){
  ctx.fillStyle=c;
  ctx.fillRect(Math.round(x),Math.round(y),w,h);
}
function line(x,y,a,b,c,width=1){
  let n=Math.max(1,Math.abs(x-a),Math.abs(y-b));
  for(let i=0;i<=n;i++) box(x+(a-x)*i/n,y+(b-y)*i/n,width,width,c);
}
function glow(x,y,r,color){
  const g=ctx.createRadialGradient(x,y,0,x,y,r);
  g.addColorStop(0,color);g.addColorStop(1,'transparent');
  box(x-r,y-r,r*2,r*2,g);
}
const colors={
  '#':ink,w:'#fffdee',s:'#d8e7f5',a:'#96abc4',b:'#607594',d:'#364362',n:'#222a48',
  y:'#ffdf64',l:'#fff4a2',g:'#efa130',o:'#bf6026',t:'#733728',m:'#3a1d25',
  r:'#ec3940',R:'#ff7860',v:'#942137',u:'#501831',c:'#57f3ff',C:'#059fd4',
  p:'#af99ff',P:'#8860e0',i:'#5939a6',I:'#322063'
};
function sprite(rows,x,y,palette=colors){
  rows.forEach((row,j)=>{
    for(let i=0;i<row.length;i++){
      const c=palette[row[i]];
      if(c)box(x+i,y+j,1,1,c);
    }
  });
}
const helmet=[
'.........#######....',
'.......##RRrrrrr##..',
'......#Rrrrrvvvvrr#.',
'.....#Rrrvv####vvr#.',
'.....#rrv##....#vv#.',
'.....#vv#......#v#..',
'....#####.......#...',
'...#gyyyg#####......',
'..##swssssssaa#.....',
'.#swwsssaasaaab#....',
'.#wwssaaaaswaab#....',
'#awsaabbbaswaabb#...',
'#assabbbbaswaabb#...',
'#bbddddddaswaabb#...',
'##aaaaaaaaswaaaa#...',
'.#dd#####bsa####....',
'.#b#n#cc#ba#cc#d#...',
'.#b#n#cc#ba#cc#d#...',
'.#b##nnn#ba#nn#d#...',
'..#abbbb#ba#bbb#....',
'...#daaaaabaaa#.....',
'....##bbaaabb#......',
'......#######.......'];
const armor=[
'...#vrRRrrrvvvr#...',
'..#srvrRRrrrrvvb#..',
'.#wws#vrrrrvv#saa#.',
'.#sab#sauuvuas#aa#.',
'..#b#assssssab#b#..',
'..#d#baaasaabb#d#..',
'.#ab#tttgggttt#ba#.',
'.#bd#mmmgygmmm#bb#.',
'..###abbdddbaa###..',
'....#bd####db#.....',
'...#sab#..#sab#....',
'...#ddd#..#ddd#....',
'....###....###.....'];
const blade=[
'..............###',
'.............#ww#',
'............#wws#',
'...........#wwsa#',
'..........#wwsa#.',
'.........#wwsa#..',
'........#wwsa#...',
'...##..#wwsa#....',
'...#y##wwsa#.....',
'...#gy#asa#......',
'....#gy#a#.......',
'....#oyyg##......',
'...#tm#ogg#......',
'..#rm#.####......',
'.#gm#............',
'#yg#.............',
'###..............'];
const guard=[
'.....##.....',
'...##yy##...',
'.##yyggyy##.',
'#ygaabbbdgy#',
'#gawaaabbbg#',
'#gasaaabbdg#',
'#gaaaabbddo#',
'.#gbabbbdo#.',
'.#gbbbdddo#.',
'..#gbdddo#..',
'...#gddo#...',
'....#go#....',
'.....##.....'];
const potion=[
'......####.....',
'.....#yggt#....',
'.....#ottt#....',
'....#swwaaa#...',
'.....#sddb#....',
'....#wsdddb#...',
'...#wsnnnddb#..',
'..#wsnRRrrvdb#.',
'..#wRRrrrrrvb#.',
'..#swRrrrrrvb#.',
'..#sRRrrrrvub#.',
'..#arrvvvvuub#.',
'...#avvuuuba#..',
'....#aaaaaa#...',
'.....######....'];
const keyArt=[
'..........####..',
'.........#lyyg#.',
'........#lygggo#',
'........#yg##go#',
'........#yg##go#',
'.......#yyggggo#',
'......#lyggygo#.',
'.....#lygo####..',
'....#lygo#......',
'...#lygo#.......',
'..#lygoo#.......',
'.#lygggo#.......',
'#lygg###........',
'.#ggyg#.........',
'..##go#.........',
'....##..........'];
const coin=[
'....######....',
'..##llyyyg##..',
'.#llygggggyg#.',
'.#lygoooogyg#.',
'#lygooyygooyg#',
'#lygooyygooyg#',
'#yygooyggoogg#',
'#yygooyggoogg#',
'#gygoogggooggo#',
'.#gygoooogyg#.',
'.#ogyggggyggo#',
'..##gyyygg##..',
'....######....'];
function knight(x,y,t,flip=false,portrait=false){
  ctx.save();ctx.translate(x,y);
  if(flip)ctx.scale(-1,1);
  const bob=Math.round(Math.sin(t*3)*.7);
  sprite(['...#######','#rrrRrrrvv#','.#vvvvvv##','..#rru##','...##'], -15,-2+bob);
  sprite(armor,-10,-1);
  sprite(helmet,-9,-21+bob);
  if(!portrait){
    ctx.save();ctx.translate(-7,6);ctx.scale(-.88,.88);sprite(blade,-3,-15);ctx.restore();
    sprite(guard,4,0);
  }
  ctx.restore();
}
function icon(name){
  const white='#dce6f6',dark='#7d93ae';
  switch(name){
    case 'sound':case 'mute':
      sprite(['.....##','....#s#','...#ss#','###sss#','#swsss#','#ssssa#','#assaa#','###aaa#','...#aa#','....#a#','.....##'],0,3);
      if(name==='sound'){
        box(9,6,2,5,white);box(12,3,2,3,white);box(14,6,2,5,white);box(12,11,2,3,white);
      }else{line(9,5,14,10,white,2);line(14,5,9,10,white,2)}
      break;
    case 'help':sprite(['.ssssss.','sswwwwss','ss....ss','......ss','.....sss','...sssa.','...sa...','...aa...','........','...ss...','...aa...'],4,3);break;
    case 'restart':
      sprite(['.....sssss..','s..ssssssss.','sssss....sss','ssss......ss','sssss.....ss','ssssss....aa','..........aa','aa........aa','aaa......aaa','.aaaaaaaaaa.','..aaaaaaaa..','....aaaa....'],2,2);break;
    case 'shield':sprite(guard,2,2);break;
    case 'coin':sprite(coin,1,2);break;
    case 'attack':case 'sword':sprite(blade,0,0);break;
    case 'potion':sprite(potion,1,1);break;
    case 'key':sprite(keyArt,0,1);break;
    case 'spin':
      sprite(['...........c..','......CCCC..c.','...CCccc..CC.c','..Cc.......CCc','..c.....cccccc','....cc........','..cc....CCCC..','.cc...CC...Cc.','cc..CC.....c..','cc.Cc.....c...','c.Cc....cc....','c.CcccCC......','.C............'],1,2);
      line(2,12,13,3,white);box(12,3,3,1,'white');break;
    case 'scroll':
      sprite(['..############..','.#llyyyyyyyyyg#.','.#yy#lllllll#o#.','..##lyyyyyyg##..','...#lyttttyg#...','...#lyyyyyyg#...','...#lytttttg#...','...#lyyyyyyg#...','...#lyttgyyg#...','...#lyyyyyyg#...','..#lllllllyyy#..','.#ygggggggy#yg#.','.#goooooooo#go#.','..############..'],0,1);break;
    case 'stairs':
      for(let i=0;i<4;i++){
        box(1+i*3,2+i*3,5,3,colors.g);box(1+i*3,2+i*3,5,2,colors.y)
      }
      box(1,14,15,1,colors.o);line(10,1,14,5,white);box(14,2,1,4,white);box(11,5,4,1,white);break;
    case 'mouse':
      box(5,1,7,15,white);box(3,3,11,11,white);box(5,3,7,11,dark);box(4,8,9,6,'#31384d');box(8,2,1,6,ink);box(4,3,4,4,white);break;
  }
}
function drawIcon(canvas,name){
  canvas.width=canvas.height=17;surface(canvas);icon(name);
}
function drawTitle(){
  surface($('#title'));
  const glyph={
    D:[124,126,103,99,99,99,103,126,124],
    U:[99,99,99,99,99,99,103,127,62],
    N:[99,115,115,123,123,111,111,103,99],
    G:[62,127,99,96,111,103,103,127,62],
    E:[127,127,96,96,126,96,96,127,127],
    O:[62,127,99,99,99,99,99,127,62],
    I:[126,126,24,24,24,24,24,126,126],
    V:[99,99,99,99,99,119,54,62,28],
    R:[126,127,99,99,127,126,110,103,99],
    S:[63,127,96,124,62,7,3,127,126]
  };
  ctx.save();ctx.translate(0,1);ctx.scale(1.6,1.6);sprite(blade,0,0);ctx.restore();
  for(let layer=3;layer>=0;layer--){
    let x=33;
    for(const [i,ch] of [...'DUNGEON DIVERS'].entries()){
      if(ch===' '){x+=7;continue}
      const gold=i>7;
      glyph[ch].forEach((bits,y)=>{
        for(let j=0;j<7;j++)if(bits&(1<<(6-j))){
          const px=x+j*2,py=3+y*2;
          if(layer===3)box(px-2,py-2,6,10,ink);
          if(layer===2)box(px,py+4,2,2,gold?'#723629':'#414666');
          if(layer===1)box(px,py+2,2,2,gold?'#af521c':'#8c8391');
          if(!layer)box(px,py,2,2,(gold?['#fff59c','#ffdd59','#ffbd36']:['#fffef0','#fff5d9','#e6dcce'])[Math.floor(y/3)]);
        }
      });
      x+=16;
    }
  }
}
drawTitle();
document.querySelectorAll('[data-icon]').forEach(el=>drawIcon(el,el.dataset.icon));
surface($('#face'));
box(0,0,32,32,'#23304b');box(2,2,28,30,'#354663');box(4,4,24,28,'#435777');
ctx.translate(14,27);ctx.scale(1.25,1.25);knight(0,0,0,false,true);

const slime=[
'.......######.......',
'.....##lllljj##.....',
'....#lljjjjjjhj#....',
'...#lwwjjjjjhhhj#...',
'..#jlwjjjjjjhhhhj#..',
'..#jjjjjjjjjhhhhh#..',
'.#jjjjj##jhj##hhhh#.',
'.#jjjjj##hhh##hhhh#.',
'.#jjhhh##hhh##hhhH#.',
'#jjjhhhhhhhhhhhHHHH#',
'#hhhhhhhhhHHHHHHHHH#',
'#hHHHHHHHHHHHHHHHHF#',
'.#HFFHHHFFFFFFFFFF#.',
'..################..'];
const bat=[
'.....##...........##.....',
'...##p#...........#p##...',
'..#ppP#..#.....#..#Ppp#..',
'.#pPPPi##P#...#P##iPPPp#.',
'.#pPIii#iP#####Pi#iiIPp#.',
'#pPIIPP#iPPpppPPi#PPIIPp#',
'#PPIIPi#iPPPPPPPi#iPIIPP#',
'#PiIIii#I#######I#iiIIiP#',
'#iI##Ii##Rr###rR##iI##Ii#',
'#i#..#I##rr###rr##I#..#i#',
'##....##iIwsIswIi##....##',
'........#iIIIIii#........',
'.........##iii##.........',
'...........###...........'];
const skull=[
'...########...',
'..#wwwwsssa#..',
'.#wwwssssssa#.',
'#wwsssssssss##',
'#wsssssssssaa#',
'#ssssssssssaa#',
'#ss####ss####a#',
'#sa#rr#sa#rr#a#',
'.#a####aa####a#',
'..#aasabbasa##',
'...#ssaasaas#.',
'...#sa#sa#sa#.',
'....########..'];
const bones=[
'....#aa#s#aa#....',
'..##b##asa##b##..',
'.#sa#ss#a#ss#as#.',
'.#a##aa#a#aa##a#.',
'.#s##ss#a#ss##s#.',
'.#a##aa#a#aa##a#.',
'#ab#.###a###.#ba#',
'#sa#.#otgot#.#as#',
'.##.#aa###aa#.##.',
'....#s#...#s#....',
'....#a#...#a#....',
'...#ss#...#ss#...',
'...####...####...'];
function monster(type,x,y,t,flip){
  ctx.save();ctx.translate(x,y);if(flip)ctx.scale(-1,1);
  if(type==='slime'){
    ctx.scale(1.09,1+Math.round(Math.sin(t*4))*.07);
    sprite(slime,-10,-14,{...colors,l:'#c5ff91',j:'#82ed5b',h:'#40c952',H:'#239952',F:'#125051'});
  }else if(type==='bat'){
    ctx.translate(0,Math.round(Math.sin(t*4)*1.5));
    let wing=Math.round(Math.sin(t*10)*2);
    bat.forEach((row,j)=>{
      for(let i=0;i<row.length;i++){
        const c=colors[row[i]];
        if(c)box(i-12,j-20+wing*Math.max(0,Math.abs(i-12)-4)/4,1,1,c)
      }
    });
  }else{
    if(type==='warden'){
      ctx.scale(1.4,1.4);
      box(-9,-12,18,10,colors.v);
      box(-8,-20,16,10,colors.u);
      sprite(['#y#....#y#....#y#','#gy#..#gyg#..#yg#','.#y###ggggg###yg#','..#yyyyyRyyyyyg#..','..#oggggrggggo#..'], -8,-27);
    }
    sprite(bones,-8,-13);
    sprite(skull,-7,-23+Math.round(Math.sin(t*3)*.6));
    ctx.save();ctx.translate(-7,-6);ctx.scale(-.66,.66);sprite(blade,-4,-12);ctx.restore();
    if(type==='warden')sprite(guard,2,-13);
  }
  ctx.restore();
}
function loot(type,x,y,t){
  if(type==='chest'){
    sprite(['..################..','.#gyyygyyyyyygyyyg#.','#ygRRrgorrrrogRRrgy#','#ygroogoogggogorrgy#','#ggtoogoooooogootgg#','#ggtttgoooooottttgg#','#yyyyyyyggggyyyyyyy#','#oooooogyyyygoooooo#','#mtttttgy##ygtttttm#','#ygoooogy##ygoooogy#','#ggtoooggyyggtootgg#','#ggtttttmmmmtttttgg#','#ogoooooooooooooogo#','#gggggggggggggggggg#','####################'],-10+x,y-15);
  }
  if(type==='key'){
    glow(x,y-9,26,'#ffb10055');sprite(keyArt,x-8,y-18+Math.round(Math.sin(t*3)*1.5))
  }
  if(type==='potion')sprite(potion,x-7,y-15);
  if(type==='gold'){
    for(let [dx,dy] of [[-6,-3],[1,-6],[-2,-1],[5,-1]]){
      box(x+dx-3,y+dy-2,7,4,ink);box(x+dx-2,y+dy-2,5,3,colors.o);box(x+dx-2,y+dy-2,5,2,colors.y);box(x+dx-1,y+dy-2,2,1,colors.l)
    }
  }
  if(type!=='potion'){
    const size=Math.round(2*Math.sin(4*t+x));
    if(size>0){
      const px=x+5,py=y-(type==='gold'?9:17);
      box(px-size,py,2*size+1,1,'#fff9bf');box(px,py-size,1,2*size+1,'white');
    }
  }
}

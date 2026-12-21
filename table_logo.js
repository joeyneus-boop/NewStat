// ---- logo made of tiles
const lg=document.getElementById("logo"),lx=lg.getContext("2d");lg.width=3420;lg.height=1400;
const og=document.createElement("canvas");og.width=171;og.height=70;const ox=og.getContext("2d");
ox.fillStyle="#fff";ox.beginPath();ox.roundRect(4,7,56,56,12);ox.fill();ox.globalCompositeOperation="destination-out";ox.fillRect(17,38,7,13);ox.fillRect(30,22,7,29);ox.fillRect(43,31,7,20);ox.globalCompositeOperation="source-over";
const ICON=ox.getImageData(0,0,171,70);const og2=document.createElement("canvas");og2.width=171;og2.height=70;const o2=og2.getContext("2d");o2.fillStyle="#fff";o2.font="900 40px Inter,Arial";const mw=o2.measureText("NEW-STAT").width;o2.font=`900 ${Math.floor(40*98/mw)}px Inter,Arial`;o2.textBaseline="middle";o2.fillText("NEW-STAT",68,38);const TXT=o2.getImageData(0,0,171,70);
let seed=7;const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647};
const chips=[];for(let y=0;y<70;y++)for(let x=0;x<171;x++){const i=(y*171+x)*4;const ic=ICON.data[i+3]>128,tx=TXT.data[i+3]>128;if(!ic&&!tx)continue;const l=rnd();chips.push({x:x*20,y:y*20,c:ic?`hsl(22 100% ${52+l*14}%)`:`hsl(${214+l*12} 40% ${78+l*18}%)`,sx:(rnd()-.5)*5200,sy:(rnd()-.2)*6000,d:rnd()*1.2})}
let logoDone=-1;
function drawLogo(t){const k=t>2.6?1:0;if(k&&logoDone===1)return;logoDone=k;lx.clearRect(0,0,3420,1400);for(const c of chips){const p=k?1:E((t-0.1-c.d)/1.3);if(p<=0)continue;lx.globalAlpha=Math.min(1,p*1.6);lx.fillStyle=c.c;const x=c.x+(1-p)*c.sx,y=c.y+(1-p)*c.sy;lx.beginPath();lx.roundRect(x+2,y+2,16,16,4);lx.fill()}lx.globalAlpha=1}

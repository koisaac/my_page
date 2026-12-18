// Draw a family of offset curves with two moving peaks.
const ctx=document.querySelector('canvas').getContext('2d');
ctx.lineWidth=2.4;
for(let j=0;j<76;j++){
 const t=j/75;
 ctx.beginPath();
 for(let i=0;i<=300;i++){
  const u=i/300,x=42+u*942+t*164;
  const peak=(c,w)=>Math.exp(-(((u-c)/w)**2));
  const y=470+285*t-110*u-324*peak(.66-.33*t,.155)*(.81+.19*Math.sin(t*6))-143*peak(.23+.59*t,.16)+25*Math.sin(9*u+t*7);
  ctx.lineTo(x,y);
 }
 ctx.strokeStyle='#fa5016';ctx.stroke();
}
ctx.strokeStyle='#292925';
for(const x of [24,1176])for(const y of [36,770]){
 ctx.beginPath();ctx.moveTo(x-12,y);ctx.lineTo(x+12,y);ctx.moveTo(x,y-12);ctx.lineTo(x,y+12);ctx.stroke();
}

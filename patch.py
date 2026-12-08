from pathlib import Path
import sys
def replace(source, old, new):
    assert source.count(old) == 1, (old, source.count(old))
    return source.replace(old, new)

src = Path(sys.argv[1]) / 'assets'
out = Path(sys.argv[2]) / 'assets'
out.mkdir(parents=True, exist_ok=True)
entry = src / 'index-Cg_oghAg.js'
scene = src / 'scene-BaFkoqbC.js'
text = entry.read_text()
text = replace(text, ',s.jsxs("button",{onClick:lt,"aria-pressed":k,"data-camera":q,children:[s.jsx(R1,{size:20}),s.jsx("span",{children:"手势控制"})]})', '')
text = replace(text, 'k&&s.jsx(vg,{currentHand:Et,onStatus:F}),', '')
text = replace(text, '悬停或轻点相框可翻转拉近。用拇指和食指捏合可抓住照片，分开手指可放回。', '树长成后会按相册顺序循环展示照片。悬停或轻点相框也可拉近查看。')
text = replace(text, ',s.jsxs("p",{children:[s.jsx(R1,{size:19}),s.jsxs("span",{children:[s.jsx("strong",{children:"手势控制"}),"开启摄像头后，用食指移动光标，张开手掌或捏合绽放星光。"]})]})', '')
(out / entry.name).write_text(text)

text = scene.read_text()
text = replace(text, 'function ag(i,t){', '''
function applyOpeningGrowth(root, elapsed, reducedMotion) {
  const progress = reducedMotion ? 1 : Math.min(1, elapsed / 4.4);
  const height = yn.smoothstep(progress, 0, 1);
  const width = yn.smoothstep(progress, .08, .94);
  const scaleY = .06 + .94 * height;
  root.scale.set(.16 + .84 * width, scaleY, .16 + .84 * width);
  root.position.y = dn * (1 - scaleY);
  root.updateMatrixWorld(true);
  return yn.smoothstep(progress, .66, 1);
}
function ag(i,t){''')
text = replace(text, 'burstWidth:T,floating:R,audio:A,pixels:C,spin:L})', 'burstWidth:T,floating:R,audio:A,pixels:C,spin:L,openingStar=1})')
text = replace(text, 'd.group.scale.setScalar(1+A*.19),d.lamp.intensity=3+A*12', 'd.group.scale.setScalar(Math.max(.001,openingStar)*(1+A*.19)),d.lamp.intensity=(3+A*12)*openingStar')
text = replace(text, 'const Ut=new ResizeObserver(Kt);', 'let openingTime=0;const Ut=new ResizeObserver(Kt);')
text = replace(text, 'k=y,V+=X,f.update();const et=', 'k=y,V+=X,f.update();if(!document.querySelector(".intro"))openingTime+=X;const openingStar=applyOpeningGrowth(g.root,openingTime,o);const et=')
text = replace(text, 'audio:Z,pixels:$,spin:l}', 'audio:Z,pixels:$,spin:l,openingStar}')
text = replace(text, 'Qs=0,pinchId=null;function z(G){', '''
Qs=0,pinchId=null;
let orderedPhotos=[], slideshowTime=0;
function slideshowPhoto(delta, paused, elapsed) {
  if (paused || elapsed < 4.85 || !orderedPhotos.length) return null;
  const slot = Math.floor(slideshowTime / 5.6);
  const id = slideshowTime % 5.6 < 4.65 ? orderedPhotos[slot % orderedPhotos.length] : null;
  slideshowTime = (slideshowTime + delta) % (orderedPhotos.length * 5.6);
  return id;
}
function z(G){
  const nextOrder=G.map(photo=>photo.id);
  if (nextOrder.length!==orderedPhotos.length || nextOrder.some((id,index)=>id!==orderedPhotos[index])) {
    orderedPhotos=nextOrder;
    slideshowTime=0;
  }
''')
text = replace(text, 'function J(G,Z,$,st,Tt){', 'function J(G,Z,$,st,Tt,openingTime){')
text = replace(text, 'm.frame(u,ot,V,X,g.root.rotation.y)', 'm.frame(u,ot,V,X,g.root.rotation.y,openingTime)')
text = replace(text, 'const ht=pinchId||A||R||T;', 'const automaticPhoto=slideshowPhoto(st,document.hidden||!!document.querySelector("dialog[open], .intro"),openingTime);const ht=pinchId||A||R||T||automaticPhoto;')
(out / scene.name).write_text(text)

# The growth and dressing phases stay separate from the scene's normal scale.
start = text.index('function applyOpeningGrowth(')
end = text.index('function ag(i,t){', start)
text = text[:start] + '''function revealDecoration(group, amount) {
  const seen = new Set();
  group.traverse(object => {
    if (!object.material) return;
    for (const material of [].concat(object.material)) {
      if (seen.has(material)) continue;
      seen.add(material);
      const previous = material.onBeforeCompile;
      material.onBeforeCompile = function(shader, renderer) {
        previous.call(this, shader, renderer);
        shader.uniforms.decorationAmount = amount;
        const gate = `
            if (decorationAmount < 1.0) {
              float grain = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));
              if (grain > decorationAmount) discard;
            }
        `;
        const clipping = "#include <clipping_planes_fragment>";
        const fragment = shader.fragmentShader;
        shader.fragmentShader = "uniform float decorationAmount;\\n" +
          (fragment.includes(clipping)
            ? fragment.replace(clipping, clipping + gate)
            : fragment.replace(/void main\\s*\\(\\s*\\)\\s*\\{/, main => main + gate));
      };
      material.customProgramCacheKey = () => "desktop-decoration-" + previous.toString();
    }
  });
}
''' + text[end:]
text = replace(text, 'const openingStar=applyOpeningGrowth(g.root,openingTime,o);', 'const openingStage=o?10:openingTime;')
text = replace(text, 'spin:l,openingStar}', 'spin:l,openingStage}')
text = replace(text, 'spin:L,openingStar=1}', 'spin:L,openingStage=10}')
text = replace(text, 'n.add(u.group,d.group,f.baubles,f.boxes),e.add(n);let x,g;',
'''n.add(u.group,d.group,f.baubles,f.boxes),e.add(n);
const lightReveal={value:0}, ballReveal={value:0}, giftReveal={value:0}, particleReveal={value:0};
revealDecoration(u.group,lightReveal);
revealDecoration(f.baubles,ballReveal);
revealDecoration(f.boxes,giftReveal);
let x,g;''')
text = replace(text, 'x=yo(Xx(p.particles,p)),e.add(x)', 'x=yo(Xx(p.particles,p)),revealDecoration(x,particleReveal),e.add(x)')
text = replace(text, 'L!==!1&&R<.05&&(e.rotation.y+=E*.12),n.visible=R<.98;', '''
const growth=yn.smoothstep(openingStage,0,3.8);
const treeHeight=.03+.97*growth;
h.scale.y=treeHeight;
h.position.y=dn+.68*treeHeight;
c.scale.y=treeHeight;
c.position.y=dn*(1-treeHeight);
const branchWidth=.18+.82*yn.smoothstep(openingStage,.35,3.8);
lightReveal.value=yn.smoothstep(openingStage,4.0,5.55);
ballReveal.value=yn.smoothstep(openingStage,4.55,6.0);
giftReveal.value=yn.smoothstep(openingStage,4.9,6.35);
particleReveal.value=yn.smoothstep(openingStage,5.45,7.2);
const openingStar=yn.smoothstep(openingStage,6.45,7.5);
u.group.visible=lightReveal.value>0;
f.baubles.visible=ballReveal.value>0;
f.boxes.visible=giftReveal.value>0;
x.visible=particleReveal.value>0;
d.group.visible=openingStar>0;
L!==!1&&R<.05&&(e.rotation.y+=E*.12),n.visible=R<.98;''')
text = replace(text, 'c.scale.set(v,1,v)', 'c.scale.set(v*branchWidth,treeHeight,v*branchWidth)')
text = replace(text, 'elapsed < 4.85', 'elapsed < 8')
text = replace(text, 'g.root.rotation.y,openingTime)', 'g.root.rotation.y,openingTime,openingStage)')
text = replace(text, 'function J(G,Z,$,st,Tt,openingTime){', 'function J(G,Z,$,st,Tt,openingTime,openingStage){')
text = replace(text, 'for(const Pt of n.values()){const Kt=Pt.id===C,isOrb=Pt.mode===1;', '''
let medalOrder=0;
for(const Pt of n.values()){
const delay=Math.min(1,medalOrder++*.12);
const arrival=yn.smoothstep(openingStage,5.45+delay,6.65+delay);
Pt.group.visible=arrival>0;
const Kt=Pt.id===C,isOrb=Pt.mode===1;''')
text = replace(text, 'l.copy(Pt.home),i||', 'l.copy(Pt.home),l.y+=.65*(1-arrival),i||')
text = replace(text, 'Kt?(Pt.id===pinchId?1.2:1.3):.87,5.6,st)', '(Kt?(Pt.id===pinchId?1.2:1.3):.87)*(.15+.85*arrival),5.6,st)')
(out / scene.name).write_text(text)

# The slideshow owns the photo position, including the interval for returning to the tree.
text = replace(text, 'if (paused || elapsed < 8 || !orderedPhotos.length) return null;',
               'if (paused || elapsed < 8 || !orderedPhotos.length) return undefined;')
text = replace(text, 'const ht=pinchId||A||R||T||automaticPhoto;',
               'const ht=automaticPhoto===undefined ? (pinchId||A||R||T) : automaticPhoto;')
(out / scene.name).write_text(text)

text = (out / entry.name).read_text()
text = replace(text, '):x}),s.jsxs("div",{className:"hero-actions"',
'''):x}),s.jsxs("p",{className:"hero-letter",children:[
  s.jsx("span",{children:"愿你在忙碌的日子里，也有小小的欢喜。"}),
  s.jsx("span",{children:"愿每一个想念的人，都离你近一些。"}),
  s.jsx("span",{children:"愿冬夜有灯，回家有你。"})
]}),s.jsxs("div",{className:"hero-actions"''')
(out / entry.name).write_text(text)
css = src / 'index-auIkoduB.css'
(out / css.name).write_text(css.read_text() + """
/* The letter shares the left-side safe area with the existing greeting. */
.hero-wish, .hero-letter {
  font-family: "Kaiti SC", STKaiti, KaiTi, "Songti SC", "Noto Serif CJK SC", serif;
  font-weight: 400;
}
.hero-letter {
  max-width: min(36vw, 340px);
  margin: 20px 0 0;
  padding-left: 14px;
  border-left: 1px solid #edc89965;
  color: #f0dfbd;
  font-size: clamp(14px, 1.28vw, 18px);
  line-height: 1.85;
  letter-spacing: .055em;
  text-shadow: 0 2px 12px #020a15, 0 0 6px #061322;
}
.hero-letter span { display: block; }
@media (max-width: 760px) {
  .hero-letter {
    max-width: min(68vw, 290px);
    margin-top: 9px;
    padding-left: 8px;
    font-size: 12px;
    line-height: 1.55;
  }
  .hero-letter span:not(:last-child) { display: none; }
}
""")

text = (out / scene.name).read_text()
start = text.index('function slideshowPhoto')
end = text.index('function z(G)',start)
text = text[:start] + '''function slideshowPhoto(delta, paused, elapsed) {
  if (paused || elapsed < 8 || !orderedPhotos.length) return undefined;
  const arrivalTime = .85;
  const holdTime = 3;
  const returnTime = .95;
  const slotTime = arrivalTime + holdTime + returnTime;
  const photoTime = orderedPhotos.length * slotTime;
  const cycleTime = photoTime + 3.4;
  const time = slideshowTime;
  slideshowTime = (time + delta) % cycleTime;
  if (time >= photoTime) {
    e.dispatchEvent({type:"finale",remaining:cycleTime-time});
    return null;
  }
  const slot = Math.floor(time / slotTime);
  return time % slotTime < arrivalTime + holdTime ? orderedPhotos[slot] : null;
}
''' + text[end:]
text = replace(text, 'm=Qx(o,c);g.root.add(m.root);','''m=Qx(o,c);g.root.add(m.root);
const giftFinale=createGiftFinale(i);
let receivedFinale=false;
m.root.addEventListener("finale",event=>{
  receivedFinale=true;
  giftFinale.show(event.remaining);
});''')
text = replace(text, 'const ft=m.frame(u,ot,V,X,g.root.rotation.y,openingTime,openingStage),Mt=', 'receivedFinale=false;const ft=m.frame(u,ot,V,X,g.root.rotation.y,openingTime,openingStage);if(!receivedFinale)giftFinale.hide();const Mt=')
text = replace(text, 'm.dispose(),x.dispose()', 'giftFinale.dispose(),m.dispose(),x.dispose()')
text = replace(text, 'Pt.flipTime=0),C=ht', 'Pt.flipTime=0),C=ht') if 'Pt.flipTime=0),C=ht' in text else text
text = replace(text, 'C=ht,e.getWorldQuaternion', '''C=ht,e.getWorldQuaternion''') if False else text
text = replace(text, 'const Kt=Pt.id===C,isOrb=Pt.mode===1;', '''const Kt=Pt.id===C,isOrb=Pt.mode===1;
const sweep=Kt&&!i?Math.sin(Math.PI*Pt.flipTime):0;''')
text = replace(text, 'Kt&&(l.copy(c),isOrb||(l.y+=.85));', '''Kt&&(l.copy(c),isOrb||(l.y+=.85),l.y+=sweep*.72,l.x+=sweep*(Pt.index%2===0?.58:-.58));''')
text = replace(text, '(Kt?(Pt.id===pinchId?1.2:1.3):.87)*(.15+.85*arrival)', '(Kt?(Pt.id===pinchId?1.2:1.34)+sweep*.18:.87)*(.15+.85*arrival)')
text = replace(text, 'const tt=yn.smoothstep(Pt.flipTime,0,1);ry=tt<1?tt*jc:0', 'const tt=yn.smoothstep(Pt.flipTime,0,1);ry=(1-tt)*-.85+Math.sin(tt*Math.PI)*.16;rz+=Math.sin(tt*Math.PI)*.17')
text = replace(text, 'function ag(i,t){', '''
function createGiftFinale(mount) {
  const finale=document.createElement("div");
  finale.className="gift-finale";
  finale.hidden=true;
  finale.setAttribute("aria-hidden","true");
  const box=document.createElement("div");
  box.className="finale-box";
  const lid=document.createElement("div");
  lid.className="finale-lid";
  const glow=document.createElement("div");
  glow.className="finale-glow";
  finale.append(glow,box,lid);
  const colors=["#ffe4a5","#fff5db","#ffc573","#e98d83","#c6edda"];
  for(let index=0;index<58;index++){
    const star=document.createElement("i");
    const angle=index*2.399963;
    const radius=65+(index*37)%225;
    star.style.setProperty("--x",Math.cos(angle)*radius+"px");
    star.style.setProperty("--y",Math.sin(angle)*radius-48+"px");
    star.style.setProperty("--fall",Math.sin(angle)*radius+45+"px");
    star.style.setProperty("--delay",(index%8)*18+"ms");
    star.style.setProperty("--spark",colors[index%colors.length]);
    star.style.setProperty("--size",(index%5+3)+"px");
    finale.append(star);
  }
  mount.append(finale);
  return {
    show(remaining){
      if (!finale.hidden) return;
      finale.hidden=false;
      finale.style.setProperty("--offset", Math.max(0,3.4-remaining)+"s");
    },
    hide(){finale.hidden=true;},
    dispose(){finale.remove();}
  };
}
function ag(i,t){''')
(out / scene.name).write_text(text)
with (out / css.name).open('a') as sheet:
    sheet.write("""
.gift-finale {
  position:absolute; z-index:2; left:58%; top:57%; width:0; height:0;
  pointer-events:none; color:#fff4d6;
}
.gift-finale[hidden]{display:none}
.finale-box,.finale-lid,.finale-glow,.gift-finale i{
  position:absolute; animation-fill-mode:both; animation-delay:calc(var(--offset,0s) * -1);
}
.finale-box,.finale-lid{
  left:-50px; width:100px; border-radius:5px;
  background:linear-gradient(90deg,#0003 0 16%,transparent 36%),linear-gradient(90deg,#932e3e 0 43%,#efc583 43% 56%,#b83d49 56% 100%);
  border:1px solid #ffdfa376; box-shadow:0 8px 24px #0709139c,inset 0 0 16px #f5bb6c33;
}
.finale-box{height:68px;top:-19px;animation-name:gift-body;animation-duration:3.4s}
.finale-lid{height:25px;top:-37px;width:112px;left:-56px;animation-name:gift-lid;animation-duration:3.4s}
.finale-lid::before,.finale-lid::after{
  position:absolute;content:"";width:25px;height:14px;top:-15px;border:4px solid #ffd59a;border-radius:70% 85% 0 85%;
}
.finale-lid::before{right:50%;transform:rotate(18deg)}
.finale-lid::after{left:50%;transform:scaleX(-1) rotate(18deg)}
.finale-glow{width:250px;height:250px;left:-125px;top:-140px;border-radius:50%;background:radial-gradient(ellipse,#fff3c9aa,#efb55b22 42%,transparent 71%);animation-name:gift-glow;animation-duration:3.4s}
.gift-finale i{
  width:var(--size);height:var(--size); background:var(--spark);border-radius:1px;
  box-shadow:0 0 9px var(--spark);animation-name:gift-spark;animation-duration:3.22s;
  animation-delay:calc(var(--delay) - var(--offset,0s));
}
@keyframes gift-body{
  0%{opacity:0;transform:translateY(42px) scale(.64)}
  18%,27%{opacity:1;transform:translateY(0) scale(1)}
  33%{transform:scale(1.11,.89)}
  43%,75%{opacity:1;transform:scale(1)}
  100%{opacity:0;transform:translateY(18px) scale(.88)}
}
@keyframes gift-lid{
  0%{opacity:0;transform:translateY(42px) scale(.64)}
  18%,28%{opacity:1;transform:translateY(0) rotate(0)}
  33%{transform:translateY(3px) rotate(-7deg)}
  55%{opacity:1;transform:translate(85px,-103px) rotate(31deg)}
  85%,100%{opacity:0;transform:translate(161px,12px) rotate(92deg)}
}
@keyframes gift-glow{
  0%,26%{opacity:0;transform:scale(.27)}
  39%{opacity:1;transform:scale(1.09)}
  80%,100%{opacity:0;transform:scale(1.8)}
}
@keyframes gift-spark{
  0%,28%{opacity:0;transform:scale(.2)}
  35%{opacity:1}
  58%{opacity:.94;transform:translate(var(--x),var(--y)) rotate(150deg) scale(1)}
  92%,100%{opacity:0;transform:translate(var(--x),var(--fall)) rotate(330deg) scale(.25)}
}
@media(max-width:760px){.gift-finale{left:50%;transform:scale(.65)}}
@media(prefers-reduced-motion:reduce){.gift-finale{display:none}}
""")

text = (out / scene.name).read_text()
text = replace(text, 'ht&&ht!==C&&!i&&(n.get(ht).flipTime=0),C=ht,', '''
if(automaticPhoto && automaticPhoto!==C && !i) e.dispatchEvent({type:"photoArrival"});
ht&&ht!==C&&!i&&(n.get(ht).flipTime=0),C=ht,''')
text = replace(text, 'm.root.addEventListener("finale",event=>{', '''m.root.addEventListener("photoArrival",()=>giftFinale.flash());
m.root.addEventListener("finale",event=>{''')
text = replace(text, '  mount.append(finale);\n  return {', '''  const photoGlint=document.createElement("div");
  photoGlint.className="photo-glint";
  photoGlint.setAttribute("aria-hidden","true");
  mount.append(finale,photoGlint);
  let glintMotion;
  return {
    flash(){
      glintMotion?.cancel();
      glintMotion=photoGlint.animate([
        {opacity:0,transform:"scale(.63) rotate(-9deg)"},
        {opacity:.74,offset:.27},
        {opacity:0,transform:"scale(1.37) rotate(7deg)"}
      ],{duration:940,easing:"ease-out"});
    },''')
text = replace(text, '    dispose(){finale.remove();}', '    dispose(){glintMotion?.cancel();finale.remove();photoGlint.remove();}')
(out / scene.name).write_text(text)
with (out / css.name).open('a') as sheet:
    sheet.write("""
.photo-glint{
  position:absolute;z-index:1;left:calc(58% - 105px);top:calc(48% - 105px);
  pointer-events:none;width:210px;height:210px;opacity:0;
  background:radial-gradient(circle at 24% 26%,#fff3c7 0 2px,transparent 5px),
    radial-gradient(circle at 81% 26%,#ffe3a0 0 1.5px,transparent 4px),
    radial-gradient(circle at 17% 72%,#ffd995 0 1.5px,transparent 4px),
    radial-gradient(circle at 74% 75%,#fff6d6 0 2px,transparent 5px),
    radial-gradient(ellipse,#f2c66b20 25%,transparent 67%);
}
@media(max-width:760px){.photo-glint{left:calc(50% - 105px)}}
""")

text=(out / scene.name).read_text()
text=replace(text,'for(let index=0;index<58;index++){','for(let index=0;index<148;index++){')
text=replace(text,'''    const radius=65+(index*37)%225;
    star.style.setProperty("--x",Math.cos(angle)*radius+"px");
    star.style.setProperty("--y",Math.sin(angle)*radius-48+"px");
    star.style.setProperty("--fall",Math.sin(angle)*radius+45+"px");''','''    const reach=.23+((index*47)%83)/145;
    star.style.setProperty("--x",Math.cos(angle)*reach*100+"vw");
    star.style.setProperty("--y",(Math.sin(angle)*reach*96-10)+"vh");
    star.style.setProperty("--fall",(Math.sin(angle)*reach*96+19)+"vh");''')
text=replace(text,'(index%5+3)+"px"','(index%7+3)+"px"')
(out / scene.name).write_text(text)
with (out / css.name).open('a') as sheet:
    sheet.write("""
.gift-finale {
  position:fixed;z-index:8;inset:0;width:auto;height:auto;transform:none;
  overflow:hidden;isolation:isolate;
  --box-width:clamp(165px,26vmin,320px);
  --box-height:calc(var(--box-width)*.66);
}
.gift-finale::before{
  content:"";position:absolute;inset:0;pointer-events:none;
  background:radial-gradient(ellipse at 50% 52%,#25162c48,#050a16d6 91%);
  animation:gift-backdrop 3.4s both;
  animation-delay:calc(var(--offset,0s) * -1);
}
.finale-box,.finale-lid{left:50%;translate:-50% 0;width:var(--box-width);z-index:1}
.finale-box{top:53%;height:var(--box-height)}
.finale-lid{top:calc(53% - var(--box-width)*.21);height:calc(var(--box-width)*.25);width:calc(var(--box-width)*1.12)}
.finale-lid::before,.finale-lid::after{width:23%;height:calc(var(--box-width)*.13);top:calc(var(--box-width)*-.13);border-width:clamp(4px,.65vmin,8px)}
.finale-glow{
  left:50%;top:50%;translate:-50% -50%;
  width:100vw;height:100vh;max-width:none;border-radius:0;
  background:radial-gradient(ellipse,#fff0bcbd 0%,#ffce713b 31%,#db8c3219 57%,transparent 76%);
}
.gift-finale i{left:50%;top:51%;z-index:2}
.gift-finale i:nth-of-type(4n){border-radius:50%}
.gift-finale i:nth-of-type(5n){clip-path:polygon(50% 0,62% 36%,100% 50%,62% 64%,50% 100%,38% 64%,0 50%,38% 36%)}
@keyframes gift-backdrop{
  0%,100%{opacity:0}
  18%,65%{opacity:.8}
}
@keyframes gift-lid{
  0%{opacity:0;transform:translateY(8vh) scale(.62)}
  18%,28%{opacity:1;transform:translateY(0) rotate(0)}
  33%{transform:translateY(4px) rotate(-6deg)}
  54%{opacity:1;transform:translate(15vw,-25vh) rotate(38deg)}
  87%,100%{opacity:0;transform:translate(34vw,3vh) rotate(112deg)}
}
@keyframes gift-glow{
  0%,27%{opacity:0;transform:scale(.12)}
  41%{opacity:.94;transform:scale(1.12)}
  90%,100%{opacity:0;transform:scale(1.52)}
}
""")

text=(out / scene.name).read_text()
text=replace(text,'const cycleTime = photoTime + 3.4;', 'const cycleTime = photoTime + giftFinaleDuration;')
text=replace(text, 'function createGiftFinale(mount) {', 'const giftFinaleDuration=5.6;\nfunction createGiftFinale(mount) {')
text=replace(text, '  const photoGlint=document.createElement("div");', '''
  const wish=document.createElement("p");
  wish.className="finale-wish";
  for(const line of ["愿今夜的星光","落在你身旁"]){
    const phrase=document.createElement("span");
    phrase.textContent=line;
    wish.append(phrase);
  }
  finale.append(wish);
  const photoGlint=document.createElement("div");''')
text=replace(text, 'Math.max(0,3.4-remaining)', 'Math.max(0,giftFinaleDuration-remaining)')
(out / scene.name).write_text(text)
with (out / css.name).open('a') as sheet:
    sheet.write("""
.gift-finale::before{animation-duration:5.6s}
.finale-wish{
  position:absolute;z-index:4;left:50%;top:33%;width:max-content;max-width:90vw;
  margin:0;transform:translate(-50%,-50%);text-align:center;
  color:#fff1d3;font:400 clamp(30px,6.3vmin,76px)/1.18 "Kaiti SC",STKaiti,KaiTi,"Songti SC",serif;
  letter-spacing:.12em;text-shadow:0 3px 13px #16121e,0 0 28px #ffbe71b0;
}
.finale-wish span{
  display:block;animation:gift-wish 5.6s both;
  animation-delay:calc(var(--offset,0s) * -1);
}
.finale-wish span+span{margin-top:.17em;color:#f8d8a0;animation-name:gift-wish-second}
@keyframes gift-wish{
  0%,29%{opacity:0;transform:translateY(12px)}
  45%,86%{opacity:1;transform:translateY(0)}
  100%{opacity:0;transform:translateY(-5px)}
}
@keyframes gift-wish-second{
  0%,35%{opacity:0;transform:translateY(10px)}
  51%,86%{opacity:1;transform:translateY(0)}
  100%{opacity:0;transform:translateY(-5px)}
}
""")

# Import starts empty. Keep the local blessing editor and remove the online sharing panel.
text = (out / entry.name).read_text()
text = replace(text, '[_t]=Y.useState(lg)', '[_t]=Y.useState(()=>[])')
start = text.index(',s.jsxs("section",{className:"panel-section",children:[s.jsx("h3",{children:"分享给朋友"})')
end = text.index(']})}function Rg(',start)
text = text[:start] + text[end:]
text = replace(text, 'const nt=new URLSearchParams(location.search).get("gift");if(!nt)return;', 'const nt=null;if(!nt)return;')
(out / entry.name).write_text(text)

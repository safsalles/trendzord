// Mapa de bolas, usado pelas duas páginas. A página define I, D, UN, ITEM, GR, M, nf, ab, NO, al, tot, pt, vl, e, emAlta(), acha(), dados(), lista() e tudo().
const RG=document.createElement("b");RG.id="regua";document.body.append(RG);
let LARG={};const larg=w=>LARG[w]??=(RG.textContent=w,RG.offsetWidth/100);
// divide o nome em linhas e acha a maior letra que cabe no círculo; se ficar miúda demais, corta o fim do nome
function cabe(n,R,num){let P=n.replace(/ x /," x\u00a0").split(" "),m;for(let corte=P.length;corte>0;corte--){const p=P.slice(0,corte);if(corte<P.length)p[corte-1]=p[corte-1].replace(/[^\p{L}\p{N}]+$/u,"")+"…";m=null;
  for(let k=1;k<=Math.min(p.length,4);k++){const ls=[],alvo=p.join(" ").length/k;for(const w of p){if(ls.length&&((ls.at(-1)+" "+w).length<=alvo*1.25||ls.length==k))ls[ls.length-1]+=" "+w;else ls.push(w)}
   const f=Math.min(R*1.78/Math.hypot(Math.max(...ls.map(larg)),ls.length+(num?.98:0)),R*.62);if(!m||f>m.f)m={f,ls}}
  m.cortou=corte<P.length;if(m.f>=12||(corte<3&&m.f>=9.5))break}return m}
// encaixa círculos sem sobrepor: cada um vai para a posição livre de menor custo, encostado nos já colocados
function encaixa(C,gap,custo){const P=[];for(const c of C){if(!P.length){P.push({...c,x:0,y:0});continue}let m=null;
 const testa=(x,y)=>{if(P.every(p=>Math.hypot(p.x-x,p.y-y)>=p.r+c.r+gap-.01)){const v=custo(x,y,c.r);if(!m||v<m.v)m={v,x,y}}};
 for(const p of P){for(let a=0;a<24;a++){const R=p.r+c.r+gap,t=a*Math.PI/12;testa(p.x+R*Math.cos(t),p.y+R*Math.sin(t))}
  for(const q of P){if(p===q)continue;const A=p.r+c.r+gap,B=q.r+c.r+gap,dx=q.x-p.x,dy=q.y-p.y,d=Math.hypot(dx,dy);if(d>A+B||!d)continue;const u=(A*A-B*B+d*d)/(2*d),h2=A*A-u*u;if(h2<0)continue;const h=Math.sqrt(h2);for(const s of[-1,1])testa(p.x+(u*dx+s*h*dy)/d,p.y+(u*dy-s*h*dx)/d)}}
 P.push({...c,x:m.x,y:m.y})}return P}
const nos={};
// com um grupo aberto, o mapa se divide: cada subtema vira um bloco, no seu tom
const subs=g=>I.subs[g]||[],temSub=g=>new Set(D.filter(d=>d.g==g).map(d=>d.sb)).size>1;let gr="",su="",CT={},NV=0;
// um subtema que tem partes (Vasco: elenco, técnicos, ex-jogadores) também se divide quando é aberto
let pa="";const partes=()=>I.blocos?.[su]||null,chave=d=>partes()?d.i[su]:d.sb,CI=g=>GR.length>4?[0,4,1,2,3][GR.indexOf(g)]:GR.indexOf(g);
const tom=s=>{const B=partes();return`var(--c${CI(gr)}-${B?Math.max(B.indexOf(s),0):/outr[oa]s/i.test(s)||!subs(gr).includes(s)?7:subs(gr).indexOf(s)})`},cor=d=>gr&&(partes()||temSub(gr))?tom(chave(d)):`var(--c${CI(d.g)})`;
const divide=()=>gr&&(partes()?!pa:!su)&&new Set(NO.map(chave)).size>1;
// quem vai para o mapa: os n mais fortes; com um grupo aberto entra bem mais gente, e o mapa cresce para baixo
function escolhe(V,n,T=V){CT={};T.forEach(d=>CT[chave(d)]=(CT[chave(d)]||0)+1);if(gr&&!su&&I.blocos)for(const s of subs(gr))if(I.blocos[s])CT[s]=doSubtema(s).length;const mob=innerWidth<700;if(!gr)return V.slice(0,n);if((partes()?pa:su)||new Set(V.map(chave)).size<2)return V.slice(0,mob?30:60);const c={},k=mob?14:30;return V.filter(d=>(c[chave(d)]=(c[chave(d)]||0)+1)<=k)}
const mede=P=>{const l=Math.min(...P.map(p=>p.x-p.r)),t=Math.min(...P.map(p=>p.y-p.r));return{P,l,t,w:Math.max(...P.map(p=>p.x+p.r))-l,h:Math.max(...P.map(p=>p.y+p.r))-t}};
// nome (e número, se couber) de uma bola de raio R; null se ficaria ilegível
function rotulo(d,R){let num=R>30,c=R<16?null:cabe(d.c,R*.93,num);if(c&&num&&(c.f<15||c.cortou)){num=false;c=cabe(d.c,R*.93,num)} // o nome vale mais que o número, que está na lista
 return c&&c.f>=9.5?{...c,num}:null}
// maior escala que cabe; a área da bola é sempre proporcional ao valor
function escala(a,b,cabe){let m=cabe(b);if(m.ok)return m;let r=null;for(let i=0;i<9;i++){const k=(a+b)/2,t=cabe(k);if(t.ok){a=k;r=t}else b=k}return r||cabe(a)}
function junto(W,mob,mx){const H=gr?(mob?900:980):mob?560:680;let m=escala(8/mx,(mob?115:225)/mx,k=>{const m=mede(encaixa(NO.map(d=>({d,r:Math.sqrt(tot(d))*k})),4,(x,y,r)=>Math.hypot(x/W,y/H)+Math.max((Math.abs(x)+r)/W,(Math.abs(y)+r)/H)*.35));m.ok=m.w<=W&&m.h<=H;return m});
 if(gr)m=mede(m.P.filter((p,i)=>!i||rotulo(p.d,p.r))); // com um tema aberto, bola sem espaço para o nome fica só na lista
 return{h:m.h,T:[],P:m.P.map(p=>({...p,x:p.x-m.l+(W-m.w)/2,y:p.y-m.t}))}}
function porSub(W,mob,mx){const G={};NO.forEach(d=>(G[chave(d)]??=[]).push(d));const H=mob?2300:1500,gx=mob?18:44,gy=mob?26:34,TH=56,rm=mob?21:23;
 return escala(8/mx,(mob?110:225)/mx,k=>{
  // bola pequena demais para ter nome fica só na lista, mas todo subtema mostra ao menos uma
  const B=Object.entries(G).map(([s,L])=>{const c=mede(encaixa(L.map(d=>({d,r:Math.sqrt(tot(d))*k})).filter((p,i)=>!i||p.r>=rm&&rotulo(p.d,p.r)),4,(x,y)=>Math.hypot(x/1.35,y)));return{s,c,w:Math.max(c.w,larg(s)*25*1.2,90),h:c.h+TH}}).sort((a,b)=>b.h*b.w-a.h*a.w),R=[];
  for(const b of B){let m=null;for(const x of[0,...R.map(r=>r.x+r.w+gx)])for(const y of[0,...R.map(r=>r.y+r.h+gy)])if(x+b.w<=W&&R.every(r=>x>=r.x+r.w+gx-.1||x+b.w+gx-.1<=r.x||y>=r.y+r.h+gy-.1||y+b.h+gy-.1<=r.y)){const v=Math.max(y+b.h,...R.map(r=>r.y+r.h))*4+y+x*.2;if(!m||v<m.v)m={v,x,y}}
   if(!m)return{ok:false,P:[],T:[],h:0};R.push({...b,x:m.x,y:m.y})}
  const h=Math.max(...R.map(r=>r.y+r.h)),y0=10;
  return{ok:h<=H,h:h+y0,T:R.map(r=>({s:r.s,x:r.x,y:r.y+y0})),P:R.flatMap(r=>r.c.P.map(p=>({...p,x:p.x-r.c.l+r.x,y:p.y-r.c.t+r.y+TH+y0})))}})}
function mapa(){const W=M.clientWidth,mob=W<640,vi=new Set;M.querySelectorAll(".sb").forEach(x=>x.remove());NV=0;if(!NO.length){for(const i in nos){nos[i].remove();delete nos[i]}M.style.height="0";return}
 const m=(divide()?porSub:junto)(W,mob,Math.sqrt(Math.max(...NO.map(tot))));NV=m.P.length;
 for(const t of m.T){const n=Object.assign(document.createElement("button"),{className:"sb",innerHTML:`<b style="color:${tom(t.s)}">${e(t.s)}</b><span>${nf(CT[t.s])} ${CT[t.s]==1?ITEM[0]:ITEM[1]}</span>`});n.dataset[partes()?"a":"s"]=t.s;n.style.transform=`translate(${t.x.toFixed(1)}px,${t.y.toFixed(1)}px)`;M.append(n)}
 M.style.height=m.h+"px";
 for(const p of m.P){const d=p.d,i=D.indexOf(d),id="b"+i,novo=!nos[id],n=nos[id]??=Object.assign(document.createElement("button"),{className:"b"}),R=p.r,T=vl(d),yt=d.u&&emAlta();vi.add(id);
  if(novo){n.dataset.i=i;n.style.transition="none";M.append(n)}
  n.style.width=n.style.height=2*R+"px";n.style.background=cor(d);n.style.transform=`translate(${(p.x-R).toFixed(1)}px,${(p.y-R).toFixed(1)}px)`;if(novo){n.offsetWidth;n.style.transition=""}
  const c=rotulo(d,R);
  n.innerHTML=c?`<b style="font-size:${c.f.toFixed(1)}px">${c.ls.map(e).join("<br>")}${c.num?`<small>${yt?"▶ ":""}${T}</small>`:""}</b>`:"";
  n.title=d.n;n.setAttribute("aria-label",`${d.n}, ${T} ${UN}${yt?", também em alta no YouTube":""}`);n.setAttribute("aria-expanded",ab==i)}
 for(const i in nos)if(!vi.has(i)){nos[i].remove();delete nos[i]}}
function abre(i){ab=i;$("cx")?.remove();document.querySelectorAll(".b").forEach(b=>b.setAttribute("aria-expanded",b.dataset.i==i));if(i==null)return;const d=D[i],n=nos["b"+i],c=document.createElement("div");c.id="cx";c.className="dt";c.setAttribute("role","dialog");c.setAttribute("aria-label",d.n);
 c.innerHTML='<button id="fx" aria-label="Fechar">×</button>'+dados(d);M.append(c);
 const t=new DOMMatrix(n.style.transform),R=n.offsetWidth,W=M.clientWidth;let x=t.e+R+12;if(x+350>W)x=t.e-362;if(x<0)x=Math.max(0,Math.min(W-350,t.e+R/2-175));c.style.left=x+"px";c.style.top=Math.max(0,Math.min(M.clientHeight-c.offsetHeight,t.f+R/2-c.offsetHeight/2))+"px";$("fx").onclick=()=>{abre(null);n.focus()}}
// grupos como botões, com a cor de cada um
const botoes=()=>{const B=pa?partes():null,k=B?"a":"s",S=B?B.filter(s=>D.some(d=>d.i?.[su]==s&&tot(d)>0)):su?subs(gr).filter(s=>D.some(d=>d.g==gr&&d.sb==s)):[];$("sus").hidden=!S.length;$("sus").innerHTML=S.length?`<button data-${k}="">‹ ${B?`Tudo de ${e(su)}`:"Todos os subtemas"}</button>`+S.map(s=>`<button data-${k}="${e(s)}" aria-pressed="${(B?pa:su)==s}"><i style="background:${tom(s)}"></i>${e(s)}</button>`).join(""):"";$("gru").innerHTML=["",...GR].filter(g=>!g||D.some(d=>d.g==g)).map(g=>`<button data-g="${e(g)}" aria-pressed="${gr==g}">${g?`<i style="background:var(--c${CI(g)})"></i>${e(g)}`:"Tudo"}</button>`).join("")};
// abre um subtema direto, pelo menu ou pelo endereço
const doSub=s=>{su=s;pa="";gr=GR.find(g=>subs(g).includes(s))||"";if(!gr)su=""};
const menuSub=()=>{const c={};D.forEach(d=>c[d.sb]=(c[d.sb]||0)+1);for(const s in I.blocos)c[s]=D.filter(d=>d.i?.[s]).length;$("tem").innerHTML='<option value="">Subtemas</option>'+GR.map(g=>`<optgroup label="${e(g)}">${subs(g).filter(s=>c[s]).map(s=>`<option value="${e(s)}">${e(s)} (${c[s]})</option>`).join("")}</optgroup>`).join("");};
// a escolha mais recente manda: se ela e um filtro antigo juntos não dão nada, o antigo é desligado
const limpa=()=>{gr=su=pa="";$("bus").value=""};
const ajusta=()=>{if(!acha().length)$("bus").value=""},troca=()=>{ajusta();tudo()};
document.onclick=v=>{const b=v.target.closest(".b"),l=v.target.closest("[data-l]"),g=v.target.closest("[data-g]"),s=v.target.closest("[data-s]"),a=v.target.closest("[data-a]");if(b)abre(ab==+b.dataset.i?null:+b.dataset.i);else if(!v.target.closest("#cx")&&ab!=null)abre(null);
 if(v.target.closest("#lf")){limpa();tudo();document.querySelector('[data-g=""]')?.focus({preventScroll:true})}
 if(a){pa=a.dataset.a;troca();if(M.getBoundingClientRect().top<0)$("gru").scrollIntoView();(document.querySelector(`#sus [data-a="${pa}"]`)||document.querySelector(`#sus [data-s="${su}"]`))?.focus({preventScroll:true})}
 if(s){su=s.dataset.s;pa="";troca();if(M.getBoundingClientRect().top<0)$("gru").scrollIntoView();(document.querySelector(`#sus [data-s="${su}"]`)||document.querySelector(`[data-g="${gr}"]`))?.focus({preventScroll:true})}
 if(g){if(g.dataset.g){gr=g.dataset.g;su=pa="";troca()}else{limpa();tudo()}document.querySelector(`[data-g="${gr}"]`)?.focus({preventScroll:true})}
 if(l){const i=+l.dataset.l;al=al==i?null:i;lista();document.querySelector(`[data-l="${i}"]`)?.focus({preventScroll:true})}};
document.onkeydown=v=>{if(v.key=="Escape"&&ab!=null){const n=nos["b"+ab];abre(null);n?.focus()}};
const parado=f=>{M.classList.add("ja");f();M.offsetWidth;M.classList.remove("ja")};let lw=innerWidth;onresize=()=>{if(innerWidth!=lw){lw=innerWidth;parado(tudo)}};
// a letra da página pode chegar depois: mede de novo
document.fonts?.addEventListener?.("loadingdone",()=>{LARG={};parado(mapa)});

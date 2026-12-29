// Placas 1080x1440 — node build.js
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const D=[
 {n:'Salar de Uyuni',c:'Bolivia',a:['Diciembre a marzo','El espejo','El agua refleja todo el cielo'],b:['Mayo a octubre','El desierto blanco','Hexágonos de sal hasta el horizonte'],p:'Para la foto espejo: enero y febrero',f:'uyuni'},
 {n:'Kioto',c:'Japón',a:['Fin de marzo a abril','Los cerezos','La ciudad entera en rosa'],b:['Fin de noviembre a diciembre','Los arces','Jardines y templos en rojo'],p:'Los cerezos duran días, el otoño semanas',f:'kioto'},
 {n:'Bariloche',c:'Argentina',a:['Diciembre a marzo','Los lagos','Playas, kayak y senderos'],b:['Julio a septiembre','La nieve','Esquí, chocolate y chimenea'],p:'Para esquiar: julio y agosto',f:'bariloche'},
 {n:'Islandia',c:'Europa',a:['Mayo a julio','El sol de medianoche','Hasta 21 horas de luz'],b:['Septiembre a marzo','Las auroras','Noches largas y cielo verde'],p:'En junio no se ven auroras',f:'islandia'},
 {n:'Nueva York',c:'Estados Unidos',a:['Fin de octubre a noviembre','El otoño','Central Park en dorado'],b:['Enero y febrero','La nieve','Central Park en blanco'],p:'Para ver los colores: principios de noviembre',f:'ny'},
];
const POS=JSON.parse(fs.readFileSync(__dirname+'/pos.json')),COV=JSON.parse(fs.readFileSync(__dirname+'/portada.json'));
const ph=(f,p)=>`<div class="ph ${f}" style="background-image:url(fotos/${f}.jpg);background-position:${p||POS[f]||'50% 50%'}"></div>`;
const css=`${fs.readFileSync(__dirname+'/fonts.css')}
:root{--cream:#fbf7f2;--beige:#f1e7db;--sand:#dcc8b3;--taupe:#857060;--blush:#f6e1e1;--rose:#b8737c;--deep:#9a5a64;--ink:#4a3d38}
*{box-sizing:border-box;margin:0}body{background:#999}
.s{width:1080px;height:1440px;position:relative;overflow:hidden;background:var(--cream);color:var(--ink);font-family:Inter;margin-bottom:20px}
h1,h2,h3,.sf{font-family:'Cormorant Garamond';font-weight:500}em{color:var(--rose);font-style:italic}
.row{position:absolute;left:0;right:0;display:grid;grid-template-columns:1fr 1fr;gap:10px}
.ph{background-size:cover;filter:saturate(.96) brightness(1.03)}
.k{font-size:23px;letter-spacing:.2em;text-transform:uppercase;font-weight:500;color:var(--taupe)}
.top{top:0;height:490px}.bot{bottom:0;height:490px}
.band{position:absolute;left:0;right:0;top:490px;height:460px}
.name{height:150px;text-align:center;padding-top:26px}.name h2{font-size:82px;line-height:76px}.name span{font-size:25px;color:var(--taupe)}
.two{display:grid;grid-template-columns:1fr 1fr;height:310px}
.col{background:var(--beige);text-align:center;padding:42px 16px 0}.col.b{background:var(--blush)}
.col .m{font-size:29px;font-weight:500;color:var(--taupe)}.b .m,.b p{color:var(--deep)!important}
.col h3{font-size:65px;line-height:1.05;margin:12px 0 14px;white-space:nowrap;font-style:italic}.b h3{color:var(--deep)}
.col p{font-size:26px;color:var(--taupe)}
.seal{position:absolute;left:50%;top:950px;transform:translate(-50%,-50%);background:var(--deep);color:#fff;border-radius:99px;padding:18px 46px 20px;font-size:31px;font-weight:500;white-space:nowrap;border:7px solid var(--cream)}
.cov .row{height:715px}
.card{position:absolute;left:90px;right:90px;top:400px;height:640px;background:var(--cream);border-radius:450px 450px 0 0;text-align:center;padding-top:150px}
.card::before{content:"";position:absolute;inset:20px;border:1.5px solid var(--rose);opacity:.5;border-radius:430px 430px 0 0}
.card h1{font-size:126px;line-height:.98;margin:20px 0 26px}.card p{font-size:32px;color:var(--taupe);line-height:1.4}
.fin{background:var(--beige);padding:90px 90px}.fin h1{font-size:104px;line-height:1;margin:18px 0 36px}
.tb{background:var(--cream);border-radius:28px;padding:8px 46px}
.r{padding:21px 0 23px;border-bottom:1.5px solid var(--sand)}.r:last-child{border:0}
.r .sf{font-size:47px;line-height:1.05;font-weight:600;margin-bottom:8px}.r div div{display:grid;grid-template-columns:1fr 1fr;gap:16px;font-size:25px;line-height:1.35;color:var(--taupe)}
.r b{display:block;font-weight:500;color:var(--deep)}
.fin .cta{font-size:50px;text-align:center;margin-top:36px;line-height:1.15}
.nt{position:absolute;left:90px;right:90px;bottom:52px;text-align:center;font-size:21px;color:var(--taupe)}`;
const S=[`<div class="s cov"><div class="row" style="top:0">${ph(...COV[0])}${ph(...COV[1])}</div><div class="row" style="bottom:0">${ph(...COV[2])}${ph(...COV[3])}</div>
<div class="card"><span class="k">Viajes</span><h1>Mismo lugar,<br><em>otra época</em></h1><p>5 destinos que cambian por completo<br>según el mes en que vayas</p></div></div>`];
for(const d of D)S.push(`<div class="s"><div class="row top">${ph(d.f+'_a1')}${ph(d.f+'_b1')}</div>
<div class="band"><div class="name"><h2>${d.n}</h2><span>${d.c}</span></div><div class="two">${['a','b'].map(x=>`<div class="col ${x}"><div class="m">${d[x][0]}</div><h3>${d[x][1]}</h3><p>${d[x][2]}</p></div>`).join('')}</div></div>
<div class="row bot">${ph(d.f+'_a2')}${ph(d.f+'_b2')}</div><div class="seal">${d.p}</div></div>`);
S.push(`<div class="s fin"><span class="k">Tu calendario</span><h1>¿Cuándo <em>irías?</em></h1><div class="tb">${D.map(d=>`<div class="r"><div class="sf">${d.n}</div><div><div>${['a','b'].map(x=>`<span><b>${d[x][1]}</b>${d[x][0]}</span>`).join('')}</div></div></div>`).join('')}</div>
<p class="cta sf"><em>Guardalo para tu próximo viaje</em></p><p class="nt">Fechas habituales: varían cada año según el clima. Confirmalas antes de reservar.</p></div>`);
(async()=>{fs.writeFileSync(__dirname+'/carrusel.html',`<!doctype html><html lang="es"><meta charset="utf-8"><title>Carrusel</title><style>${css}</style>${S.join('\n')}</html>`);
const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1440}});await p.goto('file://'+__dirname+'/carrusel.html');await p.evaluate(()=>document.fonts.ready);
const over=await p.$$eval('.col h3,.col p,.col .m,.seal,.name h2',e=>e.filter(x=>x.scrollWidth>x.clientWidth+1).map(x=>x.innerText));if(over.length)console.log('DESBORDA',over);
for(const [i,e] of (await p.$$('.s')).entries())await e.screenshot({path:path.join(__dirname,'..',`${String(i+1).padStart(2,'0')}.jpg`),type:'jpeg',quality:94});await b.close()})();

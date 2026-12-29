// Genera las placas del carrusel (1080x1440, 3:4) — node build.js
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
// USD por persona por día, promedio, sin vuelos (budgetyourtrip.com, dic 2026)
const D=[
 {a:'Maldivas',b:'Filipinas',sb:'El Nido, Palawan',pa:351,pb:68,f:['maldivas3','maldivas2','filipinas1','filipinas2']},
 {a:'Suiza',b:'Eslovenia',sb:'Lago Bled',pa:343,pb:115,f:['suiza1','suiza2','eslovenia3','eslovenia2']},
 {a:'Costa Amalfitana',b:'Albania',sb:'Riviera albanesa',pa:263,pb:119,f:['positano1','positano2','albania1','albania2']},
 {a:'París',b:'Budapest',sb:'Hungría',pa:283,pb:119,f:['paris1','paris2','budapest1','budapest2']},
 {a:'Aruba',b:'Búzios',sb:'Brasil',pa:369,pb:86,f:['aruba1','aruba2','buzios1','buzios2']},
];
const POS=fs.existsSync(__dirname+'/pos.json')?JSON.parse(fs.readFileSync(__dirname+'/pos.json')):{};
const ph=f=>`<div class="ph" style="background-image:url(fotos/${f}.jpg);background-position:${POS[f]||'50% 50%'}"></div>`;
const pin='<svg class="pin" viewBox="0 0 24 24"><path fill-rule="evenodd" d="M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7zm0 9.6a2.6 2.6 0 1 1 0-5.2 2.6 2.6 0 0 1 0 5.2z"/></svg>';
const pct=d=>Math.round((1-d.pb/d.pa)*100), fmt=n=>String(n).replace(/\B(?=(\d{3})+$)/g,'.');
const css=`${fs.readFileSync(__dirname+'/fonts.css')}
:root{--cream:#fbf7f2;--beige:#f1e7db;--sand:#dcc8b3;--taupe:#857060;--blush:#f6e1e1;--rose:#b8737c;--deep:#9a5a64;--ink:#4a3d38}
*{box-sizing:border-box;margin:0}body{background:#999}
.s{width:1080px;height:1440px;position:relative;overflow:hidden;background:var(--cream);color:var(--ink);font-family:Inter;margin-bottom:20px}
h1,h2,.sf{font-family:'Cormorant Garamond';font-weight:500}em{color:var(--rose);font-style:italic}
.row{position:absolute;left:0;right:0;display:grid;grid-template-columns:1fr 1fr;gap:10px}
.ph{background-size:cover;filter:saturate(.96) brightness(1.03)}
.k{font-size:23px;letter-spacing:.2em;text-transform:uppercase;font-weight:500;color:var(--taupe)}
.top{top:0;height:520px}.bot{bottom:0;height:520px}
.band{position:absolute;left:0;right:0;top:520px;height:400px;background:var(--cream);display:grid;grid-template-columns:1fr 1fr}
.col{padding:44px 20px 0;text-align:center}.col.b{background:var(--blush)}
.col .k{display:block}.col.b .k{color:var(--deep)}
.col h2{font-size:66px;line-height:66px;margin:12px 0 6px;white-space:nowrap}
.col .sub{font-size:25px;color:var(--taupe);height:32px}.col.b .sub{color:var(--deep)}
.pr{margin-top:14px;display:flex;justify-content:center;align-items:baseline;gap:12px}
.pr b{font-family:'Cormorant Garamond';font-weight:600;font-size:106px;line-height:1;font-feature-settings:"lnum"}
.pr i{font-style:normal;font-size:27px;font-weight:500}.b .pr{color:var(--deep)}
.pd{font-size:24px;color:var(--taupe);margin-top:2px}.b .pd{color:var(--deep)}
.seal{position:absolute;left:50%;top:924px;transform:translate(-50%,-50%);background:var(--deep);color:#fff;border-radius:99px;padding:18px 46px 20px;font-size:31px;font-weight:500;white-space:nowrap;border:7px solid var(--cream)}
.pin{width:26px;height:26px;fill:var(--rose);vertical-align:-4px;margin-right:6px}
.cov .row{height:715px}.ph[style*=maldivas3]{filter:brightness(.9) saturate(.85)}.ph[style*=albania2]{filter:brightness(1.15) saturate(.9)}
.card{position:absolute;left:90px;right:90px;top:400px;height:640px;background:var(--cream);border-radius:450px 450px 0 0;text-align:center;padding-top:150px}
.card::before{content:"";position:absolute;inset:20px;border:1.5px solid var(--rose);opacity:.5;border-radius:430px 430px 0 0}
.card h1{font-size:126px;line-height:.98;margin:20px 0 26px}.card p{font-size:32px;color:var(--taupe);line-height:1.4}
.fin{background:var(--beige);padding:96px 90px}.fin h1{font-size:104px;line-height:1;margin:18px 0 40px}
.tb{background:var(--cream);border-radius:28px;padding:10px 46px}
.r{display:grid;grid-template-columns:1fr auto;align-items:center;padding:27px 0;border-bottom:1.5px solid var(--sand)}.r:last-child{border:0}
.r .sf{font-size:49px;line-height:1.05;font-weight:600}.r small{display:block;font-size:25px;color:var(--taupe);margin-top:4px}
.r .n.sf{text-align:right;color:var(--deep);font-size:62px;font-feature-settings:"lnum"}
.fin .cta{font-size:50px;text-align:center;margin-top:44px;line-height:1.15}
.nt{position:absolute;left:90px;right:90px;bottom:58px;text-align:center;font-size:21px;line-height:1.45;color:var(--taupe)}`;
const S=[];
S.push(`<div class="s cov"><div class="row" style="top:0">${ph('portada1')}${ph('portada2')}</div><div class="row" style="bottom:0">${ph('eslovenia1')}${ph('filipinas1')}</div>
<div class="card"><span class="k">Viajes</span><h1>Destino caro<br><em>vs. barato</em></h1><p>5 alternativas más económicas<br>y cuánto sale cada una por día</p></div></div>`);
for(const d of D)S.push(`<div class="s"><div class="row top">${ph(d.f[0])}${ph(d.f[2])}</div>
<div class="band"><div class="col"><span class="k">Si buscás esto</span><h2>${d.a}</h2><div class="sub"></div><div class="pr"><i>USD</i><b>${d.pa}</b></div><div class="pd">por día</div></div>
<div class="col b"><span class="k">Visitá esto</span><h2><em>${d.b}</em></h2><div class="sub">${pin}${d.sb}</div><div class="pr"><i>USD</i><b>${d.pb}</b></div><div class="pd">por día</div></div></div>
<div class="row bot">${ph(d.f[1])}${ph(d.f[3])}</div><div class="seal">${d.b} es ${pct(d)}% más económico</div></div>`);
S.push(`<div class="s fin"><span class="k">En una semana</span><h1>Lo que <em>ahorrás</em></h1><div class="tb">${[...D].sort((x,y)=>(y.pa-y.pb)-(x.pa-x.pb)).map(d=>`<div class="r"><div><div class="sf">${d.b}</div><small>en vez de ${d.a}</small></div><div class="n sf">USD ${fmt((d.pa-d.pb)*7)}</div></div>`).join('')}</div>
<p class="cta sf">¿Cuál elegís?<br><em>Guardalo para tu próximo viaje</em></p>
<p class="nt">Gasto promedio por persona, sin vuelos: alojamiento, comida, transporte y paseos.<br>Fuente: Budget Your Trip, diciembre 2026. Valores aproximados;<br>Filipinas, Eslovenia y Albania: promedio de todo el país.</p></div>`);
(async()=>{
 fs.writeFileSync(__dirname+'/carrusel.html',`<!doctype html><html lang="es"><meta charset="utf-8"><title>Carrusel</title><style>${css}</style>${S.join('\n')}</html>`);
 const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1440}});
 await p.goto('file://'+__dirname+'/carrusel.html');await p.evaluate(()=>document.fonts.ready);
 for(const [i,e] of (await p.$$('.s')).entries())await e.screenshot({path:path.join(__dirname,'..',`${String(i+1).padStart(2,'0')}.jpg`),type:'jpeg',quality:94});
 await b.close();
})();

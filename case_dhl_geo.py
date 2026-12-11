import base64, sys, re
b64 = lambda p, m: "data:%s;base64,%s" % (m, base64.b64encode(open(p, "rb").read()).decode())
"""Página do case DHL Express (GEO): gera cases/dhl-geo.html.

Uso, da raiz do repositório:
  python3 case_dhl_geo.py cases/dhl-geo.html site   -> versão do site (links relativos, SEO, fontes locais)
  python3 case_dhl_geo.py /caminho/saida.html       -> versão avulsa (artifact), com imagens embutidas

A página não passa pelo pos_build.py (fica fora das pastas que ele lê). Texto e números mudam aqui.
"""
import os
SITE = os.path.dirname(os.path.abspath(__file__))
CSS = '\n/* Case de resultados no sistema visual do site: blocos de cor cheia, número gigante como imagem, e o amarelo e vermelho da DHL só onde a marca dela aparece. */\n:root{\n  --claro:#EEF3F7; --navy:#001B2E; --rosa:#FF8DC6; --azul:#3A63FF; --branco:#FFFFFF;\n  --tinta2:#2D4558; --cinza:#4A6275; --linha:#C9D6E0; --nevoa:#9DB4C8; --navy2:#0B2A42;\n  --dhl-amarelo:#FFCC00; --dhl-vermelho:#D40511;\n  --display:\'Bricolage Grotesque\',system-ui,sans-serif; --serifa:\'Instrument Serif\',Georgia,serif; --apoio:\'Outfit\',system-ui,sans-serif;\n  --r:clamp(64px,7vw,108px); --g:clamp(16px,3.5vw,48px);\n  color-scheme:light;\n}\n*{box-sizing:border-box}\nhtml{-webkit-text-size-adjust:100%;scroll-behavior:smooth}\nbody{margin:0;background:var(--claro);color:var(--navy);font-family:var(--display);overflow-x:clip}\na{color:inherit} a:hover{opacity:.8}\na:focus-visible,button:focus-visible,input:focus-visible{outline:3px solid var(--azul);outline-offset:3px;border-radius:6px}\n.escuro a:focus-visible,.escuro button:focus-visible,.escuro input:focus-visible{outline-color:var(--rosa)}\nimg{max-width:100%}\nh1,h2,h3,p{margin:0} h1,h2{text-wrap:balance}\nbutton{font:inherit;color:inherit;cursor:pointer}\n.it{font-family:var(--serifa);font-style:italic;font-weight:400;letter-spacing:-.03em}\n.tn{font-variant-numeric:tabular-nums}\n.eyebrow{display:flex;align-items:center;gap:12px;font-family:var(--apoio);font-weight:500;font-size:15px;color:var(--cinza)}\n.eyebrow::before{content:"";flex:none;width:18px;height:3px;background:var(--rosa);transform:rotate(-43deg)}\n.sec{padding:var(--r) var(--g)}\n.h2{font-size:clamp(44px,6vw,104px);line-height:.88;letter-spacing:-.06em;font-weight:800;margin-top:16px}\n.lead{font-size:clamp(17px,1.4vw,20px);line-height:1.5;max-width:38em}\n.fonte{font-family:var(--apoio);font-weight:500;font-size:12.5px;line-height:1.5;color:var(--cinza);margin-top:26px}\n.btn{display:inline-block;text-decoration:none;background:var(--navy);color:var(--claro);padding:17px 26px;border-radius:999px;font-size:16px;font-weight:700;border:0}\n.btn.p{padding:12px 18px;font-size:14px}\n.lk{font-size:16px;font-weight:600}\n.cab{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-end;gap:22px 48px;margin-bottom:clamp(32px,4.4vw,64px)}\n.cab .lead{flex:0 1 30em;opacity:.88}\n.escuro{background:var(--navy);color:var(--claro)}\n.escuro .eyebrow,.escuro .fonte{color:var(--nevoa)}\n.escuro .h2 .it{color:var(--rosa)}\n\n/* seletor de duas ou três opções */\n.seg{display:inline-flex;gap:4px;padding:4px;border-radius:999px;background:rgba(0,27,46,.08)}\n.seg button{border:0;background:none;border-radius:999px;padding:9px 16px;font-size:14px;font-weight:700;min-height:40px}\n.seg button[aria-pressed="true"]{background:var(--navy);color:var(--claro)}\n.escuro .seg{background:rgba(238,243,247,.1)}\n.escuro .seg button[aria-pressed="true"]{background:var(--rosa);color:var(--navy)}\n.rosa .seg{background:rgba(0,27,46,.12)}\n\n/* topo */\n.topo{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:14px 28px;padding:22px var(--g)}\n.topo svg{display:block}\n.topo nav{display:flex;flex-wrap:wrap;align-items:center;gap:6px 28px;font-size:15px;font-weight:500}\n.topo nav a{text-decoration:none;padding:12px 0}\n.trilha{display:flex;flex-wrap:wrap;gap:6px 10px;padding:0 var(--g);font-family:var(--apoio);font-weight:500;font-size:13.5px;color:var(--cinza)}\n.trilha a{text-decoration:none} .trilha [aria-hidden]{opacity:.5} .trilha [aria-current]{opacity:.7}\n\n/* abertura */\n.hero{display:flex;flex-wrap:wrap;align-items:stretch;justify-content:space-between;gap:36px 48px;padding:clamp(28px,4vw,60px) var(--g) clamp(40px,5vw,72px)}\n.hero-a{flex:1 1 560px;min-width:0;display:flex;flex-direction:column;justify-content:flex-end}\n.hero h1{margin:18px 0 0 -.03em;font-size:clamp(60px,10vw,176px);line-height:.84;letter-spacing:-.065em;font-weight:800}\n.hero h1 .it{color:var(--azul);display:block}\n.hero .lead{margin-top:26px;color:var(--tinta2);max-width:33em}\n.acoes{display:flex;flex-wrap:wrap;align-items:center;gap:14px 28px;margin-top:30px}\n.hero-b{flex:0 1 480px;min-width:min(100%,280px);background:var(--dhl-amarelo);color:var(--navy);border-radius:36px 120px 36px 36px;padding:clamp(26px,3vw,44px);display:flex;flex-direction:column;justify-content:space-between;gap:clamp(36px,6vw,90px);position:relative;overflow:hidden}\n.hero-b::after{content:"";position:absolute;left:0;right:0;bottom:0;height:10px;background:var(--dhl-vermelho)}\n.hero-b img{display:block;width:min(78%,330px);height:auto}\n.hero-b .proj{font-family:var(--apoio);font-weight:600;font-size:14px;margin-top:12px}\n.hero-b .n{display:block;font-size:clamp(96px,12.5vw,200px);line-height:.8;letter-spacing:-.07em;font-weight:800}\n.hero-b .l{display:block;font-size:clamp(18px,1.5vw,22px);line-height:1.25;font-weight:700;margin-top:14px}\n.hero-b .d{display:block;font-family:var(--apoio);font-weight:500;font-size:14px;margin-top:4px;padding-bottom:8px}\n\n/* faixa de números */\n.faixa{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(230px,100%),1fr));gap:14px;padding:0 var(--g) var(--r)}\n.tile{background:var(--branco);border-radius:28px;padding:clamp(20px,2.2vw,30px);display:flex;flex-direction:column;gap:8px;min-width:0;transition:transform .25s ease,box-shadow .25s ease}\n.tile:first-child{border-radius:28px 80px 28px 28px;background:var(--navy);color:var(--claro)}\n.tile:first-child .n{color:var(--rosa)} .tile:first-child .d{color:var(--nevoa)}\n.tile:hover{transform:translateY(-4px);box-shadow:0 18px 40px rgba(0,27,46,.12)}\n.tile .n{font-size:clamp(52px,5.4vw,92px);line-height:.86;letter-spacing:-.06em;font-weight:800}\n.tile .l{font-size:clamp(15px,1.2vw,18px);line-height:1.3;font-weight:700}\n.tile .d{font-family:var(--apoio);font-weight:500;font-size:13.5px;color:var(--cinza)}\n\n/* linha do tempo */\n.tl{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1.6fr);gap:clamp(28px,4vw,72px);align-items:end}\n.tl-data{font-family:var(--apoio);font-weight:600;font-size:15px;color:var(--nevoa)}\n.tl-n{display:block;font-size:clamp(88px,11vw,190px);line-height:.8;letter-spacing:-.07em;font-weight:800;color:var(--rosa);margin-top:10px}\n.tl-l{display:block;font-size:clamp(18px,1.5vw,22px);font-weight:700;margin-top:14px}\n.tl-mini{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-top:28px}\n.tl-mini div{border-top:2px solid rgba(238,243,247,.5);padding-top:10px;display:flex;flex-direction:column;gap:2px;min-width:0}\n.tl-mini b{font-size:clamp(24px,2.4vw,38px);line-height:1;letter-spacing:-.04em;font-weight:800}\n.tl-mini span{font-family:var(--apoio);font-weight:500;font-size:12.5px;line-height:1.3;color:var(--nevoa)}\n.graf{position:relative;margin:56px 16px 60px;height:clamp(240px,30vw,400px)}\n.graf svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}\n.graf .gl{position:absolute;left:-16px;right:-16px;border-top:1px solid rgba(238,243,247,.12)}\n.graf .base{position:absolute;left:-16px;right:-16px;bottom:0;border-top:2px solid rgba(238,243,247,.5)}\n.graf .cur{position:absolute;top:-20px;bottom:0;width:0;border-left:2px dashed rgba(255,141,198,.6);transition:left .45s cubic-bezier(.2,.7,.2,1)}\n.pt{position:absolute;width:0;height:0}\n.pt button{position:absolute;left:-22px;top:-22px;width:44px;height:44px;border:0;background:none;border-radius:50%;padding:0}\n.pt button::after{content:"";position:absolute;left:15px;top:15px;width:14px;height:14px;border-radius:50%;background:var(--navy);border:3px solid var(--nevoa);transition:all .25s ease}\n.pt.ja button::after{border-color:var(--rosa);background:var(--rosa)}\n.pt.on button::after{left:10px;top:10px;width:24px;height:24px;background:var(--rosa);border-color:var(--navy);box-shadow:0 0 0 7px rgba(255,141,198,.25)}\n.pt .v{position:absolute;bottom:20px;left:0;transform:translateX(-50%);font-size:clamp(15px,1.5vw,21px);font-weight:800;letter-spacing:-.03em;white-space:nowrap;color:var(--nevoa);transition:color .25s}\n.pt.ja .v{color:var(--claro)} .pt.on .v{color:var(--rosa)}\n.pt.ini .v{transform:none;left:-8px} .pt.fim .v{transform:none;left:auto;right:-8px}\n.dt{position:absolute;top:calc(100% + 12px);transform:translateX(-50%);font-family:var(--apoio);font-weight:600;font-size:13.5px;white-space:nowrap;color:var(--nevoa)}\n.dt.on{color:var(--claro)}\n.dt.ini{transform:none;margin-left:-8px} .dt.fim{transform:translateX(-100%);margin-left:8px}\n.tl-ctrl{display:flex;align-items:center;gap:16px;margin:0 6px}\n.tl-ctrl .play{flex:none;border:0;background:var(--rosa);color:var(--navy);border-radius:999px;padding:11px 18px;font-size:14px;font-weight:700;min-height:44px}\n.tl-ctrl input{flex:1;min-width:0;accent-color:var(--rosa);height:28px}\n\n/* plataformas e respostas */\n.duas{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(400px,100%),1fr));gap:clamp(36px,5vw,84px);align-items:start}\n.bloco-t{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px 20px;margin-bottom:22px}\n.sub{font-size:clamp(24px,2.2vw,34px);line-height:1.05;letter-spacing:-.04em;font-weight:800}\n.plats{display:flex;flex-direction:column;gap:24px}\n.plat{display:grid;grid-template-columns:auto 1fr;align-items:baseline;gap:6px 18px;border-top:2px solid var(--navy);padding-top:14px}\n.plat .n{font-size:clamp(44px,5vw,80px);line-height:.86;letter-spacing:-.06em;font-weight:800;min-width:2.4ch}\n.plat .l{font-size:clamp(18px,1.5vw,22px);font-weight:700}\n.bar{grid-column:1/-1;height:12px;background:rgba(0,27,46,.09);border-radius:999px;overflow:hidden;margin-top:6px}\n.bar i{display:block;height:100%;background:var(--azul);border-radius:999px;transition:width .7s cubic-bezier(.2,.7,.2,1)}\n.plat .d{grid-column:1/-1;font-family:var(--apoio);font-weight:500;font-size:14px;color:var(--cinza)}\n.ia{background:var(--navy);color:var(--claro);border-radius:36px 36px 110px 36px;padding:clamp(22px,2.6vw,36px);display:flex;flex-direction:column;gap:18px}\n.ia-busca{display:flex;align-items:center;gap:12px;background:var(--claro);color:var(--navy);border-radius:999px;padding:13px 20px;font-size:clamp(16px,1.3vw,19px);font-weight:600;min-height:52px}\n.ia-busca svg{flex:none}\n.ia-busca span::after{content:"";display:inline-block;width:2px;height:1.05em;background:var(--azul);margin-left:3px;vertical-align:-.15em;animation:pisca 1s steps(2) infinite}\n@keyframes pisca{50%{opacity:0}}\n.ia-rot{font-family:var(--apoio);font-weight:600;font-size:13px;color:var(--rosa);display:flex;align-items:center;gap:8px}\n.ia-rot::before{content:"";width:9px;height:9px;border-radius:50%;background:var(--rosa)}\n.ia-linhas{display:flex;flex-direction:column;gap:9px}\n.ia-linhas i{display:block;height:11px;border-radius:999px;background:rgba(238,243,247,.14)}\n.ia-fonte{display:flex;flex-wrap:wrap;align-items:center;gap:10px 14px;background:var(--dhl-amarelo);color:var(--navy);border-radius:20px;padding:14px 18px}\n.ia-fonte img{height:15px;width:auto;flex:none}\n.ia-fonte b{font-size:clamp(16px,1.3vw,19px);font-weight:800;line-height:1.2}\n.ia-fonte small{font-family:var(--apoio);font-weight:500;font-size:12.5px;flex-basis:100%}\n.ia-cont{font-size:clamp(15px,1.2vw,17px);line-height:1.4}\n.ia-cont b{color:var(--rosa);font-size:1.5em;font-weight:800;letter-spacing:-.03em}\n.chips{display:flex;flex-wrap:wrap;gap:8px}\n.chips button{border:1px solid rgba(238,243,247,.4);background:none;border-radius:999px;padding:8px 14px;font-size:14px;font-weight:600;min-height:40px}\n.chips button[aria-pressed="true"]{background:var(--rosa);border-color:var(--rosa);color:var(--navy)}\n.ia-nota{font-family:var(--apoio);font-weight:500;font-size:12px;color:var(--nevoa)}\n\n/* roscas */\n.roscas{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(300px,100%),1fr));gap:14px;margin-top:clamp(40px,5vw,72px)}\n.rosca{background:var(--branco);border-radius:28px;padding:clamp(22px,2.4vw,34px);display:flex;align-items:center;gap:clamp(18px,2vw,30px)}\n.rosca .anel{flex:none;width:clamp(104px,10vw,148px);aspect-ratio:1;border-radius:50%;background:conic-gradient(var(--cor,var(--azul)) calc(var(--p)*1%),rgba(0,27,46,.1) 0);display:grid;place-items:center}\n.rosca .anel span{width:68%;aspect-ratio:1;border-radius:50%;background:var(--branco);display:grid;place-items:center;font-size:clamp(24px,2.4vw,36px);font-weight:800;letter-spacing:-.05em}\n.rosca p{font-size:clamp(16px,1.25vw,18px);line-height:1.35;font-weight:600}\n.rosca small{display:block;font-family:var(--apoio);font-weight:500;font-size:13px;color:var(--cinza);margin-top:6px}\n.rosca.salto{background:var(--azul);color:var(--branco);flex-direction:column;align-items:flex-start;gap:10px}\n.rosca.salto .n{font-size:clamp(44px,4.6vw,76px);line-height:.9;letter-spacing:-.06em;font-weight:800}\n.rosca.salto small{color:rgba(255,255,255,.82)}\n\n/* ranking */\n.rk{border-top:2px solid var(--navy)}\n.rk-l{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.5fr) 5.2em;gap:8px 20px;align-items:center;padding:14px 0;border-bottom:1px solid var(--linha)}\n.rk-l .t{font-size:clamp(16px,1.3vw,19px);font-weight:700;line-height:1.2}\n.rk-l .b{height:22px;background:rgba(0,27,46,.07);border-radius:6px 14px 6px 6px;overflow:hidden}\n.rk-l .b i{display:block;height:100%;background:var(--navy);border-radius:6px 14px 6px 6px;transition:width .7s cubic-bezier(.2,.7,.2,1)}\n.rk-l:first-child .b i{background:var(--azul)}\n.rk-l .v{text-align:right;font-size:clamp(20px,1.9vw,28px);font-weight:800;letter-spacing:-.04em}\n\n/* concorrência */\n.rosa{background:var(--rosa);color:var(--navy)}\n.rosa .eyebrow{color:var(--navy)} .rosa .eyebrow::before{background:var(--navy)}\n.rosa .fonte{color:var(--navy);opacity:.78}\n.cmps{display:flex;flex-direction:column;gap:20px}\n.cmp{display:grid;grid-template-columns:minmax(150px,240px) 1fr;gap:10px 24px;align-items:center}\n.cmp-t{display:flex;flex-direction:column;gap:4px}\n.cmp-t img{height:22px;width:auto;align-self:flex-start}\n.cmp-t strong{font-size:clamp(18px,1.6vw,24px);font-weight:800;letter-spacing:-.02em}\n.cmp-t span{font-family:var(--apoio);font-weight:500;font-size:13.5px;opacity:.8}\n.cmp-b{display:flex;align-items:center;gap:16px;min-width:0}\n.cmp-b i{display:block;flex:none;height:clamp(40px,5vw,72px);background:rgba(0,27,46,.3);border-radius:8px 28px 8px 8px;min-width:6px;transition:width 1s cubic-bezier(.2,.7,.2,1)}\n.cmp.eu .cmp-b i{background:var(--dhl-amarelo);box-shadow:inset 0 -8px 0 var(--dhl-vermelho)}\n.cmp-b b{white-space:nowrap;font-size:clamp(30px,3.6vw,60px);line-height:.9;letter-spacing:-.05em;font-weight:800}\n.ritmo{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(260px,100%),1fr));gap:22px clamp(20px,2.4vw,36px);margin-top:clamp(36px,4vw,60px)}\n.num{display:flex;flex-direction:column;gap:6px;border-top:2px solid currentColor;padding-top:16px;min-width:0}\n.num .n{font-size:clamp(52px,6vw,104px);line-height:.86;letter-spacing:-.06em;font-weight:800}\n.num .l{font-size:clamp(16px,1.3vw,19px);line-height:1.3;font-weight:700;max-width:24em}\n.num .d{font-family:var(--apoio);font-weight:500;font-size:14px;opacity:.78}\n\n/* busca: colunas por mês e por semana */\n.painel{background:var(--navy2);border-radius:32px;padding:clamp(20px,2.6vw,36px)}\n.painel+.painel{margin-top:14px}\n.painel-t{display:flex;flex-wrap:wrap;align-items:flex-end;justify-content:space-between;gap:14px 24px;margin-bottom:8px}\n.painel-t h3{font-size:clamp(22px,2vw,30px);line-height:1.05;letter-spacing:-.04em;font-weight:800}\n.painel-t p{font-family:var(--apoio);font-weight:500;font-size:13.5px;color:var(--nevoa);margin-top:6px}\n.leg{display:flex;flex-wrap:wrap;gap:6px 18px;font-family:var(--apoio);font-weight:500;font-size:13px;color:var(--nevoa);margin:14px 0 0}\n.leg i{display:inline-block;width:11px;height:11px;border-radius:3px;margin-right:7px;vertical-align:-1px}\n.cols{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:clamp(6px,1.4vw,22px);align-items:end;height:clamp(240px,26vw,360px);margin-top:44px;border-bottom:2px solid rgba(238,243,247,.5)}\n.col{display:flex;flex-direction:column;justify-content:flex-end;height:100%;min-width:0;position:relative}\n.col .pilha{display:flex;flex-direction:column;justify-content:flex-end;border-radius:8px 22px 0 0;overflow:hidden;transition:height .8s cubic-bezier(.2,.7,.2,1);min-height:4px}\n.col .pilha i{display:block;transition:flex-basis .8s}\n.col .pilha .en{background:var(--azul)} .col .pilha .pt2{background:var(--rosa);flex:1}\n.col .tot{text-align:center;font-size:clamp(14px,1.6vw,24px);font-weight:800;letter-spacing:-.03em;padding-bottom:8px;white-space:nowrap}\n.col:last-child .tot{color:var(--rosa);font-size:clamp(17px,2.4vw,38px)}\n.cols-x{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:clamp(6px,1.4vw,22px);margin-top:10px;font-family:var(--apoio);font-weight:600;font-size:13.5px;color:var(--nevoa);text-align:center}\n.sem-info{font-size:clamp(17px,1.5vw,22px);font-weight:700;margin-top:18px;min-height:1.4em}\n.sem-info b{color:var(--rosa);font-weight:800}\n.sem{display:flex;align-items:flex-end;gap:clamp(2px,.5vw,7px);height:clamp(200px,22vw,300px);margin-top:18px;border-bottom:2px solid rgba(238,243,247,.5)}\n.sem button{flex:1;min-width:0;height:100%;border:0;background:none;padding:0;display:flex;align-items:flex-end}\n.sem button i{display:block;width:100%;background:rgba(255,141,198,.42);border-radius:4px 10px 0 0;transition:height .7s cubic-bezier(.2,.7,.2,1),background .15s;min-height:3px}\n.sem button:hover i,.sem button:focus-visible i,.sem button.on i{background:var(--rosa)}\n.sem-x{display:flex;justify-content:space-between;margin-top:10px;font-family:var(--apoio);font-weight:600;font-size:13px;color:var(--nevoa)}\n\n/* indicadores */\n.inds{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(250px,100%),1fr));gap:14px;margin-top:14px}\n.ind{background:var(--navy2);border-radius:24px;padding:22px;display:flex;flex-direction:column;gap:6px;min-width:0;transition:transform .25s ease}\n.ind:hover{transform:translateY(-4px)}\n.ind .v{font-family:var(--apoio);font-weight:600;font-size:12.5px;color:var(--nevoa)}\n.ind .n{font-size:clamp(40px,3.8vw,60px);line-height:.9;letter-spacing:-.06em;font-weight:800;color:var(--rosa)}\n.ind .l{font-size:16px;font-weight:700;line-height:1.25}\n.ind .mb{display:flex;align-items:flex-end;gap:6px;height:54px;margin-top:10px}\n.ind .mb span{flex:1;display:flex;flex-direction:column;justify-content:flex-end;height:100%;gap:4px;font-family:var(--apoio);font-weight:500;font-size:11px;color:var(--nevoa);text-align:center}\n.ind .mb i{display:block;background:rgba(238,243,247,.22);border-radius:3px 8px 0 0;min-height:3px}\n.ind .mb span:last-child i{background:var(--rosa)}\n.ind .mb em{font-style:normal}\n\n/* fecho */\n.cta{display:flex;flex-wrap:wrap;align-items:flex-end;justify-content:space-between;gap:32px 48px}\n.cta .h2{font-size:clamp(52px,8.4vw,150px);margin-top:0}\n.cta .h2 .it{color:var(--azul);display:block}\n.cta-b{flex:0 1 30em;display:flex;flex-direction:column;gap:24px}\n.metodo{padding:0 var(--g) clamp(40px,5vw,64px);max-width:1100px;margin-top:0}\nfooter{background:var(--navy);color:var(--nevoa);padding:72px var(--g) 40px}\nfooter .ass{font-size:clamp(48px,8vw,140px);line-height:.88;letter-spacing:-.06em;font-weight:800;color:var(--claro)}\nfooter .ass .it{color:var(--rosa)}\nfooter .fim{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:24px 48px;margin-top:56px;border-top:1px solid rgba(238,243,247,.14);padding-top:28px;font-size:14px}\nfooter nav{display:flex;flex-wrap:wrap;gap:10px 28px} footer a{text-decoration:none}\nfooter .c{font-family:var(--apoio);font-weight:500;font-size:13.5px}\nfooter .fim-d{display:flex;flex-wrap:wrap;align-items:center;gap:14px 24px}\nfooter nav.redes{gap:10px}\nfooter .redes a{display:inline-flex;align-items:center;justify-content:center;width:40px;height:40px;border-radius:50%;border:1px solid rgba(238,243,247,.22);color:var(--claro)}\nfooter .redes a:hover{opacity:1;background:var(--rosa);border-color:var(--rosa);color:var(--navy)}\n\n@media (max-width:900px){\n  .topo nav{order:3;width:100%;gap:0 20px;font-size:14px}\n  .hero-b{border-radius:28px 80px 28px 28px}\n  .tl{grid-template-columns:1fr}\n  .graf{height:260px}\n  .pt:not(.on) .v{font-size:13px}\n  .cmp{grid-template-columns:1fr}\n  .rk-l{grid-template-columns:minmax(0,1fr) 4.6em} .rk-l .b{grid-column:1/-1;grid-row:2}\n  .rosca{flex-direction:column;align-items:flex-start}\n  .sem-x span:nth-child(even){display:none}\n}\n@media (prefers-reduced-motion:reduce){*{transition:none !important;animation:none !important}}\n'
CSS = CSS.replace("scroll-behavior:smooth", "")
LOGO = '<svg viewBox="0 0 267.5 90" width="118" height="40" role="img" aria-label="Núcleo"><g transform="translate(4 10)" fill="none" stroke="currentColor" stroke-width="8.6" stroke-linejoin="round"><path d="M8 69.5V41C8 18 42 18 42 41V49C42 72 76 72 76 49V20.5"></path><path d="M61 12L74 0"></path><path d="M131 32C126 25 119 24 112 24C86 24 86 66 112 66C120 66 127 62 132 57"></path><path d="M146 7V69.5"></path><path d="M163 44H201C202 18 163 17 163 44C163 69 191 73 202 57"></path><ellipse cx="234.5" cy="45" rx="19" ry="21"></ellipse></g></svg>'
EXTRA = r'''
/* ---------- versão em quadros: só resultados ---------- */
.seis{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(300px,100%),1fr));gap:12px}
.kp{position:relative;overflow:hidden;background:var(--branco);border-radius:26px;padding:clamp(18px,2vw,28px);display:flex;flex-direction:column;gap:4px;min-width:0;transition:transform .25s ease,box-shadow .25s ease}
.kp:hover{transform:translateY(-4px);box-shadow:0 18px 40px rgba(0,27,46,.14)}
.kp .r{font-family:var(--apoio);font-weight:600;font-size:13px;color:var(--cinza)}
.kp .n{font-size:clamp(48px,5.6vw,96px);line-height:.88;letter-spacing:-.06em;font-weight:800;position:relative;z-index:1}
.kp .l{font-size:clamp(15px,1.25vw,19px);line-height:1.25;font-weight:700;position:relative;z-index:1}
.kp .d{font-family:var(--apoio);font-weight:500;font-size:13px;color:var(--cinza);position:relative;z-index:1}
.kp svg.sp{position:absolute;right:0;top:0;width:52%;height:58%;overflow:visible;opacity:.7}
.kp.a{background:var(--navy);color:var(--claro);border-radius:26px 84px 26px 26px} .kp.a .n{color:var(--rosa)} .kp.a .r,.kp.a .d{color:var(--nevoa)}
.kp.b{background:var(--azul);color:var(--branco)} .kp.b .r,.kp.b .d{color:rgba(255,255,255,.82)}
.kp.c{background:var(--dhl-amarelo)} .kp.c .l{max-width:68%} .kp.c .r,.kp.c .d{color:var(--navy)}
.kp.e{background:var(--rosa)} .kp.e .r,.kp.e .d{color:var(--navy)}
.kp .anelzinho{position:absolute;right:clamp(16px,2vw,28px);bottom:clamp(16px,2vw,28px);width:clamp(64px,7vw,104px);aspect-ratio:1;border-radius:50%;background:conic-gradient(var(--dhl-vermelho) 50%,rgba(0,27,46,.16) 0)}
.kp .anelzinho::after{content:"";position:absolute;inset:22%;border-radius:50%;background:var(--dhl-amarelo)}
.trf{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1.6fr);gap:clamp(28px,4vw,72px);align-items:end}
.trf-n{display:block;font-size:clamp(80px,11vw,190px);line-height:.8;letter-spacing:-.07em;font-weight:800;color:var(--azul);margin-top:10px}
.trf-l{display:block;font-size:clamp(18px,1.5vw,22px);font-weight:700;margin-top:14px;line-height:1.25}
.trf-d{display:block;font-family:var(--apoio);font-weight:500;font-size:14px;color:var(--cinza);margin-top:6px}
.trf .seg{margin-top:22px}
.mes{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:clamp(8px,1.6vw,26px);align-items:end;height:clamp(260px,30vw,420px);border-bottom:2px solid var(--navy)}
.mes .c{display:flex;flex-direction:column;justify-content:flex-end;height:100%;min-width:0}
.mes .c b{text-align:center;font-size:clamp(16px,2vw,30px);font-weight:800;letter-spacing:-.04em;padding-bottom:8px;white-space:nowrap}
.mes .c i{display:block;background:rgba(0,27,46,.16);border-radius:10px 30px 0 0;min-height:4px;transition:height .8s cubic-bezier(.2,.7,.2,1)}
.mes .c:last-child i{background:var(--azul)} .mes .c:last-child b{color:var(--azul);font-size:clamp(20px,3vw,48px)}
.mes-x{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:clamp(8px,1.6vw,26px);margin-top:10px;text-align:center;font-family:var(--apoio);font-weight:600;font-size:13.5px;color:var(--cinza)}
.mes-x small{display:block;font-weight:500;font-size:12px;margin-top:2px}
.vezes{display:flex;flex-wrap:wrap;gap:10px;margin-top:clamp(14px,2vw,26px)}
.vezes span{background:var(--navy);color:var(--rosa);border-radius:999px;padding:9px 16px;font-size:clamp(15px,1.3vw,19px);font-weight:800}
.vezes span small{color:var(--claro);font-family:var(--apoio);font-weight:500;font-size:12.5px;margin-left:6px}
.agr{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(240px,100%),1fr));gap:12px}
.ag{background:var(--navy2);border-radius:28px;padding:clamp(20px,2.4vw,36px);display:flex;flex-direction:column;gap:10px;min-width:0;transition:transform .25s ease}
.ag:hover{transform:translateY(-4px)}
.ag .n{font-size:clamp(52px,5.6vw,96px);line-height:.88;letter-spacing:-.06em;font-weight:800;color:var(--rosa)}
.ag h3{font-size:clamp(20px,1.9vw,28px);line-height:1.05;letter-spacing:-.03em;font-weight:800}
.ag p{font-size:clamp(15px,1.2vw,17px);line-height:1.45;color:#C9D6E0}
.ag .d{font-family:var(--apoio);font-weight:500;font-size:12.5px;color:var(--nevoa);margin-top:auto}
.ag .l{font-size:clamp(16px,1.35vw,20px);line-height:1.3;font-weight:700}
.ag.val{background:var(--claro);color:var(--navy);border-radius:28px 90px 28px 28px}
.ag.val .tag{align-self:flex-start;background:var(--dhl-amarelo);color:var(--navy);font-family:var(--apoio);font-weight:700;font-size:12.5px;padding:5px 12px;border-radius:999px;border-bottom:3px solid var(--dhl-vermelho)}
.ag.val ul{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:12px}
.ag.val li{font-size:clamp(14px,1.15vw,17px);line-height:1.4;padding-left:22px;position:relative}
.ag.val li::before{content:"";position:absolute;left:0;top:.5em;width:12px;height:3px;background:var(--rosa);transform:rotate(-43deg)}
.ag.val b{font-weight:800}
@media (max-width:900px){.trf{grid-template-columns:1fr} .mes{height:260px}}

/* abertura nas cores da DHL */
.f1{background:var(--navy);color:var(--claro);position:relative;overflow:hidden;display:flex;flex-direction:column}
.f1 .trilha,.f1 .eyebrow{color:var(--nevoa)}
.f1 .btn{background:var(--claro);color:var(--navy)} .f1 .acoes .btn{background:var(--rosa)}
.f1 a:focus-visible{outline-color:var(--rosa)}
.h1x{flex:1;position:relative;display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:clamp(20px,4vw,64px);align-items:center;padding:clamp(20px,3.4vh,56px) var(--g)}
.h1x-a,.h1x-b{position:relative;z-index:1;min-width:0}
.prova{display:inline-flex;align-items:center;gap:14px;font-family:var(--apoio);font-weight:600;font-size:clamp(13px,1.1vw,16px);color:var(--nevoa);margin-bottom:clamp(10px,2.4vh,24px)}
.h1x-logo{display:block;box-sizing:content-box;width:min(170px,30vh);height:auto;background:var(--dhl-amarelo);padding:clamp(10px,1.8vh,16px) clamp(16px,1.6vw,24px);border-radius:10px 26px 10px 10px;border-bottom:5px solid var(--dhl-vermelho)}
.h1x h1{margin:clamp(12px,2.6vh,28px) 0 0 -.03em;font-size:clamp(42px,min(6.4vw,13vh),150px);line-height:.84;letter-spacing:-.065em;font-weight:800}
.h1x h1 .it{display:block;color:var(--rosa)}
.h1x .lead{margin-top:clamp(14px,3vh,28px);max-width:33em;color:#C9D6E0}
.h1x-b{display:flex;flex-direction:column;align-items:flex-end;text-align:right}
.h1x-b .n{font-size:clamp(110px,min(22vw,42vh),420px);line-height:.76;letter-spacing:-.08em;font-weight:800;margin-right:-.02em}
.h1x-b .l{font-size:clamp(17px,min(1.8vw,3.3vh),30px);font-weight:800;letter-spacing:-.02em;margin-top:clamp(12px,2.8vh,26px);background:var(--dhl-amarelo);color:var(--navy);padding:.35em .8em;border-radius:999px}
.h1x-b .d{font-family:var(--apoio);font-weight:600;font-size:clamp(13px,min(1.1vw,2.2vh),16px);margin-top:8px;background:var(--navy);color:var(--nevoa);padding:3px 10px;border-radius:999px}
.curva{position:absolute;left:34%;right:0;top:6%;bottom:0;z-index:0;-webkit-mask-image:linear-gradient(90deg,transparent,#000 30%);mask-image:linear-gradient(90deg,transparent,#000 30%);animation:sobe 1.8s cubic-bezier(.2,.7,.2,1) both}
.curva svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
.curva i{position:absolute;right:-9px;top:10.3%;width:22px;height:22px;margin-top:-11px;border-radius:50%;background:var(--dhl-amarelo);box-shadow:0 0 0 0 rgba(255,204,0,.5);animation:pulso 2s ease-out 1.8s infinite}
@keyframes sobe{from{clip-path:inset(0 100% 0 0)}to{clip-path:inset(0 -40px 0 0)}}
@keyframes pulso{to{box-shadow:0 0 0 26px rgba(255,204,0,0)}}
.fita{position:relative;z-index:1;background:var(--navy2);border-top:4px solid var(--dhl-vermelho);color:var(--claro);overflow:hidden;white-space:nowrap;padding:clamp(9px,1.9vh,18px) 0;font-size:clamp(15px,min(1.5vw,2.8vh),24px);font-weight:500}
.fita>div{display:inline-flex;animation:fita 38s linear infinite}
.fita:hover>div{animation-play-state:paused}
.fita span{padding:0 clamp(18px,2vw,34px);border-right:2px solid rgba(238,243,247,.2)}
.fita b{font-weight:800;color:var(--dhl-amarelo);margin-right:6px}
@keyframes fita{to{transform:translateX(-50%)}}
@media (max-width:900px){.h1x{grid-template-columns:1fr} .h1x-b{align-items:flex-start;text-align:left} .curva{left:0;top:40%;opacity:.7}}

/* chamada final */
.cta2{position:relative;overflow:hidden;background:var(--azul);color:var(--branco);border-radius:36px 140px 36px 36px;padding:clamp(28px,4vw,64px);display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:clamp(28px,4vw,72px);align-items:center}
.cta2::after{content:"";position:absolute;right:-8%;bottom:-40%;width:46%;aspect-ratio:1;border-radius:50%;border:clamp(18px,3vw,44px) solid rgba(255,141,198,.28);pointer-events:none}
.cta2-a,.cta2-b{position:relative;z-index:1;min-width:0}
.cta2 .eyebrow{color:rgba(255,255,255,.85)}
.cta2 .h2{font-size:clamp(48px,7vw,128px);margin-top:14px}
.cta2 .h2 .it{display:block;color:var(--rosa)}
.cta2-k{margin-top:clamp(16px,2.6vh,28px);font-size:clamp(17px,1.5vw,22px);font-weight:700;line-height:1.3;max-width:24em;border-left:4px solid var(--dhl-amarelo);padding-left:14px}
.cta2-b{background:var(--navy);border-radius:28px;padding:clamp(22px,2.6vw,38px);display:flex;flex-direction:column;gap:clamp(16px,2.4vh,24px)}
.cta2-t{font-size:clamp(16px,1.3vw,19px);line-height:1.4;color:#C9D6E0}
.cta2-l{list-style:none;margin:0;padding:0;display:flex;flex-direction:column}
.cta2-l li{display:flex;gap:16px;align-items:baseline;padding:clamp(10px,1.6vh,14px) 0;border-top:1px solid rgba(238,243,247,.16);font-size:clamp(16px,1.35vw,20px);font-weight:700;line-height:1.3}
.cta2-l li span{flex:none;font-family:var(--apoio);font-weight:700;font-size:14px;color:var(--rosa)}
.cta2-btn{background:var(--rosa);color:var(--navy);font-size:17px;padding:18px 30px;transition:transform .2s ease,box-shadow .2s ease}
.cta2-btn:hover{opacity:1;transform:translateY(-2px);box-shadow:0 14px 30px rgba(255,141,198,.35)}
.cta2-b .lk{color:var(--claro)}
@media (max-width:900px){.cta2{grid-template-columns:1fr;border-radius:28px 80px 28px 28px}}

/* computador: cada quadro ocupa exatamente uma tela; os tamanhos seguem também a altura da janela */
@media (min-width:901px) and (min-height:520px){
  .frame{min-height:100vh;min-height:100svh;display:flex;flex-direction:column;justify-content:center}
  .sec.frame{padding-top:clamp(16px,4vh,64px);padding-bottom:clamp(16px,4vh,64px)}
  .h2{font-size:clamp(32px,min(6vw,9vh),104px);margin-top:clamp(6px,1.6vh,16px)}
  .lead{font-size:clamp(15px,min(1.4vw,2.5vh),20px)}
  .cab{margin-bottom:clamp(12px,3vh,56px)}
  .fonte{margin-top:clamp(8px,1.8vh,26px);font-size:11.5px}
  .f1{justify-content:flex-start}
  .topo{padding-top:clamp(8px,1.8vh,22px);padding-bottom:clamp(8px,1.8vh,22px)}
  .f1 .hero{flex:1;padding:clamp(14px,3.4vh,60px) var(--g) clamp(18px,4.4vh,72px);gap:20px 48px}
  .hero h1{font-size:clamp(48px,min(8.2vw,17vh),190px);margin-top:clamp(8px,2vh,18px)}
  .hero .lead{margin-top:clamp(12px,3vh,26px);max-width:36em}
  .acoes{margin-top:clamp(14px,3.4vh,30px)}
  .hero-b{padding:clamp(18px,4vh,44px) clamp(22px,2.6vw,40px);gap:clamp(12px,4vh,90px);flex-basis:min(500px,36vw)}
  .hero-b img{width:min(78%,52vh)}
  .hero-b .n{font-size:clamp(72px,min(13vw,24vh),220px)}
  .hero-b .l{font-size:clamp(15px,min(1.5vw,2.8vh),22px);margin-top:clamp(6px,1.8vh,14px)}
  .seis{grid-template-columns:repeat(3,minmax(0,1fr));flex:1;max-height:62vh;grid-auto-rows:1fr}
  .kp{padding:clamp(12px,2.4vh,28px) clamp(16px,1.8vw,28px);justify-content:flex-end}
  .kp .r{margin-bottom:auto}
  .kp .n{font-size:clamp(38px,min(5.6vw,9.4vh),96px)}
  .kp .l{font-size:clamp(14px,min(1.25vw,2.4vh),19px)}
  .tl-n{font-size:clamp(64px,min(11vw,19vh),190px)}
  .tl-mini{margin-top:clamp(12px,3vh,28px)}
  .graf{height:min(30vw,40vh);margin:clamp(30px,6vh,56px) 16px clamp(34px,6vh,60px)}
  .trf-n{font-size:clamp(64px,min(11vw,19vh),190px)}
  .trf .seg{margin-top:clamp(10px,2.6vh,22px)}
  .mes{height:min(36vw,52vh)}
  .vezes{margin-top:clamp(8px,2vh,26px)}
  .cmps{gap:clamp(8px,2vh,20px)}
  .cmp-b i{height:clamp(32px,min(5vw,8.4vh),72px)}
  .cmp-b b{font-size:clamp(26px,min(3.6vw,6vh),60px)}
  .ritmo{margin-top:clamp(12px,3vh,60px)}
  .num{padding-top:clamp(8px,1.6vh,16px);gap:4px}
  .num .n{font-size:clamp(40px,min(6vw,9vh),104px)}
  .num .l{font-size:clamp(14px,min(1.3vw,2.4vh),19px)}
  .agr{grid-template-columns:repeat(3,minmax(0,1fr)) minmax(0,1.3fr)}
  .ag .l{font-size:clamp(15px,min(1.3vw,2.6vh),20px)}
  .ag.val li{font-size:clamp(13.5px,min(1.1vw,2.3vh),17px)}
  .ag .d{margin-top:auto;padding-top:clamp(8px,2vh,20px)}
  .ag{padding:clamp(14px,3vh,36px) clamp(18px,2.2vw,36px);gap:clamp(6px,1.4vh,10px)}
  .ag .n{font-size:clamp(40px,min(4.8vw,11vh),100px)}
  .ag h3{font-size:clamp(19px,min(1.9vw,3.6vh),30px)}
  .ag p{font-size:clamp(14px,min(1.3vw,2.6vh),19px)}
  .f9>.sec{padding-top:clamp(40px,8vh,96px);padding-bottom:clamp(28px,5vh,64px)}
  .cta .h2{font-size:clamp(44px,min(8.4vw,13vh),150px)}
  .cta-b{gap:clamp(12px,2.4vh,24px)}
  .metodo{padding-bottom:clamp(10px,2.4vh,40px);margin-top:0}
  footer{padding:clamp(18px,4.5vh,72px) var(--g) clamp(14px,2.6vh,40px)}
  footer .ass{font-size:clamp(40px,min(7vw,10.5vh),140px)}
  footer .fim{margin-top:clamp(12px,3vh,56px);padding-top:clamp(10px,2.2vh,28px)}
}
'''
CSS = CSS.replace("@media (prefers-reduced-motion:reduce){", EXTRA + "@media (prefers-reduced-motion:reduce){")
assert EXTRA in CSS
T = r'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
@@HEAD@@
</head>
<body>

<div class="frame f1" id="f1">
<header class="topo">
  <a href="@@U@@/" aria-label="Núcleo, página inicial">@@LOGO@@</a>
  <nav aria-label="Principal"><a href="@@U@@/servicos">Serviços</a><a href="@@U@@/como-operamos">Como operamos</a><a href="@@U@@/arkhen">Arkhen</a><a href="@@U@@/conteudos">Conteúdos</a><a href="@@U@@/a-nucleo">A Núcleo</a></nav>
  <a class="btn p" href="@@U@@/contato">Fale com a Núcleo</a>
</header>
<nav class="trilha" aria-label="Você está aqui"><a href="@@U@@/">Núcleo</a><span aria-hidden="true">/</span><a href="@@U@@/servicos/geo">GEO</a><span aria-hidden="true">/</span><span aria-current="page">Case DHL Express</span></nav>
<section class="h1x">
  <div class="curva" aria-hidden="true"><svg viewBox="0 0 100 100" preserveAspectRatio="none"><defs><linearGradient id="gh" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFCC00" stop-opacity=".16"/><stop offset="1" stop-color="#FFCC00" stop-opacity="0"/></linearGradient></defs><polygon points="0,100 0,95.5 26,89 52,75.7 83.1,33.3 100,10.3 100,100" fill="url(#gh)"/><polyline points="0,95.5 26,89 52,75.7 83.1,33.3 100,10.3" fill="none" stroke="#FFCC00" stroke-width="6" stroke-linejoin="round" stroke-linecap="round" vector-effect="non-scaling-stroke"/></svg><i></i></div>
  <div class="h1x-a">
    <p class="eyebrow">Case de GEO</p>
    <h1>Seu cliente pergunta à IA. <span class="it">Ela cita você?</span></h1>
    <p class="lead">A escolha de um fornecedor já começa numa resposta do ChatGPT ou da IA do Google, e só algumas marcas aparecem nela. GEO é o trabalho de colocar a sua entre elas. Veja o que ele fez pela DHL Express no Brasil.</p>
    <div class="acoes"><a class="btn" href="@@U@@/contato">Quero a minha marca na resposta</a><a class="lk" href="#f2">Ver o case ↓</a></div>
  </div>
  <div class="h1x-b">
    <span class="prova">O case<img class="h1x-logo" src="@@DHLR@@" alt="DHL Express" width="641" height="96"></span>
    <span class="n tn" data-to="20" data-suf="×">20×</span>
    <span class="l">mais citações em respostas de IA</span>
    <span class="d tn">em menos de 3 meses, no Brasil</span>
  </div>
</section>
<div class="fita"><div>@@FITA@@@@FITA2@@</div></div>
</div>

<section class="sec frame" id="f2" aria-labelledby="t-seis">
  <div class="cab"><div><p class="eyebrow">O resultado</p><h2 class="h2" id="t-seis">Seis números, <span class="it">poucos meses.</span></h2></div>
    <p class="lead">Uma marca global, um mercado disputado e resultado em semanas, não em anos. A IA, o Google e outros sites passaram a recomendar a DHL ao mesmo tempo.</p></div>
  <div class="seis">
    <div class="kp a"><span class="r">Citações em IA</span><span class="n tn" data-to="20" data-suf="×">20×</span><span class="l">mais citações em respostas de IA</span><span class="d tn">de 91 para 1.794 em menos de 3 meses</span><svg class="sp" data-s="91,220,486,1335,1794" data-c="#FF8DC6" aria-hidden="true"></svg></div>
    <div class="kp"><span class="r">Visitas pelo Google</span><span class="n tn" data-to="585" data-pre="+" data-suf="%">+585%</span><span class="l">de tráfego orgânico em 3 meses</span><span class="d tn">de 1.570 para 10.758 visitas por mês</span><svg class="sp" data-s="1570,2896,6207,10758" data-c="#3A63FF" aria-hidden="true"></svg></div>
    <div class="kp b"><span class="r">Visibilidade</span><span class="n tn" data-to="645" data-pre="+" data-suf="%">+645%</span><span class="l">mais aparições no Google em 3 meses</span><span class="d tn">de 132 mil para 984 mil por mês</span><svg class="sp" data-s="132119,200353,504188,984114" data-c="#FFFFFF" aria-hidden="true"></svg></div>
    <div class="kp c"><span class="r">Presença na IA do Google</span><span class="n tn" data-to="50" data-suf="%">50%</span><span class="l">das respostas de IA que citam a DHL usam o conteúdo trabalhado pela Núcleo</span><span class="d tn">326 de 651 respostas, no Brasil</span><span class="anelzinho" aria-hidden="true"></span></div>
    <div class="kp"><span class="r">Top 3 do Google</span><span class="n tn">20 → 584</span><span class="l">buscas com a DHL entre os 3 primeiros resultados</span><span class="d">em 2 meses</span></div>
    <div class="kp e"><span class="r">Autoridade</span><span class="n tn">0 → 63</span><span class="l">sites que passaram a indicar o conteúdo da DHL</span><span class="d">em 4 meses, sem compra de link</span></div>
  </div>
</section>

<section class="sec escuro frame" id="f3" aria-labelledby="t-evo">
  <div class="cab">
    <div><p class="eyebrow">Velocidade</p><h2 class="h2" id="t-evo">Resultado em semanas, <span class="it">não em anos.</span></h2></div>
  </div>
  <div class="tl">
    <div aria-live="polite">
      <span class="tl-data" id="tl-d">Após 11 semanas</span>
      <span class="tl-n tn" id="tl-n">1.794</span>
      <span class="tl-l">citações em respostas de IA</span>
      <div class="tl-mini">
        <div><b class="tn" id="tl-x">19,7×</b><span>sobre a primeira medição</span></div>
        <div><b class="tn" id="tl-g">+34%</b><span>sobre a medição anterior</span></div>
        <div><b class="tn" id="tl-t">77</b><span>dias desde o início</span></div>
      </div>
    </div>
    <div>
      <div class="graf" id="graf">
        <span class="gl" style="top:25%"></span><span class="gl" style="top:50%"></span><span class="gl" style="top:75%"></span><span class="base"></span>
        <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
          <defs><linearGradient id="ga" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FF8DC6" stop-opacity=".36"/><stop offset="1" stop-color="#FF8DC6" stop-opacity="0"/></linearGradient></defs>
          <polygon id="g-area" fill="url(#ga)"/>
          <polyline id="g-tudo" fill="none" stroke="#9DB4C8" stroke-opacity=".45" stroke-width="2" stroke-dasharray="5 5" vector-effect="non-scaling-stroke"/>
          <polyline id="g-ate" fill="none" stroke="#FF8DC6" stroke-width="4" stroke-linejoin="round" stroke-linecap="round" vector-effect="non-scaling-stroke"/>
        </svg>
        <span class="cur" id="g-cur"></span>
      </div>
      <div class="tl-ctrl">
        <button type="button" class="play" id="tl-play">▶ Reproduzir</button>
        <input type="range" id="tl-range" min="0" max="4" step="1" value="4" aria-label="Medição">
      </div>
    </div>
  </div>
</section>

<section class="sec frame" id="f4" aria-labelledby="t-trf">
  <div class="cab"><div><p class="eyebrow">Efeito no Google</p><h2 class="h2" id="t-trf">GEO também <span class="it">traz visitas.</span></h2></div>
    <p class="lead">O conteúdo que a IA escolhe como fonte é o mesmo que sobe no Google. Em três meses, as visitas da DHL vindas da busca ficaram quase sete vezes maiores.</p></div>
  <div class="trf">
    <div aria-live="polite">
      <span class="trf-n tn" id="trf-n">+585%</span>
      <span class="trf-l" id="trf-l">de visitas vindas do Google em 3 meses</span>
      <span class="trf-d tn" id="trf-d">de 1.570 para 10.758 por mês</span>
      <div class="seg" role="group" aria-label="Indicador" id="seg-trf"><button type="button" data-k="c" aria-pressed="true">Visitas</button><button type="button" data-k="i" aria-pressed="false">Aparições</button></div>
    </div>
    <div>
      <div class="mes" id="mes" role="img" aria-label="Total por mês, do início ao terceiro mês"></div>
      <div class="mes-x" id="mes-x" aria-hidden="true"></div>
    </div>
  </div>
</section>

<section class="sec rosa frame" id="f5" aria-labelledby="t-cmp">
  <div class="cab"><div><p class="eyebrow">Concorrência</p><h2 class="h2" id="t-cmp">Na IA, não vence o maior. <span class="it">Vence a melhor fonte.</span></h2></div>
    <p class="lead">A DHL disputa o Brasil com duas gigantes globais de marca tão forte quanto a dela. Em menos de três meses, passou a ser mais citada pela IA do que as duas juntas. Se a sua marca não ocupa esse espaço, um concorrente ocupa.</p></div>
  <div class="cmps" id="cmps">
    <div class="cmp eu"><div class="cmp-t"><img src="@@DHLN@@" alt="DHL Express"><span>conteúdo do Brasil</span></div><div class="cmp-b"><i data-w="70"></i><b class="tn">1.335</b></div></div>
    <div class="cmp"><div class="cmp-t"><strong>Concorrente global A</strong><span>páginas do Brasil</span></div><div class="cmp-b"><i data-w="36.3"></i><b class="tn">693</b></div></div>
    <div class="cmp"><div class="cmp-t"><strong>Concorrente global B</strong><span>páginas do Brasil</span></div><div class="cmp-b"><i data-w="10.7"></i><b class="tn">205</b></div></div>
  </div>
  <div class="ritmo">
    <div class="num"><span class="n tn">1,9×</span><span class="l">as citações da principal concorrente</span></div>
    <div class="num"><span class="n tn">6,5×</span><span class="l">as citações da segunda</span></div>
    <div class="num"><span class="n tn">5×</span><span class="l">o ritmo de crescimento: +175% em 24 dias, contra +35% da principal concorrente</span></div>
  </div>
</section>

<section class="sec escuro frame" id="f6" aria-labelledby="t-agr">
  <div class="cab"><div><p class="eyebrow">Resultado na DHL</p><h2 class="h2" id="t-agr">A DHL virou <span class="it">fonte da IA.</span></h2></div>
    <p class="lead">Além de mais citada, a DHL passou a ser a fonte das respostas e a aparecer para quem ainda não buscava a marca.</p></div>
  <div class="agr">
    <div class="ag"><span class="n tn">50%</span><span class="l">das respostas de IA do Google que citam a DHL no Brasil usam o conteúdo trabalhado pela Núcleo</span><span class="d">326 de 651 respostas</span></div>
    <div class="ag"><span class="n tn">7×</span><span class="l">mais respostas de IA do Google usando a DHL como fonte, em cinco semanas</span><span class="d">de 44 para 326 respostas</span></div>
    <div class="ag"><span class="n tn">+126%</span><span class="l">de aparições da DHL em buscas sem o nome da marca, em um mês</span><span class="d">de 155 mil para 350 mil aparições</span></div>
    <div class="ag val"><span class="tag">Validação</span><h3>Por que este case importa</h3>
      <ul>
        <li><b>Marca global</b> em um dos mercados mais disputados do país, a logística internacional.</li>
        <li><b>Concorrentes do mesmo porte</b>, com marcas tão fortes quanto, ficaram para trás.</li>
        <li><b>Resultado em menos de 3 meses</b>, não em anos.</li>
        <li><b>Medição independente</b>, com Ahrefs, Google Search Console e DataForSEO.</li>
      </ul>
    </div>
  </div>
</section>

<div class="f9" id="f7">
<section class="sec" aria-labelledby="t-cta">
  <div class="cta2">
    <div class="cta2-a">
      <p class="eyebrow">Auditoria de GEO</p>
      <h2 class="h2" id="t-cta">Quem a IA cita <span class="it">no seu mercado?</span></h2>
      <p class="cta2-k">Quanto antes a sua marca vira fonte, mais difícil fica tirar esse lugar dela.</p>
    </div>
    <div class="cta2-b">
      <p class="cta2-t">Antes de investir, veja onde você está. A auditoria mostra:</p>
      <ol class="cta2-l">
        <li><span>01</span>Em quais perguntas a sua marca já aparece nas respostas de IA</li>
        <li><span>02</span>Em quais só o concorrente aparece</li>
        <li><span>03</span>O que fazer primeiro para virar fonte</li>
      </ol>
      <div class="acoes" style="margin-top:0"><a class="btn cta2-btn" href="@@U@@/auditoria-seo">Pedir auditoria de GEO →</a><a class="lk" href="@@U@@/servicos/geo">Conhecer o serviço de GEO</a></div>
    </div>
  </div>
</section>
<footer>
  <p class="ass">Núcleo. <span class="it">Crescimento que se sustenta.</span></p>
  <div class="fim">
    <nav aria-label="Rodapé"><a href="@@U@@/servicos">Serviços</a><a href="@@U@@/como-operamos">Como operamos</a><a href="@@U@@/arkhen">Arkhen</a><a href="@@U@@/conteudos">Conteúdos</a><a href="@@U@@/blog">Blog</a><a href="@@U@@/a-nucleo">A Núcleo</a><a href="@@U@@/contato">Contato</a><a href="@@U@@/privacidade">Privacidade</a></nav>
    <div class="fim-d"><nav aria-label="Redes sociais" class="redes"><a href="https://www.instagram.com/somosnucleo.ai/" target="_blank" rel="noopener" aria-label="Núcleo no Instagram" title="Instagram"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="5"></rect><circle cx="12" cy="12" r="4.2"></circle><circle cx="17.4" cy="6.6" r="1.1" fill="currentColor" stroke="none"></circle></svg></a><a href="https://www.linkedin.com/company/somos-nucleo/" target="_blank" rel="noopener" aria-label="Núcleo no LinkedIn" title="LinkedIn"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2"><path fill="currentColor" stroke="none" d="M20.45 20.45h-3.55v-5.57c0-1.33-.03-3.04-1.85-3.04-1.86 0-2.14 1.45-2.14 2.94v5.67H9.35V9h3.41v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.46v6.28zM5.34 7.43a2.06 2.06 0 1 1 0-4.12 2.06 2.06 0 0 1 0 4.12zM7.12 20.45H3.56V9h3.56v11.45z"></path></svg></a><a href="https://www.tiktok.com/@somosnucleo.ai" target="_blank" rel="noopener" aria-label="Núcleo no TikTok" title="TikTok"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2"><path fill="currentColor" stroke="none" transform="translate(3 3) scale(.75)" d="M12.53.02c1.31-.02 2.61-.01 3.91-.02.08 1.53.63 3.09 1.75 4.17 1.12 1.11 2.7 1.62 4.24 1.79v4.03c-1.44-.05-2.89-.35-4.2-.97-.57-.26-1.1-.59-1.62-.93-.01 2.92.01 5.84-.02 8.75-.08 1.4-.54 2.79-1.35 3.94-1.31 1.92-3.58 3.17-5.91 3.21-1.43.08-2.86-.31-4.08-1.03-2.02-1.19-3.44-3.37-3.65-5.71-.02-.5-.03-1-.01-1.49.18-1.9 1.12-3.72 2.58-4.96 1.66-1.44 3.98-2.13 6.15-1.72.02 1.48-.04 2.96-.04 4.44-.99-.32-2.15-.23-3.02.37-.63.41-1.11 1.04-1.36 1.75-.21.51-.15 1.07-.14 1.61.24 1.64 1.82 3.02 3.5 2.87 1.12-.01 2.19-.66 2.77-1.61.19-.33.4-.67.41-1.06.1-1.79.06-3.57.07-5.36.01-4.03-.01-8.05.02-12.07z"></path></svg></a><a href="https://x.com/somosnucleoai" target="_blank" rel="noopener" aria-label="Núcleo no X" title="X"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2"><path fill="currentColor" stroke="none" transform="translate(3 3) scale(.75)" d="M18.9 1.15h3.68l-8.04 9.19L24 22.85h-7.41l-5.8-7.58-6.64 7.58H.47l8.6-9.83L0 1.15h7.59l5.24 6.93zM17.61 20.64h2.04L6.49 3.24H4.3z"></path></svg></a></nav><span class="c">© 2026 Núcleo · AI Marketing Agency · São Paulo</span></div>
  </div>
</footer>
</div>

<script>
(function(){
var $=function(s){return document.querySelector(s)};
var calmo=false; try{calmo=matchMedia('(prefers-reduced-motion: reduce)').matches}catch(e){}
function fmt(n,d){return n.toLocaleString('pt-BR',{minimumFractionDigits:d||0,maximumFractionDigits:d||0})}
function anima(el,de,para,d,pre,suf,ms){
  if(calmo||de===para){el.textContent=(pre||'')+fmt(para,d)+(suf||'');return}
  var t0=performance.now(); cancelAnimationFrame(el._r);
  (function passo(t){var k=Math.max(0,Math.min(1,(t-t0)/(ms||600))); k=1-Math.pow(1-k,3);
    el.textContent=(pre||'')+fmt(de+(para-de)*k,d)+(suf||''); if(k<1) el._r=requestAnimationFrame(passo)})(t0);
}
function seg(id,fn){var g=$(id); g.addEventListener('click',function(e){var b=e.target.closest('button'); if(!b) return;
  [].forEach.call(g.children,function(x){x.setAttribute('aria-pressed',x===b?'true':'false')}); fn(b.getAttribute('data-k'))})}

/* números que contam ao entrar na tela (o valor final já está escrito no HTML) */
if('IntersectionObserver' in window && !calmo){
  var io=new IntersectionObserver(function(es){es.forEach(function(e){ if(!e.isIntersecting) return; io.unobserve(e.target);
    var el=e.target; anima(el,0,parseFloat(el.dataset.to),+(el.dataset.dec||0),el.dataset.pre||'',el.dataset.suf||'',1100)})},{threshold:.6});
  [].forEach.call(document.querySelectorAll('[data-to]'),function(el){io.observe(el)});
}

/* curvas de fundo dos cartões */
[].forEach.call(document.querySelectorAll('svg.sp'),function(sv){var v=sv.dataset.s.split(',').map(Number), mx=Math.max.apply(null,v), c=sv.dataset.c;
  var p=v.map(function(x,i){return (i/(v.length-1)*100).toFixed(1)+','+(96-x/mx*88).toFixed(1)}).join(' ');
  sv.setAttribute('viewBox','0 0 100 100'); sv.setAttribute('preserveAspectRatio','none');
  sv.innerHTML='<polygon points="0,100 '+p+' 100,100" fill="'+c+'" fill-opacity=".14"/><polyline points="'+p+'" fill="none" stroke="'+c+'" stroke-width="3" stroke-linejoin="round" stroke-linecap="round" vector-effect="non-scaling-stroke"/>'});

/* linha do tempo das citações */
var S=[{d:'início',t:'No início',x:0,c:91},{d:'3 semanas',t:'Após 3 semanas',x:20,c:220},{d:'6 semanas',t:'Após 6 semanas',x:40,c:486},{d:'9 semanas',t:'Após 9 semanas',x:64,c:1335},{d:'11 semanas',t:'Após 11 semanas',x:77,c:1794}];
var TOPO=2000, G=$('#graf'), atual=4, toca=null;
var P=S.map(function(s){return [s.x/77*100,100-s.c/TOPO*100]});
function pts(a){return a.map(function(p){return p[0].toFixed(2)+','+p[1].toFixed(2)}).join(' ')}
$('#g-tudo').setAttribute('points',pts(P));
S.forEach(function(s,i){var lado=i===0?' ini':(i===S.length-1?' fim':'');
  var d=document.createElement('div'); d.className='pt'+lado; d.style.left=P[i][0]+'%'; d.style.top=P[i][1]+'%';
  d.innerHTML='<span class="v tn">'+fmt(s.c)+'</span><button type="button" aria-label="'+s.t+': '+fmt(s.c)+' citações"></button>';
  d.querySelector('button').addEventListener('click',function(){para(); vai(i)}); G.appendChild(d);
  var t=document.createElement('span'); t.className='dt tn'+lado; t.style.left=P[i][0]+'%'; t.textContent=s.d; G.appendChild(t)});
function vai(i){var ant=S[atual], s=S[i]; atual=i;
  $('#g-ate').setAttribute('points',pts(P.slice(0,i+1)));
  $('#g-area').setAttribute('points',P[0][0]+',100 '+pts(P.slice(0,i+1))+' '+P[i][0].toFixed(2)+',100');
  $('#g-cur').style.left=P[i][0]+'%';
  [].forEach.call(G.querySelectorAll('.pt'),function(el,k){el.classList.toggle('on',k===i); el.classList.toggle('ja',k<=i)});
  [].forEach.call(G.querySelectorAll('.dt'),function(el,k){el.classList.toggle('on',k===i)});
  $('#tl-d').textContent=s.t;
  anima($('#tl-n'),ant.c,s.c,0);
  $('#tl-x').textContent=i===0?'1×':fmt(s.c/91,1)+'×';
  $('#tl-g').textContent=i===0?'início':'+'+fmt((s.c/S[i-1].c-1)*100,0)+'%';
  $('#tl-t').textContent=s.x;
  $('#tl-range').value=i}
function para(){clearInterval(toca); toca=null; $('#tl-play').textContent='▶ Reproduzir'}
$('#tl-range').addEventListener('input',function(){para(); vai(+this.value)});
$('#tl-play').addEventListener('click',function(){ if(toca){para();return}
  this.textContent='❚❚ Pausar'; vai(0); var i=0; toca=setInterval(function(){i++; vai(i); if(i>=S.length-1) para()},1300)});
vai(4);

/* tráfego orgânico por mês */
var M={c:{v:[1570,2896,6207,10758],n:585,l:'de visitas vindas do Google em 3 meses',d:'de 1.570 para 10.758 por mês'},
       i:{v:[132119,200353,504188,984114],n:645,l:'de aparições nos resultados do Google em 3 meses',d:'de 132 mil para 984 mil por mês'}};
var MN=['início','1 mês depois','2 meses depois','3 meses depois'], mes=$('#mes'), mesK='c';
MN.forEach(function(){var c=document.createElement('div'); c.className='c'; c.innerHTML='<b class="tn"></b><i></i>'; mes.appendChild(c)});
function mesVai(k){var m=M[k], mx=m.v[3], ant=M[mesK].n; mesK=k;
  [].forEach.call(mes.children,function(c,i){c.querySelector('b').textContent=k==='i'?fmt(m.v[i]/1000,0)+' mil':fmt(m.v[i]); c.querySelector('i').style.height=(m.v[i]/mx*84)+'%'});
  $('#mes-x').innerHTML=MN.map(function(n,i){return '<span>'+n+'<small>'+(i===0?'ponto de partida':fmt(m.v[i]/m.v[0],1)+'× o início')+'</small></span>'}).join('');
  anima($('#trf-n'),ant,m.n,0,'+','%',500); $('#trf-l').textContent=m.l; $('#trf-d').textContent=m.d}
mesVai('c'); seg('#seg-trf',mesVai);

/* concorrência: as barras crescem ao entrar na tela */
var barras=[].slice.call(document.querySelectorAll('#cmps i'));
barras.forEach(function(b){b.style.width=b.dataset.w+'%'});
if('IntersectionObserver' in window && !calmo){
  if($('#cmps').getBoundingClientRect().top>=innerHeight){barras.forEach(function(b){b.style.width='0%'});
    var io2=new IntersectionObserver(function(es){ if(es[0].isIntersecting){io2.disconnect(); barras.forEach(function(b,i){setTimeout(function(){b.style.width=b.dataset.w+'%'},i*160)})}},{threshold:.35});
    io2.observe($('#cmps'))}
}
})();
</script>
</body>
</html>
'''
FITA = '<span><b>20×</b> citações em IA</span><span><b>+585%</b> visitas pelo Google</span><span><b>+645%</b> aparições no Google</span><span><b>50%</b> das respostas de IA que citam a DHL</span><span><b>20 → 584</b> buscas no top 3</span><span><b>0 → 63</b> sites indicando o conteúdo</span><span><b>1,9×</b> a principal concorrente</span>'
SITE_MODO = len(sys.argv) > 2 and sys.argv[2] == "site"
HEAD_ART = '<meta charset="utf-8">\n<title>Case DHL Express GEO</title>\n<meta name="claude:search" content="Proposta de página de case para o site da Núcleo, voltada a quem avalia contratar GEO, com o caso da DHL Express no Brasil como prova. Sete quadros de uma tela cada: abertura com a logo da DHL, seis números de crescimento, linha do tempo interativa das citações em IA, tráfego orgânico por mês, comparação com concorrentes e o que o resultado agrega. Visual do site em azul-marinho, claro e rosa. Também chamada de estudo de caso ou case de GEO.">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,300..800&family=Instrument+Serif:ital@0;1&family=Outfit:wght@400..700&display=swap">\n<style>@@CSS@@</style>'
HEAD_SITE = '<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>Case DHL Express: 20 vezes mais citações em IA com GEO · Núcleo</title>\n<meta name="description" content="Em menos de três meses, a DHL Express passou a ser citada 20 vezes mais nas respostas de IA no Brasil, à frente de duas concorrentes globais. Veja os números do case de GEO da Núcleo.">\n<link rel="canonical" href="https://somosnucleo.ai/cases/dhl-geo">\n<meta name="robots" content="index, follow, max-image-preview:large">\n<meta property="og:type" content="website">\n<meta property="og:site_name" content="Núcleo">\n<meta property="og:locale" content="pt_BR">\n<meta property="og:title" content="Case DHL Express: 20 vezes mais citações em IA com GEO · Núcleo">\n<meta property="og:description" content="Em menos de três meses, a DHL Express passou a ser citada 20 vezes mais nas respostas de IA no Brasil, à frente de duas concorrentes globais. Veja os números do case de GEO da Núcleo.">\n<meta property="og:url" content="https://somosnucleo.ai/cases/dhl-geo">\n<meta property="og:image" content="https://somosnucleo.ai/img/og/servicos-geo.png">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:title" content="Case DHL Express: 20 vezes mais citações em IA com GEO · Núcleo">\n<meta name="twitter:description" content="Em menos de três meses, a DHL Express passou a ser citada 20 vezes mais nas respostas de IA no Brasil, à frente de duas concorrentes globais. Veja os números do case de GEO da Núcleo.">\n<meta name="twitter:image" content="https://somosnucleo.ai/img/og/servicos-geo.png">\n<meta name="theme-color" content="#001B2E">\n<script type="application/ld+json">{"@context": "https://schema.org", "@graph": [{"@type": "WebPage", "@id": "https://somosnucleo.ai/cases/dhl-geo#pagina", "url": "https://somosnucleo.ai/cases/dhl-geo", "name": "Case DHL Express: 20 vezes mais citações em IA com GEO · Núcleo", "description": "Em menos de três meses, a DHL Express passou a ser citada 20 vezes mais nas respostas de IA no Brasil, à frente de duas concorrentes globais. Veja os números do case de GEO da Núcleo.", "inLanguage": "pt-BR", "isPartOf": {"@id": "https://somosnucleo.ai/#site"}, "breadcrumb": {"@id": "https://somosnucleo.ai/cases/dhl-geo#trilha"}}, {"@type": "BreadcrumbList", "@id": "https://somosnucleo.ai/cases/dhl-geo#trilha", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Núcleo", "item": "https://somosnucleo.ai/"}, {"@type": "ListItem", "position": 2, "name": "GEO", "item": "https://somosnucleo.ai/servicos/geo"}, {"@type": "ListItem", "position": 3, "name": "Case DHL Express", "item": "https://somosnucleo.ai/cases/dhl-geo"}]}]}</script>\n<link rel="icon" href="/favicon.svg?v=2" type="image/svg+xml">\n<link rel="icon" href="/favicon-32.png?v=2" sizes="32x32" type="image/png">\n<link rel="apple-touch-icon" href="/apple-touch-icon.png?v=2">\n<link rel="preload" href="/fonts/bricolage-grotesque-latin.woff2" as="font" type="font/woff2" crossorigin>\n<link rel="preload" href="/fonts/outfit-latin.woff2" as="font" type="font/woff2" crossorigin>\n<link rel="preload" href="/fonts/instrument-serif-italic-latin.woff2" as="font" type="font/woff2" crossorigin>\n<script async src="/js/medicao.js"></script>\n<style>@font-face { font-family: \'Bricolage Grotesque\'; font-style: normal; font-weight: 300 800; font-display: swap; src: url(/fonts/bricolage-grotesque-latin-ext.woff2) format(\'woff2\'); unicode-range: U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF; }\n@font-face { font-family: \'Bricolage Grotesque\'; font-style: normal; font-weight: 300 800; font-display: swap; src: url(/fonts/bricolage-grotesque-latin.woff2) format(\'woff2\'); unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD; }\n@font-face { font-family: \'Instrument Serif\'; font-style: italic; font-weight: 400; font-display: swap; src: url(/fonts/instrument-serif-italic-latin-ext.woff2) format(\'woff2\'); unicode-range: U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF; }\n@font-face { font-family: \'Instrument Serif\'; font-style: italic; font-weight: 400; font-display: swap; src: url(/fonts/instrument-serif-italic-latin.woff2) format(\'woff2\'); unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD; }\n@font-face { font-family: \'Instrument Serif\'; font-style: normal; font-weight: 400; font-display: swap; src: url(/fonts/instrument-serif-latin-ext.woff2) format(\'woff2\'); unicode-range: U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF; }\n@font-face { font-family: \'Instrument Serif\'; font-style: normal; font-weight: 400; font-display: swap; src: url(/fonts/instrument-serif-latin.woff2) format(\'woff2\'); unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD; }\n@font-face { font-family: \'Outfit\'; font-style: normal; font-weight: 400 700; font-display: swap; src: url(/fonts/outfit-latin-ext.woff2) format(\'woff2\'); unicode-range: U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF; }\n@font-face { font-family: \'Outfit\'; font-style: normal; font-weight: 400 700; font-display: swap; src: url(/fonts/outfit-latin.woff2) format(\'woff2\'); unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD; }\n@@CSS@@</style>'
T = T.replace("@@HEAD@@", HEAD_SITE if SITE_MODO else HEAD_ART)
if SITE_MODO:
    T = T.replace("@@U@@", "").replace("@@DHLR@@", "/img/clientes/dhl-vermelho.png").replace("@@DHLN@@", "/img/clientes/dhl.webp")
H = (T.replace("@@FITA2@@", FITA.replace("<span>", '<span aria-hidden="true">')).replace("@@FITA@@", FITA).replace("@@CSS@@", CSS).replace("@@U@@", "https://somosnucleo.ai").replace("@@LOGO@@", LOGO)
      .replace("@@DHLR@@", b64(SITE + "/img/clientes/dhl-vermelho.png", "image/png")).replace("@@DHLN@@", b64(SITE + "/img/clientes/dhl.webp", "image/webp")))
assert "@@" not in H
open(sys.argv[1], "w", encoding="utf-8").write(H); print(len(H))

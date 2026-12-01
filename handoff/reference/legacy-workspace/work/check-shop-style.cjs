const fs=require('fs');
const {chromium}=require('C:/Users/sepni/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
(async()=>{
 const browser=await chromium.launch({headless:true,channel:'msedge'});
 const page=await browser.newPage({viewport:{width:1600,height:1000},deviceScaleFactor:1,offline:true});
 const errors=[],requests=[],checks=[];page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(/^https?:/.test(r.url()))requests.push(r.url());});
 await page.goto('file:///C:/Users/sepni/OneDrive/Desktop/2026-10-17/oc/outputs/So_do_Shop_MB_KhoMMO.html');
 await page.waitForFunction(()=>window.shopStyleMapState);await page.waitForTimeout(250);
 const assert=(truth,message)=>{if(!truth)throw Error(message);checks.push(message);};
 assert(await page.locator('[data-node]').count()===25,'All 25 nodes render offline');
 const geometry=await page.evaluate(()=>{
   const nodes=[...document.querySelectorAll('[data-node]')],overflow=[];
   for(const el of nodes){const b=el.getBoundingClientRect();for(const child of el.querySelectorAll('.node-title,.node-subtitle')){const r=child.getBoundingClientRect();if(r.bottom>b.bottom||r.left<b.left||r.right>b.right)overflow.push({id:el.dataset.node,text:child.textContent});}}
   const rects=nodes.map(el=>({id:el.dataset.node,x:parseFloat(el.style.left),y:parseFloat(el.style.top),w:parseFloat(el.style.width),h:parseFloat(el.style.height)})),overlaps=[];
   for(let i=0;i<rects.length;i++)for(let j=i+1;j<rects.length;j++){const a=rects[i],b=rects[j];if(a.x<b.x+b.w&&a.x+a.w>b.x&&a.y<b.y+b.h&&a.y+a.h>b.y)overlaps.push([a.id,b.id]);}
   const crossings=[];for(const edge of document.querySelectorAll('[data-edge]')){const ends=edge.dataset.edge.split('--'),len=edge.getTotalLength(),cross=new Set();for(let d=4;d<len-4;d+=8){const p=edge.getPointAtLength(d);for(const r of rects)if(!ends.includes(r.id)&&p.x>r.x+2&&p.x<r.x+r.w-2&&p.y>r.y+2&&p.y<r.y+r.h-2)cross.add(r.id);}if(cross.size)crossings.push({edge:edge.dataset.edge,nodes:[...cross]});}
   return{overflow,overlaps,crossings};
 });
 console.log('Geometry:',JSON.stringify(geometry));
 assert(geometry.overlaps.length===0,'Node boxes do not overlap');
 assert(geometry.overflow.length===0,'Node labels fit their boxes');
 assert(geometry.crossings.length===0,'Wires avoid unrelated boxes');
 await page.screenshot({path:'C:/Users/sepni/OneDrive/Desktop/2026-10-17/oc/work/shop-style-buy.png'});
 await page.locator('[data-region="supply"]').click();await page.waitForTimeout(180);
 await page.screenshot({path:'C:/Users/sepni/OneDrive/Desktop/2026-10-17/oc/work/shop-style-supply.png'});
 await page.locator('#show-details').click();await page.locator('#node-picker').selectOption('kho-buy');
 assert((await page.locator('#detail-title').innerText()).includes('KhoMMO'),'Node picker opens supplier detail');
 assert((await page.locator('#notes').innerText()).includes('ví VND'),'Supplier detail separates wallet payment');
 const neighbor=await page.locator('#connections [data-link-node="kho-track"]').first();await neighbor.click();
 assert((await page.evaluate(()=>shopStyleMapState())).selected==='kho-track','Connected node navigation works');
 await page.locator('#close').click();await page.locator('[data-region="pay"]').click();
 assert((await page.evaluate(()=>shopStyleMapState())).region==='pay','Region navigation changes camera');
 await page.locator('#show-details').click();await page.locator('#node-picker').selectOption('matching');await page.locator('#close').click();
 await page.locator('[data-region="buy"]').click();
 const box=await page.locator('[data-node="order"]').boundingBox();
 const before=await page.locator('[data-edge="order--qr"]').getAttribute('d');
 await page.mouse.move(box.x+box.width/2,box.y+35);await page.mouse.down();await page.mouse.move(box.x+box.width/2+35,box.y+60,{steps:6});await page.mouse.up();
 let s=await page.evaluate(()=>shopStyleMapState());assert(s.offsets.order&&s.offsets.order.x>10,'Dragging a box moves it');
 assert(before!==await page.locator('[data-edge="order--qr"]').getAttribute('d'),'Wires stay attached when box moves');
 const v=await page.locator('#viewport').boundingBox(),c={...(await page.evaluate(()=>shopStyleMapState())).camera};
 await page.mouse.move(v.x+8,v.y+8);await page.mouse.down();await page.mouse.move(v.x+60,v.y+37,{steps:6});await page.mouse.up();
 s=await page.evaluate(()=>shopStyleMapState());assert(s.camera.x-c.x>40,'Dragging background pans camera');
 const z=s.camera.z;await page.locator('#zoom-in').click();assert((await page.evaluate(()=>shopStyleMapState())).camera.z>z,'Zoom button updates map');
 await page.locator('#reset').click();assert(Object.keys((await page.evaluate(()=>shopStyleMapState())).offsets).length===0,'Reset restores node layout');
 await page.locator('#help').click();assert(await page.locator('#help-dialog').isVisible(),'Help dialog opens');await page.keyboard.press('Escape');
 await page.locator('[data-region="all"]').click();
 const vector=await page.evaluate(()=>shopStyleMapExport());fs.writeFileSync('C:/Users/sepni/OneDrive/Desktop/2026-10-17/oc/outputs/So_do_Shop_MB_KhoMMO.svg',vector);
 assert(vector.includes('Tiền khách vào MB')&&vector.includes('<svg'),'SVG export includes diagram and payment distinction');
 await page.setViewportSize({width:390,height:850});await page.waitForTimeout(250);
 assert(await page.evaluate(()=>document.documentElement.scrollWidth===innerWidth),'Mobile toolbar fits screen');
 await page.locator('#show-details').click();assert(await page.locator('#drawer').isVisible(),'Mobile details open');
 const m=await page.locator('#drawer').boundingBox();assert(m.x>=0&&m.x+m.width<=390,'Mobile detail panel stays inside screen');
 await page.setViewportSize({width:320,height:850});await page.waitForTimeout(200);
 assert(await page.evaluate(()=>document.documentElement.scrollWidth===innerWidth),'320px layout has no horizontal page overflow');
 assert(errors.length===0,'No JavaScript errors');assert(requests.length===0,'No network dependencies or API calls');
 fs.writeFileSync('C:/Users/sepni/OneDrive/Desktop/2026-10-17/oc/work/shop-style-qa.json',JSON.stringify({checks,errors,requests,geometry},null,2));
 const image=await browser.newPage({viewport:{width:3190,height:1750},deviceScaleFactor:1});await image.goto('file:///C:/Users/sepni/OneDrive/Desktop/2026-10-17/oc/outputs/So_do_Shop_MB_KhoMMO.svg');await image.locator('svg').screenshot({path:'C:/Users/sepni/OneDrive/Desktop/2026-10-17/oc/outputs/So_do_Shop_MB_KhoMMO.png'});
 console.log(JSON.stringify({checks,errors,requests},null,2));await browser.close();
})().catch(e=>{console.error(e.stack);process.exit(1);});

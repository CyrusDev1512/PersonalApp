const fs = require('fs');
const path = require('path');
const { chromium } = require('C:/Users/sepni/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');

(async () => {
  let browser;
  try { browser=await chromium.launch({headless:true}); }
  catch(e) { browser=await chromium.launch({headless:true,channel:'msedge'}); }
  const page=await browser.newPage({viewport:{width:800,height:1000},deviceScaleFactor:1});
  const errors=[];
  page.on('pageerror',err=>errors.push(err.message));
  await page.goto('file:///C:/Users/sepni/OneDrive/Desktop/2026-10-17/oc/work/shop-system-map-preview.html');
  const frame=page.frameLocator('iframe');
  await frame.locator('#shop-map-oct18[data-visible-nodes="30"]').waitFor({timeout:15000});
  const checks=[];
  async function dimensions(label){
    checks.push(await frame.locator('#shop-map-oct18').evaluate((r,label)=>{
      const graph=r.querySelector('#sm-graph');
      const host=r.querySelector('#sm-graph-host');
      const overlap=[];
      const nodes=[...r.querySelectorAll('[data-node]')].map(el=>({id:el.dataset.node,box:el.getBoundingClientRect()}));
      for(let i=0;i<nodes.length;i++)for(let j=i+1;j<nodes.length;j++){
        const a=nodes[i].box,b=nodes[j].box;
        if(a.left<b.right&&a.right>b.left&&a.top<b.bottom&&a.bottom>b.top)overlap.push([nodes[i].id,nodes[j].id]);
      }
      const overflow=[];
      for(const el of r.querySelectorAll('select,button,input,summary')){
        const b=el.getBoundingClientRect();
        if(b.width&&b.right>r.getBoundingClientRect().right+2)overflow.push({tag:el.tagName,text:el.textContent.slice(0,50),right:b.right});
      }
      const labelOverflow=[];
      for(const n of r.querySelectorAll('[data-node]')){
        const bg=n.querySelector('.sm-node-body').getBBox();
        for(const t of n.querySelectorAll('text')){
          const b=t.getBBox();
          if(b.x<0||b.y<0||b.x+b.width>bg.width||b.y+b.height>bg.height) labelOverflow.push({node:n.dataset.node,text:t.textContent});
        }
      }
      return {label,width:r.getBoundingClientRect().width,scrollWidth:r.scrollWidth,graphWidth:host.getBoundingClientRect().width,nodeCount:nodes.length,selected:r.dataset.selectedNode,overlap,overflow,labelOverflow};
    },label));
  }
  await dimensions('desktop overview');
  await frame.locator('#sm-node').selectOption('payment-inbox');
  await frame.locator('#sm-inspector-header').getByText(/N11/).waitFor();
  const paymentText=await frame.locator('#sm-steps').innerText();
  if(!paymentText.includes('lưu thành công'))throw Error('Payment inbox detail did not update');
  await frame.locator('#sm-flow').selectOption('account');
  const stepStart=await frame.locator('#sm-step-count').innerText();
  await frame.locator('#sm-next').click();
  const stepNext=await frame.locator('#sm-step-count').innerText();
  if(stepStart===stepNext)throw Error('Step navigation did not advance');
  await frame.locator('#sm-node').selectOption('credit');
  if(await frame.locator('#sm-flow').inputValue()!=='overview')throw Error('Hidden node selection failed to return to full map');
  await frame.locator('#sm-flow').selectOption('service');
  for(let i=0;i<8;i++)await frame.locator('#sm-next').click();
  if(!await frame.locator('#sm-next').isDisabled())throw Error('Last step should disable next');
  await dimensions('desktop service');
  await frame.locator('#sm-flow').selectOption('overview');
  await frame.locator('#sm-node').selectOption('orders');
  await frame.locator('#sm-roadmap').locator('summary').click();
  if(await frame.locator('.sm-phase').count()!==8)throw Error('Roadmap missing stages');
  await frame.locator('#sm-roadmap').locator('summary').click();
  await page.screenshot({path:'C:/Users/sepni/OneDrive/Desktop/2026-10-17/oc/work/shop-map-desktop.png',fullPage:true});
  await page.setViewportSize({width:384,height:900});
  await page.waitForTimeout(250);
  await dimensions('mobile overview');
  await frame.locator('#sm-flow').selectOption('late');
  await frame.locator('#sm-next').click();
  await dimensions('mobile late flow');
  await frame.locator('#sm-node').selectOption('matching');
  await page.screenshot({path:'C:/Users/sepni/OneDrive/Desktop/2026-10-17/oc/work/shop-map-mobile.png',fullPage:true});
  await page.setViewportSize({width:352,height:900});
  await frame.locator('#sm-flow').selectOption('overview');
  await dimensions('minimum content width 320');
  await page.setViewportSize({width:320,height:900});
  await dimensions('narrow host width 320');
  const result={errors,checks,interaction:{paymentDetail:true,stepNavigation:true,allNodeSelection:true,roadmapStages:8}};
  fs.writeFileSync('C:/Users/sepni/OneDrive/Desktop/2026-10-17/oc/work/shop-map-qa.json',JSON.stringify(result,null,2));
  console.log(JSON.stringify(result,null,2));
  await browser.close();
  if(errors.length||checks.some(c=>c.overlap.length||c.overflow.length||c.labelOverflow.length||c.scrollWidth>Math.ceil(c.width)+2))process.exitCode=1;
})().catch(err=>{console.error(err.stack);process.exitCode=1;});

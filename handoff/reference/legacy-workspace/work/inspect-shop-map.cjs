const {chromium}=require('C:/Users/sepni/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
(async()=>{
  const browser=await chromium.launch({headless:true,channel:'msedge'});
  const page=await browser.newPage({viewport:{width:800,height:1100},deviceScaleFactor:1});
  await page.goto('file:///C:/Users/sepni/OneDrive/Desktop/2026-10-17/oc/work/shop-system-map-preview.html');
  const frame=page.frameLocator('iframe');
  await frame.locator('#shop-map-oct18[data-visible-nodes="30"]').waitFor();
  await page.screenshot({path:'C:/Users/sepni/OneDrive/Desktop/2026-10-17/oc/work/shop-map-top.png'});
  await frame.locator('#sm-graph').screenshot({path:'C:/Users/sepni/OneDrive/Desktop/2026-10-17/oc/work/shop-map-graph.png'});
  console.log(await frame.locator('#sm-graph').evaluate(el=>({rect:el.getBoundingClientRect().toJSON(),transform:el.querySelector('[data-world]').getAttribute('transform'),fill:getComputedStyle(el.querySelector('.sm-node-body')).fill,stroke:getComputedStyle(el.querySelector('.sm-edge')).stroke,color:getComputedStyle(el).color,font:getComputedStyle(el.querySelector('text')).font,scrollY:window.scrollY})));
  await frame.locator('#sm-flow').selectOption('account');
  for(let i=0;i<5;i++)await frame.locator('#sm-next').click();
  await frame.locator('#sm-graph').screenshot({path:'C:/Users/sepni/OneDrive/Desktop/2026-10-17/oc/work/shop-map-payment-step.png'});
  await page.setViewportSize({width:352,height:950});
  await frame.locator('#sm-flow').selectOption('credit');
  await frame.locator('#sm-graph').screenshot({path:'C:/Users/sepni/OneDrive/Desktop/2026-10-17/oc/work/shop-map-mobile-graph.png'});
  await browser.close();
})().catch(e=>{console.error(e);process.exitCode=1;});

const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file:///tmp/print/horus_set.html');await p.evaluate(()=>document.fonts.ready);
console.log(await p.evaluate(()=>[...document.fonts].map(f=>f.family+':'+f.status).join(',')));
await p.pdf({path:'/tmp/print/horus_set.pdf',format:'Letter',preferCSSPageSize:true,displayHeaderFooter:true,headerTemplate:'<div></div>',
footerTemplate:'<div style="width:100%;text-align:center;font-size:9px;font-family:Georgia,serif;color:#444"><span class="pageNumber"></span></div>'});
await b.close();})();

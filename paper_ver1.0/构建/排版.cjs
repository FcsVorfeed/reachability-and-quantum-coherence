const fs=require('node:fs'), path=require('node:path'), {pathToFileURL}=require('node:url')
const root=path.resolve(__dirname,'..'), join=(...s)=>path.join(root,...s)
fs.mkdirSync(join('构建/tmp'), {recursive: true})
const md=require('markdown-it')({html:false,typographer:false,linkify:false}), katex=require('katex')
const {chromium}=require('playwright')
const read=(...s)=>fs.readFileSync(join(...s),'utf8')
const ka=path.dirname(require.resolve('katex/package.json'))
const css=fs.readFileSync(path.join(ka,'dist/katex.min.css'),'utf8').replace(/url\(fonts\/(.*?\.woff2)\) format\("woff2"\)[^;}]+/g,(_,n)=>'url(data:font/woff2;base64,'+fs.readFileSync(path.join(ka,'dist/fonts',n)).toString('base64')+') format("woff2")')
const parts=read('论文.md').trim().split(/\r?\n---\s*\r?\n/)
const titles=parts.map(s=>s.trim().split('\n')[0].replace(/^#+\s*/,'').trim())
const pad=n=>String(n).padStart(2,'0')
let count=0
const body=parts.map((part,idx)=>{
 const forms=[]
 // 空行保证独立公式与编号列表分离
 const clean=part.replace(/\$\$([\s\S]*?)\$\$|\$([^$\n]+?)\$/g,(_,display,inline)=>{
  let n=forms.length
  forms.push(katex.renderToString((display||inline).trim(),{throwOnError:true,strict:'error',displayMode:!!display,output:'html'}))
  count++
  return (display?'\n\n':'')+'EQ'+n+'QQ'+(display?'\n\n':'')
 })
 let html=md.render(clean).replace(/<p>(EQ\d+QQ)<\/p>/g,(_,s)=>s)
 html=html.replace(/EQ(\d+)QQ/g,(_,n)=>forms[Number(n)]).replace(/src="([^"]+\.svg)"/g,(_,src)=>'src="data:image/svg+xml;base64,'+fs.readFileSync(join(decodeURIComponent(src))).toString('base64')+'"')
 if(html.includes('**')||html.includes('EQ0QQ'))throw Error('markdown page '+(idx+1))
 return '<article id="p'+(idx+1)+'"><header><span>量子信息理论　 /　相干性与样本复杂度</span><div>研究论文　·　ver 1.0</div></header><main>'+html+'</main><footer><span>动力学可达性与相干性观测</span><b>'+pad(idx+1)+'　/　'+pad(parts.length)+'</b></footer></article>'
}).join('\n')
const tmpl='<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+titles[0]+'</title><!--KaTeX\n'+fs.readFileSync(path.join(ka,'LICENSE'),'utf8')+'--><style>'+css+'\n'+read('构建','排版.css')+'</style></head><body>'+body+'</body></html>'
console.log(parts.length,'页，公式',count)
fs.writeFileSync(join('构建/tmp/titles.json'),JSON.stringify(titles))
fs.writeFileSync(join('阅读版.html'),tmpl)
;(async()=>{
 const exe=process.env.BROWSER_EXE||''
 const browser=await chromium.launch({...(exe?{executablePath:exe}:{}),headless:true,args:['--disable-background-networking']})
 try{
 const pg=await browser.newPage({viewport:{width:1100,height:1300},offline:true})
 await pg.emulateMedia({media:'print'})
 await pg.goto(pathToFileURL(join('阅读版.html')).href)
 await pg.evaluate(async()=>{await document.fonts.ready})
 const result=await pg.evaluate(()=>{
   const r=x=>x.getBoundingClientRect()
   let styles='',stats=[]
   if([...document.images].some(im=>!im.naturalWidth))throw Error('figure')
   for(const page of document.querySelectorAll('article')){
    let m=page.querySelector('main'),foot=page.querySelector('footer'),size=17,line=1.83
    for(;size>=13;size-=.10){
     m.style.fontSize=size.toFixed(1)+'px'
     m.style.lineHeight=line.toFixed(3)
     if(r(m).bottom<=r(foot).top-16)break
     line=Math.max(1.56,line-.011)
    }
    styles+='#'+page.id+' main{font-size:'+m.style.fontSize+';line-height:'+line.toFixed(3)+'}\n'
    let errs=[]
    const nodes=[...m.querySelectorAll('.katex-display>.katex,.katex-display .base,.katex .tag,.katex:not(.katex-display>.katex),img,table,th,td,h2,h3,p,li')]
    for(const x of nodes)if(r(x).right>r(m).right+2||r(x).left<r(m).left-2)errs.push(x.textContent.slice(0,35))
    for(const k of m.querySelectorAll('.katex-display>.katex')){
      const tag=k.querySelector('.tag')
      if(tag&&[...k.querySelectorAll(':scope>.katex-html>.base')].some(x=>r(x).right>r(tag).left-4))errs.push('编号重叠'+k.textContent.slice(0,35))
    }
    stats.push([page.id,m.style.fontSize,Math.round(r(foot).top-r(m).bottom),errs])
   }
   return {styles,stats}
 })
 console.log('页码 字号 底部留白(px) 溢出项')
 console.log(result.stats.map(l=>l.join(' ')).join('\n'))
 fs.writeFileSync(join('阅读版.html'),tmpl.replace('</style>','@media print{'+result.styles+'}</style>'))
 await pg.pdf({path:join('构建/tmp/reading.pdf'),preferCSSPageSize:true,printBackground:true,tagged:true})
 await pg.emulateMedia({media:'screen'})
 for(const w of [375,800,1200]){
  await pg.setViewportSize({width:w,height:900})
  await pg.reload()
  await pg.evaluate(async()=>{await document.fonts.ready})
  const overflow=await pg.evaluate(()=>document.documentElement.scrollWidth-innerWidth)
  console.log('视口',w,'横向溢出',overflow)
 }
 if(result.stats.some(l=>l[2]<10||l[3].length))throw Error('检查排版')
 } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})

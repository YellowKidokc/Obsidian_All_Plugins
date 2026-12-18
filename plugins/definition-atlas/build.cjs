const fs=require('node:fs')
require('../semantic-ai/node_modules/esbuild').build({
 entryPoints:['atlas.js'],bundle:true,external:['obsidian'],format:'cjs',target:'es2022',outfile:'main.js',
 plugins:[{name:'normalize-markdown',setup(build){
   build.onLoad({filter:/\.md$/},({path})=>({contents:fs.readFileSync(path,'utf8').replace(/\r\n/g,'\n'),loader:'text'}))
 }}]
}).catch(()=>process.exit(1))

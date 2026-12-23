// junta imagens numa folha só: node 3d/folha.mjs saida.jpg larg cols a.png b.png ...
import {createRequire} from 'node:module'; const sharp=createRequire(import.meta.url)('sharp');
const [,,out,w,c,...f]=process.argv, W=+w,C=+c; const b=await Promise.all(f.map(x=>sharp(x).resize(W).toBuffer({resolveWithObject:true}))); const H=Math.max(...b.map(x=>x.info.height));
await sharp({create:{width:W*C,height:H*Math.ceil(f.length/C),channels:3,background:'#888'}}).composite(b.map((x,i)=>({input:x.data,left:(i%C)*W,top:Math.floor(i/C)*H}))).jpeg({quality:88}).toFile(out);

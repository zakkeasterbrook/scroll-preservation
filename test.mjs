// Run with Node 24. Minimal DOM stand-in for the offline page.
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import vm from 'node:vm'
const fields={}, boxes=[]
const document={getElementById:id=>fields[id]??={append(){}},createElement:t=>{
 const x={append(){}}
 if(t==='input')boxes.push(x)
 return x
}}
const script=readFileSync(new URL('index.html',import.meta.url),'utf8').split('<script>')[1].split('</script>')[0]
vm.runInNewContext(script,{document,crypto,TextEncoder,TextDecoder,alert:assert.fail})
for(const text of ['A','AB','π 🌱\nZakk']){
 document.getElementById('source').value=text
 await fields.seal.onclick()
 for(let mask=0;mask<8;mask++){
  boxes.forEach((x,i)=>x.checked=!!(mask&(1<<i)))
  for(const tamper of [false,true]){
   document.getElementById('flip').checked=tamper
   await fields.recover.onclick()
   const enough=boxes.filter(x=>x.checked).length>=2
   assert.equal(fields.result.textContent,enough&&!tamper?text:'')
   assert.match(fields.status.textContent,!enough?/Insufficient/:tamper?/failed/:/Recovered/)
  }
 }
}
console.log('48 recovery checks passed')

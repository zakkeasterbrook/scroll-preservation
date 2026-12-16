const c=require('node:crypto'), fs=require('node:fs'), assert=require('node:assert/strict')
const sha=x=>c.createHash('sha256').update(x).digest('hex')
async function run(){
 const [receipt,pub,key,urls,expected]=process.argv.slice(2)
 const m=JSON.parse(receipt), parts={}
 for(const [n,url] of Object.entries(JSON.parse(urls))){
  const r=await fetch(url,{cache:'no-store',signal:AbortSignal.timeout(15000)})
  console.log(n,r.status)
  if(n==='A'){assert(!r.ok);continue}
  assert(r.ok)
  parts[n]=Buffer.from(await r.arrayBuffer())
  assert.equal(sha(parts[n]),m.fragments[n])
 }
 const {B,C}=parts
 assert.equal(B.length,C.length)
 const A=C.map((v,i)=>v^B[i])
 assert.equal(sha(A),m.fragments.A)
 const ct=Buffer.concat([A,B]).subarray(0,m.length)
 const dec=c.createDecipheriv('aes-256-gcm',Buffer.from(key,'base64'),Buffer.from(m.nonce,'hex'))
 dec.setAuthTag(ct.subarray(-16))
 const data=Buffer.concat([dec.update(ct.subarray(0,-16)),dec.final()])
 assert.equal(sha(data),expected)
 assert.equal(sha(data),m.sha256)
 const pk=c.createPublicKey({key:{kty:'OKP',crv:'Ed25519',x:Buffer.from(pub,'base64').toString('base64url')},format:'jwk'})
 assert(c.verify(null,data,pk,Buffer.from(m.signature,'hex')))
 fs.writeFileSync('restored.pdf',data,{flag:'wx'})
 console.log('verified',data.length,sha(data))
}
run().catch(e=>{console.error(e.message);process.exitCode=1})
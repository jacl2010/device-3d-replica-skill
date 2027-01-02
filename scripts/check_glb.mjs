// Run from the project that provides three. Static, uncompressed, texture-free GLBs.
import {readFileSync} from 'node:fs'
import {createRequire} from 'node:module'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {gunzipSync} from 'node:zlib'
import {parseArgs} from 'node:util'

const {positionals,values} = parseArgs({allowPositionals:true,options:{
  baseline:{type:'string'},allow:{type:'string'},root:{type:'string'},html:{type:'string'},exclude:{type:'string'},count:{type:'string'}
}})
if(positionals.length!==1) throw Error('Usage: node check_glb.mjs model.glb [--root NAME] [--exclude REGEX] [--count N] [--html page.html] [--baseline old.json --allow REGEX]')
const req=createRequire(resolve('package.json'))
const {GLTFLoader}=await import(pathToFileURL(req.resolve('three/addons/loaders/GLTFLoader.js')))
const {Box3}=await import(pathToFileURL(req.resolve('three/src/math/Box3.js')))
const {LoadingManager}=await import(pathToFileURL(req.resolve('three/src/loaders/LoadingManager.js')))
const bytes=readFileSync(positionals[0])
const manager=new LoadingManager()
manager.setURLModifier(()=>{throw Error('External resources and textures unsupported')})
const {scene}=await new GLTFLoader(manager).parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.length),'')
const root=values.root ? scene.getObjectByName(values.root) : scene.children.length===1 ? scene.children[0] : scene
if(!root || !root.children.length) throw Error('Select an assembly root with direct child groups')
scene.updateMatrixWorld(true)
const exclude=values.exclude && new RegExp(values.exclude)
const total=new Box3()
const mm=v=>v.toArray().map(x=>Number((x*1000).toFixed(4)))
const bounds=box=>({min:mm(box.min),max:mm(box.max),size:mm(box.max.clone().sub(box.min))})
const groups=[],empty=[],excluded=[]
for(const g of root.children){
  const name=g.userData.name??g.name
  if(exclude?.test(name)){excluded.push(name);continue}
  const box=new Box3().setFromObject(g,true)
  if(box.isEmpty()){empty.push(name);continue}
  if(![...box.min,...box.max].every(Number.isFinite)) throw Error('Invalid bounds: '+name)
  total.union(box)
  const {title,explode,layer}=g.userData
  groups.push({name,title,explode,layer,...bounds(box)})
}
if(!groups.length) throw Error('No measurable groups')
let embedded
if(values.html){
  embedded=false
  const html=readFileSync(values.html,'utf8')
  for(const match of html.matchAll(/<script\b[^>]*>\s*(H4sI[\w+/=\s]+)<\/script>/gi)){
    const data=Buffer.from(match[1],'base64')
    if(data.readUInt32LE(data.length-4)!==bytes.length) continue
    if(gunzipSync(data,{maxOutputLength:bytes.length}).equals(bytes)){embedded=true;break}
  }
}
const changed=[]
if(values.baseline){
  const old=JSON.parse(readFileSync(values.baseline,'utf8'))
  if(old.unit!=='mm'||old.root!==root.name) throw Error('Baseline root or unit differs')
  const allowed=values.allow && new RegExp(values.allow)
  const byName=rows=>{
    const map=new Map(rows.map(row=>[row.name,row]))
    if(map.size!==rows.length) throw Error('Duplicate group names')
    return map
  }
  const before=byName(old.groups), after=byName(groups)
  for(const name of new Set([...before.keys(),...after.keys()])){
    const a=before.get(name), b=after.get(name)
    if(!a || !b || ['min','max'].some(k=>a[k].some((v,i)=>Math.abs(v-b[k][i])>0.001))){
      changed.push({name,allowed:!!allowed?.test(name)})
    }
  }
  const unexpected=changed.filter(row=>!row.allowed)
  if(unexpected.length){
    console.error('Unexpected bounds or membership changes:',unexpected.map(row=>row.name))
    process.exitCode=1
  }
}
console.log(JSON.stringify({changed,root:root.name,unit:'mm',count:groups.length,...bounds(total),embedded,empty,excluded,groups},null,2))
if(empty.length || embedded===false || (values.count!==undefined && Number(values.count)!==groups.length)){
  console.error('Check empty groups, embedded asset or expected count')
  process.exitCode=1
}

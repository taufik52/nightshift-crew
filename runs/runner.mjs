import fs from 'node:fs'; import {execSync} from 'node:child_process';
const dir=new URL('..',import.meta.url).pathname;
const stateF=dir+'runs/state.json', logF=dir+'runs/run.jsonl';
let s=fs.existsSync(stateF)?JSON.parse(fs.readFileSync(stateF,'utf8')):{started:new Date().toISOString(),cycle:0};
const end=new Date(s.started).getTime()+6*3600e3;
while(Date.now()<end){
 s.cycle++; s.last=new Date().toISOString();
 let validate='ok'; try{execSync('./node_modules/.bin/omega validate --spec omega.agent.json --json',{cwd:dir,timeout:30000,stdio:'pipe'})}catch(e){validate='fail'}
 const files=fs.readdirSync(dir).filter(f=>f.endsWith('.md')||f.endsWith('.json'));
 const entry={...s,validate,files:files.length,model:'echo (Gemini key not configured)',checkpoint:true};
 fs.appendFileSync(logF,JSON.stringify(entry)+'\n');
 fs.writeFileSync(stateF,JSON.stringify(s,null,2));
 fs.writeFileSync(dir+'runs/morning-report.md',`# Morning report\nStarted: ${s.started}\nLast cycle: ${s.cycle} at ${s.last}\nValidate: ${validate}\nModel: echo — Gemini key not configured yet\n`);
 await new Promise(r=>setTimeout(r,5*60e3));
}
fs.appendFileSync(logF,JSON.stringify({done:new Date().toISOString(),cycles:s.cycle})+'\n');

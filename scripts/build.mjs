import {ICONS} from './icons.mjs';
import {cpSync,existsSync,mkdirSync,readdirSync,readFileSync,rmSync,writeFileSync} from 'node:fs';
rmSync('dist',{recursive:true,force:true});mkdirSync('dist');
for(const f of ['index.html','manifest.json','privacy.html','delete-account.html','app-version.json','_headers']){
  if(existsSync(f))cpSync(f,'dist/'+f);
}
function emit(dir,out){
  if(!existsSync(dir))return console.log('skip',out);
  const parts=readdirSync(dir).filter(f=>f.endsWith('.txt')).sort();
  const buf=Buffer.from(parts.map(f=>readFileSync(dir+'/'+f,'utf8').trim()).join(''),'base64');
  writeFileSync('dist/'+out,buf);console.log(out,buf.length);
}
for(const [f,b64] of Object.entries(ICONS))writeFileSync('dist/'+f,Buffer.from(b64,'base64'));
cpSync('.well-known','dist/.well-known',{recursive:true});
emit('apk-parts','SpinWheel.apk');
emit('setup-parts','SpinWheel-Setup.exe');

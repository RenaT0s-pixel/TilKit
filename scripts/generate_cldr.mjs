// Generate a local starter terminology dictionary. No web requests.
// Requires Node.js with full ICU and the three locales. Reproducible for the
// same ICU/CLDR version. Output is Unicode-3.0 data, not MIT.
import fs from 'node:fs';
const locales=['ky','ru','en'];
if (Intl.DisplayNames.supportedLocalesOf(locales).length!==3) throw Error('Full ICU required');
const source='https://cldr.unicode.org/';
const ver='CLDR '+process.versions.cldr+' / ICU '+process.versions.icu;
const output=[];
const seen=new Set();
function add(id, kind, labels) {
  if (labels.some(v=>typeof v!=='string'||!v.trim())) return;
  const sig=kind+':'+labels.join('|');
  if(seen.has(sig))return;
  seen.add(sig);
  output.push({id,ky:labels[0],ru:labels[1],en:labels[2],part_of_speech:kind,
    example_ky:'',source,source_version:ver,license:'Unicode-3.0',verification_status:'upstream_unreviewed'});
}
const make=(type)=>locales.map(l=>new Intl.DisplayNames([l],{type,fallback:'none',languageDisplay:'standard'}));
for(const type of ['region','currency','language','script']){
  let codes=[];
  if(type==='region'){
    for(let a=65;a<91;a++)for(let b=65;b<91;b++)codes.push(String.fromCharCode(a,b));
  } else if(type==='currency'){
    codes=Intl.supportedValuesOf('currency');
  } else if(type==='language'){
    codes='ky ru en kk uz tg tk az tr uk be zh ja ko hi ar fa ur ps mn de fr es it pt nl sv no da fi pl cs sk ro hu bg el he vi th id ms ka hy et lv lt is sq sr hr sl mk bs sw af am ne bn ta te pa ml mr si my km lo'.split(' ');
  } else{
    codes=['Cyrl','Latn','Arab','Grek','Hani','Hans','Hant','Deva','Hebr','Armn','Geor','Hang','Jpan','Thai'];
  }
  const displays=make(type);
  for(const code of codes) add(type+'-'+code,type,displays.map(d=>d.of(code)));
}
for(let i=0;i<12;i++){
  const date=new Date(Date.UTC(2024,i,15));
  add('month-'+(i+1),'month',locales.map(l=>new Intl.DateTimeFormat(l,{month:'long',timeZone:'UTC'}).format(date)));
}
for(let i=0;i<7;i++){
  const date=new Date(Date.UTC(2024,0,1+i));
  add('weekday-'+(i+1),'weekday',locales.map(l=>new Intl.DateTimeFormat(l,{weekday:'long',timeZone:'UTC'}).format(date)));
}
const fields=['id','ky','ru','en','part_of_speech','example_ky','source','source_version','license','verification_status'];
const esc=s=>'"'+String(s).replaceAll('"','""')+'"';
fs.writeFileSync(process.argv[2]||'src/tilkit/resources/dictionary.csv',
  fields.join(',')+'\n'+output.map(r=>fields.map(k=>esc(r[k])).join(',')).join('\n')+'\n','utf8');
console.log(output.length,ver,Object.fromEntries([...new Set(output.map(x=>x.part_of_speech))].map(k=>[k,output.filter(x=>x.part_of_speech===k).length])));

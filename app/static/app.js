const $=id=>document.getElementById(id);
const el=(tag,text,cls)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n;};
async function request(path,body){const r=await fetch(path,{method:body?'POST':'GET',headers:body?{'Content-Type':'application/json'}:{},body:body?JSON.stringify(body):undefined});if(!r.ok){let d;try{d=await r.json();}catch{}throw Error(typeof d?.detail==='string'?d.detail:'İstek tamamlanamadı. Girdiyi ve sunucuyu kontrol edin.');}return r.json();}
let samples=[];
request('/api/samples').then(data=>{samples=data;data.forEach((s,i)=>{const o=el('option',s.title);o.value=i;$('sample').append(o);});$('sample').value='0';loadSample();}).catch(()=>{$('status').textContent='Sunucuya bağlanılamadı. README içindeki başlatma adımlarını izleyin.';});
function loadSample(){const s=samples[$('sample').value];if(!s)return;$('poem').value=s.text;$('sampleNote').textContent=s.note;$('results').hidden=true;}
$('sample').onchange=loadSample;
$('poem').oninput=()=>{$('sample').value='';$('sampleNote').textContent='';$('results').hidden=true;};
$('analyze').onclick=async()=>{const button=$('analyze');button.disabled=true;$('status').textContent='İnceleniyor…';$('results').hidden=true;try{let selected=null;const raw=$('rhymeLines').value.trim();if(raw){if(!/^\d+(\s*,\s*\d+)*$/.test(raw))throw Error('Dize numaralarını virgülle ayırın: 1,2,4');selected=raw.split(',').map(Number);}const d=await request('/api/analyze',{text:$('poem').value,rhyme_lines:selected});render(d);$('status').textContent='İnceleme tamamlandı. Aşağıdaki adayları yöntem notlarıyla birlikte değerlendirin.';}catch(e){$('status').textContent=e.message;}finally{button.disabled=false;}};
function render(d){$('warnings').replaceChildren(...d.warnings.map(x=>el('p',x)));$('meters').replaceChildren();d.meters.forEach(m=>{const box=el('div',undefined,'meter');box.append(el('b',m.name),el('code',m.pattern));const p=el('progress');p.max=100;p.value=m.similarity;box.append(p,el('div',`%${m.similarity} yazım benzerliği · Dize başına fark maliyeti: ${m.distances.join(', ')}`,'muted'));$('meters').append(box);});$('rhymes').replaceChildren();if(!d.rhyme_groups.length)$('rhymes').append(el('p','Seçilen dizelerde ortak son adayı bulunamadı.'));d.rhyme_groups.forEach(g=>{const b=el('div',undefined,'rhyme');b.append(el('b',`Dizeler ${g.lines.join(' · ')} — ${g.end_words.join(' / ')}`),el('p',`Kafiye adayı: ${g.rhyme_candidate||'bulunamadı'} · Kelime redifi adayı: ${g.word_redif_candidate||'yok'} · Ek redifi adayı: ${g.suffix_redif_candidate||'yok'}`),el('p',g.explanation,'muted'));$('rhymes').append(b);});$('lines').replaceChildren();d.lines.forEach((l,i)=>{const b=el('div',undefined,'verse');b.append(el('span',`${i+1}. `,'muted'));l.line.split(/\s+/).forEach(w=>{const a=el('button',w,'word');a.onclick=()=>{$('word').value=w.replace(/^[.,;:!?“”"()]+|[.,;:!?“”"()]+$/g,'');lookup();$('dictionaryForm').scrollIntoView({behavior:'smooth',block:'center'});};b.append(a);});const row=el('div',undefined,'syllables');l.syllables.forEach(s=>{const n=el('span',s.text,'syllable');n.append(el('b',s.value==='-'?'—':'•'));row.append(n);});b.append(row,el('p',`${l.count} hece · Ham: ${l.raw_pattern} · Karşılaştırma: ${l.pattern}`,'muted'));if(l.possible_wasl_after_words.length)b.append(el('p',`Olası ulama: ${l.possible_wasl_after_words.join(', ')}. sözcükten sonra (hesaba uygulanmadı).`,'muted'));$('lines').append(b);});$('results').hidden=false;}
let lookupVersion=0;
const matchNames={exact:'Doğrudan madde',known_form:'Bilinen biçim eşleştirmesi',spelling_variant:'Yazım varyantı',stem_candidate:'Olası kök — doğrulama gerekli',tdk_exact_query:'TDK sorgu sonucu'};
const tdkMessages={not_requested:'Bu aramada çevrim içi sorgu yapılmadı.',found:'TDK sonucu alındı.',not_found:'TDK sorgusu tamamlandı; bu biçim için madde bulunamadı.',unavailable:'TDK’ye şu anda ulaşılamıyor veya yanıtı okunamıyor. Bu, kelimenin sözlükte olmadığı anlamına gelmez.',rate_limited:'TDK istek sınırına ulaşıldı. Daha sonra tekrar deneyin.',busy:'Aramalar çok yakın aralıkla yapıldı. Biraz sonra yeniden deneyin.'};
request('/api/status').then(d=>{$('dictionaryCount').textContent=`${d.dictionary.local_entries} maddelik yerel divan sözlüğü`;}).catch(()=>{});
async function lookup(){
 const version=++lookupVersion;
 $('definition').textContent='Aranıyor…';
 try{
  const d=await request('/api/dictionary',{word:$('word').value,context:$('poem').value,source:$('dictionarySource').value});
  if(version!==lookupVersion)return;
  const nodes=[el('p',`Aranan: ${d.query}`,'muted')];
  if(!d.entries.length)nodes.push(el('p',['unavailable','busy','rate_limited'].includes(d.tdk.state)?'Yerel eşleşme yok; çevrim içi sorgu tamamlanamadı.':'Sonuç bulunamadı. Kelimenin yalın veya farklı çevriyazı biçimini deneyin.'));
  d.entries.forEach(e=>{
   const card=el('article',undefined,'definition-entry');
   card.append(el('b',e.lemma),el('span',matchNames[e.match_type]||e.match_type,'match-label'));
   if(e.source_url){const link=el('a',e.source,'source-label');link.href=e.source_url;link.target='_blank';link.rel='noopener noreferrer';card.append(link);}
   else card.append(el('p',e.source,'source-label'));
   card.append(el('p',e.meaning),el('p',e.context,'muted'));
   if(e.matched_cues.length)card.append(el('p',`Bağlam ipuçları: ${e.matched_cues.join(', ')}`,'muted'));
   if(e.labels?.length)card.append(el('p',e.labels.join(' · '),'muted'));
   nodes.push(card);
  });
  nodes.push(el('p',(tdkMessages[d.tdk.state]||'')+(d.tdk.cached?' (Geçici bellekten)':''),'dictionary-state'));
  d.suggestions.forEach(s=>{const button=el('button',`${s.word} olarak ara`,'suggestion');button.type='button';button.title=s.reason;button.onclick=()=>{$('word').value=s.word;lookup();};nodes.push(button,el('p',s.reason,'muted'));});
  if(d.entries.length && !d.entries.some(e=>e.source_url) && $('dictionarySource').value!=='tdk'){
   const button=el('button','TDK’de de ara','suggestion');button.type='button';button.onclick=()=>{$('dictionarySource').value='tdk';lookup();};nodes.push(button);
  }
  nodes.push(el('p',d.method,'muted'));
  $('definition').replaceChildren(...nodes);
 }catch(e){if(version===lookupVersion)$('definition').textContent=e.message;}
}
$('dictionaryForm').onsubmit=e=>{e.preventDefault();lookup();};


$('bpm').oninput=()=>{$('bpmValue').value=$('bpm').value;};
$('compose').onclick=async()=>{
  const button=$('compose');
  const snapshot=$('poem').value;
  button.disabled=true;
  $('musicStatus').textContent='Heceler notalara dönüştürülüyor…';
  try{
    const d=await request('/api/music',{text:snapshot,bpm:Number($('bpm').value),timbre:$('timbre').value});
    $('generatedAudio').pause();
    $('generatedAudio').src=d.audio_url;
    $('generatedAudio').load();
    $('downloadMusic').href=d.audio_url;
    $('musicMeta').textContent=`${d.line_count} dize · ${d.syllable_count} hece → ${d.syllable_count} nota · ${d.duration_seconds.toFixed(1)} saniye · ${d.bpm} vuruş/dakika · ${d.timbre==='strings'?'Tel':'Nefes'} tınısı`;
    $('musicPoem').textContent=snapshot;
    $('musicMethod').textContent=d.method+' '+d.mapping;
    $('musicLimitations').textContent=d.limitations;
    $('musicPattern').replaceChildren(...d.notes.map(n=>{
      const b=el('span',undefined,'music-note '+n.length);
      b.style.height=(14+(n.midi-62)*3)+'px';
      b.style.width=(n.length==='long'?14:8)+'px';
      b.title=`Dize ${n.line}: ${n.syllable} · MIDI ${n.midi} · ${n.duration} sn`;
      return b;
    }));
    $('musicResult').hidden=false;
    $('musicStatus').textContent='Melodi hazır. Aşağıdaki oynatıcıdan dinleyebilir veya WAV olarak indirebilirsin.';
    $('musicResult').scrollIntoView({behavior:'smooth',block:'start'});
  }catch(e){$('musicStatus').textContent=e.message;}
  finally{button.disabled=false;}
};

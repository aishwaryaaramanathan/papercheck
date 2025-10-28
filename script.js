// Basic upload UI + simulated evaluation pipeline
const qFile = document.getElementById('qFile');
const sFile = document.getElementById('sFile');
const rFile = document.getElementById('rFile');
const startBtn = document.getElementById('startBtn');
const upStatus = document.getElementById('upStatus');

const resultsCard = document.getElementById('resultsCard');
const alignedImg = document.getElementById('alignedImg');
const rot = document.getElementById('rot');
const sx = document.getElementById('sx');
const sy = document.getElementById('sy');
const tx = document.getElementById('tx');
const ty = document.getElementById('ty');
const confVal = document.getElementById('confVal');
const confFill = document.getElementById('confFill');
const resTable = document.querySelector('#resTable tbody');
const totalScore = document.getElementById('totalScore');
const downloadBtn = document.getElementById('download');

function readPreview(fileInput, imgElement){
  const f = fileInput.files[0];
  if(!f) return;
  if(f.type === 'application/pdf') return;
  const url = URL.createObjectURL(f);
  imgElement.src = url;
}

sFile && sFile.addEventListener('change', ()=> readPreview(sFile, alignedImg));

startBtn && startBtn.addEventListener('click', ()=>{
  if(!qFile.files[0] || !sFile.files[0] || !rFile.files[0]){
    upStatus.innerText = 'Please upload all three files';
    upStatus.style.color = '#ffd2d2';
    return;
  }
  upStatus.style.color = '#dbe8ff';
  upStatus.innerText = 'Uploading and processing...';
  startBtn.disabled = true;

  simulatePipeline().then(results=>{
    renderResults(results);
    upStatus.innerText = 'Completed';
    startBtn.disabled = false;
  }).catch(err=>{
    upStatus.innerText = 'Error processing';
    startBtn.disabled = false;
  });
});

// simulate backend pipeline
function simulatePipeline(){
  return new Promise((res)=>{
    const delays = [700, 900, 800, 1000];
    let acc = 0;
    delays.forEach((d,i)=> setTimeout(()=> { /* step message could be shown */ }, acc += d));
    setTimeout(()=>{
      const t = {
        transform:{
          rotation_deg: (Math.random()*6-3).toFixed(2),
          scaleX: (0.98 + Math.random()*0.06).toFixed(3),
          scaleY: (0.98 + Math.random()*0.06).toFixed(3),
          translateX: Math.round((Math.random()*12-6)),
          translateY: Math.round((Math.random()*12-6))
        },
        confidence: (92 + Math.random()*7).toFixed(2),
        evaluation:{
          totalMarks:20,
          perQuestion:[]
        }
      };
      let obt = 0;
      for(let i=1;i<=10;i++){
        const correct = Math.random() > 0.2;
        const mm = (i <= 7 ? 1 : 2);
        const mark = correct ? mm : 0;
        obt += mark;
        t.evaluation.perQuestion.push({q:i, text:`Answer ${i}`, marks:mark, max:mm, correct});
      }
      t.evaluation.obtained = obt;
      res(t);
    }, 3400);
  });
}

function renderResults(json){
  resultsCard.style.display = 'block';
  // transform
  rot.innerText = json.transform.rotation_deg + '°';
  sx.innerText = json.transform.scaleX;
  sy.innerText = json.transform.scaleY;
  tx.innerText = json.transform.translateX + ' px';
  ty.innerText = json.transform.translateY + ' px';

  confVal.innerText = json.confidence + '%';
  confFill.style.width = Math.min(100, json.confidence) + '%';

  // table
  resTable.innerHTML = '';
  json.evaluation.perQuestion.forEach(it=>{
    const tr = document.createElement('tr');
    tr.innerHTML = `<td>${it.q}</td><td>${it.text}</td><td>${it.marks}/${it.max}</td>
      <td><span class="badge ${it.correct ? 'ok':'wrong'}">${it.correct ? 'Correct':'Wrong'}</span></td>`;
    resTable.appendChild(tr);
  });
  totalScore.innerText = `${json.evaluation.obtained} / ${json.evaluation.totalMarks}`;
}

// download simple text report
downloadBtn.addEventListener('click', ()=>{
  const rows = Array.from(resTable.querySelectorAll('tr')).map(r=>{
    return Array.from(r.children).map(c=>c.innerText).join(',');
  }).join('\n');

  const header = `PaperCheck Report\n\nTransform:\nRotation: ${rot.innerText}\nScaleX: ${sx.innerText}\nScaleY: ${sy.innerText}\nTranslateX: ${tx.innerText}\nTranslateY: ${ty.innerText}\nConfidence: ${confVal.innerText}\n\nResults:\nQno,Detected,Marks,Status\n${rows}\n\nTotal: ${totalScore.innerText}`;
  const blob = new Blob([header], {type:'text/plain'});
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = 'papercheck_report.txt';
  document.body.appendChild(a);
  a.click();
  a.remove();
});

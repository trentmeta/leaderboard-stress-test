const sort = (a,b) => a < b ? -1 : a > b ? 1 : 0;
function tally(panel, removed=[]) {
  const omit = new Set(removed);
  if (omit.size!==removed.length || removed.some(k=>!Object.hasOwn(panel.groups,k))) throw Error("Unknown or duplicate repository");
  const sum = Array(panel.models.length+1).fill(0);
  for (const [k,row] of Object.entries(panel.groups)) if (!omit.has(k)) row.forEach((v,i)=>sum[i]+=v);
  if (!sum[0]) return null;
  const ranks=panel.models.map((m,i)=>({id:m.id,solved:sum[i+1]})).sort((a,b)=>b.solved-a.solved||sort(a.id,b.id));
  const ties=ranks.filter(r=>r.solved===ranks[0].solved).map(r=>r.id);
  return {tasks:sum[0],winner:ties.length===1?ties[0]:null,ties,ranks};
}
function findFlip(panel) {
  const keys=Object.keys(panel.groups).sort(sort), base=tally(panel), checked={one:0,two:0};
  if (!base?.winner) return {base,checked,best:null,reason:"No unique original winner"};
  let best=null;
  function consider(removed) {
    checked[removed.length===1?"one":"two"]++;
    const after=tally(panel,removed);
    if (!after?.winner || after.winner===base.winner) return;
    const lost=base.tasks-after.tasks;
    if (!best || lost<best.lost) best={removed,lost,after};
  }
  for (const k of keys) consider([k]);
  if (best) return {base,best,checked};
  for (let i=0;i<keys.length;i++) for(let j=i+1;j<keys.length;j++) consider([keys[i],keys[j]]);
  return {base,best,checked};
}
if(typeof module!=="undefined")module.exports={tally,findFlip};

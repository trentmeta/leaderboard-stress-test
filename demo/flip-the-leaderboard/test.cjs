const a=require('node:assert/strict'), {tally,findFlip}=require('./core.cjs'), [multi,verified]=require('./panels.json');
for(const panel of [multi,verified]) {
 const width=panel.models.length+1;
 for(const g of Object.values(panel.groups))a.ok(g.length===width&&g.every(n=>Number.isInteger(n)&&n>=0&&n<=g[0]));
}
a.equal(tally(multi).tasks,300); a.equal(tally(multi).winner,'gemini-3-flash');
a.deepEqual(tally(multi,['fmtlib__fmt']).ranks.slice(0,2).map(x=>x.solved),[210,208]);
const m=findFlip(multi);a.deepEqual(m.best.removed,['google__gson']);a.equal(m.best.lost,9);a.equal(m.best.after.winner,'claude-4-6-opus');
const v=findFlip(verified);a.deepEqual(v.checked,{one:12,two:66});a.equal(v.best.lost,40);
a.deepEqual(v.best.after.ranks.slice(0,2).map(x=>x.solved),[347,346]);a.throws(()=>tally(multi,['no-such-repo']));
const tie={models:[{id:'A'},{id:'B'}],groups:{x:[1,1,0],y:[1,0,1]}};a.equal(findFlip(tie).base.winner,null);a.equal(tally(tie,['x','y']),null);
console.log('PASS both panels, fmt witness, exact minima, stable one-repo winner, ties, invalid and empty selections.');

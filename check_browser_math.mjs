import fs from 'node:fs';
import zlib from 'node:zlib';
import assert from 'node:assert/strict';
import {unpack,selectedRisk,normalDensity} from './site/math.mjs';
const data=JSON.parse(fs.readFileSync(new URL('./site/study.json',import.meta.url)));
const originals=JSON.parse(zlib.gunzipSync(fs.readFileSync(new URL('./results/cases.json.gz',import.meta.url))));
let risks=0;
data.cases.forEach((values,i)=>{
 const row=unpack(data.columns,values);assert.deepEqual(row,originals[i]);
 for(const p of [.1,.25,.5,.75,.9]) {
  const calculated=selectedRisk(row,p);
  for(const method of ['source','candidate','two_newton','exact_summary'])assert.equal(calculated[method],row.noise_expected_softplus[method]-p*row.means[method]);
  assert.ok(Object.values(calculated).every(Number.isFinite));risks+=5;
 }
 if(row.local.sigma>0)assert.ok(normalDensity(row.means.source,row.means.source,row.local.sigma)>0);
 else assert.equal(normalDensity(row.means.source,row.means.source,0),null);
});
assert.throws(()=>selectedRisk(originals[0],0),RangeError);
assert.throws(()=>selectedRisk(originals[0],Infinity),RangeError);
console.log(JSON.stringify({state:'passed',full_records_reconstructed:originals.length,case_population_policy_values:risks,scope:'Shipped projection/risk arithmetic; whole-line scientific validation is separate'}));

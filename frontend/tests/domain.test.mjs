import {test} from 'node:test';
import assert from 'node:assert/strict';
import {centsFromEuro,STATUS,mediaUrl} from '../src/domain.mjs';
test('decimal EUR becomes integer cents',()=>{assert.equal(centsFromEuro('12,50'),1250);assert.equal(centsFromEuro('0.01'),1);assert.equal(centsFromEuro('10'),1000);assert.equal(centsFromEuro('0'),0)});
test('reject invalid amounts',()=>{for(const n of ['-2','1.123','','1e2','Infinity','1000001'])assert.throws(()=>centsFromEuro(n))});
test('local media and publishing labels',()=>{assert.equal(mediaUrl(4),'/api/media/4/file');assert.match(STATUS.published,/local/) });

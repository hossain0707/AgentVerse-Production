import test from 'node:test';
import assert from 'node:assert/strict';
import {buildContext,passport,districts} from './domain.mjs';
test('all original districts have unique identities',()=>{assert.equal(districts.length,10);assert.equal(new Set(districts.map(x=>x[0])).size,10)});
test('career progress depends on records rather than elapsed time',()=>{assert.equal(passport({}).stage,'New identity');assert.equal(passport({lessons:[{}]}).stage,'Learning');assert.equal(passport({assessments:[{}]}).stage,'Assessed by owner');assert.equal(passport({tasks:[{}]}).tasks,1)});
test('context selects relevant sources and bounds included content',()=>{const text=buildContext({name:'A',role:'Research'},'Be accurate',{knowledge:[{title:'Physics',content:'Gravity '+'x'.repeat(60000)},{title:'Cooking',content:'Bread'}],lessons:[]},'Explain gravity');assert.match(text,/Source 1: Physics/);assert.doesNotMatch(text,/Cooking/);assert.ok(text.length<7000);assert.match(text,/untrusted data/)});
test('unrelated material stays out of model context',()=>{const text=buildContext({name:'A',role:'Test'},'Test',{knowledge:[{title:'Bread',content:'Flour water'}]},'Analyze rainfall');assert.doesNotMatch(text,/Flour water/)});

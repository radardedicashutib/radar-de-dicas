import test from 'node:test';
import assert from 'node:assert/strict';
import {validateProduct,simulate} from '../validator.mjs';
import {reconcileCampaign,campaignSubId} from '../attribution.mjs';
import {campaignMetrics} from '../ads-metrics.mjs';
import {recommend} from '../optimizer.mjs';
test('profit and break-even',()=>{const r=simulate({commission:50,conversionRate:.02,cpc:.5});assert.equal(r.netBeforeOtherCosts,50);assert.equal(r.breakEvenCpc,1)});
test('invalid conversion rate rejected',()=>assert.throws(()=>simulate({commission:50,conversionRate:2,cpc:.5})));
test('missing product data blocks eligibility',()=>assert.equal(validateProduct({ativo:true,comissao:50}).eligible,false));
test('latest conversion wins and pending excluded',()=>{const r=reconcileCampaign({subId:'compressor01',spend:50,clickWindowEnd:'2026-12-16',conversions:[{id:'a',subId:'compressor01',commission:100,status:'pending',updatedAt:'2026-12-09'},{id:'a',subId:'compressor01',commission:100,status:'approved',updatedAt:'2026-12-10'},{id:'b',subId:'compressor01',commission:20,status:'pending',updatedAt:'2026-12-10'}]});assert.equal(r.approvedNetBeforeOtherCosts,50);assert.equal(r.pending,20)});
test('zero clicks gives no CPC',()=>assert.equal(campaignMetrics({spend:10,impressions:100,linkClicks:0,currency:'BRL'}).cpc,null));
const base={spend:50,approved:100,pending:0,unknown:0,windowClosed:true,dataVerified:true,spendLimit:100,clicks:150};
test('open attribution window prevents scaling',()=>assert.equal(recommend({...base,windowClosed:false}).action,'monitor'));
test('spend limit takes precedence',()=>assert.equal(recommend({...base,spendLimit:50}).action,'consider_pause'));
test('recommendations never execute automatically',()=>assert.equal(recommend(base).automatic,false));

test('tracking identifiers distinguish channels and variants',()=>{assert.equal(campaignSubId('meta','Compressor','01'),'gemetacompressor01');assert.notEqual(campaignSubId('meta','Compressor','01'),campaignSubId('whatsapp','Compressor','01'));assert.notEqual(campaignSubId('meta','Compressor','01'),campaignSubId('meta','Compressor','02'));});
test('tracking identifiers reject invalid channels and empty names',()=>{assert.throws(()=>campaignSubId('invalid','Compressor'));assert.throws(()=>campaignSubId('meta','!!!'));});

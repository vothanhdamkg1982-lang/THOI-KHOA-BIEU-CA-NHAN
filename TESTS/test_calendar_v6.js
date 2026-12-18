// Independent regression runner: node TESTS/test_calendar_v6.js
'use strict';
const fs=require('fs'),vm=require('vm'),assert=require('assert');
const src=fs.readFileSync(__dirname+'/../app.js','utf8');
const start=src.indexOf('const SCHOOL_WEEK_COUNT = 35;');
const end=src.indexOf('function schoolCalendarCacheKey()',start);
const code=src.slice(start,end);
const scope=vm.createContext({Date,console});
vm.runInContext(code,scope);
const call=(name,...args)=>vm.runInContext(`(${name})`,scope)(...args);
const checks=[];function test(label,fn){fn();checks.push(label);console.log('PASS',label)}
function getW(breaks,startDate='2026-09-07'){return call('generateSchoolWeeks',startDate,breaks)}
const tet=[{start:'2027-02-01',end:'2027-02-14',label:'Nghỉ Tết'}];
test('Tết đủ 14 ngày: tuần 20,21,22,23,24,35 đúng ngày',()=>{
 const w=getW(tet);
 const expected={20:['2027-01-18','2027-01-22'],21:['2027-01-25','2027-01-29'],22:['2027-02-15','2027-02-19'],23:['2027-02-22','2027-02-26'],24:['2027-03-01','2027-03-05'],35:['2027-05-17','2027-05-21']};
 for(const [n,[a,b]] of Object.entries(expected)){assert.strictEqual(w[+n-1].start,a);assert.strictEqual(w[+n-1].end,b)}
 assert.strictEqual(w.length,35);
});
test('Không tuần nào giao ngày 01-14/02/2027',()=>{for(const w of getW(tet)){assert(! (w.start<='2027-02-14' && w.end>='2027-02-01'))}});
test('35 tuần đánh số 1-35, không trùng ngày và từ thứ Hai đến thứ Sáu',()=>{
 const w=getW(tet);for(let i=0;i<35;i++){assert.strictEqual(w[i].week,i+1);if(i) assert(w[i-1].end<w[i].start)}
 assert(call('validateSchoolWeeks',w,tet));
});
test('Nhiều kỳ nghỉ và khoảng giao nhau không trùng hoặc mất tuần',()=>{
 const extra=[...tet,{start:'2027-04-05',end:'2027-04-11'},{start:'2027-04-09',end:'2027-04-15'}];const w=getW(extra);assert.strictEqual(w.length,35);assert(w[34].end>'2027-05-21');assert(call('validateSchoolWeeks',w,extra));
});
test('Nghỉ chạm đúng ngày đầu/cuối tuần đều bỏ qua toàn tuần',()=>{
 const a=getW([{start:'2026-09-11',end:'2026-09-11'}]);assert.strictEqual(a[0].start,'2026-09-14');
 const b=getW([{start:'2026-09-07',end:'2026-09-07'}]);assert.strictEqual(b[0].start,'2026-09-14');
});
test('Nghỉ thứ Bảy/Chủ Nhật không bỏ cả tuần học tiếp theo',()=>{
 const w=getW([{start:'2026-09-12',end:'2026-09-13'}]);assert.strictEqual(w[0].start,'2026-09-07');assert.strictEqual(w[1].start,'2026-09-14');
});
test('Phát hiện khoảng nghỉ nhập thiếu ngày, đảo chiều, ngày không tồn tại',()=>{
 for(const a of [[{start:'2027-02-01'}],[{start:'2027-02-14',end:'2027-02-01'}],[{start:'2027-02-30',end:'2027-03-01'}]])assert.throws(()=>getW(a));
});
test('Ngày bắt đầu tuần 1 phải là thứ Hai',()=>assert.throws(()=>getW([], '2026-09-08')));
test('Chặn lưu lịch nếu tuần trùng với ngày nghỉ hoặc trùng ngày',()=>{
 const w=getW(tet);w[21].start='2027-02-01';w[21].end='2027-02-05';assert.throws(()=>call('validateSchoolWeeks',w,tet));
 const v=getW(tet);v[1].start=v[0].start;v[1].end=v[0].end;assert.throws(()=>call('validateSchoolWeeks',v,tet));
});
test('Tính ngày giống nhau ở mọi múi giờ (được runner gọi với TZ khác nhau)',()=>{
 assert.strictEqual(getW(tet)[21].start,'2027-02-15');assert.strictEqual(call('fmtDateVN','2027-02-15'),'15/02/2027');
});
console.log('ALL PASS:',checks.length);

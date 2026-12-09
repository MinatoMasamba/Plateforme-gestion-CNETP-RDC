const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const html = fs.readFileSync('templates/app/app.html','utf8');
const start = html.indexOf('    function renderMeetingsList() {');
const end = html.indexOf('    window.openMeetingRoom',start);
const source = html.slice(start,end);
function render(meeting) {
  const target = {};
  vm.runInNewContext(source + '\nrenderMeetingsList();', {
    document:{getElementById:()=>target},
    appState:{meetings:[meeting],activeMeetingId:meeting.id},
    sameId:(a,b)=>a===b,meetingDateParts:()=>({date:'date',time:'heure'}),
    typeLabel:x=>x,statusLabel:x=>x,
    meetingEscape:x=>String(x||'').replaceAll('<','&lt;'),
  });
  return target.innerHTML;
}
test('join link uses server availability, never nested interactive buttons',()=>{
  const html = render({id:4,type:'ASSEMBLEE',status:'IN_PROGRESS',titre:'Plénière',join_availability:{can_join:true}});
  assert.match(html,/href="\/app\/salle\/4\/"/);
  assert.equal((html.match(/<button /g)||[]).length,1);
  assert.match(html,/<div class="w-full/);
});
test('early or excluded invitation displays the actual reason',()=>{
  const html = render({id:4,titre:'<img>',join_availability:{can_join:false,reason:'La salle ouvre demain.'}});
  assert.doesNotMatch(html,/href="\/app\/salle/);
  assert.match(html,/La salle ouvre demain/);
  assert.doesNotMatch(html,/<img>/);
});

test('Créer et rejoindre opens the room; scheduled creation opens the invitation',()=>{
  const planner = fs.readFileSync('templates/static/js/meeting-planner.js','utf8');
  const targetLine = planner.split('\n').find(line=>line.includes('const target = new URL('));
  for (const immediate of [true,false]) {
    const context = {URL,immediate,data:{id:6},window:{location:{origin:'http://localhost'}}};
    vm.runInNewContext(targetLine+'\nglobalThis.result=target.pathname;',context);
    assert.equal(context.result,immediate ? '/app/salle/6/' : '/meeting/6/');
  }
});

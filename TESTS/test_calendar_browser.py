"""Offline Chromium integration test for calendar manager + mocked Supabase."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import re
root=Path(__file__).resolve().parent.parent
errors=[]; popups=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 context=browser.new_context(viewport={'width':1366,'height':850},locale='vi-VN')
 page=context.new_page()
 def prepare(pg):
  html=(root/'index.html').read_text()
  html=re.sub(r'<script[^>]*>\s*</script>', '', html)
  html=re.sub(r'<link[^>]*>', '', html)
  pg.set_content(html,wait_until='domcontentloaded')
  pg.evaluate("""() => { const state={}; Object.defineProperty(window,'localStorage',{value:{getItem:k=>state[k]??null,setItem:(k,v)=>{state[k]=String(v)},removeItem:k=>delete state[k]},configurable:true}); }""")
  pg.add_style_tag(content=(root/'styles.css').read_text())
  pg.add_script_tag(content=(root/'app.js').read_text())
 page.on('pageerror',lambda e:errors.append(str(e.stack)))
 page.on('dialog',lambda dialog:(popups.append(dialog.message),dialog.accept()))
 prepare(page)
 page.wait_for_timeout(500)
 assert page.locator('#calendarBtn').count()==1,'Calendar button missing'
 inject='''() => {
   currentAuthUser={id:'test-v6'}; currentSchoolYearId='test-year';
   window._academicRows=[];window._versionRows=[{id:'v22',effective_week:22,effective_date:'2027-02-01',source_filename:'TKB tháng 11'}];
   supabaseClient={from:(name)=>{
     if(name==='tkb_academic_weeks') return {
       upsert:async rows=>{window._academicRows=rows.map(x=>({...x}));return {error:null};},
       select:()=>({eq(){return this},order(){return Promise.resolve({data:window._academicRows.map(x=>({week_number:x.week_number,start_date:x.start_date,end_date:x.end_date,note:x.note})),error:null})}})
     };
     if(name==='tkb_timetable_versions') return {update:payload=>({eq(){window._versionRows[0].effective_date=payload.effective_date;return this},then(resolve){resolve({error:null})}})};
     throw Error('Mock forbids unrelated write: '+name);
   }};
   fetchAllTimetableVersions=async()=>window._versionRows.map(x=>({...x}));
 }'''
 page.evaluate(inject)
 page.locator('#calendarBtn').click()
 assert page.locator('#manageModal').count()>0
 page.locator('[data-break-start="0"]').fill('2027-02-01')
 page.locator('[data-break-end="0"]').fill('2027-02-14')
 page.locator('#regenCalendar').click()
 assert page.locator('[data-week-start="22"]').input_value()=='2027-02-15','Week22 after regen'
 assert page.locator('[data-week-end="21"]').input_value()=='2027-01-29','Week21 after regen'
 assert page.locator('[data-week-start="35"]').input_value()=='2027-05-17','Week35 after regen'
 assert page.locator('[data-week-start]').count()==35
 page.screenshot(path=str(root/'TESTS/calendar_v6_35_weeks_preview.png'),full_page=False)
 page.locator('#saveCalendar').click()
 page.wait_for_timeout(250)
 assert any('Đã lưu và xác minh 35 tuần' in s for s in popups),popups
 assert page.evaluate('window._academicRows.length')==35
 assert page.evaluate('window._versionRows[0].effective_date')=='2027-02-15', 'TKB effective date was not synced'
 assert page.evaluate("window._academicRows[0].note.startsWith('TKB_CALENDAR_BREAKS_V1:')")
 assert page.evaluate("schoolCalendar.weeks.find(w=>w.week===22).start")=='2027-02-15'
 assert page.evaluate("(document.querySelector('#weekSelect').value='22',selectedWeekDates().days[0])")=='15/02/2027'
 # Reload browser UI then inject mock Supabase populated with server result and call actual restoration.
 saved=page.evaluate('window._academicRows')
 page.close(); page=context.new_page()
 page.on('pageerror',lambda e:errors.append(str(e.stack)))
 page.on('dialog',lambda dialog:(popups.append(dialog.message),dialog.accept()))
 prepare(page)
 page.wait_for_timeout(350)
 page.evaluate(inject)
 page.evaluate('(rows)=>{window._academicRows=rows;}',saved)
 page.evaluate('''async ()=>{await restoreSchoolCalendarFromSupabase();}''')
 assert page.evaluate('schoolCalendar.weeks[21].start')=='2027-02-15','Restore week 22'
 assert page.evaluate('schoolCalendar.breaks[0].start')=='2027-02-01','Restore holiday metadata'
 assert page.evaluate('schoolCalendar.breaks[0].end')=='2027-02-14'
 assert page.evaluate('schoolWeekDates(22).days[0]')=='15/02/2027'
 assert page.evaluate('schoolWeekDates(35).days[4]')=='21/05/2027'
 # Phụ lục 1.4 lấy ngày từ lịch đã lưu.
 page.evaluate("document.querySelector('#weekSelect').value='22'")
 formal=page.evaluate("buildFormalOutput([{thu:'Hai',buoi:'Sáng',tiet:1,monHoc:'Tin học',lop:'3B1',diemTruong:'Thiên Tuế',thoiGian:'7h-7h35',plan:{title:'Bài kiểm tra',week:22,annualPeriod:22,subject:'Tin học',grade:3}}])")
 assert 'Tuần 22: từ ngày 15/02/2027 đến 19/02/2027' in formal,'PL1.4 dates not synchronized'
 assert 'Ngày 15/02/2027' in formal,'PL1.4 weekday header dates not synchronized'
 # Dùng bộ ghi XLSX mô phỏng, lấy đúng dữ liệu bảng được đưa vào xuất Excel.
 export_test="""async () => {
   const source={thu:'Hai',buoi:'Sáng',tiet:1,monHoc:'Tin học',lop:'3B1',diemTruong:'Thiên Tuế',thoiGian:'7h-7h35',sheetNguon:'TT',cotNguon:7,dongNguon:5,oNguon:'Tin học',plan:{title:'Bài kiểm tra',week:22,annualPeriod:22,subject:'Tin học',grade:3}};
   sharedCurriculumPreviewData=async()=>[source];
   window.XLSX={utils:{
     book_new:()=>({SheetNames:[],Sheets:{}}),
     aoa_to_sheet:(rows)=>{const ws={_rows:rows};rows.forEach((r,ri)=>r.forEach((v,ci)=>ws[String.fromCharCode(65+ci)+(ri+1)]={t:'s',v}));return ws},
     decode_range:(range)=>range,
     encode_cell:({r,c})=>String.fromCharCode(65+c)+(r+1),
     book_append_sheet:(wb,ws,name)=>{wb.SheetNames.push(name);wb.Sheets[name]=ws}
   },writeFile:(wb,fileName)=>{window._lastExcel={wb,fileName}}};
   await exportExcel();
   return {rows:window._lastExcel?.wb?.Sheets?.['TKB tuần']?._rows,fileName:window._lastExcel?.fileName};
 }"""
 excel=page.evaluate(export_test)
 assert excel['rows'][3][0]=='Tuần 22: từ ngày 15/02/2027 đến 19/02/2027',excel.get('rows',[None]*4)[3]
 assert 'Ngày 15/02/2027' in excel['rows'][4][2],excel['rows'][4]
 assert excel['fileName'].endswith('TUAN_22.xlsx')

 page.locator('#calendarBtn').click()
 assert page.locator('[data-break-start="0"]').input_value()=='2027-02-01'
 assert page.locator('[data-week-start="22"]').input_value()=='2027-02-15'
 # check rejected invalid manual week
 page.locator('[data-week-start="22"]').fill('2027-02-01')
 page.locator('#saveCalendar').click()
 page.wait_for_timeout(200)
 assert any('Không lưu được Lịch năm học' in s for s in popups),'Invalid save was not blocked'
 assert page.evaluate('schoolCalendar.weeks[21].start')=='2027-02-15','Rejected save changed active data'
 # Test multiple breaks in UI
 page.locator('[data-week-start="22"]').fill('2027-02-15')
 page.locator('#addBreak').click()
 page.locator('[data-break-start="1"]').fill('2027-04-05')
 page.locator('[data-break-end="1"]').fill('2027-04-11')
 page.locator('#regenCalendar').click()
 assert page.locator('[data-week-start]').count()==35
 assert page.locator('[data-week-start="35"]').input_value()=='2027-05-24'
 print('PASS Chromium: regenerate 35, skip Tết, save/read-back, reload, PL1.4, Excel mapping, invalid edit, multiple holidays')
 if errors:
  print('Browser page errors:',errors)
 assert not [x for x in errors if 'Supabase' not in x], 'Unexpected page errors'
 browser.close()

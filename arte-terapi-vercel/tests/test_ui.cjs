const fs=require('fs'),vm=require('vm'),assert=require('assert')
const html=fs.readFileSync(__dirname+'/../web/index.html','utf8')
const nodes={}
const context=vm.createContext({console,document:{querySelector:key=>nodes[key]??={dataset:{}},addEventListener(){}},Intl,Date})
const run=code=>vm.runInContext(code,context)
run(html.split('<script>')[1].split('</script>')[0].split('start().catch(error)')[0])
module.exports={run,nodes,context}
run("db={members:[{id:1,ad:'<Demo>',terapist_id:3}],staff:[{id:3,aktif:1,ad:'A'}],services:[{terapist_ids:[3]}],packages:[{id:5,danisan_id:1,aktif:1,kalan:2,baslangic:'2026-01-01',bitis:'2026-12-31',grup_turu:'bireysel',ad:'Paket',fiyat:500,bakiye:150,tahsilat:350}],groups:[],plans:[]}")
run("calendar({days:days.map((_,index)=>({index,date:add(week,index),label:index})),items:[{danisan_id:1,danisan_adi:'<Demo>',paket_id:5,tarih:week,saat:'07:00',terapist_id:3,kaynak:'planli'}]})")
const grid=nodes.main.innerHTML
assert(grid.includes('07:00')&&grid.includes('20:00')&&!grid.includes('Pazar ·'))
assert(grid.includes('&lt;Demo&gt;')&&grid.includes('2 hak')&&!grid.includes('<Demo>'))
run('members()')
assert(nodes.main.innerHTML.includes('Kalan ₺150')&&nodes.main.innerHTML.includes('Çizelge'))
assert.equal(run("monday('2027-01-01')"),'2026-12-28')

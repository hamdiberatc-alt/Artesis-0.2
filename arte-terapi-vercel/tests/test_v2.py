import unittest
from datetime import date,timedelta
import test_core
import session_earnings

class StudioTest(unittest.TestCase):
    setUp=test_core.AppTest.setUp
    tearDown=test_core.AppTest.tearDown
    call=test_core.AppTest.call
    rows=test_core.AppTest.rows

    def test_membership_retry_and_rollback(self):
        data=dict(ad='Yeni',terapist_id=3,key='retry',tarife=self.call('studio_data')['rates'][0]['id'],
                  baslangic=self.today,grup_turu='bireysel',fiyat=800,odeme=900,yas=30)
        with self.assertRaises(ValueError): self.call('studio_member',data)
        self.assertEqual(len(self.call('studio_data')['members']),2)
        data['odeme']=200
        did=self.call('studio_member',data)
        self.assertEqual(self.call('studio_member',data),did)
        self.assertEqual(self.call('paketler_listesi',did)[0]['bakiye'],600)
        self.assertEqual(len(self.call('studio_data')['members']),3)

    def test_group_partial_and_cancellation(self):
        end=(date.today()+timedelta(days=30)).isoformat()
        rows=[]
        for did in [self.a,self.b]:
            pid=self.call('paket_kaydet',dict(danisan_id=did,ad='Grup',fiyat=800,seans_sayisi=8,
                baslangic=self.today,bitis=end,grup_turu='grup2'))
            rows.append(dict(danisan_id=did,paket_id=pid,terapist_id=3,hizmet_id=11,
                saat='08:00',tarih=self.today,kaynak='planli'))
        self.call('grup_kaydet',dict(ad='Grup',kapasite=2,uyeler=rows))
        self.call('studio_attendance',dict(rows=rows,status='done',present=[self.a]))
        self.assertEqual([p['kalan'] for p in self.call('paketler_listesi')],[7,7])
        self.assertIn('katılmadı',self.call('paket_seanslari',rows[1]['paket_id'])[0]['gelmedi_nedeni'])
        for row in rows:row['saat']='10:00'
        self.call('studio_attendance',dict(rows=rows,status='cancel'))
        for row in rows:row['saat']='11:00'
        self.call('studio_attendance',dict(rows=rows,status='done',present=[self.b]))
        session_earnings.save_rates(self.m,dict(ay=self.today[:7],terapist_id=3,esik=1,ilk_80_oran=30,sonraki_oran=50))
        report=session_earnings.report(self.m,self.today[:7])
        self.assertEqual((report['toplam_seans'],report['toplam_kazanc']),(2,160))
        self.assertEqual(sum(x['ucret'] for x in report['iptaller']),200)

    def test_makeup_uses_one_right_only_on_completion(self):
        start=(date.today()-timedelta(days=2)).isoformat()
        pid=self.call('paket_kaydet',dict(danisan_id=self.a,ad='Ders',fiyat=500,seans_sayisi=2,
            baslangic=start,bitis=self.today))
        row=dict(danisan_id=self.a,paket_id=pid,terapist_id=3,hizmet_id=11,
                 saat='10:00',tarih=start,kaynak='planli')
        self.call('studio_attendance',dict(rows=[row],status='makeup'))
        self.assertEqual(self.call('paketler_listesi')[0]['kalan'],2)
        row['tarih']=self.today
        self.call('studio_attendance',dict(rows=[row],status='done',present=[self.a]))
        self.assertEqual(self.call('paketler_listesi')[0]['kalan'],1)
        self.assertEqual(self.call('studio_data')['waiting'],[])
        self.assertEqual(session_earnings.report(self.m,self.today[:7],3)['toplam_kazanc'],100)

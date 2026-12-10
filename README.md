# deprem-analiz-uygulamasi
DEPREM ANALİZ UYGULAMASI READ ME DOSYASI 
1. Bu uygulama, Türkiye'nin 81 iline ait deprem verilerini AFAD'ın resmi API'sinden çekerek
yerel bir SQLite veri tabanında saklar ve Matplotlib ile görsel
grafik analizleri sunar.
Kullanıcı, istediği ili seçerek o ile ait depremleri listeleyebilir
ve zaman serisi grafiği oluşturabilir. Grafik; saatlik, günlük veya
aylık bazda gruplanmış deprem sayısı ile ortalama büyüklüğü
birlikte göstermektedir.

2. KULLANILAN TEKNOLOJİLER
Python 3.x
Tkinter        : Masaüstü grafik arayüzü (GUI)
SQLite3        : Yerel veri tabanı (deprem_data.db)
requests       : AFAD REST API'sine HTTP istekleri
matplotlib     : Deprem zaman serisi grafikleri
re             : Konum metninden il adı çıkarımı (regex)
datetime       : Tarih aralığı hesaplama ve gruplama

3. UYGULAMA KULLANIMI 
1 — Veri Senkronizasyonu
Uygulamayı ilk açtığınızda veri tabanı boş olabilir.
Sağ alttaki "Verileri API'den Senkronize Et" butonuna tıklayın.
Uygulama AFAD API'sinden son 7 günün deprem verilerini çeker
ve "deprem_data.db" dosyasına kaydeder.
Senkronizasyon tamamlandığında kaç yeni kayıt eklendiği
bildirim olarak gösterilir.
İnternet bağlantısı olmadan bu adım çalışmaz; ancak daha önce
senkronize edilmiş veriler veri tabanında saklandığından
grafik ve listeleme işlemleri çevrimdışı çalışmaya devam eder.
2 — İl Seçimi
Sol taraftaki listeden incelemek istediğiniz ili seçin.
Üst kısımdaki arama kutusuna il adının bir kısmını yazarak
listeyi filtreleyebilirsiniz (örn. "ank" yazınca Ankara görünür).
3 — Grafik ve Liste Görüntüleme
"Depremleri Listele ve Grafik Çiz" butonuna tıklayın.
Orta panelde seçilen ile ait depremler listelenir:
Tarih / Konum / Büyüklük (Mw) / Derinlik (km)
Sağ panelde zaman serisi grafiği oluşturulur.
Alt çubukta en büyük ve en küçük deprem bilgisi gösterilir.

4. KULLANILAN API
Kaynak :AFAD
URL    : https://deprem.afad.gov.tr/apiv2/event/filter

5. KURULUM VE ÇALIŞTIRMA
```bash
pip install matplotlib requests
python deprem.py

# constants.py

YKS_TOPICS = {
    'TYT': {
        'Türkçe': ['Sözcükte Anlam','Cümlede Anlam','Paragraf','Ses Bilgisi','Yazım Kuralları','Noktalama İşaretleri','Sözcükte Yapı/Ekler','İsimler','Zamirler','Sıfatlar','Zarflar','Edat – Bağlaç – Ünlem','Fiilde Anlam (Kip-Kişi-Yapı)','Ek Fiil','Fiilimsi','Fiilde Çatı','Sözcük Grupları','Cümlenin Ögeleri','Cümle Türleri','Anlatım Bozukluğu'],
        'Tarih': ['Tarih ve Zaman','İnsanlığın İlk Dönemleri','Orta Çağ’da Dünya','İlk ve Orta Çağlarda Türk Dünyası','İslam Medeniyetinin Doğuşu','Türklerin İslamiyet’i Kabulü ve İlk Türk İslam Devletleri','Yerleşme ve Devletleşme Sürecinde Selçuklu Türkiyesi','Beylikten Devlete Osmanlı Siyaseti','Devletleşme Sürecinde Savaşçılar ve Askerler','Beylikten Devlete Osmanlı Medeniyeti','Dünya Gücü Osmanlı','Sultan ve Osmanlı Merkez Teşkilatı','Klasik Çağda Osmanlı Toplum Düzeni','Değişen Dünya Dengeleri Karşısında Osmanlı Siyaseti','Değişim Çağında Avrupa ve Osmanlı','Uluslararası İlişkilerde Denge Stratejisi (1774-1914)','Devrimler Çağında Değişen Devlet-Toplum İlişkileri','Sermaye ve Emek','XIX. ve XX. Yüzyılda Değişen Gündelik Hayat','XX. Yüzyıl Başlarında Osmanlı Devleti ve Dünya','Milli Mücadele','Atatürkçülük ve Türk İnkılabı'],
        'Coğrafya': ['Doğa ve İnsan','Dünya’nın Şekli ve Hareketleri','Coğrafi Konum','Harita Bilgisi','Atmosfer ve Sıcaklık','İklimler','Basınç ve Rüzgarlar','Nem, Yağış ve Buharlaşma','İç Kuvvetler / Dış Kuvvetler','Su – Toprak ve Bitkiler','Nüfus','Göç','Yerleşme','Türkiye’nin Yer Şekilleri','Ekonomik Faaliyetler','Bölgeler','Uluslararası Ulaşım Hatları','Çevre ve Toplum','Doğal Afetler'],
        'Felsefe': ['Felsefe’nin Konusu','Bilgi Felsefesi','Varlık Felsefesi','Ahlak Felsefesi','Sanat Felsefesi','Din Felsefesi','Siyaset Felsefesi','Bilim Felsefesi','İlk Çağ Felsefesi','2. Yüzyıl ve 15. Yüzyıl Felsefeleri','15. Yüzyıl ve 17. Yüzyıl Felsefeleri','18. Yüzyıl ve 19. Yüzyıl Felsefeleri','20. Yüzyıl Felsefesi'],
        'Din Kültürü ve Ahlak Bilgisi': ['Bilgi ve İnanç','İslam ve İbadet','Ahlak ve Değerler','Allah İnsan İlişkisi','Hz. Muhammed (S.A.V.)','Vahiy ve Akıl','İslam Düşüncesinde Yorumlar, Mezhepler','Din, Kültür ve Medeniyet','İslam ve Bilim, Estetik, Barış','Yaşayan Dinler'],
        'Matematik': ['Temel Kavramlar','Sayı Basamakları','Bölme ve Bölünebilme','EBOB – EKOK','Rasyonel Sayılar','Basit Eşitsizlikler','Mutlak Değer','Üslü Sayılar','Köklü Sayılar','Çarpanlara Ayırma','Oran Orantı','Denklem Çözme','Problemler','Kümeler – Kartezyen Çarpım','Mantık','TYT Fonskiyonlar','Polinomlar','2.Dereceden Denklemler','Permütasyon ve Kombinasyon','Olasılık','Veri – İstatistik'],
        'Geometri': ['Temel Kavramlar','Doğruda Açılar','Özel Üçgenler','Dik Üçgen','İkizkenar Üçgen','Eşkenar Üçgen','Açıortay','Kenarortay','Eşlik ve Benzerlik','Üçgende Alan','Açı Kenar Bağıntıları','Dörtgenler','Deltoid','Paralelkenar','Eşkenar Dörtgen','Dikdörtgen','Kare','Yamuk','Çemberde Açı','Çemberde Uzunluk','Dairede Çevre ve Alan','Noktanın Analitiği','Doğrurun Analitiği','Dönüşüm Geometrisi','Katı Cisimler (Prizmalar, Küp, Silindir)','Piramit','Koni','Küre','Çemberin Analitiği'],
        'Fizik': ['Fizik Bilimine Giriş','Madde ve Özellikleri','Sıvıların Kaldırma Kuvveti','Basınç','Isı, Sıcaklık ve Genleşme','Hareket ve Kuvvet','Dinamik','İş, Güç ve Enerji','Elektrik','Manyetizma','Dalgalar','Optik'],
        'Kimya': ['Kimya Bilimi','Atom ve Periyodik Sistem','Kimyasal Türler Arası Etileşimler','Maddenin Halleri','Doğa ve Kimya','Kimyanın Temel Kanunları','Kimyasal Hesaplamalar','Karışımlar','Asit, Baz ve Tuz','Kimya Her Yerde'],
        'Biyoloji': ['Canlıların Ortak Özellikleri','Canlıların Temel Bileşenleri','Hücre ve Organelleri','Hücre Zarından Madde Geçişi','Canlıların Sınıflandırılması','Mitoz ve Eşeysiz Üreme','Mayoz ve Eşeyli Üreme','Kalıtım','Ekosistem Ekolojisi','Güncel Çevre Sorunları']
    },
    'AYT': {
        'Matematik': ['Mantık','Kümeler','Fonksiyonlar','Polinomlar','İkinci Dereceden Denklemler','Parabol','Eşitsizlikler','Trigonometri','Logaritma','Diziler','Limit ve Süreklilik','Türev','İntegral','Permütasyon, Kombinasyon, Binom','Olasılık'],
        'Geometri': ['Çember ve Daire','Analitik Geometri','Katı Cisimler','Vektörler','Dönüşümlerle Geometri'],
        'Fizik': ['Vektörler','Bağıl Hareket','Newton\'un Hareket Yasaları','Sabit İvmeli Hareket','Enerji ve Hareket','İtme ve Momentum','Tork, Denge ve Kütle Merkezi','Basit Makineler','Elektriksel Kuvvet ve Alan','Elektriksel Potensel','Düzgün Elektrik Alan ve Sığa','Manyetizma ve Elektromanyetik İndükleme','Alternatif Akım','Transformatörler','Çembersel Hareket','Basit Harmonik Hareket','Dalga Mekaniği','Atom Fiziği ve Radyoaktivite','Modern Fizik','Modern Fiziğin Teknolojideki Uygulamaları'],
        'Kimya': ['Kimya ve Enerji','Tepkimelerde Hız ve Denge','Kimya ve Elektrik','Karbon Kimyasına Giriş','Organik Bileşikler','Modern Atom Teorisi','Gazlar','Sıvı Çözeltiler'],
        'Biyoloji': ['Sinir Sistemi','Endokrin Sistem','Duyu Organları','Destek ve Hareket Sistemi','Sindirim Sistemi','Dolaım ve Bağışıklık Sistemi','Solunum Sistemi','Boşaltım Sistemi','Üreme Sistemi ve Embriyonik Gelişim','Komünite ve Popülaşyon Ekolojisi','Genetik Şifre ve Protein Sentezi','Canlılarda Enerji Dönüşümleri (Fotosentez, Kemosentez, Hücresel Solunum)','Bitki Biyolojisi','Canlılık ve Çevre']
    }
}
TYT_SORU_SAYILARI = { "Türkçe": 40, "Tarih": 5, "Coğrafya": 5, "Felsefe": 5, "Din Kültürü ve Ahlak Bilgisi": 5, "Matematik": 30, "Geometri": 10, "Fizik": 7, "Kimya": 7, "Biyoloji": 6 }
AYT_SAYISAL_SORU_SAYILARI = { "Matematik": 30, "Geometri": 10, "Fizik": 14, "Kimya": 13, "Biyoloji": 13 }
BRANS_SORU_SAYILARI = {
    "TYT Türkçe": 40, "TYT Sosyal Bilimler": 20, "TYT Matematik": 40, "TYT Fen Bilimleri": 20, "TYT Tarih": 5, "TYT Coğrafya": 5, "TYT Felsefe": 5, "TYT Din Kültürü ve Ahlak Bilgisi": 5, "TYT Geometri": 10, "TYT Fizik": 7, "TYT Kimya": 7, "TYT Biyoloji": 6,
    "AYT Matematik": 40, "AYT Fizik": 14, "AYT Kimya": 13, "AYT Biyoloji": 13, "AYT Fen Bilimleri": 40, "AYT Geometri": 10
}
TYT_BRANS_DERSLERI = ["Türkçe", "Sosyal Bilimler", "Matematik", "Fen Bilimleri", "Tarih", "Coğrafya", "Felsefe", "Din Kültürü ve Ahlak Bilgisi", "Geometri", "Fizik", "Kimya", "Biyoloji"]
AYT_SAYISAL_BRANS_DERSLERI = ["Matematik", "Fen Bilimleri", "Fizik", "Kimya", "Biyoloji", "Geometri"]
APP_FONT = ("Segoe UI", 14)
DATE_FORMAT = "%Y-%m-%d"
STATUS_OPTIONS = ["Başlanmadı", "Çalışılıyor", "Bitirildi", "Tekrar Edilecek"]
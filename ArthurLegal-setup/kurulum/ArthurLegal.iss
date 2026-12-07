; ArthurLegal kurulum betiği (Inno Setup 6). Bu dosya UTF-8 BOM ile kaydedilmelidir:
; BOM olmazsa Türkçe karakterler bozulur (yayin/derle.py denetler).
; Doğrudan derlenmez; yayin/derle.py tanımları (/D...) vererek ISCC'yi çağırır.
; Kurulum üç dillidir (İngilizce, Türkçe ve Azerbaycanca): açılışta dil sorulur, Windows'un diline uyan dil seçili
; gelir. Azerbaycanca iletiler bu betiğin yanındaki Azerbaijani.isl dosyasındadır (Inno Setup'la gelmez).
; Seçilen dil kur.py'ye --dil ile geçer; kısayol adları ve başlangıç rehberi aynı dilde yazılır.

#ifndef Kaynak
  #error "Kaynak tanımlı değil: yayin/derle.py ile derleyin"
#endif
#ifndef FirmaAd
  #define FirmaAd ""
#endif
; Büroya özel kurulumda ürün adı ve simge büronun markasından gelir (derle.py, ortak.urun_adi):
; programlar listesi, Başlat menüsü ve kaldırma kısayolu bu adı taşır. Kurulum klasörü değişmez.
#ifndef UrunAd
  #define UrunAd "Arthur"
#endif
#ifndef Simge
  #define Simge "arthurlegal.ico"
#endif
; Modül ekranı yalnız bu derlemedeki paketleri ve Tapu'yu gösterir (derle.py /DPaketler, /DTapuVar).
#ifndef Paketler
  #define Paketler "hukuk-burosu,kurumsal,adliye,akademisyen"
#endif
#ifndef UyapVar
  #define UyapVar "0"
#endif
#ifndef TapuVar
  #define TapuVar "1"
#endif
; kur.py'deki _kaldir_adi ile aynı olmalı (üç dil).
#if UrunAd == "Arthur"
  #define KaldirAdiTr "Arthur'u Kaldır"
  #define KaldirAdiEn "Uninstall Arthur"
  #define KaldirAdiAz "Arthur-u Sil"
#else
  #define KaldirAdiTr UrunAd + " - Kaldır"
  #define KaldirAdiEn UrunAd + " - Uninstall"
  #define KaldirAdiAz UrunAd + " - Sil"
#endif

[Setup]
AppId={{5B7A1E2C-9D4F-4C8B-A6E3-2F1D0C9B8A71}
AppName={#UrunAd}
AppVersion={#Surum}
AppVerName={#UrunAd} {#Surum}
AppPublisher=Arthur
AppPublisherURL=https://github.com/beerbottle90/ArthurLegal
AppSupportURL=https://github.com/beerbottle90/ArthurLegal/issues
VersionInfoVersion={#Surum}
VersionInfoDescription={#UrunAd} Setup
DefaultDirName={localappdata}\Programs\ArthurLegal
DefaultGroupName={#UrunAd}
; Üzerine kurulumda Başlat menüsü klasörü önceki kurulumdan değil ürün adından gelir (kur.py ile aynı).
UsePreviousGroup=no
DisableDirPage=yes
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputDir={#CiktiDizini}
OutputBaseFilename={#CiktiAdi}
SetupIconFile={#Kaynak}\bin\{#Simge}
UninstallDisplayIcon={app}\bin\{#Simge}
WizardImageFile={#Varlik}\sihirbaz.png
WizardSmallImageFile={#Varlik}\sihirbaz-kucuk.png
UninstallDisplayName={#UrunAd} {#Surum}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
; Modern sihirbazın varsayılanı 120,120; pencere yalnız dikeyde uzar. Modül ekranı yüksekliğe güvenmez (T073): dokuz
; modül 3.6.0'da 130'da da taştı, ArthurMask yarıda kesildi. Modüller kendiliğinden kayan bir listededir (ModulYerlesimi);
; liste yüzeyden uzunsa kaydırma çubuğu ve fare tekerleği çalışır, ölçek ve ekran boyu ne olursa olsun.
WizardSizePercent=120,130
; Dil her kurulumda sorulur; Windows'un arayüz diline uyan dil seçili gelir, uymuyorsa ilk dil (İngilizce).
ShowLanguageDialog=yes
LanguageDetectionMethod=uilanguage
CloseApplications=yes
RestartApplications=no
SetupLogging=yes
#ifdef Imzali
; Windows 11 Akıllı Uygulama Denetimi imzasız kurulum motorunu (.tmp) engeller; imza hem kurulumu hem kaldırıcıyı kapsar.
; Bulut imzalama (Certum SimplySign, SSL.com eSigner) hız sınırlıdır: yeniden deneme ve bekleme olmadan derleme yarıda düşer.
SignTool=imzaci
SignedUninstaller=yes
SignToolRetryCount=3
SignToolMinimumTimeBetween=2000
#endif

[Languages]
; Lisans sayfası dile göre: önsöz o dilde, lisans metinleri üçünde de İngilizce asıllarıdır (derle.py lisans_yaz).
Name: "en"; MessagesFile: "compiler:Default.isl"; LicenseFile: "{#Kaynak}\LICENSE.txt"
Name: "tr"; MessagesFile: "compiler:Languages\Turkish.isl"; LicenseFile: "{#Kaynak}\LISANS.txt"
Name: "az"; MessagesFile: "Azerbaijani.isl"; LicenseFile: "{#Kaynak}\LISENZIYA.txt"

[Messages]
; Inno Setup 6 karşılama sayfasını göstermez; kurulum lisans sayfasıyla açılır. Bilgi "Kurulmaya hazır" sayfasında.
; Modüller kendi sayfalarında seçilir (Kod: ModulSayfasiOlustur); "Kurulmaya hazır" sayfası seçimi listeler.
#if FirmaAd != ""
en.ReadyLabel1={#UrunAd} is ready to install ({#FirmaAd}) with the modules below and the research connector.
tr.ReadyLabel1={#UrunAd} kurulmaya hazır ({#FirmaAd}): aşağıdaki modüller ve araştırma bağlantısı.
az.ReadyLabel1={#UrunAd} quraşdırılmağa hazırdır ({#FirmaAd}): aşağıdakı modullar və araşdırma bağlantısı.
#else
en.ReadyLabel1=Setup is ready to install Arthur with the modules below and the research connector.
tr.ReadyLabel1=Kurulum, Arthur'u kurmaya hazır: aşağıdaki modüller ve araştırma bağlantısı.
az.ReadyLabel1=Quraşdırma Arthur-u quraşdırmağa hazırdır: aşağıdakı modullar və araşdırma bağlantısı.
#endif
en.ReadyLabel2a=Click Install. If you chose ArthurMask and it is not installed yet, it is downloaded (about 1 GB, a few minutes). Claude Desktop is closed if it is open, so send any message you are typing first. No administrator rights are needed; from now on updates install themselves in the background.
en.ReadyLabel2b=Click Install. If you chose ArthurMask and it is not installed yet, it is downloaded (about 1 GB, a few minutes). Claude Desktop is closed if it is open, so send any message you are typing first. No administrator rights are needed; from now on updates install themselves in the background.
tr.ReadyLabel2a=Kur düğmesine tıklayın. ArthurMask'i seçtiyseniz ve bilgisayarda kurulu değilse indirilir (yaklaşık 1 GB, birkaç dakika). Claude Desktop açıksa kapatılır; yazdığınız bir mesaj varsa önce gönderin. Yönetici yetkisi gerekmez; güncellemeler bundan sonra arka planda kendiliğinden kurulur.
tr.ReadyLabel2b=Kur düğmesine tıklayın. ArthurMask'i seçtiyseniz ve bilgisayarda kurulu değilse indirilir (yaklaşık 1 GB, birkaç dakika). Claude Desktop açıksa kapatılır; yazdığınız bir mesaj varsa önce gönderin. Yönetici yetkisi gerekmez; güncellemeler bundan sonra arka planda kendiliğinden kurulur.
az.ReadyLabel2a=Quraşdır düyməsinə klikləyin. ArthurMask-ı seçmisinizsə və o, kompüterdə quraşdırılmayıbsa, yüklənir (təxminən 1 GB, bir neçə dəqiqə). Claude Desktop açıqdırsa, bağlanır; yazdığınız mesaj varsa, əvvəlcə göndərin. Administrator hüquqları tələb olunmur; bundan sonra yeniləmələr arxa planda özü quraşdırılır.
az.ReadyLabel2b=Quraşdır düyməsinə klikləyin. ArthurMask-ı seçmisinizsə və o, kompüterdə quraşdırılmayıbsa, yüklənir (təxminən 1 GB, bir neçə dəqiqə). Claude Desktop açıqdırsa, bağlanır; yazdığınız mesaj varsa, əvvəlcə göndərin. Administrator hüquqları tələb olunmur; bundan sonra yeniləmələr arxa planda özü quraşdırılır.
en.FinishedLabel={#UrunAd} is installed.%n%nThe package icons on the desktop ({#UrunAd}, Courthouse, Academician) open the interface you chose: with the new interface, Claude Desktop with 'Arthur Masası'nı aç' typed (press Enter); with the classic one, Claude Desktop and the start panel. You can also open a new chat in Claude Desktop and type your question. When Claude asks for permission the first time it uses a tool, choose 'Always allow'.%n%nTo add or remove modules or to change the interface, run this setup again.
tr.FinishedLabel={#UrunAd} kuruldu.%n%nMasaüstündeki paket simgeleri ({#UrunAd}, Courthouse, Akademisyen) seçtiğiniz arayüzü açar: yeni arayüzde Claude Desktop 'Arthur Masası'nı aç' yazılı gelir (Enter'a basın), klasikte Claude Desktop ve başlangıç paneli açılır. Claude Desktop'ta yeni bir sohbet açıp sorunuzu doğrudan da yazabilirsiniz. Claude bir aracı ilk kez kullanırken izin sorarsa 'Always allow' (Her zaman izin ver) seçin.%n%nModül eklemek, çıkarmak ya da arayüzü değiştirmek için bu kurulumu yeniden çalıştırın.
az.FinishedLabel={#UrunAd} quraşdırıldı.%n%nİş masasındakı paket nişanları ({#UrunAd}, Courthouse, Akademik) seçdiyiniz interfeysi açır: yeni interfeysdə Claude Desktop 'Arthur Masası'nı aç' yazılmış halda açılır (Enter düyməsini basın), klassikdə Claude Desktop və başlanğıc paneli açılır. Claude Desktop-da yeni söhbət açıb sualınızı birbaşa da yaza bilərsiniz. Claude hər hansı aləti ilk dəfə istifadə edərkən icazə soruşsa, 'Always allow' (Həmişə icazə ver) seçin.%n%nModul əlavə etmək, çıxarmaq və ya interfeysi dəyişmək üçün bu quraşdırmanı yenidən işə salın.

[CustomMessages]
en.KaldirAdi={#KaldirAdiEn}
tr.KaldirAdi={#KaldirAdiTr}
az.KaldirAdi={#KaldirAdiAz}
; Başlangıç sayfası her dilde Türkçe açılır; AZ ve EN sayfalarına bayraklı bağlantı verir (A107, T086).
en.RehberDosyasi=baslangic.html
tr.RehberDosyasi=baslangic.html
az.RehberDosyasi=baslangic.html
en.RehberAc=Open the start guide (last step)
tr.RehberAc=Başlangıç rehberini aç (son adım)
az.RehberAc=Başlanğıc bələdçisini aç (son addım)
en.ClaudeBaslat=Start Claude Desktop
tr.ClaudeBaslat=Claude Desktop'u başlat
az.ClaudeBaslat=Claude Desktop-u başlat
en.MaskIndiriliyor=Downloading ArthurMask
tr.MaskIndiriliyor=ArthurMask indiriliyor
az.MaskIndiriliyor=ArthurMask yüklənir
en.MaskAciklama=The privacy gate that masks client documents on your computer (about 1 GB). It takes a few minutes, depending on your connection.
tr.MaskAciklama=Müvekkil belgelerini bilgisayarınızda maskeleyen gizlilik kapısı (yaklaşık 1 GB). İnternet hızınıza göre birkaç dakika sürer.
az.MaskAciklama=Müvəkkil sənədlərini kompüterinizdə maskalayan məxfilik qapısı (təxminən 1 GB). İnternet sürətinizdən asılı olaraq bir neçə dəqiqə çəkir.
en.MaskIndirilmedi=ArthurMask could not be downloaded, or the download was stopped.
tr.MaskIndirilmedi=ArthurMask indirilemedi ya da indirme durduruldu.
az.MaskIndirilmedi=ArthurMask yüklənə bilmədi və ya yükləmə dayandırıldı.
en.MaskOlmadanKur=Install Arthur without ArthurMask for now? The UYAP bridge needs ArthurMask; ArthurMask is downloaded again in the background at the next update check.
tr.MaskOlmadanKur=Arthur şimdilik ArthurMask olmadan kurulsun mu? UYAP bağlantısı ArthurMask ister; ArthurMask bir sonraki güncelleme denetiminde arka planda yeniden indirilir.
az.MaskOlmadanKur=Arthur hələlik ArthurMask olmadan quraşdırılsın? UYAP bağlantısı üçün ArthurMask lazımdır; ArthurMask növbəti yeniləmə yoxlamasında arxa planda yenidən yüklənir.
en.MaskKuruluyor=Installing ArthurMask (this may take a few minutes)...
tr.MaskKuruluyor=ArthurMask kuruluyor (birkaç dakika sürebilir)...
az.MaskKuruluyor=ArthurMask quraşdırılır (bir neçə dəqiqə çəkə bilər)...
; Son sayfada kalın hatırlatma (yalnız yeni arayüz; Kod: CurPageChanged). Mesaj yazılı gelir ama gönderilmez.
en.MasaEnterHatirlatma=Important: when Claude Desktop opens, 'Arthur Masası'nı aç' is already typed in the message box. Press Enter to open the desk; the message is not sent by itself. The same happens every time you click the desktop icon.
tr.MasaEnterHatirlatma=Önemli: Claude Desktop açıldığında yazma kutusunda 'Arthur Masası'nı aç' yazılı gelir. Masanın açılması için Enter'a basın; mesaj kendiliğinden gönderilmez. Masaüstündeki simgeyle her açılışta da böyledir.
az.MasaEnterHatirlatma=Vacib: Claude Desktop açılanda mesaj qutusunda 'Arthur Masası'nı aç' (Arthur Masasını aç) yazılmış olur. Masanın açılması üçün Enter düyməsini basın; mesaj öz-özünə göndərilmir. İş masasındakı nişanla hər açılışda da belədir.
; Modül ekranı. Kısa açıklamalar istemci/kur.py'deki MODUL_METNI ile aynı tutulur (zip kurulumunun sorusu).
en.ModulBaslik=Choose modules
tr.ModulBaslik=Modülleri seçin
az.ModulBaslik=Modulları seçin
en.ModulAciklama=Tick what you want to install. At least one package is needed; run setup again later to change.
tr.ModulAciklama=Kurmak istediklerinizi işaretleyin. En az bir paket gerekir; sonra kurulumu yeniden çalıştırıp değiştirebilirsiniz.
az.ModulAciklama=Quraşdırmaq istədiklərinizi işarələyin. Ən azı bir paket lazımdır; sonra quraşdırmanı yenidən işə salıb dəyişə bilərsiniz.
en.ModulPaketler=Assistant packages (choose at least one)
tr.ModulPaketler=Asistan paketleri (en az birini seçin)
az.ModulPaketler=Köməkçi paketləri (ən azı birini seçin)
en.ModulAraclar=Tools
tr.ModulAraclar=Araçlar
az.ModulAraclar=Alətlər
en.ModulHukuk=Law Firm
tr.ModulHukuk=Hukuk Bürosu
az.ModulHukuk=Hüquq Bürosu
en.ModulHukukAciklama=For lawyers: petitions, contracts, case-law and legislation research, deadlines.
tr.ModulHukukAciklama=Avukatlar için dilekçe, sözleşme, içtihat ve mevzuat araştırması, süre takibi.
az.ModulHukukAciklama=Vəkillər üçün ərizə, müqavilə, məhkəmə təcrübəsi və qanunvericilik araşdırması, müddətlərin izlənməsi.
en.ModulKurumsal=Corporate Assistant
tr.ModulKurumsal=Kurumsal Asistan
az.ModulKurumsal=Korporativ Köməkçi
en.ModulKurumsalAciklama=For in-house legal teams: contract review, compliance, data protection, company law.
tr.ModulKurumsalAciklama=Şirket hukuk birimleri için sözleşme incelemesi, uyum, KVKK ve şirketler hukuku.
az.ModulKurumsalAciklama=Şirkətlərin hüquq şöbələri üçün müqavilələrin yoxlanması, uyğunluq, KVKK və şirkətlər hüququ.
en.ModulAdliye=Courthouse
tr.ModulAdliye=Courthouse
az.ModulAdliye=Courthouse
en.ModulAdliyeAciklama=For judges and court clerks: neutral drafts of reasoning, orders, writs and service.
tr.ModulAdliyeAciklama=Hâkim ve kalem için tarafsız taslak: gerekçe iskeleti, tensip, müzekkere, tebligat.
az.ModulAdliyeAciklama=Hakim və məhkəmə dəftərxanası üçün neytral qaralamalar: əsaslandırma, qərardadlar, rəsmi sorğular və bildirişlər.
en.ModulAkademisyen=Academician
tr.ModulAkademisyen=Akademisyen
az.ModulAkademisyen=Akademik
en.ModulAkademisyenAciklama=For legal academics: literature, citation checks, journal choice, publication ethics.
tr.ModulAkademisyenAciklama=Hukuk akademisyenleri için literatür, atıf doğrulama, dergi seçimi, yayın etiği.
az.ModulAkademisyenAciklama=Hüquqşünas akademiklər üçün ədəbiyyat, istinadların yoxlanması, jurnal seçimi, nəşr etikası.
en.ModulProfesyonel=Professional
tr.ModulProfesyonel=Profesyonel
az.ModulProfesyonel=Peşəkar
en.ModulProfesyonelAciklama=For non lawyers, their own company or work: occupational safety, public affairs, startups, software. Free for now.
tr.ModulProfesyonelAciklama=Avukat olmayanlar için kendi şirketi ya da işi: iş sağlığı ve güvenliği, kamu ilişkileri, startup, yazılım. Şimdilik ücretsiz.
az.ModulProfesyonelAciklama=Vəkil olmayanlar üçün öz şirkəti ya da işi: əməyin mühafizəsi, dövlət qurumları ilə əlaqələr, startap, proqram təminatı. Hələlik pulsuzdur.
en.ModulBireysel=Personal
tr.ModulBireysel=Bireysel
az.ModulBireysel=Fərdi
en.ModulBireyselAciklama=For non lawyers, their own everyday matters: rent, consumer, work, family, inheritance, enforcement.
tr.ModulBireyselAciklama=Avukat olmayanlar için kendi gündelik işi: kira, tüketici, iş, aile, miras, icra.
az.ModulBireyselAciklama=Vəkil olmayanlar üçün öz gündəlik işi: kirayə, istehlakçı, əmək, ailə, miras, icra.
en.ModulTapu=ArthurTapu
tr.ModulTapu=ArthurTapu
az.ModulTapu=ArthurTapu
en.ModulTapuAciklama=Live Turkish land-registry parcels (TKGM) by block/parcel or place name, with sketch.
tr.ModulTapuAciklama=Ada/parsel ya da yer adıyla TKGM'den canlı parsel bilgisi, kroki ve harç.
az.ModulTapuAciklama=Ada/parsel və ya yer adı ilə TKGM-dən (Türkiyənin tapu-kadastr idarəsi) canlı parsel məlumatı, kroki və rüsum.
en.ModulMask=ArthurMask
tr.ModulMask=ArthurMask
az.ModulMask=ArthurMask
en.ModulMaskAciklama=Masks documents on this computer before the AI sees them; about 1 GB download.
tr.ModulMaskAciklama=Belgeleri yapay zekâya vermeden önce bu bilgisayarda maskeler; yaklaşık 1 GB indirilir.
az.ModulMaskAciklama=Sənədləri süni intellektə verməzdən əvvəl bu kompüterdə maskalayır; təxminən 1 GB yüklənir.
en.ModulHafiza=Arthur Memory
tr.ModulHafiza=Arthur Hafıza
az.ModulHafiza=Arthur Yaddaş
en.ModulHafizaAciklama=Keeps your preferences, corrections and last session across chats, in a folder on this computer.
tr.ModulHafizaAciklama=Tercihlerinizi, düzeltmelerinizi ve son oturumu sohbetler arasında bu bilgisayardaki bir klasörde tutar.
az.ModulHafizaAciklama=Seçimlərinizi, düzəlişlərinizi və son sessiyanı söhbətlər arasında bu kompüterdəki bir qovluqda saxlayır.
en.ModulMaskKurulu=ArthurMask (already installed)
tr.ModulMaskKurulu=ArthurMask (bu bilgisayarda kurulu)
az.ModulMaskKurulu=ArthurMask (artıq quraşdırılıb)
en.ModulMaskKuruluAciklama=Installed on this computer; its updates arrive by themselves.
tr.ModulMaskKuruluAciklama=Bu bilgisayarda kurulu; güncellemeleri kendiliğinden gelir.
az.ModulMaskKuruluAciklama=Bu kompüterdə quraşdırılıb; yeniləmələri özü gəlir.
; UYAP Dashboard (yalnız Windows; derle.py /DUyapVar): Mask açıklamasının sonuna eklenir. ortak.uyap_acik ile aynı koşul.
en.ModulMaskUyap=With Law Firm or Corporate, the UYAP Dashboard comes too.
tr.ModulMaskUyap=Hukuk Bürosu ya da Kurumsal ile UYAP Dashboard da gelir.
az.ModulMaskUyap=Hüquq Bürosu və ya Korporativ Köməkçi ilə birlikdə UYAP Dashboard da gəlir.
en.ModulPaketGerekli=Choose at least one package: Law Firm, Corporate Assistant, Courthouse, Academician, Professional or Personal.
tr.ModulPaketGerekli=En az bir paket seçin: Hukuk Bürosu, Kurumsal Asistan, Courthouse, Akademisyen, Profesyonel ya da Bireysel.
az.ModulPaketGerekli=Ən azı bir paket seçin: Hüquq Bürosu, Korporativ Köməkçi, Courthouse, Akademik, Peşəkar və ya Fərdi.
en.ModulGecersiz=Invalid /MODULLER value: %1%n%nUse a comma-separated list with at least one package, for example /MODULLER=adliye,tapu,mask. Modules: hukuk-burosu, kurumsal, adliye, akademisyen, profesyonel, bireysel, tapu, mask, hafiza.
tr.ModulGecersiz=Geçersiz /MODULLER değeri: %1%n%nEn az bir paket içeren, virgülle ayrılmış bir liste verin, örneğin /MODULLER=adliye,tapu,mask. Modüller: hukuk-burosu, kurumsal, adliye, akademisyen, profesyonel, bireysel, tapu, mask, hafiza.
az.ModulGecersiz=Yanlış /MODULLER dəyəri: %1%n%nƏn azı bir paketi olan, vergüllə ayrılmış siyahı verin, məsələn /MODULLER=adliye,tapu,mask. Modullar: hukuk-burosu, kurumsal, adliye, akademisyen, profesyonel, bireysel, tapu, mask, hafiza.
en.ModulOzet=Modules:
tr.ModulOzet=Modüller:
az.ModulOzet=Modullar:
; Arayüz ekranı (2.7.0), modül ekranından sonra (Kod: ArayuzSayfasiOlustur). macOS kurulumu da bu metinleri okur.
en.ArayuzBaslik=Choose the interface
tr.ArayuzBaslik=Arayüzü seçin
az.ArayuzBaslik=İnterfeysi seçin
en.ArayuzAciklama=How should Arthur open? Run setup again later to change.
tr.ArayuzAciklama=Arthur nasıl açılsın? Sonra kurulumu yeniden çalıştırıp değiştirebilirsiniz.
az.ArayuzAciklama=Arthur necə açılsın? Sonra quraşdırmanı yenidən işə salıb dəyişə bilərsiniz.
en.ArayuzYeni=Arthur new interface
tr.ArayuzYeni=Arthur yeni arayüz
az.ArayuzYeni=Arthur yeni interfeys
en.ArayuzYeniAciklama=The desktop icon opens Arthur Masası inside the app you chose (Claude Desktop or ChatGPT): modules on the left, the steps in the middle; results come as Arthur cards. Recommended.
tr.ArayuzYeniAciklama=Masaüstündeki simge Arthur Masası'nı seçtiğiniz uygulamanın (Claude Desktop ya da ChatGPT) içinde açar: solda modüller, ortada iş adımları; sonuçlar Arthur kartlarıyla gelir. Önerilen.
az.ArayuzYeniAciklama=İş masasındakı nişan Arthur Masasını seçdiyiniz tətbiqin (Claude Desktop və ya ChatGPT) içində açır: solda modullar, ortada iş addımları; nəticələr Arthur kartları ilə gəlir. Tövsiyə olunur.
en.ArayuzKlasik=The app's own chat (classic)
tr.ArayuzKlasik=Uygulamanın kendi sohbeti (klasik)
az.ArayuzKlasik=Tətbiqin öz söhbəti (klassik)
en.ArayuzKlasikAciklama=The app you chose opens as usual and you type your question in the chat. No desk and no cards; results come as text.
tr.ArayuzKlasikAciklama=Seçtiğiniz uygulama her zamanki gibi açılır, sorunuzu sohbete yazarsınız. Masa ve kartlar kapalı; sonuçlar metin olarak gelir.
az.ArayuzKlasikAciklama=Seçdiyiniz tətbiq həmişəki kimi açılır, sualınızı söhbətə yazırsınız. Masa və kartlar bağlıdır; nəticələr mətn kimi gəlir.
en.ArayuzOzet=Interface:
tr.ArayuzOzet=Arayüz:
az.ArayuzOzet=İnterfeys:
en.ArayuzGecersiz=Invalid /ARAYUZ value: %1%n%nUse yeni (Arthur new interface) or klasik (the app's own chat).
tr.ArayuzGecersiz=Geçersiz /ARAYUZ değeri: %1%n%nyeni (Arthur yeni arayüz) ya da klasik (uygulamanın kendi sohbeti) yazın.
az.ArayuzGecersiz=Yanlış /ARAYUZ dəyəri: %1%n%nyeni (Arthur yeni interfeys) və ya klasik (tətbiqin öz söhbəti) yazın.
; Bitiş sayfasındaki kutu, seçilen uygulamaya göre (Kod: MasaAcMetni). İkisi seçildiyse simge başlangıç panelini açar,
; masa oradaki iki düğmeyle seçilen uygulamada açılır (K29).
en.MasaAc_claude=Open Arthur Masası in Claude Desktop
tr.MasaAc_claude=Arthur Masası'nı Claude Desktop'ta aç
az.MasaAc_claude=Arthur Masasını Claude Desktop-da aç
en.MasaAc_chatgpt=Open Arthur Masası in ChatGPT
tr.MasaAc_chatgpt=Arthur Masası'nı ChatGPT'de aç
az.MasaAc_chatgpt=Arthur Masasını ChatGPT-də aç
en.MasaAc_ikisi=Open the start panel (the desk opens in Claude Desktop or ChatGPT)
tr.MasaAc_ikisi=Başlangıç panelini aç (masa Claude Desktop'ta ya da ChatGPT'de açılır)
az.MasaAc_ikisi=Başlanğıc panelini aç (masa Claude Desktop-da və ya ChatGPT-də açılır)
en.ChatGPTBaslat=Start ChatGPT
tr.ChatGPTBaslat=ChatGPT'yi başlat
az.ChatGPTBaslat=ChatGPT-ni başlat
; "Kimsiniz?" ekranı (T051, A27): lisanstan hemen sonra, tek seçim (Kod: KimlikSayfasiOlustur). Seçim modül ekranını
; önden doldurur; Profesyonel ve Bireysel yalnız kendi paketini ve araçları görür. Kısa metinler istemci/kur.py'deki
; KIMLIK_METNI ile aynı tutulur (zip kurulumunun sorusu). macOS kurulumu da Kimlik* metinlerini okur.
en.KimlikBaslik=Who are you?
tr.KimlikBaslik=Kimsiniz?
az.KimlikBaslik=Siz kimsiniz?
en.KimlikAciklama=Arthur is installed for your choice. Choose one; run setup again later to change.
tr.KimlikAciklama=Arthur seçiminize göre kurulur. Birini seçin; sonra kurulumu yeniden çalıştırıp değiştirebilirsiniz.
az.KimlikAciklama=Arthur seçiminizə görə quraşdırılır. Birini seçin; sonra quraşdırmanı yenidən işə salıb dəyişə bilərsiniz.
en.Kimlik_avukat=Lawyer
tr.Kimlik_avukat=Avukat
az.Kimlik_avukat=Vəkil
en.Kimlik_avukatAciklama=Lawyer or trainee registered with a bar.
tr.Kimlik_avukatAciklama=Baroya kayıtlı avukat ve stajyer.
az.Kimlik_avukatAciklama=Vəkillər kollegiyasına üzv vəkil və stajçı.
en.Kimlik_sirket=In-house lawyer
tr.Kimlik_sirket=Şirket hukukçusu
az.Kimlik_sirket=Şirkət hüquqşünası
en.Kimlik_sirketAciklama=Lawyer or legal counsel in a company or institution.
tr.Kimlik_sirketAciklama=Şirket ya da kurum hukuk biriminde avukat ve hukukçu.
az.Kimlik_sirketAciklama=Şirkətin və ya qurumun hüquq şöbəsində vəkil və hüquqşünas.
en.Kimlik_adliye=Judge or court clerk
tr.Kimlik_adliye=Hâkim ve kalem
az.Kimlik_adliye=Hakim və dəftərxana
en.Kimlik_adliyeAciklama=Judge, prosecutor or court registry.
tr.Kimlik_adliyeAciklama=Hâkim, savcı ve mahkeme kalemi.
az.Kimlik_adliyeAciklama=Hakim, prokuror və məhkəmə dəftərxanası.
en.Kimlik_akademisyen=Academician
tr.Kimlik_akademisyen=Akademisyen
az.Kimlik_akademisyen=Akademik
en.Kimlik_akademisyenAciklama=Legal academic or researcher.
tr.Kimlik_akademisyenAciklama=Hukuk akademisyeni ve araştırmacı.
az.Kimlik_akademisyenAciklama=Hüquq akademiki və tədqiqatçı.
en.Kimlik_profesyonel=Professional
tr.Kimlik_profesyonel=Profesyonel
az.Kimlik_profesyonel=Peşəkar
en.Kimlik_profesyonelAciklama=Not a lawyer; information for your own company or work (occupational safety, public affairs, startups, software).
tr.Kimlik_profesyonelAciklama=Avukat değilim; kendi şirketim ya da işim için bilgi (iş sağlığı ve güvenliği, kamu ilişkileri, startup, yazılım).
az.Kimlik_profesyonelAciklama=Vəkil deyiləm; öz şirkətim və ya işim üçün məlumat (əməyin mühafizəsi, dövlət qurumları ilə əlaqələr, startap, proqram təminatı).
en.Kimlik_bireysel=Personal
tr.Kimlik_bireysel=Bireysel
az.Kimlik_bireysel=Fərdi
en.Kimlik_bireyselAciklama=Not a lawyer; information for your own everyday matter (rent, consumer, work, family, inheritance).
tr.Kimlik_bireyselAciklama=Avukat değilim; kendi gündelik işim için bilgi (kira, tüketici, iş, aile, miras).
az.Kimlik_bireyselAciklama=Vəkil deyiləm; öz gündəlik işim üçün məlumat (kirayə, istehlakçı, əmək, ailə, miras).
en.KimlikGerekli=Choose who you are to continue.
tr.KimlikGerekli=Devam etmek için kim olduğunuzu seçin.
az.KimlikGerekli=Davam etmək üçün kim olduğunuzu seçin.
en.KimlikGecersiz=Invalid /KIMLIK value: %1%n%nUse one of: avukat, sirket, adliye, akademisyen, profesyonel, bireysel.
tr.KimlikGecersiz=Geçersiz /KIMLIK değeri: %1%n%nŞunlardan birini yazın: avukat, sirket, adliye, akademisyen, profesyonel, bireysel.
az.KimlikGecersiz=Yanlış /KIMLIK dəyəri: %1%n%nBunlardan birini yazın: avukat, sirket, adliye, akademisyen, profesyonel, bireysel.
en.KimlikUyumsuz=/MODULLER does not fit /KIMLIK=%1.%n%nprofesyonel and bireysel take only their own package and the tools tapu, mask and hafiza.
tr.KimlikUyumsuz=/MODULLER, /KIMLIK=%1 ile uyuşmuyor.%n%nprofesyonel ve bireysel yalnız kendi paketini ve tapu, mask, hafiza araçlarını alır.
az.KimlikUyumsuz=/MODULLER /KIMLIK=%1 ilə uyğun gəlmir.%n%nprofesyonel və bireysel yalnız öz paketini və tapu, mask, hafiza alətlərini alır.
en.KimlikOzet=Who you are:
tr.KimlikOzet=Kimsiniz:
az.KimlikOzet=Siz kimsiniz:
en.MaskOlmadanKurGenel=Install Arthur without ArthurMask for now? ArthurMask is downloaded again in the background at the next update check.
tr.MaskOlmadanKurGenel=Arthur şimdilik ArthurMask olmadan kurulsun mu? ArthurMask bir sonraki güncelleme denetiminde arka planda yeniden indirilir.
az.MaskOlmadanKurGenel=Arthur hələlik ArthurMask olmadan quraşdırılsın? ArthurMask növbəti yeniləmə yoxlamasında arxa planda yenidən yüklənir.
; Asistan ekranı (16.11.2026, K21): lisanstan sonra, modüllerden önce (Kod: AsistanSayfasiOlustur). Bu bilgisayarda
; kurulu olan önden işaretli gelir; en az biri gerekir. macOS kurulumu da Asistan* metinlerini okur.
en.AsistanBaslik=Choose your AI app
tr.AsistanBaslik=Yapay zekâ uygulamanızı seçin
az.AsistanBaslik=Süni intellekt tətbiqinizi seçin
en.AsistanAciklama=Arthur works inside the app you choose. Tick at least one; run setup again later to change.
tr.AsistanAciklama=Arthur seçtiğiniz uygulamanın içinde çalışır. En az birini işaretleyin; sonra kurulumu yeniden çalıştırıp değiştirebilirsiniz.
az.AsistanAciklama=Arthur seçdiyiniz tətbiqin içində işləyir. Ən azı birini işarələyin; sonra quraşdırmanı yenidən işə salıb dəyişə bilərsiniz.
en.AsistanClaude=Claude Desktop
tr.AsistanClaude=Claude Desktop
az.AsistanClaude=Claude Desktop
en.AsistanClaudeAciklama=Anthropic's desktop app. If it is not installed, setup installs it too.
tr.AsistanClaudeAciklama=Anthropic'in masaüstü uygulaması. Kurulu değilse kurulum onu da kurar.
az.AsistanClaudeAciklama=Anthropic-in masaüstü tətbiqi. Quraşdırılmayıbsa, quraşdırma onu da quraşdırır.
en.AsistanChatGPT=ChatGPT
tr.AsistanChatGPT=ChatGPT
az.AsistanChatGPT=ChatGPT
en.AsistanChatGPTAciklama=OpenAI's desktop app. If it is not installed, setup installs it from the Microsoft Store; if that is not possible, the desktop icon opens the official download page.
tr.AsistanChatGPTAciklama=OpenAI'ın masaüstü uygulaması. Kurulu değilse kurulum onu Microsoft Store'dan kurar; olmazsa masaüstündeki simge resmî indirme sayfasını açar.
az.AsistanChatGPTAciklama=OpenAI-ın masaüstü tətbiqi. Quraşdırılmayıbsa, quraşdırma onu Microsoft Store-dan quraşdırır; alınmasa, iş masasındakı nişan rəsmi yükləmə səhifəsini açır.
en.AsistanKurulu=(installed on this computer)
tr.AsistanKurulu=(bu bilgisayarda kurulu)
az.AsistanKurulu=(bu kompüterdə quraşdırılıb)
en.AsistanMarka=Claude is a trademark of Anthropic; ChatGPT and OpenAI are trademarks of OpenAI.
tr.AsistanMarka=Claude, Anthropic'in; ChatGPT ve OpenAI, OpenAI'ın markalarıdır.
az.AsistanMarka=Claude Anthropic-in, ChatGPT və OpenAI isə OpenAI-ın ticarət nişanlarıdır.
en.AsistanGerekli=Choose at least one app: Claude Desktop or ChatGPT.
tr.AsistanGerekli=En az bir uygulama seçin: Claude Desktop ya da ChatGPT.
az.AsistanGerekli=Ən azı bir tətbiq seçin: Claude Desktop və ya ChatGPT.
en.AsistanGecersiz=Invalid /ASISTAN value: %1%n%nUse claude, chatgpt or ikisi (both).
tr.AsistanGecersiz=Geçersiz /ASISTAN değeri: %1%n%nclaude, chatgpt ya da ikisi yazın.
az.AsistanGecersiz=Yanlış /ASISTAN dəyəri: %1%n%nclaude, chatgpt və ya ikisi (hər ikisi) yazın.
en.AsistanOzet=AI app:
tr.AsistanOzet=Yapay zekâ uygulaması:
az.AsistanOzet=Süni intellekt tətbiqi:
; Seçimin adı: hazır sayfasının listesi (Uyg_) ve cümle içinde (UygYa_: "... açıksa kapatılır").
en.Uyg_claude=Claude Desktop
tr.Uyg_claude=Claude Desktop
az.Uyg_claude=Claude Desktop
en.Uyg_chatgpt=ChatGPT
tr.Uyg_chatgpt=ChatGPT
az.Uyg_chatgpt=ChatGPT
en.Uyg_ikisi=Claude Desktop and ChatGPT
tr.Uyg_ikisi=Claude Desktop ve ChatGPT
az.Uyg_ikisi=Claude Desktop və ChatGPT
en.UygYa_claude=Claude Desktop
tr.UygYa_claude=Claude Desktop
az.UygYa_claude=Claude Desktop
en.UygYa_chatgpt=ChatGPT
tr.UygYa_chatgpt=ChatGPT
az.UygYa_chatgpt=ChatGPT
en.UygYa_ikisi=Claude Desktop or ChatGPT
tr.UygYa_ikisi=Claude Desktop ya da ChatGPT
az.UygYa_ikisi=Claude Desktop və ya ChatGPT
; "Kurulmaya hazır" sayfasının metni (Kod: CurPageChanged), %1 seçilen uygulama. [Messages] ReadyLabel2a/b Claude
; Desktop'lu hâliyle yedek olarak durur.
en.HazirMetni=Click Install. If you chose ArthurMask and it is not installed yet, it is downloaded (about 1 GB, a few minutes). %1 is closed if it is open, so send any message you are typing first. No administrator rights are needed; from now on updates install themselves in the background.
tr.HazirMetni=Kur düğmesine tıklayın. ArthurMask'i seçtiyseniz ve bilgisayarda kurulu değilse indirilir (yaklaşık 1 GB, birkaç dakika). %1 açıksa kapatılır; yazdığınız bir mesaj varsa önce gönderin. Yönetici yetkisi gerekmez; güncellemeler bundan sonra arka planda kendiliğinden kurulur.
az.HazirMetni=Quraşdır düyməsinə klikləyin. ArthurMask-ı seçmisinizsə və o, kompüterdə quraşdırılmayıbsa, yüklənir (təxminən 1 GB, bir neçə dəqiqə). %1 açıqdırsa, bağlanır; yazdığınız mesaj varsa, əvvəlcə göndərin. Administrator hüquqları tələb olunmur; bundan sonra yeniləmələr arxa planda özü quraşdırılır.
; Bitiş sayfası, ChatGPT ya da ikisi seçildiyse (Kod: CurPageChanged); yalnız Claude'da [Messages] FinishedLabel.
en.Bitti_chatgpt={#UrunAd} is installed.%n%nThe package icons on the desktop ({#UrunAd}, Courthouse, Academician) open the interface you chose: with the new interface, ChatGPT with 'Arthur Masası'nı aç' typed (press Enter); with the classic one, ChatGPT and the start panel. You can also open a new chat in ChatGPT and type your question. If ChatGPT asks for permission the first time it uses a tool, allow it.%n%nTo add or remove modules, or to change the app or the interface, run this setup again.
tr.Bitti_chatgpt={#UrunAd} kuruldu.%n%nMasaüstündeki paket simgeleri ({#UrunAd}, Courthouse, Akademisyen) seçtiğiniz arayüzü açar: yeni arayüzde ChatGPT 'Arthur Masası'nı aç' yazılı gelir (Enter'a basın), klasikte ChatGPT ve başlangıç paneli açılır. ChatGPT'de yeni bir sohbet açıp sorunuzu doğrudan da yazabilirsiniz. ChatGPT bir aracı ilk kez kullanırken izin sorarsa izin verin.%n%nModül eklemek, çıkarmak, uygulamayı ya da arayüzü değiştirmek için bu kurulumu yeniden çalıştırın.
az.Bitti_chatgpt={#UrunAd} quraşdırıldı.%n%nİş masasındakı paket nişanları ({#UrunAd}, Courthouse, Akademik) seçdiyiniz interfeysi açır: yeni interfeysdə ChatGPT 'Arthur Masası'nı aç' yazılmış halda açılır (Enter düyməsini basın), klassikdə ChatGPT və başlanğıc paneli açılır. ChatGPT-də yeni söhbət açıb sualınızı birbaşa da yaza bilərsiniz. ChatGPT hər hansı aləti ilk dəfə istifadə edərkən icazə soruşsa, icazə verin.%n%nModul əlavə etmək, çıxarmaq, tətbiqi və ya interfeysi dəyişmək üçün bu quraşdırmanı yenidən işə salın.
en.Bitti_ikisi={#UrunAd} is installed.%n%nThe package icons on the desktop ({#UrunAd}, Courthouse, Academician) open the start panel. Its two buttons open Arthur in Claude Desktop or in ChatGPT: with the new interface, 'Arthur Masası'nı aç' is typed (press Enter). If the app asks for permission the first time it uses a tool, allow it ('Always allow' in Claude Desktop).%n%nTo add or remove modules, or to change the apps or the interface, run this setup again.
tr.Bitti_ikisi={#UrunAd} kuruldu.%n%nMasaüstündeki paket simgeleri ({#UrunAd}, Courthouse, Akademisyen) başlangıç panelini açar. Paneldeki iki düğme Arthur'u Claude Desktop'ta ya da ChatGPT'de açar: yeni arayüzde 'Arthur Masası'nı aç' yazılı gelir (Enter'a basın). Uygulama bir aracı ilk kez kullanırken izin sorarsa izin verin (Claude Desktop'ta 'Always allow').%n%nModül eklemek, çıkarmak, uygulamaları ya da arayüzü değiştirmek için bu kurulumu yeniden çalıştırın.
az.Bitti_ikisi={#UrunAd} quraşdırıldı.%n%nİş masasındakı paket nişanları ({#UrunAd}, Courthouse, Akademik) başlanğıc panelini açır. Paneldəki iki düymə Arthur-u Claude Desktop-da və ya ChatGPT-də açır: yeni interfeysdə 'Arthur Masası'nı aç' yazılmış olur (Enter düyməsini basın). Tətbiq hər hansı aləti ilk dəfə istifadə edərkən icazə soruşsa, icazə verin (Claude Desktop-da 'Always allow').%n%nModul əlavə etmək, çıxarmaq, tətbiqləri və ya interfeysi dəyişmək üçün bu quraşdırmanı yenidən işə salın.
; Son sayfadaki kalın hatırlatma, ChatGPT ya da ikisi seçildiyse (yalnız Claude'da MasaEnterHatirlatma).
en.Enter_chatgpt=Important: when ChatGPT opens, 'Arthur Masası'nı aç' is already typed in the message box. Press Enter to open the desk; the message is not sent by itself. The same happens every time you click the desktop icon.
tr.Enter_chatgpt=Önemli: ChatGPT açıldığında yazma kutusunda 'Arthur Masası'nı aç' yazılı gelir. Masanın açılması için Enter'a basın; mesaj kendiliğinden gönderilmez. Masaüstündeki simgeyle her açılışta da böyledir.
az.Enter_chatgpt=Vacib: ChatGPT açılanda mesaj qutusunda 'Arthur Masası'nı aç' (Arthur Masasını aç) yazılmış olur. Masanın açılması üçün Enter düyməsini basın; mesaj öz-özünə göndərilmir. İş masasındakı nişanla hər açılışda da belədir.
en.Enter_ikisi=Important: click the Claude Desktop or ChatGPT button on the start panel; the app opens with 'Arthur Masası'nı aç' typed in the message box. Press Enter to open the desk; the message is not sent by itself.
tr.Enter_ikisi=Önemli: Başlangıç panelindeki Claude Desktop ya da ChatGPT düğmesine tıklayın; uygulama yazma kutusunda 'Arthur Masası'nı aç' yazılı açılır. Masanın açılması için Enter'a basın; mesaj kendiliğinden gönderilmez.
az.Enter_ikisi=Vacib: başlanğıc panelindəki Claude Desktop və ya ChatGPT düyməsinə klikləyin; tətbiq mesaj qutusunda 'Arthur Masası'nı aç' yazılmış halda açılır. Masanın açılması üçün Enter düyməsini basın; mesaj öz-özünə göndərilmir.
; Kurulumun son adımında durum satırı (Kod: CurStepChanged).
en.Baglaniyor_claude=Connecting to Claude Desktop...
tr.Baglaniyor_claude=Claude Desktop'a bağlanıyor...
az.Baglaniyor_claude=Claude Desktop-a qoşulur...
en.Baglaniyor_chatgpt=Connecting to ChatGPT...
tr.Baglaniyor_chatgpt=ChatGPT'ye bağlanıyor...
az.Baglaniyor_chatgpt=ChatGPT-yə qoşulur...
en.Baglaniyor_ikisi=Connecting to Claude Desktop and ChatGPT...
tr.Baglaniyor_ikisi=Claude Desktop'a ve ChatGPT'ye bağlanıyor...
az.Baglaniyor_ikisi=Claude Desktop-a və ChatGPT-yə qoşulur...
; Kaldırırken (Kod: CurUninstallStepChanged; T078). %1: masa geçmişinin klasörü. Varsayılan düğme Hayır: geçmiş kalır.
; Metin istemci ortak.GECMIS_SORUSU ile aynıdır (KALDIR.cmd ve macOS penceresi; test_istemci denetler).
en.GecmisSilinsinMi=Delete the desk history too?%n%nThe questions, answers and research on the History screen of the Arthur desk are kept in a separate folder on this computer:%n%1%n%nIf you answer No, they stay and appear on the History screen when you install Arthur again. If you answer Yes, only this folder is deleted; this cannot be undone.
tr.GecmisSilinsinMi=Masa geçmişi de silinsin mi?%n%nArthur Masası'nın Geçmiş ekranındaki sorular, cevaplar ve araştırmalar bu bilgisayarda ayrı bir klasörde durur:%n%1%n%nHayır derseniz kalır; Arthur'u yeniden kurduğunuzda Geçmiş ekranında görünür. Evet derseniz yalnız bu klasör silinir; geri alınamaz.
az.GecmisSilinsinMi=Masanın tarixçəsi də silinsin?%n%nArthur Masasının Tarixçə ekranındakı suallar, cavablar və araşdırmalar bu kompüterdə ayrıca qovluqda saxlanılır:%n%1%n%nXeyr desəniz, qalır; Arthur-u yenidən quraşdırdığınızda Tarixçə ekranında görünür. Bəli desəniz, yalnız bu qovluq silinir; geri qaytarıla bilməz.
en.GecmisTasinamadi=Uninstall stopped; nothing was deleted.%n%nSome desk history records could not be moved to their new place and are still in the installation folder:%n%1%n%nDeleting the installation folder would have deleted them too. Free some disk space, fix the folder's permissions or restart the computer, then uninstall Arthur again. If you like, copy the records somewhere else first.
tr.GecmisTasinamadi=Kaldırma durduruldu; hiçbir şey silinmedi.%n%nMasa geçmişindeki bazı kayıtlar yeni yerine taşınamadı ve hâlâ kurulum klasöründe:%n%1%n%nKurulum klasörü silinseydi bu kayıtlar da silinirdi. Diskte yer açın, klasörün izinlerini düzeltin ya da bilgisayarı yeniden başlatın; sonra Arthur'u yeniden kaldırın. İsterseniz kayıtları önce başka bir yere kopyalayın.
az.GecmisTasinamadi=Silmə dayandırıldı; heç nə silinmədi.%n%nMasanın tarixçəsindəki bəzi qeydlər yeni yerinə köçürülə bilmədi və hələ quraşdırma qovluğundadır:%n%1%n%nQuraşdırma qovluğu silinsəydi, bu qeydlər də silinərdi. Diskdə yer açın, qovluğun icazələrini düzəldin və ya kompüteri yenidən başladın; sonra Arthur-u yenidən silin. İstəsəniz, qeydləri əvvəlcə başqa yerə köçürün.

[Files]
Source: "{#Kaynak}\runtime\*"; DestDir: "{app}\runtime"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "{#Kaynak}\bin\*"; DestDir: "{app}\bin"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "{#Kaynak}\surumler\{#Surum}\*"; DestDir: "{app}\surumler\{#Surum}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "{#Kaynak}\rehber\*"; DestDir: "{app}\rehber"; Flags: ignoreversion recursesubdirs createallsubdirs
; ayar.json doğrudan yazılmaz: yeniden kurulum kullanıcının eklediği anahtarları (hafiza_dizini, bildirim ...)
; silerdi. Dosya ayar.yeni.json adıyla iner, kur --kurulum yayıncı anahtarlarını ayar.json'a işler
; (ortak.ayar_birlestir).
Source: "{#Kaynak}\ayar.json"; DestDir: "{app}"; DestName: "ayar.yeni.json"; Flags: ignoreversion
Source: "{#Kaynak}\LICENSE.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#Kaynak}\LISANS.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#Kaynak}\LISENZIYA.txt"; DestDir: "{app}"; Flags: ignoreversion
#if FirmaAd != ""
Source: "{#Kaynak}\firma\*"; DestDir: "{app}\firma"; Flags: ignoreversion recursesubdirs createallsubdirs
#endif

[Icons]
; Kısayolları kur.py yazar (zip yolu da aynısını yazsın diye): ana ArthurLegal simgesi, Tapu, rehber,
; knowledge klasörü, güncelleme denetimi. Burada yalnız kaldırma girdisi kalır.
Name: "{group}\{cm:KaldirAdi}"; Filename: "{uninstallexe}"

[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "ArthurLegalGuncelleme"; ValueData: """{app}\runtime\pythonw.exe"" -B ""{app}\bin\al.py"" guncelle --sessiz"; Flags: uninsdeletevalue

[Run]
; Yeni arayüzde tek kutu: ana simgenin işi (al.py kisayol baslat), seçilen uygulamayı masa mesajıyla açar (ikisi
; seçildiyse başlangıç panelini), rehber ilk açılışta kendiliğinden gelir. Klasikte başlangıç rehberi ve seçilen
; uygulama(lar). ChatGPT kurulamadıysa kutusu çıkmaz; simge resmî indirme sayfasını açar (K28).
Filename: "{app}\runtime\pythonw.exe"; Parameters: "-B ""{app}\bin\al.py"" kisayol baslat"; Description: "{code:MasaAcMetni}"; Flags: postinstall nowait skipifsilent; Check: ArayuzYeni
Filename: "{app}\rehber\{cm:RehberDosyasi}"; Description: "{cm:RehberAc}"; Flags: postinstall shellexec nowait skipifsilent; Check: not ArayuzYeni
Filename: "claude://"; Description: "{cm:ClaudeBaslat}"; Flags: postinstall shellexec nowait skipifsilent; Check: (not ArayuzYeni) and AsistanVar('claude')
Filename: "{win}\explorer.exe"; Parameters: "shell:AppsFolder\OpenAI.Codex_2p2nqsd0c76g0!App"; Description: "{cm:ChatGPTBaslat}"; Flags: postinstall nowait skipifsilent; Check: (not ArayuzYeni) and AsistanVar('chatgpt') and ChatGPTKurulu

[UninstallRun]
Filename: "{app}\runtime\python.exe"; Parameters: "-B ""{app}\bin\al.py"" kur --kaldir"; Flags: runhidden waituntilterminated; RunOnceId: "ClaudeKaydiniSil"

[UninstallDelete]
; Kurulumdan sonra yazılanlar (güncellemeyle gelen sürüm klasörleri, durum.js, KALDIR.cmd, günlükler)
; Inno'nun dosya listesinde yok; klasör tümüyle silinir. Klasör yalnız ArthurLegal'e aittir.
; Masa geçmişi bu klasörde DEĞİLDİR (%USERPROFILE%\.arthurlegal\masa-gecmisi, ortak.MASA_GECMISI; T078): buraya hiçbir
; zaman eklenmez (test_istemci denetler). [UninstallRun]'daki kur --kaldir, klasör silinmeden önce 3.6.0 ve öncesinin
; {app}\veri\masa-gecmisi kayıtlarını oraya taşır. Silinmesini avukat isterse CurUninstallStepChanged siler.
Type: filesandordirs; Name: "{app}"

[Code]
const
  MODUL_SAYISI = 9;
  KIMLIK_SAYISI = 6;
  { 2.5.0'dan önceki kurulumların modülleri (ortak.ESKI_SECIM): seçim verilmeyen sessiz kurulum bunlarla sürer. }
  ESKI_SECIM = 'hukuk-burosu,kurumsal,tapu,mask';

var
  IndirmeSayfasi: TDownloadWizardPage;
  MaskIndirildi: Boolean;
  KimlikSayfasi: TWizardPage;
  KimlikSecenegi: array[0..5] of TNewRadioButton;
  { "Kimsiniz?" seçimi (T051): ortak.KIMLIKLER'den biri. kur.py'ye --kimlik ile geçer; önceki veri olarak saklanır.
    KimlikUygulanan: modül ekranının en son hangi kimliğe göre doldurulduğu (kimlik değişmedikçe seçime dokunulmaz).
    KimlikYaz: kimlik açıkça seçildi ya da verildi; yalnız o zaman kaydedilir. Kimlik alanı olmayan eski kurulumun
    sessiz yeniden kurulumu türetilen kimliği yazmaz, hiçbir şey sormaz. ModullerVerildi: /MODULLER verildi, ön seçim
    uygulanmaz. }
  Kimlik, KimlikUygulanan: String;
  KimlikYaz, ModullerVerildi: Boolean;
  ModulSayfasi: TWizardPage;
  { Modül ekranı (T073): sayfa yüzeyini dolduran, kendiliğinden kayan onay listesi (TNewCheckListBox; tekerlek, çubuk
    ve klavye Windows'un). ModulSatiri: I'inci modülün listedeki satırı, görünmüyorsa ya da derlemede yoksa -1.
    ModulIsaretli: modülün işareti; liste her yerleşimde bundan yeniden kurulur, sayfadan çıkarken listeden okunur. }
  ModulListesi: TNewCheckListBox;
  ModulSatiri: array[0..8] of Integer;
  ModulIsaretli: array[0..8] of Boolean;
  { Seçilen modüller, virgüllü ve ortak.MODULLER sırasıyla (ör. "adliye,tapu,mask"). kur.py'ye --moduller ile geçer;
    önceki veri olarak saklanır, kurulum yeniden açılınca işaretli gelir. }
  Secim: String;
  ArayuzSayfasi: TWizardPage;
  ArayuzSecenegi: array[0..1] of TNewRadioButton;
  { Seçilen arayüz: 'yeni' (ArthurLegal Masası) ya da 'klasik' (Claude Desktop). kur.py'ye --arayuz ile geçer; önceki
    veri olarak saklanır. İlk kurulumda yeni seçili gelir. }
  Arayuz: String;
  EnterHatirlatmasi: TNewStaticText;
  AsistanSayfasi: TWizardPage;
  AsistanKutusu: array[0..1] of TNewCheckBox;
  { Seçilen yapay zekâ uygulaması (K21): 'claude', 'chatgpt' ya da 'ikisi'. kur.py'ye --asistan ile geçer; önceki veri
    olarak saklanır. İlk kurulumda bu bilgisayarda kurulu olan önden işaretli gelir; hiçbiri yoksa Claude Desktop. }
  Asistan: String;
  OncekiAsistan: String;

{ ArthurMask iki klasörden birinde olabilir: yeni sürümler bitişik adlı "ArthurMask" klasörüne kurar, önceki sürümler
  "Arthur Mask" klasöründedir (T029, T052; istemci ortak.mask_koku ile aynı sıra). }
function MaskKurulu: Boolean;
begin
  Result := FileExists(ExpandConstant('{localappdata}\Programs\ArthurMask\runtime\python.exe')) or
            FileExists(ExpandConstant('{localappdata}\Programs\Arthur Mask\runtime\python.exe'));
end;

function PaketKlasoruVar(const Desen: String): Boolean;
var
  F: TFindRec;
begin
  Result := FindFirst(ExpandConstant('{localappdata}\Packages\') + Desen, F);
  if Result then
    FindClose(F);
end;

{ kur.claude_kurulu ve ortak.chatgpt_kurulu ile aynı ölçüt. ChatGPT: Microsoft Store paketi OpenAI.Codex (yerel MCP
  sunucularını çalıştıran sürüm; eski "ChatGPT Classic" sayılmaz). }
function ClaudeKurulu: Boolean;
begin
  Result := DirExists(ExpandConstant('{localappdata}\AnthropicClaude')) or PaketKlasoruVar('Claude_*');
end;

function ChatGPTKurulu: Boolean;
begin
  Result := PaketKlasoruVar('OpenAI.Codex_*');
end;

function AsistanGecerli(const Kod: String): Boolean;
begin
  Result := (Kod = 'claude') or (Kod = 'chatgpt') or (Kod = 'ikisi');
end;

{ [Run] Check'i ve kapatma: seçimde bu uygulama var mı. }
function AsistanVar(const Kod: String): Boolean;
begin
  Result := (Asistan = Kod) or (Asistan = 'ikisi');
end;

function MasaAcMetni(Param: String): String;
begin
  Result := CustomMessage('MasaAc_' + Asistan);
end;

function IndirmeIlerlemesi(const Url, DosyaAdi: String; const Ilerleme, Toplam: Int64): Boolean;
begin
  Result := True;
end;

{ Modüller ortak.MODULLER sırasıyla: dört avukat paketi, Profesyonel ve Bireysel, sonra Tapu, ArthurMask ve ArthurLegal Hafıza. }
function ModulKodu(I: Integer): String;
begin
  case I of
    0: Result := 'hukuk-burosu';
    1: Result := 'kurumsal';
    2: Result := 'adliye';
    3: Result := 'akademisyen';
    4: Result := 'profesyonel';
    5: Result := 'bireysel';
    6: Result := 'tapu';
    7: Result := 'mask';
  else
    Result := 'hafiza';
  end;
end;

function ModulIletisi(I: Integer): String;
begin
  case I of
    0: Result := 'ModulHukuk';
    1: Result := 'ModulKurumsal';
    2: Result := 'ModulAdliye';
    3: Result := 'ModulAkademisyen';
    4: Result := 'ModulProfesyonel';
    5: Result := 'ModulBireysel';
    6: Result := 'ModulTapu';
    7: Result := 'ModulMask';
  else
    Result := 'ModulHafiza';
  end;
end;

function ArayuzKodu(I: Integer): String;
begin
  if I = 0 then
    Result := 'yeni'
  else
    Result := 'klasik';
end;

{ [Run] bölümünün Check'i: bitiş sayfasındaki kutular seçilen arayüze göre. }
function ArayuzYeni: Boolean;
begin
  Result := Arayuz <> ArayuzKodu(1);
end;

function ListedeVar(const Liste, Kod: String): Boolean;
begin
  Result := Pos(',' + Kod + ',', ',' + Liste + ',') > 0;
end;

function DerlemedeVar(I: Integer): Boolean;
begin
  if I <= 5 then
    Result := ListedeVar('{#Paketler}', ModulKodu(I))
  else if I = 6 then
    Result := '{#TapuVar}' = '1'
  else
    Result := True;
end;

function PaketVar(const Liste: String): Boolean;
var
  I: Integer;
begin
  Result := False;
  for I := 0 to 5 do
    if ListedeVar(Liste, ModulKodu(I)) then
      Result := True;
end;

{ Kimlikler ortak.KIMLIKLER sırasıyla; I'inci kimliğin paketi ModulKodu(I)'dir (ortak.KIMLIK_PAKETI). Avukat olmayan iki
  kimliğin kodu paketinin koduyla aynıdır. }
function KimlikKodu(I: Integer): String;
begin
  case I of
    0: Result := 'avukat';
    1: Result := 'sirket';
    2: Result := 'adliye';
    3: Result := 'akademisyen';
    4: Result := 'profesyonel';
  else
    Result := 'bireysel';
  end;
end;

function KimlikIndeksi(const K: String): Integer;
var
  I: Integer;
begin
  Result := -1;
  for I := 0 to KIMLIK_SAYISI - 1 do
    if KimlikKodu(I) = K then
      Result := I;
end;

function AvukatOlmayan(const K: String): Boolean;
begin
  Result := (K = 'profesyonel') or (K = 'bireysel');
end;

{ ortak.ilk_kurulum_kimligi (A107, T086): ilk kurulumda önden seçili kimlik Avukat; paketi bu derlemede yoksa paketi
  derlemede olan ilk kimlik. }
function VarsayilanKimlik: String;
var
  I: Integer;
begin
  Result := '';
  for I := KIMLIK_SAYISI - 1 downto 0 do
    if DerlemedeVar(I) then
      Result := KimlikKodu(I);
end;

{ ortak.gorunen_moduller: avukat olmayan kimlik yalnız kendi paketini ve araçları (Tapu, ArthurMask, Hafıza) görür. }
function KimligeGorunur(const K: String; I: Integer): Boolean;
begin
  Result := (not AvukatOlmayan(K)) or (I >= 6) or (ModulKodu(I) = K);
end;

{ ortak.secim_kimlige_uygun }
function SecimKimligeUygun(const Liste, K: String): Boolean;
var
  I: Integer;
begin
  Result := True;
  for I := 0 to MODUL_SAYISI - 1 do
    if ListedeVar(Liste, ModulKodu(I)) and not KimligeGorunur(K, I) then
      Result := False;
end;

{ ortak.kimlik_turet: ilk paketin (önce avukat paketleri) kimliği; paket yoksa boş. }
function KimlikTuret(const Liste: String): String;
var
  I: Integer;
begin
  Result := '';
  for I := KIMLIK_SAYISI - 1 downto 0 do
    if ListedeVar(Liste, ModulKodu(I)) then
      Result := KimlikKodu(I);
end;

{ ortak.araclari_ekle: seçime araçlar (Tapu, ArthurMask, Hafıza) eklenir, sıra ortak.MODULLER'in sırasıdır. Bu
  derlemede olmayan araç eklenmez. }
function AraclariEkle(const Liste: String): String;
var
  I: Integer;
begin
  Result := '';
  for I := 0 to MODUL_SAYISI - 1 do
    if ListedeVar(Liste, ModulKodu(I)) or ((I >= 6) and DerlemedeVar(I)) then
    begin
      if Result <> '' then
        Result := Result + ',';
      Result := Result + ModulKodu(I);
    end;
end;

{ ortak.kimlik_on_secimi (A77): araçlar her kimlikte önden işaretlidir. Önceki seçim kimliğin paketini taşıyor ve ona
  uyuyorsa paketleri kalır. Değilse kimliğin paketi işaretlenir; avukat kimliğinde önceki seçimin avukat paketleri de
  kalır, avukat olmayan iki paket kalkar. Kullanıcı aracın işaretini kaldırabilir; kaldırdığı araç kurulmaz. }
function KimlikOnSecimi(const K, Onceki: String): String;
var
  I: Integer;
  Paket: String;
begin
  Paket := ModulKodu(KimlikIndeksi(K));
  if ListedeVar(Onceki, Paket) and SecimKimligeUygun(Onceki, K) then
  begin
    Result := AraclariEkle(Onceki);
    exit;
  end;
  if AvukatOlmayan(K) then
  begin
    Result := AraclariEkle(Paket);
    exit;
  end;
  Result := '';
  for I := 0 to 5 do
    if (ModulKodu(I) = Paket) or (ListedeVar(Onceki, ModulKodu(I)) and not AvukatOlmayan(ModulKodu(I))) then
    begin
      if Result <> '' then
        Result := Result + ',';
      Result := Result + ModulKodu(I);
    end;
  Result := AraclariEkle(Result);
end;

{ "Adliye, tapu;mask" gibi bir listeyi doğrular ve sıraya koyar. Bilinmeyen ad, bu derlemede olmayan modül ya da
  hiç paket yoksa False: kurulum yanlış bir seçimle sessizce sürmez (kur.py de aynı denetimi yapar). }
function SecimiDogrula(const Ham: String; var Temiz: String): Boolean;
var
  Liste, Artan: String;
  I: Integer;
begin
  Liste := Lowercase(Ham);
  StringChangeEx(Liste, ' ', '', True);
  StringChangeEx(Liste, ';', ',', True);
  Artan := ',' + Liste + ',';
  Temiz := '';
  Result := True;
  for I := 0 to MODUL_SAYISI - 1 do
    if ListedeVar(Liste, ModulKodu(I)) then
    begin
      if not DerlemedeVar(I) then
        Result := False;
      if Temiz <> '' then
        Temiz := Temiz + ',';
      Temiz := Temiz + ModulKodu(I);
      while Pos(',' + ModulKodu(I) + ',', Artan) > 0 do
        StringChangeEx(Artan, ',' + ModulKodu(I) + ',', ',', True);
    end;
  StringChangeEx(Artan, ',', '', True);
  Result := Result and (Artan = '') and PaketVar(Temiz);
end;

{ BT'nin sessiz dağıtımı için: ArthurLegal-Kurulum.exe /VERYSILENT /MODULLER=adliye,tapu,mask /ARAYUZ=klasik
  /ASISTAN=claude|chatgpt|ikisi /KIMLIK=avukat|sirket|adliye|akademisyen|profesyonel|bireysel. /KIMLIK verilip
  /MODULLER verilmezse modüller kimliğin ön seçimidir; ikisi birlikte verilirse uyuşmalıdır. }
function InitializeSetup: Boolean;
var
  Param, Temiz: String;
begin
  Result := True;
  Param := Lowercase(Trim(ExpandConstant('{param:KIMLIK|}')));
  if Param <> '' then
  begin
    if (KimlikIndeksi(Param) >= 0) and DerlemedeVar(KimlikIndeksi(Param)) then
    begin
      Kimlik := Param;
      KimlikYaz := True;
    end
    else
    begin
      Log('Geçersiz /KIMLIK: ' + Param);
      SuppressibleMsgBox(FmtMessage(CustomMessage('KimlikGecersiz'), [Param]), mbCriticalError, MB_OK, IDOK);
      Result := False;
      exit;
    end;
  end;
  Param := Lowercase(Trim(ExpandConstant('{param:ASISTAN|}')));
  if Param <> '' then
  begin
    if AsistanGecerli(Param) then
      Asistan := Param
    else
    begin
      Log('Geçersiz /ASISTAN: ' + Param);
      SuppressibleMsgBox(FmtMessage(CustomMessage('AsistanGecersiz'), [Param]), mbCriticalError, MB_OK, IDOK);
      Result := False;
      exit;
    end;
  end;
  Param := Lowercase(Trim(ExpandConstant('{param:ARAYUZ|}')));
  if Param <> '' then
  begin
    if (Param = ArayuzKodu(0)) or (Param = ArayuzKodu(1)) then
      Arayuz := Param
    else
    begin
      Log('Geçersiz /ARAYUZ: ' + Param);
      SuppressibleMsgBox(FmtMessage(CustomMessage('ArayuzGecersiz'), [Param]), mbCriticalError, MB_OK, IDOK);
      Result := False;
      exit;
    end;
  end;
  Param := ExpandConstant('{param:MODULLER|}');
  if Param = '' then
    exit;
  if SecimiDogrula(Param, Temiz) then
  begin
    Secim := Temiz;
    ModullerVerildi := True;
  end
  else
  begin
    Log('Geçersiz /MODULLER: ' + Param);
    SuppressibleMsgBox(FmtMessage(CustomMessage('ModulGecersiz'), [Param]), mbCriticalError, MB_OK, IDOK);
    Result := False;
    exit;
  end;
  if (Kimlik <> '') and not SecimKimligeUygun(Secim, Kimlik) then
  begin
    Log('/MODULLER /KIMLIK ile uyuşmuyor: ' + Secim + ' / ' + Kimlik);
    SuppressibleMsgBox(FmtMessage(CustomMessage('KimlikUyumsuz'), [Kimlik]), mbCriticalError, MB_OK, IDOK);
    Result := False;
  end;
end;

{ Seçim listesinden modül işaretleri (ModulIsaretli). Kurulu ArthurMask her zaman işaretlidir. }
procedure IsaretleriYaz;
var
  I: Integer;
begin
  for I := 0 to MODUL_SAYISI - 1 do
    ModulIsaretli[I] := ListedeVar(Secim, ModulKodu(I)) or ((I = 7) and MaskKurulu);
end;

{ Listedeki işaretler ModulIsaretli'ye (sayfadan İleri ya da Geri ile çıkarken). }
procedure IsaretleriOku;
var
  I: Integer;
begin
  for I := 0 to MODUL_SAYISI - 1 do
    if ModulSatiri[I] >= 0 then
      ModulIsaretli[I] := ModulListesi.Checked[ModulSatiri[I]];
end;

{ Bir modülün liste satırı: kalın olmayan ad, alt satırda kısa açıklama. ArthurMask kuruluysa adı ve açıklaması
  "kurulu" biçimidir; açıklamasındaki UYAP Dashboard cümlesi yalnız avukat kimliklerinde görünür. }
function ModulSatirMetni(I: Integer): String;
var
  Ad, Aciklama: String;
begin
  Ad := CustomMessage(ModulIletisi(I));
  Aciklama := CustomMessage(ModulIletisi(I) + 'Aciklama');
  if (I = 7) and MaskKurulu then
  begin
    Ad := CustomMessage('ModulMaskKurulu');
    Aciklama := CustomMessage('ModulMaskKuruluAciklama');
  end;
  if (I = 7) and ('{#UyapVar}' = '1') and not AvukatOlmayan(Kimlik) then
    Aciklama := Aciklama + ' ' + CustomMessage('ModulMaskUyap');
  Result := Ad + #13#10 + Aciklama;
end;

{ Modül ekranını seçilen kimliğe göre kurar (her açılışta; Kod: CurPageChanged). Liste boşaltılır ve yalnız kimliğe
  görünen modüller eklenir: gizlenen satır boşluk bırakmaz, işareti kalkar (avukat olmayan kimlik avukat paketlerini,
  Courthouse'u ve öteki avukat olmayan paketi görmez). Avukat olmayan kimliğin kendi paketi işaretli ve kilitlidir:
  ondan başka paketi yoktur. Kurulu ArthurMask işaretli ve kilitlidir: kaldırmak bu kurulumun işi değildir. Liste
  yüzeyden uzunsa kendisi kayar (T073); günlüğe içerik ve yüzey yüksekliği yazılır. }
procedure ModulYerlesimi;
var
  I, Satir, Icerik: Integer;
  Gorunur, Kilitli, PaketGoruldu, AracGoruldu: Boolean;
begin
  PaketGoruldu := False;
  AracGoruldu := False;
  ModulListesi.Items.Clear;
  for I := 0 to MODUL_SAYISI - 1 do
    ModulSatiri[I] := -1;
  for I := 0 to MODUL_SAYISI - 1 do
  begin
    Gorunur := DerlemedeVar(I) and KimligeGorunur(Kimlik, I);
    if not Gorunur then
    begin
      ModulIsaretli[I] := False;
      continue;
    end;
    if ((I <= 5) and not PaketGoruldu) or ((I >= 6) and not AracGoruldu) then
    begin
      if I <= 5 then
        Satir := ModulListesi.AddGroup(CustomMessage('ModulPaketler'), '', 0, nil)
      else
        Satir := ModulListesi.AddGroup(CustomMessage('ModulAraclar'), '', 0, nil);
      ModulListesi.ItemFontStyle[Satir] := [fsBold];
      PaketGoruldu := PaketGoruldu or (I <= 5);
      AracGoruldu := AracGoruldu or (I >= 6);
    end;
    Kilitli := ((I <= 5) and AvukatOlmayan(Kimlik)) or ((I = 7) and MaskKurulu);
    if Kilitli then
      ModulIsaretli[I] := True;
    ModulSatiri[I] := ModulListesi.AddCheckBox(ModulSatirMetni(I), '', 1, ModulIsaretli[I], not Kilitli, False,
      False, nil);
  end;
  Icerik := 0;
  for I := 0 to ModulListesi.Items.Count - 1 do
    Icerik := Icerik + SendMessage(ModulListesi.Handle, $01A1, I, 0);
  Log(Format('Modül sayfası (%s): içerik %d, yüzey %d piksel yüksekliğinde; liste %d satır, kendisi kayar', [Kimlik,
    Icerik, ModulSayfasi.SurfaceHeight, ModulListesi.Items.Count]));
end;

{ Lisanstan sonraki sayfa: üstte "Asistan paketleri", altta "Araçlar" başlığıyla her modül bir onay satırı, altında kısa
  açıklama. Satırın her yerine tıklamak işaretler. Liste sayfa yüzeyini doldurur ve uzarsa kayar. Hangi satırın
  görüneceği kimliğe göre ModulYerlesimi'ndedir. }
procedure ModulSayfasiOlustur;
begin
  ModulSayfasi := CreateCustomPage(AsistanSayfasi.ID, CustomMessage('ModulBaslik'), CustomMessage('ModulAciklama'));
  ModulListesi := TNewCheckListBox.Create(ModulSayfasi);
  ModulListesi.Parent := ModulSayfasi.Surface;
  ModulListesi.SetBounds(0, 0, ModulSayfasi.SurfaceWidth, ModulSayfasi.SurfaceHeight);
  ModulListesi.Anchors := [akLeft, akTop, akRight, akBottom];
  IsaretleriYaz;
  ModulYerlesimi;
end;

{ Kimlik seçilince (ya da değişince) modül ekranının işaretleri kimliğin ön seçimiyle dolar (KimlikOnSecimi). Kimlik
  değişmediyse ya da /MODULLER verildiyse seçime dokunulmaz. }
procedure KimligiUygula;
begin
  if (Kimlik = '') or (Kimlik = KimlikUygulanan) then
    exit;
  if not ModullerVerildi then
    Secim := KimlikOnSecimi(Kimlik, Secim);
  KimlikUygulanan := Kimlik;
  if ModulListesi <> nil then
    IsaretleriYaz;
end;

procedure KimlikAciklamasiTiklandi(Sender: TObject);
begin
  KimlikSecenegi[TNewStaticText(Sender).Tag].Checked := True;
end;

{ Lisanstan hemen sonraki sayfa (T051): altı seçenek (kalın radyo düğmesi), altlarında bir satır açıklama (gri). İlk
  kurulumda Avukat seçili gelir (A107, VarsayilanKimlik); yeniden kurulumda önceki kimlik, kimliği kaydedilmemiş eski
  kurulumda paketlerden türetilen kimlik seçili gelir. }
procedure KimlikSayfasiOlustur;
var
  I, Ust, Girinti: Integer;
  Secenek: TNewRadioButton;
  Aciklama: TNewStaticText;
begin
  KimlikSayfasi := CreateCustomPage(wpLicense, CustomMessage('KimlikBaslik'), CustomMessage('KimlikAciklama'));
  Ust := 0;
  Girinti := ScaleX(18);
  for I := 0 to KIMLIK_SAYISI - 1 do
  begin
    KimlikSecenegi[I] := nil;
    if not DerlemedeVar(I) then
      continue;  { paketi bu derlemede olmayan kimlik gösterilmez }
    Secenek := TNewRadioButton.Create(KimlikSayfasi);
    Secenek.Parent := KimlikSayfasi.Surface;
    Secenek.Left := 0;
    Secenek.Top := Ust;
    Secenek.Width := KimlikSayfasi.SurfaceWidth;
    Secenek.Height := ScaleY(17);
    Secenek.Font.Style := [fsBold];
    Secenek.Caption := CustomMessage('Kimlik_' + KimlikKodu(I));
    Secenek.Checked := KimlikKodu(I) = Kimlik;
    KimlikSecenegi[I] := Secenek;
    Aciklama := TNewStaticText.Create(KimlikSayfasi);
    Aciklama.Parent := KimlikSayfasi.Surface;
    Aciklama.Left := Girinti;
    Aciklama.Top := Ust + Secenek.Height;
    Aciklama.Width := KimlikSayfasi.SurfaceWidth - Girinti;
    Aciklama.AutoSize := False;
    Aciklama.WordWrap := True;
    Aciklama.Font.Color := clGrayText;
    Aciklama.Tag := I;
    Aciklama.OnClick := @KimlikAciklamasiTiklandi;
    Aciklama.Caption := CustomMessage('Kimlik_' + KimlikKodu(I) + 'Aciklama');
    Aciklama.AdjustHeight;
    Ust := Aciklama.Top + Aciklama.Height + ScaleY(8);
  end;
  Log(Format('Kimlik sayfası: içerik %d, yüzey %d piksel yüksekliğinde', [Ust, KimlikSayfasi.SurfaceHeight]));
end;

procedure AsistanAciklamasiTiklandi(Sender: TObject);
var
  I: Integer;
begin
  I := TNewStaticText(Sender).Tag;
  AsistanKutusu[I].Checked := not AsistanKutusu[I].Checked;
end;

{ Kimlik sayfasından sonraki sayfa (K21): Claude Desktop ve ChatGPT, iki onay kutusu (kalın) ve altlarında kısa açıklama (gri).
  Bu bilgisayarda kurulu olanın adının yanında "(kurulu)" yazar. En az biri gerekir (NextButtonClick). En altta marka
  satırı: adlar düz yazıdır, logo yoktur. }
procedure AsistanSayfasiOlustur;
var
  I, Ust, Girinti: Integer;
  Kutu: TNewCheckBox;
  Aciklama, Marka: TNewStaticText;
  Kurulu: Boolean;
begin
  AsistanSayfasi := CreateCustomPage(KimlikSayfasi.ID, CustomMessage('AsistanBaslik'), CustomMessage('AsistanAciklama'));
  Ust := 0;
  Girinti := ScaleX(18);
  for I := 0 to 1 do
  begin
    Kutu := TNewCheckBox.Create(AsistanSayfasi);
    Kutu.Parent := AsistanSayfasi.Surface;
    Kutu.Left := 0;
    Kutu.Top := Ust;
    Kutu.Width := AsistanSayfasi.SurfaceWidth;
    Kutu.Height := ScaleY(17);
    Kutu.Font.Style := [fsBold];
    Aciklama := TNewStaticText.Create(AsistanSayfasi);
    Aciklama.Parent := AsistanSayfasi.Surface;
    Aciklama.Left := Girinti;
    Aciklama.Top := Ust + Kutu.Height;
    Aciklama.Width := AsistanSayfasi.SurfaceWidth - Girinti;
    Aciklama.AutoSize := False;
    Aciklama.WordWrap := True;
    Aciklama.Font.Color := clGrayText;
    Aciklama.Tag := I;
    Aciklama.OnClick := @AsistanAciklamasiTiklandi;
    if I = 0 then
    begin
      Kutu.Caption := CustomMessage('AsistanClaude');
      Aciklama.Caption := CustomMessage('AsistanClaudeAciklama');
      Kurulu := ClaudeKurulu;
      Kutu.Checked := AsistanVar('claude');
    end
    else
    begin
      Kutu.Caption := CustomMessage('AsistanChatGPT');
      Aciklama.Caption := CustomMessage('AsistanChatGPTAciklama');
      Kurulu := ChatGPTKurulu;
      Kutu.Checked := AsistanVar('chatgpt');
    end;
    if Kurulu then
      Kutu.Caption := Kutu.Caption + ' ' + CustomMessage('AsistanKurulu');
    AsistanKutusu[I] := Kutu;
    Aciklama.AdjustHeight;
    Ust := Aciklama.Top + Aciklama.Height + ScaleY(12);
  end;
  Marka := TNewStaticText.Create(AsistanSayfasi);
  Marka.Parent := AsistanSayfasi.Surface;
  Marka.Left := 0;
  Marka.Top := Ust + ScaleY(8);
  Marka.Width := AsistanSayfasi.SurfaceWidth;
  Marka.AutoSize := False;
  Marka.WordWrap := True;
  Marka.Font.Color := clGrayText;
  Marka.Caption := CustomMessage('AsistanMarka');
  Marka.AdjustHeight;
end;

procedure ArayuzAciklamasiTiklandi(Sender: TObject);
begin
  ArayuzSecenegi[TNewStaticText(Sender).Tag].Checked := True;
end;

{ Modül ekranından sonraki sayfa: iki seçenek (kalın), altlarında kısa açıklama (gri). Seçenekler aynı yüzeydeki
  radyo düğmeleridir, yalnız biri seçilebilir; açıklamaya tıklamak da seçer. }
procedure ArayuzSayfasiOlustur;
var
  I, Ust, Girinti: Integer;
  Secenek: TNewRadioButton;
  Aciklama: TNewStaticText;
begin
  ArayuzSayfasi := CreateCustomPage(ModulSayfasi.ID, CustomMessage('ArayuzBaslik'), CustomMessage('ArayuzAciklama'));
  Ust := 0;
  Girinti := ScaleX(18);
  for I := 0 to 1 do
  begin
    Secenek := TNewRadioButton.Create(ArayuzSayfasi);
    Secenek.Parent := ArayuzSayfasi.Surface;
    Secenek.Left := 0;
    Secenek.Top := Ust;
    Secenek.Width := ArayuzSayfasi.SurfaceWidth;
    Secenek.Height := ScaleY(17);
    Secenek.Font.Style := [fsBold];
    Aciklama := TNewStaticText.Create(ArayuzSayfasi);
    Aciklama.Parent := ArayuzSayfasi.Surface;
    Aciklama.Left := Girinti;
    Aciklama.Top := Ust + Secenek.Height;
    Aciklama.Width := ArayuzSayfasi.SurfaceWidth - Girinti;
    Aciklama.AutoSize := False;
    Aciklama.WordWrap := True;
    Aciklama.Font.Color := clGrayText;
    Aciklama.Tag := I;
    Aciklama.OnClick := @ArayuzAciklamasiTiklandi;
    if I = 0 then
    begin
      Secenek.Caption := CustomMessage('ArayuzYeni');
      Aciklama.Caption := CustomMessage('ArayuzYeniAciklama');
    end
    else
    begin
      Secenek.Caption := CustomMessage('ArayuzKlasik');
      Aciklama.Caption := CustomMessage('ArayuzKlasikAciklama');
    end;
    Secenek.Checked := (ArayuzKodu(I) = Arayuz);
    ArayuzSecenegi[I] := Secenek;
    Aciklama.AdjustHeight;
    Ust := Aciklama.Top + Aciklama.Height + ScaleY(12);
  end;
end;

procedure InitializeWizard;
var
  Temiz: String;
begin
  { /MODULLER verilmediyse önceki kurulumun seçimi işaretli gelir; sihirbazda araçlar her açılışta yeniden önden
    işaretlenir (A77, T073): kullanıcı kaldırabilir. Sessiz yeniden kurulum önceki seçime dokunmaz. İlk kurulumda
    paketi kimlik seçer (KimlikOnSecimi); yalnız seçimsiz sessiz kurulum 2.5.0 öncesinin modülleriyle sürer. }
  if Secim = '' then
  begin
    if SecimiDogrula(GetPreviousData('Moduller', ''), Temiz) then
    begin
      Secim := Temiz;
      if not WizardSilent then
        Secim := AraclariEkle(Secim);
    end
    else if WizardSilent and (Kimlik <> '') then
      Secim := KimlikOnSecimi(Kimlik, '')
    else if WizardSilent then
      Secim := ESKI_SECIM;
  end;
  { /KIMLIK verilmediyse önceki kurulumun kimliği (seçime uyuyorsa). O da yoksa seçimden türetilir (kimliği kaydedilmemiş
    eski kurulum): yeniden kurulumda o seçili gelir, sessiz kurulumda hiçbir şey sorulmaz ve türetilen kimlik yazılmaz
    (KimlikYaz yalnız açık seçimde). /KIMLIK verilip /MODULLER verilmediyse önceki seçim kimliğe uymuyorsa kimliğin ön
    seçimi kurulur. }
  if Kimlik = '' then
  begin
    Temiz := GetPreviousData('Kimlik', '');
    if (KimlikIndeksi(Temiz) >= 0) and SecimKimligeUygun(Secim, Temiz) then
    begin
      Kimlik := Temiz;
      KimlikYaz := True;
    end
    else
      Kimlik := KimlikTuret(Secim);
    KimlikUygulanan := Kimlik;
  end
  else if ModullerVerildi then
    KimlikUygulanan := Kimlik
  else
    KimligiUygula;
  { İlk kurulumda (önceki seçim yok) sihirbaz Avukat'ı ve onun ön seçimini, yani Hukuk Bürosu paketini ve bütün araçları,
    önden işaretli getirir (A107, T086); kullanıcı değiştirebilir. Kimlik ve paket birlikte kurulur, modül ekranı paketsiz
    kalmaz. Kimlik yalnız İleri'ye basılınca yazılır (KimlikYaz). Sessiz ilk kurulum değişmez (ESKI_SECIM). }
  if (Secim = '') and not WizardSilent then
  begin
    if Kimlik = '' then
      Kimlik := VarsayilanKimlik;
    if Kimlik <> '' then
    begin
      Secim := KimlikOnSecimi(Kimlik, '');
      KimlikUygulanan := Kimlik;
    end;
  end;
  { /ARAYUZ verilmediyse önceki kurulumun seçimi; o da yoksa (ilk kurulum, 2.7.0'dan önceki kurulum) yeni arayüz. }
  if Arayuz = '' then
    Arayuz := GetPreviousData('Arayuz', ArayuzKodu(0));
  if Arayuz <> ArayuzKodu(1) then
    Arayuz := ArayuzKodu(0);
  { /ASISTAN verilmediyse önceki kurulumun seçimi. O da yoksa (ilk kurulum, ChatGPT desteğinden önceki kurulum): sessiz
    kurulumda Claude Desktop (kimseye sessizce yeni uygulama eklenmez), sihirbazda bu bilgisayarda kurulu olan(lar). }
  OncekiAsistan := GetPreviousData('Asistan', '');
  if Asistan = '' then
  begin
    if AsistanGecerli(OncekiAsistan) then
      Asistan := OncekiAsistan
    else if WizardSilent then
      Asistan := 'claude'
    else if ClaudeKurulu and ChatGPTKurulu then
      Asistan := 'ikisi'
    else if ChatGPTKurulu then
      Asistan := 'chatgpt'
    else
      Asistan := 'claude';
  end;
  KimlikSayfasiOlustur;
  AsistanSayfasiOlustur;
  ModulSayfasiOlustur;
  ArayuzSayfasiOlustur;
  IndirmeSayfasi := CreateDownloadPage(CustomMessage('MaskIndiriliyor'), CustomMessage('MaskAciklama'),
    @IndirmeIlerlemesi);
end;

{ "Kurulmaya hazır" sayfası: metin seçilen uygulamayı söyler ("... açıksa kapatılır"); uzarsa liste aşağı kayar.
  Son sayfa: ChatGPT ya da ikisi seçildiyse bitiş metni onlara göre. Yeni arayüzde uygulama mesaj yazılmış olarak
  açılır ama gönderilmez; kullanıcı Enter'a basmazsa masa açılmaz. FinishedLabel kalın yazamaz: altına kalın bir satır
  konur, "Masayı aç" kutusu onun altına kayar. }
procedure CurPageChanged(CurPageID: Integer);
var
  Eski, Fark: Integer;
begin
  if CurPageID = ModulSayfasi.ID then
  begin
    ModulYerlesimi;
    exit;
  end;
  if CurPageID = wpReady then
  begin
    Eski := WizardForm.ReadyLabel.Height;
    WizardForm.ReadyLabel.Caption := FmtMessage(CustomMessage('HazirMetni'), [CustomMessage('UygYa_' + Asistan)]);
    WizardForm.AdjustLabelHeight(WizardForm.ReadyLabel);
    Fark := WizardForm.ReadyLabel.Height - Eski;
    WizardForm.ReadyMemo.Top := WizardForm.ReadyMemo.Top + Fark;
    WizardForm.ReadyMemo.Height := WizardForm.ReadyMemo.Height - Fark;
    exit;
  end;
  if CurPageID <> wpFinished then
    exit;
  if (Asistan = 'chatgpt') or (Asistan = 'ikisi') then
  begin
    WizardForm.FinishedLabel.Caption := CustomMessage('Bitti_' + Asistan);
    WizardForm.AdjustLabelHeight(WizardForm.FinishedLabel);
    WizardForm.RunList.Top := WizardForm.FinishedLabel.Top + WizardForm.FinishedLabel.Height + ScaleY(12);
  end;
  if (not ArayuzYeni) or (EnterHatirlatmasi <> nil) then
    exit;
  EnterHatirlatmasi := TNewStaticText.Create(WizardForm.FinishedPage);
  EnterHatirlatmasi.Parent := WizardForm.FinishedPage;
  EnterHatirlatmasi.AutoSize := False;
  EnterHatirlatmasi.WordWrap := True;
  EnterHatirlatmasi.Left := WizardForm.FinishedLabel.Left;
  EnterHatirlatmasi.Width := WizardForm.FinishedLabel.Width;
  EnterHatirlatmasi.Top := WizardForm.FinishedLabel.Top + WizardForm.FinishedLabel.Height + ScaleY(12);
  EnterHatirlatmasi.Font.Style := [fsBold];
  if Asistan = 'claude' then
    EnterHatirlatmasi.Caption := CustomMessage('MasaEnterHatirlatma')
  else
    EnterHatirlatmasi.Caption := CustomMessage('Enter_' + Asistan);
  EnterHatirlatmasi.AdjustHeight;
  WizardForm.RunList.Top := EnterHatirlatmasi.Top + EnterHatirlatmasi.Height + ScaleY(12);
end;

{ Modül ekranından Geri ile çıkılınca işaretler saklanır: kimlik değişmezse ekran döndüğünde aynı gelir. }
function BackButtonClick(CurPageID: Integer): Boolean;
begin
  Result := True;
  if CurPageID = ModulSayfasi.ID then
    IsaretleriOku;
end;

procedure RegisterPreviousData(PreviousDataKey: Integer);
begin
  SetPreviousData(PreviousDataKey, 'Moduller', Secim);
  SetPreviousData(PreviousDataKey, 'Arayuz', Arayuz);
  SetPreviousData(PreviousDataKey, 'Asistan', Asistan);
  if KimlikYaz then
    SetPreviousData(PreviousDataKey, 'Kimlik', Kimlik);
end;

function UpdateReadyMemo(Space, NewLine, MemoUserInfoInfo, MemoDirInfo, MemoTypeInfo, MemoComponentsInfo,
  MemoGroupInfo, MemoTasksInfo: String): String;
var
  I: Integer;
begin
  Result := '';
  if Kimlik <> '' then
    Result := CustomMessage('KimlikOzet') + NewLine + Space + CustomMessage('Kimlik_' + Kimlik) + NewLine + NewLine;
  Result := Result + CustomMessage('AsistanOzet') + NewLine + Space + CustomMessage('Uyg_' + Asistan) + NewLine +
    NewLine + CustomMessage('ModulOzet');
  for I := 0 to MODUL_SAYISI - 1 do
    if ListedeVar(Secim, ModulKodu(I)) then
      Result := Result + NewLine + Space + CustomMessage(ModulIletisi(I));
  Result := Result + NewLine + NewLine + CustomMessage('ArayuzOzet') + NewLine + Space;
  if ArayuzYeni then
    Result := Result + CustomMessage('ArayuzYeni')
  else
    Result := Result + CustomMessage('ArayuzKlasik');
end;

function MaskIndir(Sessiz: Boolean): Boolean;
begin
  Result := MaskKurulu;
  if Result then
    exit;
  if Sessiz then
  begin
    try
      DownloadTemporaryFile('{#MaskUrl}', 'ArthurMask-Kurulum.exe', '{#MaskSha}', nil);
      MaskIndirildi := True;
      Result := True;
    except
      Log('ArthurMask indirilemedi: ' + GetExceptionMessage);
    end;
    exit;
  end;
  IndirmeSayfasi.Clear;
  IndirmeSayfasi.Add('{#MaskUrl}', 'ArthurMask-Kurulum.exe', '{#MaskSha}');
  IndirmeSayfasi.Show;
  try
    try
      IndirmeSayfasi.Download;
      MaskIndirildi := True;
      Result := True;
    except
      if not IndirmeSayfasi.AbortedByUser then
        Log('ArthurMask indirilemedi: ' + GetExceptionMessage);
    end;
  finally
    IndirmeSayfasi.Hide;
  end;
end;

{ UYAP cümlesi yalnız avukat kimliklerinde (avukat olmayan kimlik UYAP'ı hiç görmez). }
function MaskOlmadanKurMetni: String;
begin
  if AvukatOlmayan(Kimlik) then
    Result := CustomMessage('MaskOlmadanKurGenel')
  else
    Result := CustomMessage('MaskOlmadanKur');
end;

function NextButtonClick(CurPageID: Integer): Boolean;
var
  I: Integer;
  Liste: String;
begin
  Result := True;
  if CurPageID = KimlikSayfasi.ID then
  begin
    Liste := '';
    for I := 0 to KIMLIK_SAYISI - 1 do
      if KimlikSecenegi[I] <> nil then
        if KimlikSecenegi[I].Checked then
          Liste := KimlikKodu(I);
    if Liste = '' then
    begin
      MsgBox(CustomMessage('KimlikGerekli'), mbError, MB_OK);
      Result := False;
      exit;
    end;
    Kimlik := Liste;
    KimlikYaz := True;
    KimligiUygula;
  end;
  if CurPageID = AsistanSayfasi.ID then
  begin
    if AsistanKutusu[0].Checked and AsistanKutusu[1].Checked then
      Asistan := 'ikisi'
    else if AsistanKutusu[1].Checked then
      Asistan := 'chatgpt'
    else if AsistanKutusu[0].Checked then
      Asistan := 'claude'
    else
    begin
      MsgBox(CustomMessage('AsistanGerekli'), mbError, MB_OK);
      Result := False;
      exit;
    end;
  end;
  if CurPageID = ModulSayfasi.ID then
  begin
    IsaretleriOku;
    Liste := '';
    for I := 0 to MODUL_SAYISI - 1 do
      if (ModulSatiri[I] >= 0) and ModulIsaretli[I] then
      begin
        if Liste <> '' then
          Liste := Liste + ',';
        Liste := Liste + ModulKodu(I);
      end;
    if not PaketVar(Liste) then
    begin
      MsgBox(CustomMessage('ModulPaketGerekli'), mbError, MB_OK);
      Result := False;
      exit;
    end;
    Secim := Liste;
  end;
  if CurPageID = ArayuzSayfasi.ID then
  begin
    if ArayuzSecenegi[1].Checked then
      Arayuz := ArayuzKodu(1)
    else
      Arayuz := ArayuzKodu(0);
  end;
  if (CurPageID = wpReady) and (not WizardSilent) and ListedeVar(Secim, 'mask') and (not MaskIndir(False)) then
    Result := MsgBox(CustomMessage('MaskIndirilmedi') + #13#10#13#10 + MaskOlmadanKurMetni, mbConfirmation,
      MB_YESNO) = IDYES;
end;

{ Yalnız Claude Desktop kapatılır. Claude Code'un Windows ikili dosyası da claude.exe'dir;
  görüntü adıyla (taskkill /IM) kapatmak açık Claude Code oturumlarını da öldürür. Süreç yoluna
  bakılır: klasik kurulum %LOCALAPPDATA%\AnthropicClaude, MSIX WindowsApps\Claude_*. }
procedure ClaudeKapat;
var
  Sonuc: Integer;
begin
  Exec(ExpandConstant('{sys}\WindowsPowerShell\v1.0\powershell.exe'),
    '-NoProfile -ExecutionPolicy Bypass -Command "$d = @(Get-Process claude -ErrorAction SilentlyContinue | ' +
    'Where-Object { $_.Path -match ''AnthropicClaude|WindowsApps\\Claude_'' }); ' +
    '$d | ForEach-Object { [void]$_.CloseMainWindow() }; if ($d.Count) { Start-Sleep -Seconds 3 }; ' +
    '$d | Where-Object { -not $_.HasExited } | Stop-Process -Force -ErrorAction SilentlyContinue"',
    '', SW_HIDE, ewWaitUntilTerminated, Sonuc);
end;

{ ChatGPT masaüstü (OpenAI.Codex) ayarını ve yerel sunucuları yalnız açılışta okur; açık kalırsa ArthurLegal'in
  Python'u (sunucu) kurulumun değiştireceği dosyaları tutar. Seçimde ChatGPT varsa ya da önceki seçimde vardıysa (K30:
  kaldırılıyor) kapatılır. Yola bakılır: eski "ChatGPT Classic" (OpenAI.ChatGPT-Desktop) da ChatGPT.exe'dir. Uygulama
  sistem tepsisine küçülebilir: pencere kapanmazsa süreçleri (codex.exe dahil) sonlandırılır. }
procedure ChatGPTKapat;
var
  Sonuc: Integer;
begin
  Exec(ExpandConstant('{sys}\WindowsPowerShell\v1.0\powershell.exe'),
    '-NoProfile -ExecutionPolicy Bypass -Command "$d = @(Get-Process -ErrorAction SilentlyContinue | ' +
    'Where-Object { $_.Path -match ''WindowsApps\\OpenAI\.Codex_'' }); ' +
    '$d | ForEach-Object { [void]$_.CloseMainWindow() }; if ($d.Count) { Start-Sleep -Seconds 3 }; ' +
    '$d | Where-Object { -not $_.HasExited } | Stop-Process -Force -ErrorAction SilentlyContinue"',
    '', SW_HIDE, ewWaitUntilTerminated, Sonuc);
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  Result := '';
  if WizardSilent and ListedeVar(Secim, 'mask') then
    MaskIndir(True);
  ClaudeKapat;
  if AsistanVar('chatgpt') or (OncekiAsistan = 'chatgpt') or (OncekiAsistan = 'ikisi') then
    ChatGPTKapat;
end;

function KimlikArgumani: String;
begin
  Result := '';
  if KimlikYaz and (Kimlik <> '') then
    Result := ' --kimlik ' + Kimlik;
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  Sonuc: Integer;
begin
  if CurStep <> ssPostInstall then
    exit;
  if MaskIndirildi then
  begin
    WizardForm.StatusLabel.Caption := CustomMessage('MaskKuruluyor');
    if (not Exec(ExpandConstant('{tmp}\ArthurMask-Kurulum.exe'), '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /SP-', '',
                 SW_SHOW, ewWaitUntilTerminated, Sonuc)) or (Sonuc <> 0) then
      Log('ArthurMask kurulumu başarısız, çıkış kodu ' + IntToStr(Sonuc));
  end;
  WizardForm.StatusLabel.Caption := CustomMessage('Baglaniyor_' + Asistan);
  { al.py aktif.txt'deki sürümü seçer; üzerine kurulumda o hâlâ önceki sürümdür ve kısayollar önceki sürümün
    koduyla (eski adlarla) yazılırdı. aktif.txt yoksa al.py en yeni sürümü seçer, kur.py onu yeniden yazar;
    eski bir kurulum dosyası daha yeni bir sürümün üzerine çalışsa da en yeni sürüm kalır. kur.py doğrudan
    çalıştırılamaz: gömülü Python betiğin klasörünü sys.path'e eklemez (al.py bunun için vardır).
    --dil: kurulumda seçilen dil (en/tr/az); kısayol adları ve başlangıç rehberi bu dilde yazılır.
    --moduller: modül ekranındaki seçim; kur.py moduller.json'a yazar, kısayollar ve Claude kaydı ona göre olur.
    --arayuz: arayüz ekranındaki seçim; kur.py durum.json'a yazar, simge ve yerel sunucu ona göre açılır.
    --asistan: asistan ekranındaki seçim (claude, chatgpt, ikisi); kur.py durum.json'a yazar, ArthurLegal'i seçilen
    uygulama(lar)a kaydeder, seçimden çıkandan siler, ChatGPT kurulu değilse Microsoft Store'dan kurmayı dener.
    --kimlik: "Kimsiniz?" seçimi, yalnız açıkça seçildiyse (KimlikYaz); kur.py moduller.json'a yazar. }
  DeleteFile(ExpandConstant('{app}\aktif.txt'));
  Exec(ExpandConstant('{app}\runtime\python.exe'), '-B "' + ExpandConstant('{app}\bin\al.py') + '" kur --kurulum --kisayol --dil ' +
       ActiveLanguage + ' --moduller ' + Secim + ' --arayuz ' + Arayuz + ' --asistan ' + Asistan + KimlikArgumani,
       ExpandConstant('{app}'), SW_HIDE, ewWaitUntilTerminated, Sonuc);
  if Sonuc <> 0 then
    Log('kur --kurulum çıkış kodu ' + IntToStr(Sonuc));
end;


{ Masa geçmişi (T078, A85): kurulum klasörünün dışında, ortak.MASA_GECMISI ile aynı yer (Python'un Path.home()'u
  Windows'ta USERPROFILE'dır). Etkileşimli kaldırmada kaldırmanın başında sorulur, varsayılan düğme Hayır; sessiz
  kaldırma (/SILENT, /VERYSILENT) ve /SUPPRESSMSGBOXES sormaz, geçmişe dokunmaz. Evet denirse kaldırmanın sonunda,
  kur --kaldir eski yerdeki kayıtları taşıdıktan sonra, yalnız bu klasör silinir. }
var
  GecmisiSil: Boolean;

function GecmisKlasoru: String;
begin
  Result := GetEnv('USERPROFILE');
  if Result <> '' then
    Result := AddBackslash(Result) + '.arthurlegal\masa-gecmisi';
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
begin
  if CurUninstallStep = usUninstall then
  begin
    GecmisiSil := False;
    if (not UninstallSilent) and (GecmisKlasoru <> '') and
       (DirExists(GecmisKlasoru) or DirExists(ExpandConstant('{app}\veri\masa-gecmisi'))) then
      GecmisiSil := SuppressibleMsgBox(FmtMessage(CustomMessage('GecmisSilinsinMi'), [GecmisKlasoru]),
                                       mbConfirmation, MB_YESNO or MB_DEFBUTTON2, IDNO) = IDYES;
    Log('Masa geçmişi silinsin mi: ' + IntToStr(Ord(GecmisiSil)));
  end
  else if (CurUninstallStep = usPostUninstall) and GecmisiSil then
  begin
    if DelTree(GecmisKlasoru, True, True, True) then
      Log('Masa geçmişi silindi (kullanıcı istedi)')
    else
      Log('Masa geçmişi silinemedi');
  end;
end;

{ Kaldırma kapısı (T078 F4): kurulum klasörünün veri\masa-gecmisi'nde 3.6.0 ve öncesinin kaydı varsa önce
  kur --gecmisi-tasi onları yeni yere taşır. Taşınamayan kayıt kalırsa (klasör silinince onlar da giderdi) kaldırma hiç başlamaz: hiçbir şey
  silinmez, neden ve klasör gösterilir (sessiz kaldırmada /SUPPRESSMSGBOXES ile gösterilmeden). Bu kod yalnız bu
  kaldırıcıdadır; güncelleyiciyle gelen sürümlerde eski unins000.exe kalır (bilinen sınır). }
function EskiGecmisKaldi: Boolean;
var
  Bulunan: TFindRec;
begin
  Result := FindFirst(ExpandConstant('{app}\veri\masa-gecmisi\2*.json'), Bulunan);
  if Result then
    FindClose(Bulunan);
end;

function InitializeUninstall(): Boolean;
var
  Sonuc: Integer;
begin
  Result := True;
  if not EskiGecmisKaldi then
    Exit;
  if Exec(ExpandConstant('{app}\runtime\python.exe'), '-B "' + ExpandConstant('{app}\bin\al.py') + '" kur --gecmisi-tasi',
          '', SW_HIDE, ewWaitUntilTerminated, Sonuc) then
    Log('kur --gecmisi-tasi çıkış kodu ' + IntToStr(Sonuc))
  else
    Log('kur --gecmisi-tasi çalışmadı');
  if EskiGecmisKaldi then
  begin
    Log('Kaldırma durdu: kurulum klasöründe taşınamayan masa kaydı var');
    SuppressibleMsgBox(FmtMessage(CustomMessage('GecmisTasinamadi'), [ExpandConstant('{app}\veri\masa-gecmisi')]),
                       mbCriticalError, MB_OK, IDOK);
    Result := False;
  end;
end;

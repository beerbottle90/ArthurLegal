// Masanın arama kutusuna yazılan Türkçe isteği çözer: kurul kararı mı, mevzuat mı; hangi kurum, kaç tane, hangi
// piyasa ya da karar türü, hangi yıl ve geriye kalan konu. "son 5 EPDK elektrik piyasası kurul kararı" →
// { hedef: "kurum", kurum: "epdk", piyasa: "elektrik", sayi: 5, konu: "" }. Saf işlevler: DOM ve ağ yok. Masaya
// AL:ISTEK yer tutucusuyla gömülür; tests/test_istek.mjs aynı dosyayı Node'da sınar.
//
// Çözücü bilmediğini uydurmaz: kurum adı geçmeyen istek mevzuat aramasına gider, masada Claude'a sorma düğmesi
// her zaman durur. Kurum adı geçse de istek mevzuat soruyorsa ("Rekabetin Korunması Hakkında Kanun", "KVKK m. 5")
// mevzuata gider.
//
// Kurum listesi (T075, A79): yerleşik 19 kaynak aşağıda (BILGI); masa açılınca sunucunun tr_kurum_listesi cevabı
// listeyiGuncelle ile üstüne yazılır (bağlantı, parametreler, kaynak türü). Sunucuda olup burada olmayan bir kurum
// kısa adıyla eklenir; ikisinde de olmayan kurumu çözücü uydurmaz.

const ISTEK = (() => {
  const HARF = { "ı": "i", "İ": "i", "ş": "s", "ğ": "g", "ü": "u", "ö": "o", "ç": "c", "â": "a", "î": "i", "û": "u" };
  const kucuk = (s) => String(s || "").toLocaleLowerCase("tr");
  const katla = (s) => [...kucuk(s)].map((h) => HARF[h] || h).join("");

  // Yerleşik kurum listesi: sunucunun tr_kurum_listesi cevabının kopyası (06.12.2026, 19 kaynak). ad ekranda görünen kısa
  // ad, grup İzleme ekranındaki öbek, params sunucunun search_params alanı (gönderilen parametre yalnız bunlardan biri),
  // kaynak "canlı", "yerel indeks" ya da ikisi (Reklam Kurulu ve İBK yalnız yerel indeks).
  const BILGI = [
    ["epdk", "EPDK", "piyasa", "https://www.epdk.gov.tr/Detay/Icerik/3-0-39-3/son-kurul-kararlari/elektrik", "canlı + yerel indeks",
      ["query", "market", "category", "decision_no", "year", "max_categories", "limit"]],
    ["rekabet", "Rekabet Kurulu", "piyasa", "https://www.rekabet.gov.tr/tr/Kararlar", "canlı + yerel indeks",
      ["query", "decision_type", "decision_number", "decision_date", "publication_date", "page"]],
    ["spk", "SPK", "piyasa", "https://spk.gov.tr/spk-bultenleri", "canlı + yerel indeks", ["year", "number", "limit"]],
    ["bddk", "BDDK", "piyasa", "https://www.bddk.org.tr/Mevzuat/Liste/55", "canlı + yerel indeks", ["query", "list", "year", "limit"]],
    ["btk", "BTK", "piyasa", "https://www.btk.tr/kurul-kararlari", "canlı + yerel indeks",
      ["query", "decision_no", "decision_date", "date_from", "date_to", "unit", "page", "page_size"]],
    ["rtuk", "RTÜK", "piyasa", "https://www.rtuk.gov.tr/ust-kurul-kararlari", "canlı",
      ["query", "konu", "toplanti_no", "decision_no", "date_from", "date_to", "serh", "page", "limit"]],
    ["reklam_kurulu", "Reklam Kurulu", "piyasa", "https://ticaret.gov.tr/tuketici/ticari-reklamlar/reklam-kurulu-kararlari", "yerel indeks",
      ["query", "date_from", "date_to", "limit"]],
    ["sigorta_tahkim", "Sigorta Tahkim Komisyonu", "piyasa", "https://www.sigortatahkim.org", "canlı + yerel indeks", ["query", "issue", "limit"]],
    ["gib", "GİB özelgeleri", "piyasa", "https://gib.gov.tr/gibmevzuat", "canlı",
      ["query", "ozelge_no", "kanun_id", "date_from", "date_to", "page", "page_size"]],
    ["kvkk", "KVKK", "haklar", "https://www.kvkk.gov.tr/Icerik/5406/kurul-karar-ozetleri", "canlı + yerel indeks", ["query", "scan_pages", "limit"]],
    ["tihek", "TİHEK", "haklar", "https://www.tihek.gov.tr/kategori/pages/kararlar", "canlı",
      ["query", "year", "year_from", "year_to", "sonuc", "page", "limit"]],
    ["aihm_ceviri", "AİHM Türkçe çevirileri", "haklar", "https://inhak.adalet.gov.tr/Home/TumHaberler/3", "canlı + yerel indeks",
      ["query", "year", "date_from", "date_to", "page", "limit"]],
    ["tbb_disiplin", "TBB Disiplin Kurulu", "haklar", "https://www.barobirlik.org.tr/disiplin-kararlari", "canlı", ["query", "year", "page"]],
    ["hsk", "HSK", "haklar", "https://www.hsk.gov.tr/disiplin-kararlari_4242", "canlı + yerel indeks", ["query", "tur", "page", "limit"]],
    ["etik_kurulu", "Kamu Görevlileri Etik Kurulu", "haklar", "https://www.etik.gov.tr/kararlar/etik-ihlal-kararlari/", "canlı + yerel indeks",
      ["query", "tur", "year", "page", "limit"]],
    ["tbmm", "TBMM", "devlet", "https://www.tbmm.gov.tr/yasama/kanun-teklifleri", "canlı",
      ["query", "tur", "donem", "kanun_no", "gecmis_donem", "page", "limit"]],
    ["ysk", "YSK", "devlet", "https://www.ysk.gov.tr/tr/karar/listesi", "canlı + yerel indeks",
      ["query", "tur", "karar_no", "year", "date_from", "date_to", "page", "limit"]],
    ["sayistay", "Sayıştay Temyiz Kurulu", "devlet", "https://www.sayistay.gov.tr/KararlarTemyiz", "canlı",
      ["query", "daire", "year", "dosya_no", "tutanak_no", "page", "limit"]],
    ["ibk", "İçtihadı birleştirme kararları", "devlet", "https://www.resmigazete.gov.tr/", "yerel indeks", []],
  ].map(([anahtar, ad, grup, homepage, kaynak, params]) => ({ anahtar, ad, grup, homepage, kaynak, params, yerlesik: true }));

  // Kurum: anahtar (tr_kurum_karari_ara), adın ifadeleri (katlanmış kelime dizileri). Sıra önemlidir: ilk eşleşen
  // kurum alınır ("TBB disiplin reklam yasağı" TBB'dir, Reklam Kurulu değil).
  // "yalniz_kararla": kelime tek başına kurumu söylemez ("haksız rekabet"), yanında karar ya da kurul geçmeli.
  // "zorla": istekte kanun sözü geçse de kurumdur ("kanun teklifi" TBMM'dir, mevzuat değil).
  const KURUMLAR = [
    { anahtar: "tbmm", ifadeler: [["kanun", "teklif"], ["komisyon", "rapor"], ["sira", "sayisi"], ["kabul", "edilen", "kanun"]], zorla: true },
    { anahtar: "tbmm", ifadeler: [["tbmm"], ["buyuk", "millet", "meclis"]] },
    { anahtar: "epdk", ifadeler: [["epdk"], ["enerji", "piyasasi", "duzenleme"]] },
    { anahtar: "spk", ifadeler: [["spk"], ["sermaye", "piyasasi", "kurul"]] },
    { anahtar: "rekabet", ifadeler: [["rekabet", "kurul"], ["rekabet", "kurum"], ["rk"]] },
    { anahtar: "rekabet", ifadeler: [["rekabet"]], yalniz_kararla: true },
    { anahtar: "bddk", ifadeler: [["bddk"], ["bankacilik", "duzenleme"]] },
    { anahtar: "kvkk", ifadeler: [["kvkk"], ["kvk"], ["kisisel", "verileri", "koruma", "kurul"]] },
    { anahtar: "btk", ifadeler: [["btk"], ["bilgi", "teknolojileri", "ve", "iletisim"]] },
    { anahtar: "gib", ifadeler: [["gib"], ["ozelge"], ["gelir", "idaresi"]] },
    { anahtar: "sigorta_tahkim", ifadeler: [["sigorta", "tahkim"], ["tahkim", "komisyon"], ["hakem", "karar"]] },
    { anahtar: "tihek", ifadeler: [["tihek"], ["insan", "haklari", "ve", "esitlik"]] },
    { anahtar: "tbb_disiplin", ifadeler: [["tbb", "disiplin"], ["tbb"], ["barolar", "birligi"], ["baro", "disiplin"]] },
    { anahtar: "rtuk", ifadeler: [["rtuk"], ["radyo", "ve", "televizyon", "ust"]] },
    { anahtar: "sayistay", ifadeler: [["sayistay"]] },
    { anahtar: "reklam_kurulu", ifadeler: [["reklam", "kurul"]] },
    { anahtar: "ysk", ifadeler: [["ysk"], ["yuksek", "secim", "kurul"]] },
    { anahtar: "etik_kurulu", ifadeler: [["kamu", "gorevlileri", "etik", "kurul"], ["etik", "kurul"], ["kamu", "gorevlileri", "etik"]] },
    { anahtar: "hsk", ifadeler: [["hsk"], ["hsyk"], ["hakimler", "ve", "savcilar"]] },
    { anahtar: "aihm_ceviri", ifadeler: [["aihm"], ["avrupa", "insan", "haklari", "mahkeme"]] },
    { anahtar: "ibk", ifadeler: [["ibk"], ["ictihad", "birlestir"]] },
  ];
  const AD = Object.fromEntries(BILGI.map((k) => [k.anahtar, k.ad]));
  const bilgi = (anahtar) => BILGI.find((k) => k.anahtar === anahtar) || null;

  // Kuruma özel kayıt türü (tur parametresi): istekte geçen kelimenin başı.
  const KAYIT_TURLERI = {
    ysk: [["ilke", "ilke"]], etik_kurulu: [["ilke", "ilke"], ["ihlal", "ihlal"]],
    hsk: [["ilke", "ilke"], ["disiplin", "disiplin"]],
    tbmm: [["teklif", "teklif"], ["rapor", "rapor"], ["sira", "rapor"], ["kabul", "kanun"]],
  };
  const KAYIT_ADI = { ilke: "ilke kararı", ihlal: "etik ihlal kararı", disiplin: "disiplin kararı", teklif: "kanun teklifi",
    rapor: "komisyon raporu", kanun: "kabul edilen kanun" };

  // EPDK piyasaları (market) ve Rekabet karar türleri (decision_type): kelimenin başı yeter.
  const PIYASALAR = [["elektrik", "elektrik"], ["dogalgaz", "dogalgaz"], ["dogal|gaz", "dogalgaz"],
    ["petrol", "petrol"], ["akaryakit", "petrol"], ["lpg", "lpg"], ["otogaz", "lpg"]];
  const PIYASA_ADI = { elektrik: "elektrik", dogalgaz: "doğal gaz", petrol: "petrol", lpg: "LPG" };
  const REKABET_TURLERI = [["birlesme", "birlesme_devralma"], ["devralma", "birlesme_devralma"], ["devir", "birlesme_devralma"],
    ["ihlal", "rekabet_ihlali"], ["sorusturma", "rekabet_ihlali"], ["kartel", "rekabet_ihlali"],
    ["muafiyet", "muafiyet_menfi_tespit"], ["menfi", "muafiyet_menfi_tespit"], ["ozellestirme", "ozellestirme"]];
  const TUR_ADI = { birlesme_devralma: "birleşme ve devralma", rekabet_ihlali: "rekabet ihlali",
    muafiyet_menfi_tespit: "muafiyet ve menfi tespit", ozellestirme: "özelleştirme" };

  const SAYILAR = { bir: 1, iki: 2, uc: 3, dort: 4, bes: 5, alti: 6, yedi: 7, sekiz: 8, dokuz: 9, on: 10,
    onbes: 15, yirmi: 20, otuz: 30, elli: 50 };
  const KARAR = /^(karar|kurul|bulten|ozelge|hakem)/;
  // Kökler ünsüz yumuşamasına dayanıklı: yönetmelik → yönetmeliği, tüzük → tüzüğü.
  const MEVZUAT = /^(kanun|yonetmeli|teblig|khk|kararname|tuzu|genelge|mevzuat|madde|sayili)/;
  // Konudan atılan kelimeler (katlanmış): istek kipi, ek parçaları, liste sözcükleri.
  const DOLGU = new Set(("son en yeni guncel yakin tum butun hepsi bana lutfen getir getirir getirin goster gosterir " +
    "listele bul ara arat ilgili hakkinda iliskin dair olan ve ile icin tane adet nedir neler hangi verilen alinan " +
    "yayimlanan yayinlanan kurul kurulu kurulun kurulunun kurulca kurum kurumu kurumunun karar karari kararlari " +
    "kararlarini kararini kararlar kararlardan kararlarindan kararinin bulten bulteni bultenleri bultenler ozelge " +
    "ozelgeleri ozelgesi piyasa piyasasi piyasalari piyasasina nin nun in un ni nu yi yu ye ya de da te ta den dan " +
    "ten tan e a i u yil yili yilinda yilindaki deki daki teki taki temyiz turkce ceviri cevirisi cevirileri " +
    "teklif teklifi teklifleri rapor raporu raporlari kabul edilen ilke disiplin ihlal").split(" "));

  function kelimeler(metin) {
    // Kesme ve noktalama ayraçtır: "EPDK'nın" → "EPDK", "nın". Esas/karar no biçimleri (2024/2196) bütün kalır.
    return (String(metin || "").match(/[0-9]+\/[0-9]+|[\p{L}\p{N}]+/gu) || []).map((k) => ({ asil: k, k: katla(k) }));
  }

  // İfade (katlanmış kelime dizisi) kelime listesinde nerede başlıyor; her kelime önek olarak eşleşir.
  function ifadeBul(liste, ifade, alinan) {
    for (let i = 0; i + ifade.length <= liste.length; i++) {
      if (ifade.every((p, j) => !alinan.has(i + j) && (p.length <= 3 ? liste[i + j].k === p : liste[i + j].k.startsWith(p)))) {
        return i;
      }
    }
    return -1;
  }

  function coz(metin) {
    const liste = kelimeler(metin);
    const alinan = new Set();      // çözülüp konudan çıkan kelimelerin sırası
    const al = (i, n = 1) => { for (let j = 0; j < n; j++) alinan.add(i + j); };
    const kararVar = liste.some((w) => KARAR.test(w.k));
    const mevzuatVar = liste.some((w) => MEVZUAT.test(w.k)) || /\bm\.\s*\d/i.test(String(metin || ""));

    let kurum = null;
    let zorla = false;
    // Bulunan kurumun öteki girdileri de adını konudan çıkarır ("TBMM kanun teklifleri": teklif ve TBMM).
    for (const t of [...KURUMLAR, ...EKLENEN]) {
      if (kurum && t.anahtar !== kurum) continue;
      if (t.yalniz_kararla && !kararVar) continue;
      for (const ifade of t.ifadeler) {
        const i = ifadeBul(liste, ifade, alinan);
        if (i >= 0) {
          if (!kurum) { kurum = t.anahtar; zorla = !!t.zorla; }
          if (t.anahtar === kurum) al(i, ifade.length);
        }
      }
    }
    // Kurum adı geçse de soru mevzuatsa ("KVKK m. 5", "Rekabetin Korunması Hakkında Kanun") mevzuata gider.
    const hedef = kurum && (zorla || kararVar || !mevzuatVar) ? "kurum" : "mevzuat";

    // Sayı: "son 5", "5 tane", "son beş", "10 karar". Yoksa 10; en çok 50.
    let sayi = null;
    liste.forEach((w, i) => {
      if (sayi !== null || alinan.has(i)) return;
      const sonra = liste[i + 1] ? liste[i + 1].k : "";
      const once = liste[i - 1] ? liste[i - 1].k : "";
      const n = /^\d{1,3}$/.test(w.k) ? Number(w.k) : SAYILAR[w.k];
      if (n && (once === "son" || /^(tane|adet)$/.test(sonra) || KARAR.test(sonra) || /^(en|yeni)$/.test(once))) {
        sayi = n;
        al(i);
        if (/^(tane|adet)$/.test(sonra)) al(i + 1);
      }
    });
    const enYeni = liste.some((w) => /^(son|yeni|guncel|yakin)/.test(w.k));

    // Yıl: 1990–2099 arası dört hane, ardından "sayılı" gelmiyorsa (2004 sayılı İİK bir kanun numarasıdır).
    let yil = null;
    liste.forEach((w, i) => {
      if (yil !== null || alinan.has(i) || !/^(19[9]\d|20\d\d)$/.test(w.k)) return;
      if (liste[i + 1] && /^sayili/.test(liste[i + 1].k)) return;
      if (hedef === "mevzuat" && !(liste[i + 1] && /^yil/.test(liste[i + 1].k))) return;
      yil = Number(w.k);
      al(i);
    });

    let piyasa = null;
    let karar_turu = null;
    if (hedef === "kurum" && kurum === "epdk") {
      for (const [desen, deger] of PIYASALAR) {
        const ifade = desen.split("|");
        const i = ifadeBul(liste, ifade, alinan);
        if (i >= 0) { piyasa = deger; al(i, ifade.length); break; }
      }
    }
    if (hedef === "kurum" && kurum === "rekabet") {
      liste.forEach((w, i) => {
        if (alinan.has(i)) return;
        const tur = REKABET_TURLERI.find(([on]) => w.k.startsWith(on));
        if (tur) { karar_turu = karar_turu || tur[1]; al(i); }
      });
    }

    // Kayıt türü (YSK, Etik Kurulu, HSK ilke ya da disiplin; TBMM teklif, rapor, kanun): bütün kelimelerde aranır.
    let tur = null;
    if (hedef === "kurum" && KAYIT_TURLERI[kurum]) {
      liste.forEach((w, i) => {
        const t = KAYIT_TURLERI[kurum].find(([on]) => w.k.startsWith(on));
        if (t) { tur = tur || t[1]; al(i); }
      });
    }

    // Mevzuat sorusunda metin olduğu gibi aranır; kurum isteğinde çözülen parçalar ve dolgu kelimeler çıkar.
    const konu = hedef === "kurum"
      ? liste.filter((w, i) => !alinan.has(i) && !DOLGU.has(w.k) && !/^\d{1,3}$/.test(w.k)).map((w) => w.asil).join(" ")
      : String(metin || "").replace(/\s+/g, " ").trim();
    return {
      hedef, kurum: hedef === "kurum" ? kurum : null, kurum_adi: hedef === "kurum" ? AD[kurum] : null,
      sayi: sayi || (hedef === "kurum" ? 10 : null), sayi_yazildi: sayi !== null, en_yeni: enYeni,
      yil, piyasa, karar_turu, tur, konu,
    };
  }

  // Çözülen isteğin insan dilinde özeti: masada adım satırı olur ("EPDK · elektrik piyasası · en yeni 5 karar").
  function ozet(c) {
    if (c.hedef !== "kurum") return c.konu ? `Mevzuatta “${c.konu}”` : "Mevzuat";
    const parca = [c.kurum_adi];
    if (c.piyasa) parca.push(`${PIYASA_ADI[c.piyasa]} piyasası`);
    if (c.karar_turu) parca.push(TUR_ADI[c.karar_turu]);
    if (c.tur) parca.push(KAYIT_ADI[c.tur]);
    if (c.yil) parca.push(String(c.yil));
    if (c.konu) parca.push(`konu “${c.konu}”`);
    // Konu verilip "son" denmediyse sıra ilgiye göredir: "en yeni" yazılmaz.
    const sira = c.en_yeni || !c.konu ? "en yeni" : "en çok";
    const birim = c.kurum === "spk" && !c.konu ? "bülten" : c.kurum === "tbmm" ? "kayıt" : c.kurum === "gib" ? "özelge" : "karar";
    parca.push(`${sira} ${c.sayi} ${birim}`);
    return parca.join(" · ");
  }

  // Arama girdisi: yalnız kurumun search_params alanındaki parametreler gönderilir. Sayı limit ya da page_size ile;
  // ikisi yoksa sayfalı kaynak (Rekabet, TBB) sayfa sayfa okunur. Yıl, kaynak karar yılı alıyorsa year, tarih aralığı
  // alıyorsa date_from ve date_to ile gider; ikisi de yoksa masa gelen listeyi tarihe göre süzer (yil_suzgeci).
  // Sayıştay'ın year alanı hesap yılıdır, karar yılı değil: süzgeçle.
  function argumanlar(c, n) {
    const b = bilgi(c.kurum) || { params: [] };
    const p = new Set(b.params || []);
    const serbest = !p.size;   // parametre listesi boş kaynak (İBK dizini): yalnız konu
    const arg = { kurum: c.kurum };
    if (c.konu && (serbest || p.has("query"))) arg.query = c.konu;
    if (c.piyasa && p.has("market")) arg.market = c.piyasa;
    if (c.karar_turu && p.has("decision_type")) arg.decision_type = c.karar_turu;
    if (c.tur && p.has("tur")) arg.tur = c.tur;
    let yil_suzgeci = false;
    if (c.yil) {
      if (p.has("year") && c.kurum !== "sayistay") arg.year = c.yil;
      else if (p.has("date_from")) { arg.date_from = `${c.yil}-01-01`; arg.date_to = `${c.yil}-12-31`; }
      else yil_suzgeci = true;
    }
    if (p.has("limit")) arg.limit = n;
    else if (p.has("page_size")) arg.page_size = n;
    const sayfali = !p.has("limit") && !p.has("page_size") && p.has("page");
    return { arg, sayfali, yil_suzgeci };
  }

  // Sunucunun tr_kurum_listesi cevabı: bilinen kurumun bağlantısı, parametreleri ve kaynak türü güncellenir; yerleşik
  // listede olmayan kurum kısa adıyla (etiketin iki nokta ya da uzun tireden önceki kısmı) eklenir ve çözücü onu bu
  // adla tanır. Geçersiz cevap listeyi değiştirmez. Dönüş: eklenen kurumların anahtarları.
  const EKLENEN = [];
  function listeyiGuncelle(kurumlar) {
    const yeni = [];
    if (!Array.isArray(kurumlar)) return yeni;
    for (const k of kurumlar) {
      if (!k || typeof k.key !== "string" || !/^[a-z0-9_]{2,40}$/.test(k.key)) continue;
      const var_ = bilgi(k.key);
      const params = Array.isArray(k.search_params) ? k.search_params.filter((x) => typeof x === "string") : null;
      const homepage = typeof k.homepage === "string" && /^https:\/\//.test(k.homepage) ? k.homepage : null;
      if (var_) {
        if (params) var_.params = params;
        if (homepage) var_.homepage = homepage;
        if (typeof k.tur === "string") var_.kaynak = k.tur;
        var_.canli = k.live !== false;
        continue;
      }
      const ad = String(k.label || k.key).split(/\s*[:\u2014]\s*/)[0].trim().slice(0, 60);
      if (!ad || !homepage) continue;
      BILGI.push({ anahtar: k.key, ad, grup: "diger", homepage, kaynak: typeof k.tur === "string" ? k.tur : "", params: params || [],
        yerlesik: false, canli: k.live !== false });
      AD[k.key] = ad;
      const ifade = kelimeler(ad).map((w) => w.k).filter((w) => !DOLGU.has(w));
      if (ifade.length) EKLENEN.push({ anahtar: k.key, ifadeler: [ifade] });
      yeni.push(k.key);
    }
    return yeni;
  }

  return { coz, ozet, katla, argumanlar, listeyiGuncelle, bilgi, BILGI, KURUMLAR, AD, PIYASA_ADI, TUR_ADI, KAYIT_ADI };
})();

if (typeof module !== "undefined") module.exports = ISTEK;

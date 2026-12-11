# Məlumatlarınız hara gedir

[Türkçe](verileriniz.md) · [English](your-data.md)

Arthur pulsuz və açıq mənbəlidir; sizinlə xidmət müqaviləsi bağlamır. Buna görə aşağıdakılar müqavilə öhdəliyi
deyil, **dizaynın özüdür**: hər sətrin əsası açıq koddadır və yoxlanıla bilər.

Arthur quraşdırmada seçdiyiniz süni intellekt tətbiqinin içində işləyir: Claude Desktop, ChatGPT masaüstü tətbiqi
və ya hər ikisi. Cədvəl hər ikisini əhatə edir; yalnız ChatGPT-yə aid olanlar ayrıca yazılıb.

## Bir cədvəldə

| Nə | Harada qalır | Kimə gedir |
|---|---|---|
| Sualınız və Claude-un cavabı | Claude-da (Anthropic). Masanın tarixçəsi isə öz cihazınızda: kompüterinizdə Arthur quraşdırılıbsa ev qovluğunuzdakı `.arthurlegal\masa-gecmisi` qovluğunda (Arthur-u silmək onu silmir, silərkən soruşulur), əks halda masanın brauzer yaddaşında; 90 gündən sonra silinir. | Anthropic-ə, Claude istifadənizin öz şərtləri ilə (aşağıda "Claude ayarınız"). |
| Sualınız və ChatGPT-nin cavabı (ChatGPT-ni seçmisinizsə) | ChatGPT-də (OpenAI). Masanın tarixçəsi isə kompüterinizdə, ev qovluğunuzdakı `.arthurlegal\masa-gecmisi` qovluğunda; 90 gündən sonra silinir. | OpenAI-a, ChatGPT istifadənizin öz şərtləri ilə (aşağıda "ChatGPT ayarınız"). Sualınızla birlikdə ChatGPT-nin alətlərdən aldığı nəticələr də (qanunvericilik, məhkəmə təcrübəsi, qərarlar kimi rəsmi mənbələrdən gələn mətnlər) ChatGPT-yə gedir. |
| Araşdırma sorğusu (axtarış sözləri, qanun və maddə nömrəsi, qərar məlumatları) | Arthur serveri axtarış mətnini saxlamır və sorğu jurnalı aparmır. İstisna (Almaniya alətlərinin qısa keşi) [serverin məxfilik sənədindədir](https://github.com/beerbottle90/arthurlegal-mcp/blob/master/PRIVACY.md). Server yalnız gündəlik ümumi saylar saxlayır (aşağıda "İstifadə sayı"). | Arthur MCP serverinə (Fly.io, Amsterdam), oradan yalnız lazımi parametrlərlə rəsmi mənbəyə: mevzuat.gov.tr, Rəsmi Qəzet, Yargıtay, Danıştay, Konstitusiya Məhkəməsi və qurumlar. Semantik axtarışda axtarış mətni mənasının hesablanması üçün Voyage AI-a gedir. Xarici qanun maddələrində Claude və ya ChatGPT rəsmi sayta özü gedir (məs. gesetze-im-internet.de, e-qanun.az); Almaniya qanun maddəsində rəsmi sayt qoşulmazsa, özəl sayt olan dejure.org-a gedir. Bu saytlara yalnız qanunun adı və ya qısaltması və maddə nömrəsi gedir; sualınız və müştəri məlumatı getmir. |
| Müştəri sənədi (ArthurMask ilə) | Əsl sənəd və real adlar, nömrələr (ArthurMask-ın real adlar cədvəli) yalnız kompüterinizdə. Real adlar cədvəli siz silənə qədər qalır; maskalanmış aralıq nüsxələr 30 gündən sonra avtomatik silinir. | Claude-a və ya ChatGPT-yə yalnız etiketli mətn gedir (məs. `{{KİŞİ-01}}`). Etiketin real qarşılığı süni intellektə göndərilmir. |
| UYAP | Arthur UYAP-a heç nə yazmır; UYAP-da açdığınız siyahıları kompüterinizdə oxuyur. | Claude-a və ya ChatGPT-yə iş nömrələri etiketli gedir; real dəyərlər yalnız sizin ekranınızda görünür. |
| Arthur Yaddaş (Beyin) | Kompüterinizdə; siz silənə qədər qalır (Arthur-u silmək də onu silmir). | Claude-a və ya ChatGPT-yə, söhbət açılarkən yalnız seçimləriniz, düzəlişləriniz və son sessiya xülasəsi. |
| Claude-un hazırladığı fayllar (Word, Excel və bənzəri) | Kompüterinizdə, Sənədlər içindəki ArthurLegal qovluğunda; siz silənə qədər qalır. | Heç yerə. |
| Torpaq reyestri (TKGM) parsel sorğusu | Parsel identifikatoru və məlumatı serverin yaddaşında ən çox 24 saat; diskə və ya jurnala yazılmır. | Serverdən TKGM Parsel Sorğusuna. |
| İstifadə sayı | Kimliksiz gündəlik ümumi saylar. Arthur serveri gün ərzində neçə sessiyanın açıldığını (hansı ünvan; Claude, ChatGPT, Arthur quraşdırması və ya digər) və hansı alətin neçə dəfə çağırıldığını sayır. Kompüterinizdəki Arthur gündə ən çox iki dəfə yalnız əməliyyat sistemini (Windows və ya macOS) və Arthur versiyasını bildirir: kompüter açılanda və süni intellekt tətbiqi açılanda. Axtarış mətni, alət girişi, IP ünvanı, quraşdırma nömrəsi və ya kimlik qeydə alınmır. Ümumi saylar ArthurLegal-ın Cloudflare verilənlər bazasında saxlanılır. Kompüterinizdə yalnız son bildiriş günü (tarix) qalır. Söndürmək üçün quraşdırma qovluğundakı `ayar.json` faylına `"kullanim_sayimi": false` əlavə edin. | Serverdən və kompüterinizdən arthurlegal.ai-yə (Cloudflare, mərkəzi ABŞ-da). Hər internet bağlantısında olduğu kimi Cloudflare və Fly.io bağlantının IP ünvanını görür; Arthur onu qeydə almır. Yeniləmə yoxlaması bu gün olduğu kimi GitHub-a gedir. |
| Masanın dili və mövzusu | Cihazınızda. | Heç yerə. |

## Bu kompüterdə qalan qeydlər və onların silinməsi

TBB-nin süni intellekt bələdçisi prompt, çıxış və yüklənən sənədlərin saxlama müddəti bitəndə silinməsini tövsiyə
edir (s. 22). Arthur-un kompüterinizdə qoyduğu hər qeyd, nə qədər qaldığı və əl ilə necə silindiyi:

| Qeyd | Harada | Nə qədər qalır | Əl ilə silmə |
|---|---|---|---|
| Masanın tarixçəsi (suallar, cavablar, araşdırmalar) | Ev qovluğunuzdakı `.arthurlegal\masa-gecmisi` (Windows: `%USERPROFILE%\.arthurlegal\masa-gecmisi`, macOS: `~/.arthurlegal/masa-gecmisi`, Finder-də gizli qovluq, Cmd+Shift+. göstərir); quraşdırma qovluğundan kənardadır. 3.6.0 və əvvəlki versiyalar tarixçəni quraşdırmanın `veri\masa-gecmisi` qovluğunda saxlayırdı; 3.6.1 ilk açılışda və ya quraşdırmada köhnə qeydləri bura köçürür. Quraşdırma yoxdursa masanın brauzer yaddaşı | 90 gün və ya ən çox 2.000 qeyd; köhnələri avtomatik silinir. Arthur-u silmək onu silmir: silərkən "Masanın tarixçəsi də silinsin?" deyə soruşulur, susmaya görə cavab Xeyr (qalsın); səssiz silmə soruşmur, tarixçə qalır. Köhnə yerdəki qeyd köçürülə bilməsə, silmə dayanır, heç nə silinmir və səbəbi göstərilir | Masanın Tarixçə ekranında qeydin yanındakı Sil düyməsi və ya Tarixçəni təmizlə; yaxud silərkən suala Bəli deyin (yalnız bu qovluq silinir) |
| İş axınlarım (yadda saxladığınız iş axınları) | Eyni qovluq | Müddətsiz (ən çox 200); Tarixçəni təmizlə onları silmir | Masanın İş axınları ekranında bir bir Sil |
| Claude-un hazırladığı fayllar | Sənədlər içindəki ArthurLegal qovluğu | Siz silənə qədər | Qovluqdakı faylı silin |
| Arthur Yaddaş | Ev qovluğunuzdakı `ArthurLegal-Hafiza` (və ya quraşdırmada seçdiyiniz qovluq) | Siz silənə qədər; Arthur-u silmək onu silmir | Qovluqdakı Markdown fayllarını silin |
| ArthurMask: maskalanmış aralıq nüsxələr | Sənədlər içindəki ArthurMask qovluğunda hər işin `maskeli` qovluğu (macOS: `~/ArthurMask`) | 30 gün; ArthurMask körpüsü hər başlayanda müddəti bitənlər avtomatik silinir | Qovluqdakı faylı silin |
| ArthurMask: real adlar cədvəli (kasa), açılmış cavablar, `claude-giden.jsonl` (Claude-a göndərilən maskalanmış alət cavabları) və `kirmizi-hat.jsonl` (qırmızı xətt təsdiqləri) | Həmin işin qovluğu | Siz silənə qədər | İşin qovluğunu silin; ArthurMask-da ayrıca silmə düyməsi yoxdur |
| Masanın "Ümumi veb" ayarı (hər söhbət üçün açıq və ya bağlı) | Söhbətin qeydləri və masanın brauzer yaddaşı; müştəri məlumatı yoxdur | Söhbətin qeydləri qədər | Söhbətin bütün qeydlərini silin və ya Tarixçəni təmizlə düyməsindən istifadə edin; ayar onlarla silinir |
| UYAP körpüsünün şifrələnmiş arxivi (iş siyahıları, iş gedişatı, sənədlər və daxil etdiyiniz son gün qeydləri; son gün qeydləri işlə birlikdə silinir) | Ev qovluğunuzdakı `.arthurlegal\uyap\arsiv` (`arsiv.sqlite` və şifrələnmiş `bloblar`) | İş UYAP siyahılarında sonuncu dəfə görüldükdən sonra mülki, icra və inzibati işlərdə 1.095 gün, cinayət işlərində 730 gün; körpü hər başlayanda müddəti bitənlər silinir | Claude Desktop-u və ChatGPT masaüstü tətbiqini bağlayıb `arsiv` qovluğunu silin; körpü növbəti açılışda boş arxivlə başlayır |
| UYAP təqvim faylı (`.ics`) | Ev qovluğunuzdakı `.arthurlegal\uyap\takvim`; yalnız "Təqvimə əlavə et" düyməsini basanda yazılır | Bir gündən köhnə fayllar növbəti yazılışda silinir; təqvim proqramında saxladığınız hadisə o proqramda qalır | Qovluqdakı `.ics` fayllarını silin; hadisəni təqvim proqramından silin |
| UYAP körpüsünün TBB xəbərdarlığı tarixi (`tbb-uyari.json`) | Ev qovluğunuzdakı `.arthurlegal\uyap`; yalnız xəbərdarlığın sonuncu dəfə göstərildiyi tarix, iş və ya şəxs məlumatı yoxdur | Hər gün üzərinə yazılır | Faylı silin; xəbərdarlıq növbəti sənəd oxunuşunda yenidən göstərilir |
| Son istifadə bildirişi günü (`durum.json` içində `sayim_gunu` və `sayim_gunu_asistan`) | Quraşdırma qovluğundakı `veri\durum.json` | Hər gün üzərinə yazılır; yalnız tarix | Arthur silinəndə silinir; əl ilə silsəniz həmin gün yenidən bildirilir |
| UYAP Dashboard diaqnostika qeydi (`uyap-tani-kaydi-<tarix>.json`; yalnız Diaqnostika qeydi'ni açıb Qeydi bitir düyməsini basdığınız zaman). Ciddi maskalanıb: yalnız UYAP ekranlarının ünvan şablonu, sahə adları və dəyər növləri (mətn, rəqəm, tarix); iş nömrəsi, ad, tarix və ya məbləğ kimi real dəyər yoxdur | Yadda saxla düyməsini basanda seçdiyiniz qovluq (təklif: Sənədlər); saxlamazdan əvvəl məzmunun hamısı ekranınızda görünür, saxlamasanız heç nə yazılmır | Siz silənə qədər; heç yerə özbaşına göndərilmir | Faylı silin |

Arthur bu qeydləri sizin əvəzinizə başqa müddətlə silmir; büronuzun saxlama və məhvetmə qaydası daha uzun və ya
daha qısa müddət nəzərdə tutursa, silməni o qaydaya görə özünüz edirsiniz.

## Claude ayarınız

Arthur sizin Claude hesabınızla işləyir və bu hesabın ayarlarını görə və dəyişə bilmir. Claude-dan **Free, Pro
və ya Max** planı ilə istifadə edirsinizsə, **Ayarlar › Məxfilik** bölməsindəki model təkmilləşdirmə ayarı açıq olduğu
müddətdə yeni söhbətləriniz Anthropic-in modellərinin təkmilləşdirilməsində istifadə oluna bilər. Müştəri məlumatı
daxil etməzdən əvvəl bu ayarı yoxlayın və müştəri sənədini ArthurMask-dən keçirin. Team, Enterprise və API istifadəsi
Anthropic-in kommersiya şərtlərinə tabedir. Mənbə: [Anthropic, model təkmilləşdirmə məxfilik ayarı](https://privacy.claude.com/en/articles/12109829-how-do-i-change-my-model-improvement-privacy-settings).

## ChatGPT ayarınız

Quraşdırmada ChatGPT-ni seçmisinizsə, Arthur sizin ChatGPT hesabınızla, ChatGPT masaüstü tətbiqində işləyir.
ChatGPT-yə sualınız, ChatGPT-nin alətlərdən aldığı nəticələr (qanunvericilik, məhkəmə təcrübəsi, qərarlar kimi rəsmi
mənbələrdən gələn mətnlər) və ArthurMask ilə **maskalanmış** sənəd mətni gedir. ArthurMask-ın real adlar cədvəli,
Yaddaş qovluğu, masanın tarixçəsi, UYAP məlumatları və Tapu qeydinin mətni Claude-da olduğu kimi kompüterinizdə qalır.
Arthur-un uzaq araşdırma serveri sualın məzmununu qeydə almır. ChatGPT-nin məlumat və məxfilik ayarları
OpenAI-ın hesabınıza tətbiq etdiyi şərtlərə tabedir; Arthur onları dəyişmir. Quraşdırma ChatGPT-yə yalnız
Arthur-un serverlərini və bacarıqlarını əlavə edir. Müştəri məlumatı daxil etməzdən əvvəl ChatGPT-nin məlumat və
məxfilik ayarlarını yoxlayın.

Fərdi məlumatların xaricə ötürülməsi (Türkiyənin 6698 saylı Kişisel Verilerin Korunması Kanunu, KVKK, 9-cu maddə)
baxımından qiymətləndirmə Claude-da olduğu kimi ChatGPT-də də istifadəçiyə aiddir; müştəri sənədini ArthurMask-dən
keçirin.

KVKK-nın vəkillər üçün bələdçisinə görə, provayder Türkiyədə olsa belə, fərdi məlumat olan sənədi süni intellekt
alətinə vermək ölkə daxilində ötürmə (8-ci maddə) sayıla bilər. Axtarış xanasına və araşdırma sorğusuna da müştəri
adını və ya iş təfərrüatını yazmayın: Arthur-un araşdırma serveri Amsterdamdadır və semantik axtarışın mətni
Voyage AI-a gedir.

## Nəticə haqqında

- Arthur-un, Claude-un və ChatGPT-nin nəticəsi **hüquqi rəy deyil**.
- Nəticə **səhv və ya natamam ola bilər**.
- **Vəkil istifadə etməzdən əvvəl rəsmi mənbədən yoxlayır**; peşə məsuliyyəti vəkildədir.

Masadakı istinad yoxlaması maddə nömrəsinin və başlığının rəsmi mətndə olduğunu göstərir. Maddənin cümlədə ona aid
edilən məzmunu (hüququn sahibi, şərt, müddət, nəticə) həqiqətən deyib-demədiyini vəkil oxuyur; masanın "Mətni göstər"
düyməsi cümləni və rəsmi mətni yan-yana açır. Mənbə məlumat verməsə Arthur boşluğu doldurmur, bu sətri yazır:
`UYARI: veri çekilemedi, teyidiniz gerekli: <keçid>` ("xəbərdarlıq: məlumat alına bilmədi, təsdiqiniz lazımdır").

## Yoxlamaq istəsəniz

- Uzaq serverin ətraflı məxfilik sənədi: [arthurlegal-mcp/PRIVACY.md](https://github.com/beerbottle90/arthurlegal-mcp/blob/master/PRIVACY.md)
- ArthurMask necə işləyir: [arthur-mask](https://github.com/beerbottle90/arthur-mask)
- Quraşdırmanın ChatGPT-yə nə yazdığı: [codex_ayari.py](../ArthurLegal-setup/istemci/codex_ayari.py) (ayar faylına yalnız Arthur-un sətirləri yazılır, fayl dəyişdirilməzdən əvvəl ehtiyat nüsxəsi çıxarılır; bacarıqlar adı `arthurlegal` ilə başlayan qovluqlardır)
- Bu depo: quraşdırmanın və masanın bütün kodu.

Bu səhifə hər buraxılışla yenidən nəzərdən keçirilir; dəyişiklik tarixçəsi depodadır.

<sub>ChatGPT və OpenAI OpenAI-ın ticarət nişanlarıdır.</sub>

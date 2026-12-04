"""ArthurLegal logosu: ince lacivert ve altın çerçeve, beyaz iç, lacivert "Arthur" yazısı (04.12.2026, ofis kararı
A24; 3.0.0'dan beri kullanılan lacivert kare üzerinde altın "A"nın yerine).

    python varlik/simge.py [boyut]          # simge-onizleme.png (kare, varsayılan 512 px)

Yalnız standart kütüphane: kurulum her derlemede görselleri yeniden üretir (yayin/derle.py) ve macOS paketi GitHub
Actions'ta aynı simgeden .icns çıkarır (yayin/derle_macos.py). Çizim vektördür; her boyut ayrı çizilir, büyütülmez.

Üç biçim, hepsinde aynı çerçeve ve yazı:
  kare   uygulama ve kurulum simgesi, kısayollar, eklenti logosu, masa arması (``simge_png``, ``arma_svg``)
  yatay  README, rehber kapağı, afiş; en boyun 2,9 katı (``yatay_png``, ``yatay_svg``)
  halka  profil resmi: Instagram ve LinkedIn resmi daireyle kırpar (``halka_png``, ``halka_svg``)

Çerçeve eski logonun yumuşak köşeli karesidir (süperelips, n = 5; macOS ve Windows 11 simgelerindeki sürekli eğri):
dışta lacivert, içte altın çizgi, en içte beyaz. Çizgiler kısa kenarın %2,6'sı ve %1,4'ü; küçük boyda ikisi de en
az bir piksel kalır, yoksa altın çizgi silikleşir. Yatayda köşeler karedekinin %62'si, düz kenarlar uzar.

Yazı Fraunces'tır (Undercase Type, SIL Open Font License 1.1; ağırlık 900, opsz 144, SOFT 100, WONK 0, harf aralığı
-0,01 em). Tarayıcıda büyük çizilip kenarı izlendi (arthurlegal-marketing deposu, logo/arthur-iz.mjs); ``_YAZI`` o
izin çokgenleridir, yazı tipi dosyası pakete girmez. Yazı karede genişliğin %70'i, yatayda ve halkada %66'sı;
dikeyde satır kutusu değil harflerin kendisi (h'nin tepesi ile taban çizgisi) ortalanır.

Çizici tarama çizgisiyle çalışır: her piksel satırı ``ALT`` alt satıra bölünür, çokgen kenarlarının kesişimleri
doldurulur (çerçevede sıfır olmayan sarım, yazıda tek çift kuralı: A'nın içi boş kalır), aralıkların uçları kesirli
kapsamayla yumuşar.

Masadaki arma (``arma_svg``) aynı çizimdir: istemci/arayuz/ortak/tasarim/arma.svg'nin kaynağı arthurlegal-app4all
deposudur; bu modül aynı SVG'yi üretir, kopyası oraya elle konmaz.
"""
from __future__ import annotations

import math
import struct
import sys
import zlib
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

Nokta = Tuple[float, float]
Renk = Tuple[int, int, int]

ALT = 4                                  # piksel başına alt satır (dikey yumuşatma)

# Renkler (marka keşfi tur 1 önerisi, A24): eski #12285A'dan koyu lacivert, eski #F7BE2D'den sıcak ve canlı altın.
LACIVERT = (0x0A, 0x17, 0x36)
ALTIN = (0xFB, 0xAE, 0x17)
BEYAZ = (0xFF, 0xFF, 0xFF)

CIZGI_LACIVERT, CIZGI_ALTIN = 0.026, 0.014     # kısa kenara oran
YATAY_ORAN, YATAY_KOSE = 2.9, 0.62              # yatay logo: en/boy, köşe ölçeği
YAZI_KARE, YAZI_GENIS = 0.70, 0.66              # yazının genişliği / logonun genişliği


def _hex(r: Renk) -> str:
    return "#%02X%02X%02X" % r


# --------------------------------------------------------------------------- #
# "Arthur" (Fraunces izi): genişlik 1000, mürekkep kutusunun sol üstü (0, 0)    #
# --------------------------------------------------------------------------- #

YAZI_ORAN = 0.25103
_YAZI = """
557.5,0.2 560.5,0 563.7,0.4 565.7,0.9 567.7,2.1 569.4,3.8 570.6,5.7 571.7,8 572.3,10.9 572.4,13.6 572.4,123.4
572.6,123.6 578.5,118.2 583.7,113.8 588.9,109.9 592.8,107.4 597.1,104.9 603,102.1 609.5,99.7 615.4,98.1 619.6,97.4
623.6,97.2 625.9,97.1 630.4,97.3 635.3,98.1 640.2,99.5 644.5,101.4 648.1,103.6 650.4,105.3 651.7,106.4 654.8,109.7
657.7,113.6 660.3,118.2 662.2,122.7 663.5,127.3 664.6,132.6 665.3,139.1 665.6,145.6 665.6,203.5 665.6,207.1
666,212.3 666.6,214.6 668,217.2 669.3,218.7 672.9,221.9 674.6,223.8 676,225.7 677,228 677.7,230.6 677.8,233.6
677.6,236.5 676.9,239.1 675.9,241.1 674.7,242.7 673.9,243.5 672.3,244.8 671.6,245.1 670,245.8 668,246.4 664.4,246.8
605.3,246.8 602,246.5 600,246 598.1,245 596,243.4 594.9,241.7 594.1,239.8 593.3,236.8 593.2,233.6 593.4,231
593.7,229.3 594,228.3 595.1,226 596.4,224.1 598.4,222 600.4,220.2 601.4,218.9 602.4,217.2 603,214.9 603.4,211.7
603.6,206.4 603.6,161.3 603.4,157.4 603.1,154.5 602.1,151.5 601.2,149.2 599.7,147 598,145.3 596.1,144 594.1,143.1
592.2,142.6 589.2,142.4 585.6,142.6 583,143.1 580.4,144 577.1,145.5 574.5,147.2 572.6,148.8 572.4,149.2 572.5,209.7
572.8,213.6 573.1,215.3 573.7,217.2 574.5,218.8 575.4,219.8 577.8,222.2 579.9,224.4 581.1,226.4 582.1,228.7
582.4,230 582.9,233.6 582.7,236.5 582.5,237.8 582.1,239.5 581.1,241.7 579.8,243.6 578.1,244.9 575.8,246.1
574.2,246.5 570.9,246.8 511.4,246.8 508.2,246.4 505.9,245.8 503.9,244.9 502,243.4 501.3,242.6 500.3,241.4
499.3,239.5 498.5,236.8 498.2,233.6 498.4,230.6 499,228 500,225.8 501.5,223.8 503.3,221.7 506.9,218.5 508.2,216.9
509.5,214.3 509.9,212.6 510.2,210 510.5,203.2 510.5,58.7 510.2,54.1 509.9,51.5 509.3,49.8 508.6,48.5 506.9,46.5
501.5,42.7 499.7,40.9 498.2,39.1 497.3,37.1 496.7,34.8 496.6,33.2 496.6,30.9 496.9,29.3 498,26.3 499.5,24 501.1,22.4
505.9,19.3 510.1,17.4 535,7.3 545.8,3 551,1.3 553.9,0.7
|
60.2,18.1 63.6,18 169.2,18 173.7,18.7 176,19.4 178.3,20.6 180.3,22 182.1,24 183.3,26 184.1,28.3 184.7,30.9
184.8,34.2 184.7,37.1 184.3,39.4 183.6,41.7 182.6,44 180.9,46.2 178.3,48.8 173.4,52.1 172.1,53.4 170.7,55.4
170.3,56.7 170,58.7 170.1,60.6 170.7,63.9 172.7,71.4 205,180.3 209.9,195.3 212.2,201.2 213.5,203.8 215.2,206.8
217.1,209.4 219.3,211.7 224.1,215.2 226.4,217.2 227.9,218.9 229.4,221.1 230.3,223.1 231.1,225.4 231.4,227.7
231.6,231 231.4,234.2 230.6,236.8 229,240.1 227.5,242.1 225.4,243.9 223.1,245.2 220.5,246.1 217.2,246.7 214,246.8
137.5,246.8 134.2,246.4 132.6,246.1 129.9,245.2 128,244.1 126,242.5 124.6,240.8 123.3,238.5 122.7,236.5 122.1,233.6
121.9,231 122.1,228.3 122.6,225.4 123.3,223.4 124,222.1 124.7,221.1 126.3,219.1 129,216.8 135.8,212.6 137,211.7
137.6,210.7 138.2,209 138.5,206.1 138.2,203.2 136.9,197.3 130.9,176 62.6,176 62.3,176.2 58.3,190.1 56.9,196.3
56.6,199.6 56.6,202.2 56.9,204.8 57.3,206.1 58,207.7 59.2,209.4 61,211.1 63.6,212.7 68.2,215.2 70.8,216.8 73.1,218.4
74.5,219.8 76,221.8 76.4,222.5 77.4,224.7 78.1,227.4 78.3,231 78.1,233.9 77.7,236.2 76.7,238.8 75.6,240.8 74,242.6
72.7,243.7 71.1,244.8 68.8,245.7 67.5,246.1 65.9,246.4 62.9,246.8 15.2,246.7 10.9,246.1 8,245.1 5.4,243.5 4.1,242.4
2.7,240.8 1.6,238.8 0.7,236.5 0.2,233.6 0,231 0.1,229.3 0.4,227 1,224.7 2.2,222.1 3.9,219.8 5.6,217.9 13.6,211.2
15.3,209.4 17.3,206.4 19.2,201.9 22.5,191.7 59.4,66.8 60.4,62.6 60.7,60 60.7,58.7 60.5,57 60.1,55.4 58.7,53.4
57.4,52.1 52.2,48.5 50.2,46.6 48.2,44 47.2,41.7 46.5,39.4 46.1,37.1 45.9,33.8 46.1,30.9 46.7,28.3 47.6,26.1 48.7,24
49.3,23.4 50.5,22.1 52.3,20.8 54.8,19.4 57,18.7
|
96.9,58.3 97.2,58.3 97.7,59.7 121.4,143 72.1,143
|
437.2,60 439.2,59.8 442.1,60.1 444.4,60.8 446.7,61.9 448.8,63.9 449.8,65.2 450.8,67.2 451.7,70.4 452.1,74
452.1,100.2 452.3,100.4 482,100.4 485,100.5 486.3,100.7 487.9,101.1 489.5,101.7 492.2,103.4 493.8,105.2 494.6,106.7
495.2,108.7 495.6,111.3 495.5,112.9 495.2,115.6 494.6,117.8 493.1,120.7 491.3,123.1 488.6,125.7 486.2,127.3
483.3,128.6 480.1,129.7 475.2,130.7 471.2,131.1 466,131.2 452.3,131.2 452.1,131.6 452.2,187.5 452.6,192.4
453.2,195.3 454.1,198.3 455.2,200.1 456.5,201.7 457.2,202.3 458.5,203.2 460.4,204.1 462.7,204.6 465.3,204.8
468,204.6 470.2,203.9 472.5,202.8 476.8,199.6 483,194 484.6,192.9 486.3,192.2 488.2,191.9 490.2,192.2 491.5,193
492.7,194.3 493.5,196.3 493.9,197.9 494.2,200.5 494.3,203.8 494,208.1 493.2,212.6 491.9,216.9 489.7,221.8 487.2,226
484.1,230.3 480.4,234.4 476.8,237.6 472.5,240.8 468,243.5 463.1,245.8 457.8,247.7 452.3,249 447.7,249.7 442.8,250
434.6,249.9 429.1,249.3 423.5,248.3 418.9,247.1 413.7,245.1 409.4,242.8 405.8,240.3 402.4,237.2 399.6,233.9
397.2,230 395,225.7 393.4,221.1 392,215.9 391,210 390.3,203.8 390.2,196.6 390.2,144 390,139.4 389.6,137.1
389.3,135.8 388.5,134.2 386.9,132.4 385.3,131.2 379.7,128.1 378.1,126.8 377.8,127 378.2,131.2 378.4,136.8
378.2,142.7 377.8,147.3 376.9,152.5 375.9,156.1 374.6,159.7 372.9,163 371.2,165.5 368.1,168.8 365.6,170.8
362.4,172.8 359.1,173.9 355.5,174.8 351.6,175 347.3,174.9 344.1,174.5 340.1,173.5 337.5,172.5 334.6,171 332.3,169.2
329.9,166.6 328.3,163.9 327,160.7 326.3,157.7 326,154.8 325.8,144 325.2,141.4 324.7,140.4 323.5,139.2 322.2,138.6
320.5,138.5 319.2,138.7 317.6,139.6 315.9,141.4 314.8,143.3 313.9,145.6 312.9,149.2 312.6,151.2 312.2,153.8
311.9,159 311.9,203.8 311.9,206.8 312.6,211 312.9,212.3 313.8,214.3 314.9,215.9 316.6,217.3 317.9,218 319.9,218.6
328.7,220.1 331.3,220.7 333.9,222 335.2,223 336.8,224.7 337.9,226.7 338.6,228.7 339.2,231.3 339.3,234.5 339,236.8
338.3,239.1 337.2,241.3 335.2,243.5 333.6,244.8 331.3,245.9 329,246.5 325.4,246.8 251.2,246.8 247.6,246.4
245.3,245.8 243.4,244.9 241.1,243 239.8,241.4 239.4,240.8 238.6,239.1 238,237.2 237.7,234.9 237.7,232.9 237.8,230.6
238.4,228.3 239.5,225.8 240.9,223.8 242.6,221.8 246.3,218.5 247.4,217.2 248.3,215.8 249.1,214 249.6,210.7
249.9,206.1 249.9,155.8 249.7,151.2 249.3,148.6 248.7,146.9 248,145.6 246.3,143.6 241,139.7 239.1,138 237.7,136.1
236.7,134.2 236.2,131.9 236,129.6 236.2,127.3 236.5,126 236.7,125 237.8,122.8 239,121.1 240.4,119.6 242.7,117.8
245.3,116.4 248.6,114.9 283.3,100.7 287.8,99.1 291.4,98.1 294.7,97.5 298,97.1 300.3,97.2 301.9,97.8 302.5,98.2
303.5,98.9 304.7,100.2 305.5,101.5 305.9,102.5 306.8,105.4 307.6,108.7 309.9,127.3 310.4,129.2 310.9,127.3
312.9,122.4 314.9,118.2 317.4,113.9 320.2,110.1 322.7,107.4 324.4,105.7 326.1,104.3 329.7,101.9 333.9,99.7
338.5,98.2 342.8,97.4 347,97.1 349.3,97.1 351.6,97.2 355.2,97.8 358.8,98.8 362.4,100.4 364,101.4 365.3,102.3
367.9,104.4 370.6,107.4 372.4,110 374.2,113.3 374.5,112.9 374.7,111.3 375.3,109.3 376.7,106.7 378.7,104.4 381,102.7
383.6,101.5 386.2,100.7 389.2,100.4 392.8,100.4 394.7,100 396.4,99.3 398.3,98 400.1,96.3 402.9,93 417.6,74
420.5,70.4 423.2,67.7 425.8,65.2 428.1,63.5 430.7,61.9 434,60.6
|
737.9,97.2 740.6,97.1 743.5,97.4 745.5,97.9 746.8,98.5 748.1,99.4 749.7,100.8 751.1,103.1 752.1,105.7 752.5,107.7
752.7,110.7 752.7,186.8 753,191.4 753.3,193.7 753.9,196.3 754.3,197.3 754.9,198.9 755.9,200.5 757.4,202.5 759.2,204
761.2,205 763.2,205.6 765.4,205.8 768.7,205.6 771.3,204.9 773.6,204 776.2,202.6 778.5,201 780.5,199.3 780.6,198.9
780.6,155.8 780.6,152.8 780.3,149.9 780,148.2 779.6,147.3 778.3,145 776.6,143.2 771.7,139.7 769.7,137.9 768.4,136.1
767.6,134.5 766.9,131.9 766.8,129.6 766.9,127 767.6,124.7 768.3,123.1 769.4,121.5 771.3,119.4 773.3,118.1
776.6,116.1 779.5,114.8 808.3,103.1 815.1,100.4 819.7,98.8 822.3,98.1 825.9,97.5 829.2,97.1 831.8,97.2 833.8,97.4
836.1,98.1 837.8,99.2 839.6,100.8 840.8,102.8 841.8,105.1 842.4,107.7 842.6,110.7 842.6,203.2 842.8,210 843.1,212.6
843.5,214.3 844.2,215.9 845,217.2 846.2,218.5 849.9,221.8 851.6,223.8 853.1,225.8 854.1,228.3 854.8,231.3
854.8,234.9 854.5,237.2 853.9,239.1 852.7,241.4 851.1,243.3 849.8,244.4 848.8,245 846.2,246.1 844.2,246.5
841.3,246.8 807,246.8 801.1,245.8 795.8,243.8 793.6,242.4 791.4,240.8 788.9,238.1 787,235.8 785.1,232.3 783.7,228.7
782.8,224.2 782.7,223.8 782.4,223.7 778.5,227.4 770.3,234.5 765.8,238 761.5,240.8 756.9,243.5 750.7,246.4
745.5,248.3 739.3,250 734.7,250.7 728.5,251 723.3,250.7 719.7,250 717.4,249.3 715.4,248.7 711.5,247 707.9,244.7
704.3,241.8 701,238.1 698.4,234.5 696.1,230.3 694.1,225.4 692.4,219.5 691.5,214.3 691.1,210.4 690.8,202.8
690.7,153.8 690.4,150.2 690.1,148.2 689.4,146.6 688.6,145.3 687.3,143.8 681.8,139.7 679.7,137.8 678.5,136.1
677.7,134.5 677.1,132.2 676.9,129.6 677,127 677.7,124.7 678.4,123.1 679.8,121.1 681.4,119.4 683.4,118.1 686.7,116.1
689.6,114.8 716.1,104 725.2,100.4 731.1,98.5 734.1,97.8
|
917.8,97.2 919.7,97.1 921.4,97.2 923.7,97.9 925,98.7 925.4,99.2 926.3,100.2 927.3,101.9 928.7,106.1 929.3,109.3
931.8,129.2 934.4,122.7 936.7,117.8 939,113.9 941.6,110.3 944.6,107.1 947.5,104.4 951.5,101.8 955.4,99.8 960,98.2
964.2,97.4 969.1,97.1 973,97.2 976.6,97.8 980.5,98.9 983.8,100.4 986.8,102.2 989.4,104.3 991.7,106.7 994,110
995.7,113.3 997.4,117.2 998.6,121.8 999.3,126 999.9,131.6 1000,136.8 999.9,140.7 999.3,148.2 998.6,151.8 997.3,156.7
996.2,159.7 994.7,162.6 992.5,165.9 989.7,168.9 987.1,171 983.8,172.8 979.9,174.2 977,174.8 973,175 968.8,174.9
964.2,174.2 961.6,173.5 959,172.5 956,170.8 954.1,169.3 952.4,167.5 951.6,166.6 949.7,163.6 948.5,160.3 947.8,157.1
947.5,152.8 947.5,146.3 947.3,143.7 946.9,141.7 946,140.1 945.2,139.3 943.9,138.7 942.3,138.4 940.7,138.7 939,139.7
938,140.7 936.4,143.3 935.3,146 934.7,148.6 934,152.2 933.7,155.8 933.5,163 933.5,203.2 933.6,206.8 934,210
934.4,212 935.4,214.3 936.4,215.8 938.1,217.2 939.4,218 941.6,218.6 950.1,220 952.8,220.7 955.1,221.7 956,222.4
958.4,224.7 959.5,226.7 960.4,229 960.7,230.6 960.9,233.6 960.7,236.2 960.1,238.8 959,241 957.4,243 955.4,244.8
953.1,245.8 950.8,246.4 946.9,246.8 873,246.8 869.4,246.5 867.1,245.8 864.8,244.8 862.9,243.2 861.4,241.4
860.2,239.1 859.5,236.5 859.3,233.6 859.5,230.3 860.1,228 861.1,225.7 862.5,223.8 864.2,221.9 867.8,218.7
869.1,217.2 869.8,215.9 870.6,214.3 871.1,211.7 871.5,206.1 871.5,152.8 870.8,148.2 870.2,146.6 869.4,145.3
867.4,143.2 862.6,139.7 860.5,137.8 859.3,136.1 858.4,134.2 857.8,131.9 857.7,129.6 857.8,127.3 858.3,125.4
859.2,123.1 860.6,121.1 862.2,119.5 864.2,118 867.4,116.2 870.4,114.8 904.7,100.8 911.9,98.4 914.5,97.8
|
"""


def yazi() -> List[List[Nokta]]:
    """"Arthur"un çokgenleri, mürekkep kutusu (0, 0) ile (1, ``YAZI_ORAN``) arasında."""
    return [[(float(x) / 1000, float(y) / 1000) for x, y in (n.split(",") for n in parca.split())]
            for parca in _YAZI.split("|") if parca.strip()]


# --------------------------------------------------------------------------- #
# Şekiller (y aşağı)                                                           #
# --------------------------------------------------------------------------- #

def squircle(pay: float = 0.0, n: float = 5.0, adim: int = 160) -> List[Nokta]:
    """Süperelips |x|^n + |y|^n = 1 (birim kare): macOS ve Windows 11 simgelerindeki sürekli eğrili kare."""
    yari = 0.5 - pay
    noktalar = []
    for i in range(adim):
        a = 2 * math.pi * i / adim
        c, s = math.cos(a), math.sin(a)
        x = math.copysign(abs(c) ** (2 / n), c)
        y = math.copysign(abs(s) ** (2 / n), s)
        noktalar.append((0.5 + yari * x, 0.5 + yari * y))
    return noktalar


def kutu(x0: float, y0: float, en: float, boy: float, kose: float, adim: int = 160) -> List[Nokta]:
    """Aynı köşe eğrisiyle istenen ölçüde kutu: köşeler ``kose`` (kısa kenar uzunluğunda bir karenin köşesi
    ``kose = kısa kenar``) ölçeğinde çizilir, aradaki düz kenarlar uzar."""
    sonuc = []
    for u, v in squircle(0.0, adim=adim):
        sonuc.append((x0 + (u * kose if u <= 0.5 else en - (1 - u) * kose),
                      y0 + (v * kose if v <= 0.5 else boy - (1 - v) * kose)))
    return sonuc


def daire(cx: float, cy: float, r: float, adim: int = 256) -> List[Nokta]:
    return [(cx + r * math.cos(2 * math.pi * i / adim), cy + r * math.sin(2 * math.pi * i / adim)) for i in range(adim)]


def _yonlu(cokgen: Sequence[Nokta]) -> List[Nokta]:
    """Saat yönünde (y aşağıyken pozitif alan): sarım kuralında bütün çokgenler aynı yönde olmalı."""
    alan = sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(cokgen, list(cokgen[1:]) + [cokgen[0]]))
    return list(cokgen) if alan > 0 else list(reversed(cokgen))


def _cizgiler(kisa: float, en_az: float) -> Tuple[float, float]:
    """Lacivert ve altın çizginin kalınlığı; ``en_az`` piksel çizimde 1, vektörde 0."""
    return max(CIZGI_LACIVERT * kisa, en_az), max(CIZGI_ALTIN * kisa, en_az)


def logo_katmanlari(x0: float, y0: float, en: float, boy: float, bicim: str = "kare",
                    en_az: float = 0.0, yazi_orani: Optional[float] = None) -> List[Tuple[Renk, List[List[Nokta]], str]]:
    """Logonun katmanları (renk, çokgenler, dolgu kuralı), alttan üste. ``bicim``: kare, yatay ya da halka."""
    kisa = min(en, boy)
    a, b = _cizgiler(kisa, en_az)
    if bicim == "halka":
        cx, cy, r = x0 + en / 2, y0 + boy / 2, kisa / 2
        adim = max(96, min(512, int(kisa * 1.5)))
        cerceve = [daire(cx, cy, r, adim), daire(cx, cy, r - a, adim), daire(cx, cy, r - a - b, adim)]
    else:
        olcek = kisa * (1.0 if bicim == "kare" else YATAY_KOSE)

        def ic(d: float) -> List[Nokta]:
            return kutu(x0 + d, y0 + d, en - 2 * d, boy - 2 * d, max(olcek - d * 10 / 3, 0.05 * kisa))
        cerceve = [ic(0.0), ic(a), ic(a + b)]
    if yazi_orani is None:
        yazi_orani = YAZI_KARE if bicim == "kare" else YAZI_GENIS
    g = en * yazi_orani
    sx, sy = x0 + (en - g) / 2, y0 + (boy - YAZI_ORAN * g) / 2
    harfler = [[(sx + x * g, sy + y * g) for x, y in c] for c in yazi()]
    return [(LACIVERT, [cerceve[0]], "sarim"), (ALTIN, [cerceve[1]], "sarim"), (BEYAZ, [cerceve[2]], "sarim"),
            (LACIVERT, harfler, "cift_tek")]


# --------------------------------------------------------------------------- #
# Çizici                                                                       #
# --------------------------------------------------------------------------- #

def kapsama_px(cokgenler: Sequence[Sequence[Nokta]], en: int, boy: int, kural: str = "sarim") -> List[float]:
    """Çokgenlerin (piksel koordinatı) piksel başına kapsaması (0..1). ``kural``: "sarim" (sıfır olmayan sarım;
    birleşim) ya da "cift_tek" (tek çift; harflerin içindeki boşluklar)."""
    satirlar: List[list] = [[] for _ in range(boy)]
    for c in cokgenler:
        c = _yonlu(c) if kural == "sarim" else list(c)
        for (x1, y1), (x2, y2) in zip(c, c[1:] + c[:1]):
            if y1 == y2:
                continue
            for py in range(max(0, int(math.floor(min(y1, y2)))), min(boy, int(math.ceil(max(y1, y2))))):
                satirlar[py].append((x1, y1, x2, y2))
    sonuc = [0.0] * (en * boy)
    pay = 1.0 / ALT
    for py in range(boy):
        kenarlar = satirlar[py]
        if not kenarlar:
            continue
        satir = [0.0] * en
        for alt in range(ALT):
            y = py + (alt + 0.5) * pay
            kesisim = []
            for x1, y1, x2, y2 in kenarlar:
                if (y1 <= y < y2) or (y2 <= y < y1):
                    kesisim.append((x1 + (y - y1) * (x2 - x1) / (y2 - y1), 1 if y2 > y1 else -1))
            if not kesisim:
                continue
            kesisim.sort()
            if kural == "cift_tek":
                for i in range(0, len(kesisim) - 1, 2):
                    _aralik(satir, kesisim[i][0], kesisim[i + 1][0], pay, en)
                continue
            sarim, bas = 0, 0.0
            for x, yon in kesisim:
                onceki = sarim
                sarim += yon
                if onceki == 0 and sarim != 0:
                    bas = x
                elif onceki != 0 and sarim == 0:
                    _aralik(satir, bas, x, pay, en)
        sonuc[py * en:(py + 1) * en] = satir
    return sonuc


def kapsama(cokgenler: Sequence[Sequence[Nokta]], en: int, boy: int) -> List[float]:
    """Birim kare koordinatındaki çokgenlerin birleşiminin kapsaması (sıfır olmayan sarım)."""
    return kapsama_px([[(x * en, y * boy) for x, y in c] for c in cokgenler], en, boy)


def _aralik(satir: List[float], x0: float, x1: float, agirlik: float, en: int) -> None:
    x0, x1 = max(0.0, x0), min(float(en), x1)
    if x1 <= x0:
        return
    i0, i1 = int(x0), int(x1)
    if i0 == i1:
        satir[i0] += (x1 - x0) * agirlik
        return
    satir[i0] += (i0 + 1 - x0) * agirlik
    for i in range(i0 + 1, i1):
        satir[i] += agirlik
    if i1 < en:
        satir[i1] += (x1 - i1) * agirlik


def _karistir(a: Renk, b: Renk, t: float) -> Renk:
    t = min(1.0, max(0.0, t))
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))  # type: ignore[return-value]


class Tuval:
    """RGBA tuval (ön çarpımsız); katmanlar üst üste 'kaynak üstte' kuralıyla eklenir."""

    def __init__(self, en: int, boy: int) -> None:
        self.en, self.boy = en, boy
        self.p = [[0.0, 0.0, 0.0, 0.0] for _ in range(en * boy)]

    def _ekle(self, k: List[float], renk_satiri, saydamlik: float) -> None:
        for py in range(self.boy):
            r, g, b = renk_satiri(py)
            for px in range(self.en):
                a = min(1.0, k[py * self.en + px]) * saydamlik
                if a <= 0:
                    continue
                h = self.p[py * self.en + px]
                if a >= 1.0:
                    h[0], h[1], h[2], h[3] = r, g, b, 1.0
                    continue
                kalan = h[3] * (1 - a)
                yeni = a + kalan
                h[0] = (r * a + h[0] * kalan) / yeni
                h[1] = (g * a + h[1] * kalan) / yeni
                h[2] = (b * a + h[2] * kalan) / yeni
                h[3] = yeni

    def doldur(self, cokgenler_px: Sequence[Sequence[Nokta]], renk: Renk, kural: str = "sarim",
               saydamlik: float = 1.0) -> None:
        """Piksel koordinatındaki çokgenleri tek renkle doldurur."""
        self._ekle(kapsama_px(cokgenler_px, self.en, self.boy, kural), lambda py: renk, saydamlik)

    def boya(self, cokgenler: Sequence[Sequence[Nokta]], renk_ust: Renk, renk_alt: Renk,
             y_ust: float = 0.0, y_alt: float = 1.0, saydamlik: float = 1.0) -> None:
        """Birim kare koordinatındaki çokgen birleşimini dikey degradeyle (y_ust → y_alt) boyar."""
        def renk(py: int) -> Renk:
            return _karistir(renk_ust, renk_alt, ((py + 0.5) / self.boy - y_ust) / max(1e-9, y_alt - y_ust))
        self._ekle(kapsama(cokgenler, self.en, self.boy), renk, saydamlik)

    def logo(self, x0: float, y0: float, en: float, boy: float, bicim: str = "kare",
             yazi_orani: Optional[float] = None) -> None:
        for renk, cokgenler, kural in logo_katmanlari(x0, y0, en, boy, bicim, 1.0, yazi_orani):
            self.doldur(cokgenler, renk, kural)

    def rgba(self) -> bytes:
        cikti = bytearray()
        for py in range(self.boy):
            cikti.append(0)                                   # PNG satır süzgeci: yok
            for px in range(self.en):
                r, g, b, a = self.p[py * self.en + px]
                cikti += bytes((int(round(r)), int(round(g)), int(round(b)), int(round(a * 255))))
        return bytes(cikti)

    def png(self) -> bytes:
        def parca(tur: bytes, veri: bytes) -> bytes:
            return struct.pack(">I", len(veri)) + tur + veri + struct.pack(">I", zlib.crc32(tur + veri) & 0xFFFFFFFF)
        return (b"\x89PNG\r\n\x1a\n" + parca(b"IHDR", struct.pack(">IIBBBBB", self.en, self.boy, 8, 6, 0, 0, 0))
                + parca(b"IDAT", zlib.compress(self.rgba(), 9)) + parca(b"IEND", b""))


# --------------------------------------------------------------------------- #
# Simge, sihirbaz görselleri, arma                                             #
# --------------------------------------------------------------------------- #

def simge_tuvali(boyut: int, pay: Optional[float] = None) -> Tuval:
    """Kare simge, ``boyut`` piksel. 32 px ve altında kenar payı yok, çizgiler en az bir piksel; 24 px ve altında
    yazı biraz küçülür ki çerçeveye değmesin."""
    if pay is None:
        pay = 0.0 if boyut <= 32 else 0.035
    t = Tuval(boyut, boyut)
    x0 = pay * boyut
    t.logo(x0, x0, boyut - 2 * x0, boyut - 2 * x0, "kare", 0.64 if boyut <= 24 else None)
    return t


def simge_png(boyut: int, pay: Optional[float] = None) -> bytes:
    return simge_tuvali(boyut, pay).png()


def yatay_png(en: int) -> bytes:
    """Yatay logo, ``en`` piksel genişlik (boy = en / 2,9), arka plansız."""
    boy = int(round(en / YATAY_ORAN))
    t = Tuval(en, boy)
    t.logo(0, 0, en, boy, "yatay")
    return t.png()


def halka_png(boyut: int) -> bytes:
    """Profil resmi: daireye oturan halka, ``boyut`` piksel, arka plansız."""
    t = Tuval(boyut, boyut)
    t.logo(0, 0, boyut, boyut, "halka")
    return t.png()


def ico_yaz(yol: Path, boyutlar: Sequence[int] = (16, 24, 32, 48, 64, 128, 256)) -> Path:
    """PNG gövdeli ICO (Windows Vista'dan beri her boyutta desteklenir)."""
    goruntuler = [simge_png(b) for b in boyutlar]
    bas = struct.pack("<HHH", 0, 1, len(boyutlar))
    sira = 6 + 16 * len(boyutlar)
    dizin = b""
    for b, veri in zip(boyutlar, goruntuler):
        dizin += struct.pack("<BBBBHHII", b % 256, b % 256, 0, 0, 1, 32, len(veri), sira)
        sira += len(veri)
    Path(yol).write_bytes(bas + dizin + b"".join(goruntuler))
    return Path(yol)


def sihirbaz_tuvali(en: int = 328, boy: int = 624) -> Tuval:
    """Kurulum sihirbazının sol görseli (Inno 164x312'nin iki katı): lacivert degrade, yumuşak iki daire, ortada
    kare logo, altında ince altın çizgi. Başka yazı yok: ürün adı sihirbazın kendi metninde."""
    t = Tuval(en, boy)
    t.boya([[(0, 0), (1, 0), (1, 1), (0, 1)]], (0x13, 0x27, 0x52), (0x05, 0x0C, 0x20))
    oran = boy / en

    def daire_birim(cx: float, cy: float, r: float) -> List[Nokta]:
        # r genişliğe göre; dikey ölçek tuvalin oranıyla düzeltilir (daire yuvarlak kalsın).
        return [(cx + r * math.cos(2 * math.pi * i / 96), cy + r / oran * math.sin(2 * math.pi * i / 96))
                for i in range(96)]

    t.boya([daire_birim(0.95, 0.80, 0.62)], (0x1C, 0x36, 0x6E), (0x0A, 0x17, 0x36), 0.5, 1.0, saydamlik=0.35)
    t.boya([daire_birim(0.05, 0.10, 0.45)], (0x1E, 0x3B, 0x78), (0x10, 0x22, 0x4A), 0.0, 0.3, saydamlik=0.25)
    kenar = 0.62 * en
    x0, y0 = (en - kenar) / 2, 0.30 * boy - kenar / 2
    t.logo(x0, y0, kenar, kenar, "kare")
    cy = (y0 + kenar) / boy + 0.06
    t.boya([[(0.36, cy), (0.64, cy), (0.64, cy + 0.004), (0.36, cy + 0.004)]], ALTIN, ALTIN, saydamlik=0.9)
    return t


def _yol(c: Sequence[Nokta], ondalik: int) -> str:
    f = "%%.%df %%.%df" % (ondalik, ondalik)
    return "M" + "L".join(f % (x, y) for x, y in c) + "Z"


def _svg(en: float, boy: float, bicim: str, sinif: str, etiket: str, ondalik: int = 2) -> str:
    parcalar = []
    for renk, cokgenler, kural in logo_katmanlari(0, 0, en, boy, bicim):
        dolgu = ' fill-rule="evenodd"' if kural == "cift_tek" else ""
        parcalar.append(f'<path fill="{_hex(renk)}"{dolgu} d="{"".join(_yol(c, ondalik) for c in cokgenler)}"/>')
    sinif_ozelligi = f' class="{sinif}"' if sinif else ""
    return (f'<svg{sinif_ozelligi} viewBox="0 0 {en:g} {boy:g}" role="img" aria-label="{etiket}">'
            + "".join(parcalar) + "</svg>")


def arma_svg() -> str:
    """Masadaki arma (istemci/arayuz/ortak/tasarim/arma.svg): kare logo, 100 birimlik kutu."""
    return _svg(100, 100, "kare", "arma arthur", "ArthurLegal arması", 1)


def kare_svg() -> str:
    return _svg(100, 100, "kare", "", "Arthur")


def yatay_svg() -> str:
    return _svg(290, 100, "yatay", "", "Arthur")


def halka_svg() -> str:
    return _svg(100, 100, "halka", "", "Arthur")


if __name__ == "__main__":
    hedef = Path(__file__).resolve().parent / "simge-onizleme.png"
    hedef.write_bytes(simge_png(int(sys.argv[1]) if len(sys.argv) > 1 else 512))
    print(hedef)

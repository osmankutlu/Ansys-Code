# -*- coding: utf-8 -*-
# =====================================================================
#  SC03 CONVERTER 27   (Ansys Mechanical, IronPython 2.7)
#  DOMAIN TEST 29: Pencere / gorev cubugu ikonu exe'nin icine gomulu sc03.ico'dan alinir (once bu, olmazsa exe ikonu).
#  DOMAIN TEST 28: 3D'de elemanin TUM node'lari (orta node'lar dahil, 20'ye kadar) domain'e dahil; Hide domain artik tum nokta bulutunu gizler (ikinci derece elemanlarda orta node'lar kaliyordu).
#  DOMAIN TEST 27: 3D'de Hide domain / component, ortak arayuz node'lari dahil domain'in TUM node'larini gizler (onceden ortak node'lar kaliyordu).
#  DOMAIN TEST 26: Domain ozelligi 3D modelde de calisir: eleman kayitlari .mesh'ten okunur (eleman basina ilk 8 node, domain 2D ile ayni sutundan), Domain paneli, ekrandan
#      domain / component secimi, domain renkleri (node renkleri), sari vurgu, Add to list / Show listed, Hide / Hide others node tabanli. 3D icin .prt de Open'dan verilir.
#  DOMAIN TEST 23: Domain dugmesi panel aciksa renkli (basili); listeye eklenen domain / component yuzu 'Show listed' ile YESIL gosterilir (node'larla birlikte).
#  DOMAIN TEST 22: zoom: olcekli cizim GDI+ yerine KENDI C# kodumuzla (Fx.Warp): Windows'ta olcekli DrawImage 140-300 ms suruyordu (olcum kaydi); kare C#'ta\n#      olusturulup 1:1 basilir. Resim piksel dizileri is basina ayri + havuz.\n#  DOMAIN TEST 21: zoom daha akici: bitmap'ler GDI+ yerel bicimi (PArgb) + havuz (her karede yeni bitmap / GC yok), 1:1'e yakin cizimde en yakin komsu,
#      cizim is parcacigi dusuk oncelikli. Ctrl+Shift+Z: zoom olcum kaydi ac/kapat (kapatinca %TEMP%\SC03_zoom_log.txt).
#  DOMAIN TEST 20: program adi 'SC03-Ansys Converter'; paket uzantisi .sc03 (eski .sc3 paketleri de acilir); zoom: zamana bagli animasyon (2D + 3D),
#      hedef gorunum onceden cizilir (bulanik -> net sicrama yok), onceki resim arkada kalir, opak cizim (SourceCopy).
#  DOMAIN TEST 19: donusum TEK GECISTE (kaynak metin bir kez okunur, tarama yok), tum islemci cekirdekleri, hizli sikistirma; blok basina otomatik hassasiyet
#      (float32 birebir tutuyorsa float32, degilse double; paket surumu 2, eski .sc03 dosyalari acilir). Zoom / kaydirma sirasinda yari cozunurluklu onizleme
#      (2D ve 3D) ve daha sik kare yenileme.
#  DOMAIN TEST 18: giris ekraninda 'Convert to .sc03 first' (varsayilan acik): dosyalar secilince once .sc03 paketine cevrilir (temp / disp yanina, ayni adla),
#      sonra program o paketi acar; ayni dosyalar tekrar secilirse paket yeniden kullanilir (kaynak dosya imzasi ayni ise) ve aninda acilir.
#      Hane sayisi otomatik olculur (<= 6: Compact, degilse Full); kayit dogrulanir, uyusmazlik varsa otomatik Full ile yeniden yazilir.
#  DOMAIN TEST 17: '.sc03' paketi: yuklenen veri tek dosyada kaydedilir (Save .sc03, sag panel) ve giris ekranindaki 'Open .sc03' ile .temp / .disp tekrar
#      taranmadan acilir. Paket: mesh + prt (deflate) + temp / disp (node numaralari bir kez, degerler float32 veya double, blok blok deflate; rastgele erisim).
#      Kayit sirasinda kaynaktaki anlamli hane sayisi olculur; <= 6 hane ise Compact (float32, kayipsiz), degilse Full (double). Kayittan sonra ornek bloklar dogrulanir.
#  DOMAIN TEST 24: program dogrudan ana pencereyle acilir (giris penceresi yok); sol ustte 'Open' dugmesi (Ctrl+O) ana pencereyle ayni koyu temada dosya
#      penceresini acar (ayni adli .temp / .disp / .prt otomatik dolar); veri yokken gorunumde yonlendirme yazisi.
#  DOMAIN TEST 25: sag paneldeki 'Save as .sc03' dugmesi kaldirildi (Open ile ham dosya acilinca .sc03 zaten otomatik kaydedilir).
#  27: 'Open files' dugmesi kalktirildi (yeni dosya icin program yeniden calistirilir); Max / Min = gizlenmemis TUM node'larin max / min'i (zoom'dan
#      bagimsiz, renk skalasiyla ayni); 2D eksenler yer degistirdi: X = radyal (dikey), Y = eksenel (yatay) - eksen takimi, tablo, Export koordinatlari
#      ve Disp UX / UY (UX = dosyadaki UY, UY = dosyadaki UX) buna gore.
#  26: Export'ta MeshVal secenegi kaldirildi; Export boyunca (secim toplama, okuma, satirlar, yazma) ilerleme penceresi (2D ve 3D); Max / Min etiketi
#      Mechanical gibi (isaretli nokta + cizgi + renkli etiket, daire yok) ve ekrandaki max / min her cizimde guncel gorunumle hesaplanir (kaymaz).
#  25: hizli motor (C#) 2D'ye de uygulandi (eleman cizimi, gizleme, secim, tiklama); 3D / 2D secim bayraklari motorda: kutu secimi, Select all,
#      Add to list, Clear milyonlarca node'da bile anlik (Python kumeleri yok).
#  24: 3D icin HIZLI MOTOR (C#, calisirken derlenir): node okuma, izdusum + z-tamponlu cizim, kutu / tiklama secimi ve gizleme derlenmis kodda;
#      milyonlarca node'da her karede TUM node'lar cizilir (seyreltme yok), dondurme / zoom akici. Derlenemezse onceki Python yolu kullanilir.
#  23: 3D secimi (tiklama, kutu, select all) cizimden BAGIMSIZ: her seferinde tum node'lar guncel gorunumle projekte edilir (onizleme / eski cizim
#      sonucu kullanilmaz). Cizim hizlandi (ayni pikseldeki ayni renkli node'lar tek cizilir); ekranin ustunde 'ekrandaki / toplam node' sayaci.
#  22: 3D'de mesh'teki TUM node'lar (gizlenmeyenler) her zaman ekranda cizilir ve secilebilir: z-tampon / hucre secimi yok; Select all, kutu secim ve
#      tiklama bagimsiz olarak butun node'lar uzerinde calisir (zoom / aci degisince secilebilen node sayisi degismez).
#  21: koordinat satirlarinda bosluksuz yazilmis sayilar (Fortran E16.9: negatif sayi onceki alana yapisir) artik okunur (3D'de node'lar eksik kaliyordu);
#      okunamayan node kaydi olursa uyari verilir.
#  20: 3D'de Unselect yok, yerine 'Hide' (secili node'lari gizler); 3D acilinca bilgi penceresi cikmaz.
#  19: 2D + 3D tek kod. Z koordinati olan mesh = 3D (node bulutu: elemanlar okunmaz, z-tampon, hizli onizleme); 2D eskisi gibi.
#      Soldaki serit tek ekrana sigar (3D'de); Iso / +-X / +-Y / +-Z gorunumleri; Rotate: aci kutusu (varsayilan 5) + eksen secimi
#      (3D: X Y Z, 2D: X Y); Select all 3D'de ekranda cizilenleri secer; Export / Start pencerelerinin Close / Cancel dugmeleri kapatir.
#
#  - .mesh ve .temp dosyalarini okur (2D: X = radial, Y = eksenel)
#  - Modeli mesh + sicaklik renk skalasi (contour) ile gosterir
#  - Node secimi: tikla = sec/birak | Shift+surukle = kutu secim
#  - Saniye (TIME) secimi: combobox
#  - Secilen node'lari TEXT olarak verir:  TIME NODE X Y TEMP
#    (istenirse tum time'lar icin, istenirse mesh dosyasindaki 3. bolum degeri de ekli)
#
#  Mouse : tekerlek = zoom (imlec uzerinde) | orta tus / sol surukle = pan
#          tikla = node sec/birak | Shift+surukle (veya 'Box select mode') = kutu secim
#          Sag tus basili tut + surukle = kutu secim (her zaman)
#          Undo butonu / Ctrl+Z = son secimi geri al
#  3D TEST 1: Z koordinati olan mesh = 3D. 3D modelde dis yuzey (yuzler) orthografik izdusumle cizilir; dondurme / kaydirma / zoom,
#       node secimi, hide, probe, max/min, contour, export (Z_Loc, UZ) calisir. 2D modeller eskisi gibi acilir.
#  v18: cizim hatti ESKI haline (v15: mip genel gorunum + gorunum onbellegi, arka planda cizim, yeni resim hazir olana kadar eski resim
#       olceklenip gosterilir) geri alindi; tile piramidi kaldirildi. Arayuz / secim / Fit / bos yere tiklama ayni.
#  v17: Fit = ekranda kalan (gizlenmemis) elemanlari sigdirir; zoom sirasinda gizlenmis / olmayan yerlerin eski tile'lari artik gosterilmez
#       (gizleme sonrasi eski tile'lar gecersiz, cok kaba tile buyutulmez); bos yere tiklama gecici (sari) secimi iptal eder, 'Cancel picks' kalkti
#  v16: TILE PIRAMIDI cizim: model bir kez 512 px'lik parcalar (tile) halinde, yakinlik seviyelerine gore cizilir ve onbellekte tutulur;
#       zoom / pan sirasinda hazir tile'lar gosterilir, sadece eksik tile'lar arka planda cizilir (bastan cizim yok);
#       listeye eklenen / Hide others'ta kullanilan node'larin ekran isareti kalkar ('Show listed' ile acilabilir); 'Cancel picks' (eski Discard picks)
#  v15: secim iki asamali (node'a tikla = SARI gecici isaret, 'Add to list' = listeye ekle + YESIL isaret); renk cubugunda +/- ve Auto kalkti,
#       her yeni time / gizleme sonrasi renk skalasi otomatik; 'Rendering' yazisi kalkti; Hide others / Show all hizlandirildi
#       (renkler arka planda cizim sirasinda hesaplanir, toplu gizleme); sag panel genisligi surukleyerek ayarlanir
#  v14: ONERI 3 yerlesimi (koyu tema, sol arac seridi, ustte Field/Unit/Time, sagda secili node tablosu); Show all; secili node ID yazisi yok;
#       Unit: temp C/K, disp mm/m (son secim hatirlanir); sadece SAG TUS ile kutu secim; bilgi yazilari kalkti; eksen takimi arka karesiz;
#       ekranda gorunen node'larda MAX / MIN etiketi (Max/Min dugmesiyle acilir-kapanir); renk cubugunda sabit Min / Max + renk skalasi +/- ve Auto
#  v13: Hide others (secili node'lara dokunmayan elemanlari gizler); renk olcegi gorunen (gizlenmemis) node'lara gore
#       her gizleme degisiminde yenilenir; renk cubugu etiketleri kendi penceresine sigdirildi; baslik SC03 CONVERTER
#  v12: Mesh lines / Nodes dugmeleri varsayilan KAPALI (Node IDs kaldirildi: Nodes = node noktalari); donmus gorunumde de hizli mip;
#       renk cubugu bir kez cizilip onbellekte tutulur; hareket sirasinda buyuk secim isaretleri atlanir
#  v11: model gorunumu ESKI haline dondu (X yatay, Y dikey yukari); sadece eksen takimi X yukari (kirmizi) / Y saga (yesil);
#       Hide elements / Mesh lines / Node IDs dugme oldu, Box select kutusu kalkti, Rotate (Z ekseni, 90 derece) eklendi
#  v10: pencereler MODELESS (Ansys kullanilabilir kalir); agir cizimler arka plan thread'inde + animasyonlu zoom;
#       eksen takimi: X yukari (kirmizi), Y saga (yesil); gorunum X yukari / Y saga
#  v9: Export: tek time listesi (Shift / Ctrl ile coklu secim), Temp / Disp kutulari (varsayilan bos), kayit adi bir kez
#      sorulur (_temp / _disp eklenir), bitince 'Export completed' mesaji
#  v8: koordinat ekseni (sol alt: X radial, Y eksenel); Unselect modu; export penceresinde sadece var olan dosyaya ait secenekler aktif;
#      sag alttaki durum yazisi kaldirildi
#  v7: Export ayri pencere (agac -> liste, temp ve disp ayri dosya, UX/UY/USUM secimi, mm/m); Probe;
#      yatay renk cubugu (ekranin altinda); secili node listesi ListView (basliklar hizali); Fixed scale kaldirildi
#  v6: yeni sag panel duzeni (gruplar alt alta, secili node listesi en altta); tek yerden Field + Time secimi;
#      Undo (secim + gizleme) ve Unhide all yan yana; export basliklari T_<time> / D_<time>
#  v28: Secim hatasi: listede olup gorunmeyen node'lar kutu / tiklama secimini engelliyordu (duzeltildi); ardisik secimlerde liste kutusu yeniden kurulmaz,
#       buyuk modellerde geri alma yigini sinirli; 'Hide el.' -> 'Hide element'; yeni 'Hide node' (2D: secili node'lari kullanan elemanlari gizler)
#  v29: Hide node sadece ekrandaki secili (sari) node'lari gizler; soldan Unselect / Clear kalkti, sag uste Discard (listeden cikar) ve Clear all eklendi;
#       gorev cubugunda pencere dugmesi (APPWINDOW) her zaman gorunsun
#  v30: Discard / Clear all Show listed altinda; sag panel en az 400 px (yazilar ust uste binmez); 'fast engine' yazisi kalkti (sadece hata varsa gorunur);
#       kullanilmayan kod temizlendi; giris penceresi hizli acilir (ana pencere ilk dosya secilince kurulur, C# motoru arka planda derlenir)
#  v31: Hide element mesh cizgilerini otomatik acar; pencereler Ansys'e bagli degil (Mechanical gorev cubugundan one gelir); Probe'da X / Y (3D'de Z) koordinati
#  v32: Probe: 'X = ..  Y = ..' ve sicaklikta derece isareti (?C)
#  v34: hizli acilis: giris penceresi hemen gelir, asil kod arka planda derlenir (paketli dosya; okunabilir kaynak *_source.py)
#  v35: Export: 'Time shift (s)' kutusu - dosyadaki time etiketlerini (T_45 -> T_48) otelemeler; degerler orijinal time'dan okunur
#  v36: Ana pencerede 'Time shift' (Time kutusu ve baslik kaydirilmis time'i gosterir, veri orijinal time'dan); Export penceresi bu degerle acilir; Export'taki ipucu metni sigdirildi
#  v37: Export listeleri (sol / sag) Time shift varsa kaydirilmis time'lari gosterir (ok isareti / cift gosterim kalkti)
#  v38: Export: time filtresi - Excel'den yapistirilan time'lar sadece eslesenleri sol listede gosterir (yaklasik eslesme turuncu uyari, eslesmeyenler kirmizi rapor); '>>' filtreliyken sadece gorunenleri ekler
#  v39: Export: pencere genisledi; eslesmeyen / sayi olmayan degerler sol listede kirmizi satir; filtre sadece 'Filter'a basilinca (o anki shift'e gore) eslestirilir, sonradan shift degisince yeniden filtrelenmez
#  v40: Export: filtre alani tik kutusuyla acilir (pencere asagi buyur, 20 satirlik alan); eslesmeyen degerler sol listenin en ustunde kirmizi; raporda NOT FOUND once
#  v41: Filtre raporu: ayni time'a dusen degerler de 'not matched' (kirmizi) sayilir; ikinci satirda eslesmeyen sayisi; tam eslesen time'lar siyah listelenir
#  v42: Dosyalar okununca ana pencere one gelir; Export: kirmizi satirlar sol listeden kalkti, rapor tek siralama (exact yesil / approximate turuncu / not matched kirmizi kendi saniyesinde), dort alanda da time sayaclari
#  DOMAIN TEST 16: .temp / .disp okunurken yuzde gosterilir (C# tarama ilerlemesi), yukleme ekraninda 'C#' yazmaz.
#  DOMAIN TEST 15: renk skalasi genisledi (mavi, mor, pembe, kahverengi, krem, ...) ve komsu domain / component'ler birbirine en farkli renkleri alir.
#  DOMAIN TEST 14: AYRI yontem - dosya okuma tamamen C#'ta, Python yedegi YOK (derlenemezse / hata olursa okuma hata penceresi verir):
#      .mesh / .mesh 3D (SC3.Cloud / SC3.Mesh2D, zaten C#), .temp / .disp (SC3F.FieldFile: tarama + blok ayristirma), domain taramasi (SC3D.DomHelp).
#  DOMAIN TEST 13: Domain panelinde 'Select these nodes' / 'Show only these' / renk satiri yok: Domain / Component dugmesi ekrani direkt renklendirir; sol seritteki Hide ve Hide others
#      secili domain / component icin node secmeden calisir; 'Add to list' domain / component'in node'larini listeye alir.
#  DOMAIN TEST 11: tiklama modu dugmeleri Node / Domain / Component; renk skalasi genis ve mat, sari yok (sari yalniz secim vurgusu).
#  DOMAIN TEST 9: Domain penceresi ana pencereye entegre: sag tarafa yapisik panel (Domain dugmesi acar / kapatir); ekrana tiklayinca domain'in / component'in TUMU secilir
#      ('Click on the screen selects': Node / Whole domain / Whole component, Ctrl+tik: ekle / cikar); fare altindaki domain adi panelde gorunur.
#  DOMAIN TEST 8: .mesh'ten eleman -> domain okuma C#'ta (cok daha hizli), okuma bitince bilgi penceresi yok (ozet alt satir ipucunda; sadece sorun varsa uyari);
#      Domain penceresi: kaynak dugmeleri (secili node'lar / tum domain'ler / tum component'ler, listeden dogrudan secim, renk kutulu), ekranda domain / component
#      renklendirme (komsular farkli renk; motorda eleman basina sabit renk: EVal), pencere kapaninca renkler kapanir.
#  DOMAIN TEST 7: node / domain islemleri C#'a tasindi (ayri derlenen DomHelp: secili node -> domain sayimi, body'nin node'larini secme / sayma, 'Show only' eleman listesi,
#      domain komsulugu); Python'da yuz binlerce node uzerinde dongu / kume birlestirme yok -> mod degistirme / secim aninda. C# derlenmezse eski Python yolu.
#  DOMAIN TEST 6: takilma giderildi (ekrandaki secim degisince Domain penceresi bekleyip bir kez guncellenir, cok domain'de liste sinirli, body node'lari ve
#      'Show only' eleman listesi onbellekte); Domain dugmesi node secilmeden de acilir.
#  DOMAIN TEST 5: Domain penceresi buyudu; mod dugmeleri yan yana (cok satirli yazi), baslik 'Domains to include', dugmeler 'Select these nodes' / 'Show only these domains'.
#  DOMAIN TEST 4: DOMNAMES dosyasi kaldirildi (sadece .prt); Domain penceresinde 'Advanced' kalkti; ustte body secim dugmeleri, altta domain listesi ve sonuc.
#  DOMAIN TEST 3: Domain penceresi ana pencerenin 'owner'i olarak acilir (arkada kalmaz); birden cok yerden secilen node'larin tum domain'leri / component'leri birlikte secili gelir.
#  DOMAIN TEST 2: Domain penceresi one gelir (gorev cubugunda da gorunur), sadelesti (1-2-3 adim), ekranda secim degisince kendiliginden guncellenir,
#      'Domain number is read from' (eski 'Domain field in .mesh') varsayilan gizli, 'Advanced...' ile acilir.
#  DOMAIN TEST 1 (v42 + domain ozelligi, AYRI TEST DOSYASI): giris ekraninda iki yeni dosya: .prt (DOMAINS tablosu: domain / component / malzeme / isim) ve
#      DOMNAMES (ASCII kodlu isim dosyasi). Mesh'teki her elemanin domain numarasi eleman kaydinin basligindan okunur (sutun otomatik bulunur, elle de secilebilir).
#      Sol seritte 'Domain': secili (sari) node'larin domain'i -> baglantili domain'ler (ortak node) -> body'nin node'larini sec / sadece o body'yi goster.
#      Sadece 2D. Dosyalar bos birakilirsa program v42 gibi calisir.
#  v5: .disp (deflection) dosyasi opsiyonel; Show butonu ile contour; eleman gizleme (Hide elements);
#      zoom-out icin on-hesaplanmis genel gorunum (mip); sol ust yazilar duzeltildi
#  v4: buyuk (GB) .temp icin tembel okuma (sadece blok konumlari taranir, sicakliklar gerektikce okunur),
#      onbellekli (cache) cizim, hizli node secimi, ilerleme penceresi (iptal edilebilir)
#          Birim: ekran (contour) ve export icin C veya K (varsayilan C); dosyadaki degerler C kabul edilir
# =====================================================================
import clr
clr.AddReference("System.Windows.Forms")
clr.AddReference("System.Drawing")
import System
import re
import math
import time
import threading
import heapq
import bisect
import itertools
import zlib

from System.Windows.Forms import (RichTextBoxScrollBars, Form, Button, Label, MessageBox, MessageBoxButtons, MessageBoxIcon,
                                  FormStartPosition, DialogResult, Panel, Cursors, Control, Keys,
                                  MouseButtons, ComboBox, ComboBoxStyle, CheckBox, ListBox,
                                  OpenFileDialog, SaveFileDialog, RadioButton, AnchorStyles, Screen,
                                  TextBox, FormBorderStyle, Application, Timer, ProgressBar, ToolTip, GroupBox,
                                  ListView, ListViewItem, View, SelectionMode,
                                  FlatStyle, BorderStyle, FormWindowState, RichTextBox, DrawMode, DrawItemState, ScrollBars)
from System.Drawing import (Size, Font, FontStyle, Color, PointF, Pen, SolidBrush, Bitmap, Graphics,
                            RectangleF, GraphicsUnit, StringFormat, StringAlignment, Brushes, SystemBrushes)
from System.Drawing.Drawing2D import SmoothingMode, DashStyle, InterpolationMode, CompositingMode, CompositingQuality, PixelOffsetMode
from System.Drawing import Rectangle, ContentAlignment
from System.Drawing.Imaging import ImageLockMode, PixelFormat
from System.Runtime.InteropServices import Marshal

TITLE = u"SC03-Ansys Converter"
SUB_TRI = 6         # ucgen eleman alt bolme sayisi (renk yumusakligi)
SUB_QUAD = 4        # dortgen eleman alt bolme sayisi


# ---------------------------------------------------------------
# Dosya okuma
# ---------------------------------------------------------------
def tofloat(s):
    """Fortran tarzi sayilari da okur (0.123-100, 0.0d0, 1.5D+02)."""
    s = s.replace("d", "E").replace("D", "E")
    try:
        return float(s)
    except ValueError:
        m = re.match(r"^([-+]?\d*\.?\d+)([-+]\d+)$", s)
        if m:
            return float(m.group(1) + "E" + m.group(2))
        raise


_NUM_RE = re.compile(r"[-+]?(?:\d+\.\d*|\.\d+|\d+)(?:[EeDd][-+]?\d+)?")


def xyz_of(line):
    """Koordinat satirindan (X, Y, Z). Once bosluga gore, olmazsa (sayilar bitisik yazilmissa: 1.0E+02-2.5E+01) regex ile ayirir."""
    try:
        v = [tofloat(x) for x in line.split()]
    except ValueError:
        v = []
    if len(v) < 2:
        v = [tofloat(x) for x in _NUM_RE.findall(line)]
    if len(v) < 2:
        raise ValueError(line)
    return (v[0], v[1], v[2] if len(v) > 2 else 0.0)


def fnum(tok):
    try:
        return float(tok)
    except ValueError:
        return tofloat(tok)


def read_lines(path):
    return [unicode(l) for l in System.IO.File.ReadAllLines(path)]


class Cancelled(Exception):
    pass


ENC = System.Text.Encoding.GetEncoding(28591)       # latin-1: 1 karakter = 1 byte (dosya konumu = karakter konumu)
KINDS = {"temp": {"key": u"TEMPERATURES", "ncomp": 1},
         "disp": {"key": u"DEFLECTIONS", "ncomp": 3}}        # disp: UX UY UZ (TX TY TZ okunmaz)


SC3_FIELD_SRC = r'''using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.IO.Compression;
using System.Text;
using System.Text.RegularExpressions;

namespace SC3F
{
    // Bir .temp / .disp blogunun degerleri: node idleri + sutunlar (dosyadaki sirayla)
    public class Table
    {
        public int N;
        public int[] Ids;
        public double[][] Cols;

        public int IndexOf(int nid)
        {
            for (int i = 0; i < N; i++) if (Ids[i] == nid) return i;
            return -1;
        }
    }

    // Buyuk .temp / .disp dosyalari icin okuyucu: acilista sadece blok baslarini bulur; degerler istenen blok icin okunur.
    public partial class FieldFile
    {
        public string Path;
        public int NComp;
        public long Size;
        public int NBlocks;
        public long[] Off;
        public long[] End;
        public double[] Time;
        public bool[] HasTime;
        public int[] CaseNo;
        public bool[] HasCase;
        public double[] Rpm;
        public bool[] HasRpm;
        public int[] DataOff;
        public string Key;
        public volatile int ProgressPm;     // tarama ilerlemesi, binde (0..1000)
        public volatile bool Cancel;        // True yapilirsa tarama durur
        public bool Cancelled;

        static readonly double[] P10 = new double[] { 1e0, 1e1, 1e2, 1e3, 1e4, 1e5, 1e6, 1e7, 1e8, 1e9, 1e10, 1e11, 1e12, 1e13, 1e14, 1e15, 1e16, 1e17, 1e18, 1e19, 1e20, 1e21, 1e22 };
        static readonly Regex NoLetterExp = new Regex(@"^([-+]?\d*\.?\d+)([-+]\d+)$", RegexOptions.Compiled);

        FileStream OpenRead()
        {
            return new FileStream(Path, FileMode.Open, FileAccess.Read, FileShare.ReadWrite, 1 << 20);
        }

        public static FieldFile Create(string path, string key, int ncomp)
        {
            FieldFile f = new FieldFile();
            f.Path = path;
            f.NComp = ncomp;
            f.Key = key;
            f.Size = new FileInfo(path).Length;
            return f;
        }

        // taramayi calistirir (ayri is parcaciginda cagrilabilir; ilerleme ProgressPm'de)
        public void Run()
        {
            Scan(Key);
        }

        public static FieldFile Open(string path, string key, int ncomp)
        {
            FieldFile f = Create(path, key, ncomp);
            f.Run();
            return f;
        }

        void Scan(string key)
        {
            byte[] kb = Encoding.ASCII.GetBytes(key);
            int kl = kb.Length;
            List<long> hits = new List<long>();
            const int CH = 16 * 1024 * 1024;
            int keep = kl + 2;
            byte[] buf = new byte[CH + keep];
            int have = 0;
            long baseOff = 0;
            using (FileStream fs = OpenRead())
            {
                while (true)
                {
                    int got = 0;
                    bool eof = false;
                    while (got < CH)
                    {
                        int r = fs.Read(buf, have + got, CH - got);
                        if (r <= 0) { eof = true; break; }
                        got += r;
                    }
                    int total = have + got;
                    if (total == 0) break;
                    int start = baseOff == 0 ? 0 : 1;
                    int limit = eof ? total - kl + 1 : total - kl - 1;
                    byte k0 = kb[0];
                    for (int i = start; i < limit; i++)
                    {
                        if (buf[i] != k0) continue;
                        bool ok = true;
                        for (int j = 1; j < kl; j++) if (buf[i + j] != kb[j]) { ok = false; break; }
                        if (!ok) continue;
                        if (i > 0 && buf[i - 1] != 10 && buf[i - 1] != 13) continue;
                        hits.Add(baseOff + i);
                    }
                    ProgressPm = (int)(950.0 * (baseOff + total) / Math.Max(1L, Size));
                    if (Cancel) { Cancelled = true; return; }
                    if (eof) break;
                    Array.Copy(buf, total - keep, buf, 0, keep);
                    baseOff += total - keep;
                    have = keep;
                }
                int nb = hits.Count;
                NBlocks = nb;
                Off = new long[nb]; End = new long[nb];
                Time = new double[nb]; HasTime = new bool[nb];
                CaseNo = new int[nb]; HasCase = new bool[nb];
                Rpm = new double[nb]; HasRpm = new bool[nb];
                DataOff = new int[nb];
                byte[] hb = new byte[1200];
                for (int k = 0; k < nb; k++)
                {
                    Off[k] = hits[k];
                    End[k] = k + 1 < nb ? hits[k + 1] : Size;
                    fs.Seek(hits[k], SeekOrigin.Begin);
                    int got = fs.Read(hb, 0, hb.Length);
                    ParseHeader(Encoding.ASCII.GetString(hb, 0, got), k);
                }
                ProgressPm = 1000;
            }
        }

        static bool TryFortran(string s, out double v)
        {
            s = s.Replace('d', 'E').Replace('D', 'E');
            if (double.TryParse(s, NumberStyles.Float, CultureInfo.InvariantCulture, out v)) return true;
            Match m = NoLetterExp.Match(s);
            if (m.Success) return double.TryParse(m.Groups[1].Value + "E" + m.Groups[2].Value, NumberStyles.Float, CultureInfo.InvariantCulture, out v);
            v = 0;
            return false;
        }

        // "CASE = 1" gibi satir: ad, deger ("^(CASE|NODE|TIME|RPM)\s*=\s*(\S+)")
        static bool HdrMatch(string u, out string name, out string val)
        {
            string[] names = new string[] { "CASE", "NODE", "TIME", "RPM" };
            for (int n = 0; n < names.Length; n++)
            {
                if (!u.StartsWith(names[n], StringComparison.Ordinal)) continue;
                int i = names[n].Length;
                while (i < u.Length && char.IsWhiteSpace(u[i])) i++;
                if (i >= u.Length || u[i] != '=') continue;
                i++;
                while (i < u.Length && char.IsWhiteSpace(u[i])) i++;
                int s = i;
                while (i < u.Length && !char.IsWhiteSpace(u[i])) i++;
                if (i == s) continue;
                name = names[n]; val = u.Substring(s, i - s);
                return true;
            }
            name = null; val = null;
            return false;
        }

        internal void ParseHeader(string text, int k)
        {
            string[] lines = text.Split('\n');
            for (int j = 0; j < lines.Length && j < 14; j++)
            {
                string u = lines[j].Trim().ToUpperInvariant();
                string name, val;
                if (HdrMatch(u, out name, out val))
                {
                    double d;
                    if (TryFortran(val, out d))
                    {
                        if (name == "TIME") { Time[k] = d; HasTime[k] = true; }
                        else if (name == "RPM") { Rpm[k] = d; HasRpm[k] = true; }
                        else if (name == "CASE") { CaseNo[k] = (int)d; HasCase[k] = true; }
                    }
                    continue;
                }
                if (u.StartsWith("NODE", StringComparison.Ordinal))
                {
                    DataOff[k] = j + 1;
                    break;
                }
            }
        }

        static bool IsWs(byte c)
        {
            return c == 32 || c == 9 || c == 13 || c == 12 || c == 11;
        }

        static bool ParseInt(byte[] b, int s, int e, out int v)
        {
            v = 0;
            int i = s;
            bool neg = false;
            if (b[i] == '-') { neg = true; i++; }
            else if (b[i] == '+') i++;
            if (i >= e || e - i > 10) return false;
            long r = 0;
            for (; i < e; i++)
            {
                int d = b[i] - '0';
                if (d < 0 || d > 9) return false;
                r = r * 10 + d;
            }
            if (r > int.MaxValue) return false;
            v = (int)(neg ? -r : r);
            return true;
        }

        // Hizli sayi okuma (E / D ussu ve Fortran'in harfsiz ussu 0.5-100 dahil); olmazsa yavas yol
        static bool ParseNum(byte[] b, int s, int e, out double v)
        {
            int i = s;
            bool neg = false;
            if (b[i] == '-') { neg = true; i++; }
            else if (b[i] == '+') i++;
            long mant = 0;
            int nd = 0, scale = 0;
            bool any = false, big = false;
            while (i < e && b[i] >= '0' && b[i] <= '9')
            {
                any = true;
                int d = b[i] - '0';
                if (nd < 18) { mant = mant * 10 + d; if (mant != 0) nd++; } else { big = true; scale++; }
                i++;
            }
            if (i < e && b[i] == '.')
            {
                i++;
                while (i < e && b[i] >= '0' && b[i] <= '9')
                {
                    any = true;
                    int d = b[i] - '0';
                    if (nd < 18) { mant = mant * 10 + d; if (mant != 0) nd++; scale--; } else big = true;
                    i++;
                }
            }
            int ex = 0;
            bool good = any;
            if (good && i < e)
            {
                byte c = b[i];
                bool hasExp = false;
                if (c == 'E' || c == 'e' || c == 'D' || c == 'd') { i++; hasExp = true; }
                else if (c == '+' || c == '-') hasExp = true;
                if (hasExp)
                {
                    bool eneg = false;
                    if (i < e && b[i] == '-') { eneg = true; i++; }
                    else if (i < e && b[i] == '+') i++;
                    int digs = 0;
                    while (i < e && b[i] >= '0' && b[i] <= '9' && digs < 6) { ex = ex * 10 + (b[i] - '0'); i++; digs++; }
                    if (digs == 0) good = false;
                    if (eneg) ex = -ex;
                }
                if (i != e) good = false;
            }
            if (good && !big && nd <= 15)
            {
                int e10 = ex + scale;
                if (e10 >= -22 && e10 <= 22)
                {
                    double r = (double)mant;
                    if (e10 < 0) r /= P10[-e10]; else if (e10 > 0) r *= P10[e10];
                    v = neg ? -r : r;
                    return true;
                }
            }
            return TryFortran(Encoding.ASCII.GetString(b, s, e - s), out v);
        }

        public Table Read(int k)
        {
            if (PkOff != null) return ReadPack(k);
            int n = (int)(End[k] - Off[k]);
            byte[] b = new byte[n];
            using (FileStream fs = OpenRead())
            {
                fs.Seek(Off[k], SeekOrigin.Begin);
                int got = 0;
                while (got < n)
                {
                    int r = fs.Read(b, got, n - got);
                    if (r <= 0) break;
                    got += r;
                }
                n = got;
            }
            return ParseBlock(b, n, DataOff[k] > 0 ? DataOff[k] : 6, NComp);
        }

        internal static Table ParseBlock(byte[] b, int n, int d0, int NComp)
        {
            int p = 0;
            for (int i = 0; i < d0 && p < n; i++)
            {
                while (p < n && b[p] != 10) p++;
                if (p < n) p++;
            }
            // satir sayisi on tarama yerine ilk satirlarin ortalama uzunlugundan tahmin edilir (dizi gerekirse buyur)
            int cap;
            {
                int q0 = p, lines = 0;
                while (q0 < n && lines < 64) { if (b[q0] == 10) lines++; q0++; }
                double avg = lines > 0 ? (double)(q0 - p) / lines : 40.0;
                long est = (long)((n - p) / Math.Max(8.0, avg) * 1.1) + 64;
                cap = (int)Math.Min(est, 200000000L);
            }
            int[] ids = new int[cap];
            double[][] cols = new double[NComp][];
            for (int c = 0; c < NComp; c++) cols[c] = new double[cap];
            double[] tmp = new double[NComp];
            int cnt = 0;
            while (p < n)
            {
                int e = p;
                while (e < n && b[e] != 10) e++;
                int q = p;
                while (q < e && IsWs(b[q])) q++;
                int ts = q;
                while (q < e && !IsWs(b[q])) q++;
                int id;
                if (q > ts && ParseInt(b, ts, q, out id))
                {
                    bool ok = true;
                    for (int c = 0; c < NComp; c++)
                    {
                        while (q < e && IsWs(b[q])) q++;
                        int s2 = q;
                        while (q < e && !IsWs(b[q])) q++;
                        double v;
                        if (q == s2 || !ParseNum(b, s2, q, out v)) { ok = false; break; }
                        tmp[c] = v;
                    }
                    if (ok)
                    {
                        if (cnt == ids.Length)
                        {
                            int nc2 = (int)Math.Min((long)ids.Length * 3 / 2 + 1024, 2000000000L);
                            Array.Resize(ref ids, nc2);
                            for (int c = 0; c < NComp; c++) Array.Resize(ref cols[c], nc2);
                        }
                        ids[cnt] = id;
                        for (int c = 0; c < NComp; c++) cols[c][cnt] = tmp[c];
                        cnt++;
                    }
                }
                p = e + 1;
            }
            Table t = new Table();
            t.N = cnt;
            Array.Resize(ref ids, cnt);
            for (int c = 0; c < NComp; c++) Array.Resize(ref cols[c], cnt);
            t.Ids = ids;
            t.Cols = cols;
            return t;
        }

        // vektor buyuklugu (3 sutun)
        public static double[] Mag3(Table t)
        {
            double[] r = new double[t.N];
            double[] a = t.Cols[0], b = t.Cols[1], c = t.Cols[2];
            for (int i = 0; i < t.N; i++) r[i] = Math.Sqrt(a[i] * a[i] + b[i] * b[i] + c[i] * c[i]);
            return r;
        }

        // verilen node'larin degerleri: sonuc[j][i] = comps[j] sutunu, nids[i] node'u; yoksa found[i] = false
        public static double[][] Lookup(Table t, int[] nids, int[] comps, bool[] found)
        {
            Dictionary<int, int> idx = new Dictionary<int, int>(t.N);
            for (int i = 0; i < t.N; i++) idx[t.Ids[i]] = i;
            double[][] res = new double[comps.Length][];
            for (int j = 0; j < comps.Length; j++) res[j] = new double[nids.Length];
            for (int i = 0; i < nids.Length; i++)
            {
                int k;
                if (idx.TryGetValue(nids[i], out k))
                {
                    found[i] = true;
                    for (int j = 0; j < comps.Length; j++) res[j][i] = t.Cols[comps[j]][k];
                }
                else found[i] = false;
            }
            return res;
        }
    }
    // ======================= .sc03 paketi: okuma tarafi (FieldFile'in paket modu) =======================
    public partial class FieldFile
    {
        public string PackPath;
        public int PackPrec;                 // 0 = float32, 1 = float64
        long[] PkOff; int[] PkLen; int[] PkSet; int[] PkN; byte[] PkPrec;
        long[] SetOff; int[] SetLen; int[] SetN;
        Dictionary<int, int[]> setCache = new Dictionary<int, int[]>();

        public bool IsPack { get { return PkOff != null; } }
        public long PackBlockBytes(int k) { return (long)PkN[k] * NComp * (PkPrec[k] == 1 ? 8 : 4); }

        static readonly double[] PW = new double[] { 1e0, 1e1, 1e2, 1e3, 1e4, 1e5, 1e6, 1e7, 1e8, 1e9, 1e10, 1e11, 1e12, 1e13, 1e14, 1e15, 1e16, 1e17, 1e18, 1e19, 1e20, 1e21, 1e22 };

        // float32 degerini 'digits' (6 veya 7) anlamli haneye yuvarlayip en yakin double'a cevirir (6-7 haneli kaynak metin birebir geri gelir)
        public static double RD(float f, int digits)
        {
            double v = f;
            if (v == 0.0 || double.IsNaN(v) || double.IsInfinity(v)) return v;
            double a = Math.Abs(v);
            int e = (int)Math.Floor(Math.Log10(a));
            int k = (digits - 1) - e;
            if (k > 22 || k < -22) return v;
            double m = Math.Round(v * (k >= 0 ? PW[k] : 1.0 / PW[-k]));
            if (Math.Abs(m) >= PW[digits]) { k--; if (k > 22 || k < -22) return v; m = Math.Round(v * (k >= 0 ? PW[k] : 1.0 / PW[-k])); }
            else if (Math.Abs(m) < PW[digits - 1]) { k++; if (k > 22 || k < -22) return v; m = Math.Round(v * (k >= 0 ? PW[k] : 1.0 / PW[-k])); }
            return k >= 0 ? m / PW[k] : m * PW[-k];
        }

        byte[] ReadRange(long off, int len)
        {
            byte[] b = new byte[len];
            using (FileStream fs = new FileStream(PackPath, FileMode.Open, FileAccess.Read, FileShare.ReadWrite, 1 << 16))
            {
                fs.Seek(off, SeekOrigin.Begin);
                int got = 0;
                while (got < len) { int r = fs.Read(b, got, len - got); if (r <= 0) break; got += r; }
                if (got != len) throw new IOException("Paket dosyasi eksik / bozuk (.sc03).");
            }
            return b;
        }

        static void Inflate(byte[] comp, byte[] dst)
        {
            using (MemoryStream ms = new MemoryStream(comp))
            using (DeflateStream ds = new DeflateStream(ms, CompressionMode.Decompress))
            {
                int got = 0;
                while (got < dst.Length) { int r = ds.Read(dst, got, dst.Length - got); if (r <= 0) break; got += r; }
                if (got != dst.Length) throw new IOException("Paket blogu bozuk (.sc03).");
            }
        }

        int[] GetSet(int si)
        {
            lock (setCache)
            {
                int[] s;
                if (setCache.TryGetValue(si, out s)) return s;
                byte[] raw = new byte[SetN[si] * 4];
                Inflate(ReadRange(SetOff[si], SetLen[si]), raw);
                s = new int[SetN[si]];
                Buffer.BlockCopy(raw, 0, s, 0, raw.Length);
                int acc = 0;
                for (int i = 0; i < s.Length; i++) { acc += s[i]; s[i] = acc; }
                setCache[si] = s;
                return s;
            }
        }

        Table ReadPack(int k)
        {
            int n = PkN[k];
            byte pr = PkPrec[k];
            int bs = pr == 1 ? 8 : 4;
            byte[] raw = new byte[(long)n * NComp * bs > int.MaxValue ? 0 : n * NComp * bs];
            Inflate(ReadRange(PkOff[k], PkLen[k]), raw);
            int[] set = GetSet(PkSet[k]);
            Table t = new Table();
            t.N = n;
            t.Ids = (int[])set.Clone();
            t.Cols = new double[NComp][];
            int rd = pr == 2 ? 7 : 6;
            for (int c = 0; c < NComp; c++)
            {
                double[] col = new double[n];
                if (pr == 1)
                {
                    for (int i = 0; i < n; i++) col[i] = BitConverter.ToDouble(raw, (c * n + i) * 8);
                }
                else
                {
                    for (int i = 0; i < n; i++) col[i] = RD(BitConverter.ToSingle(raw, (c * n + i) * 4), rd);
                }
                t.Cols[c] = col;
            }
            return t;
        }

        // kaynak metin blogundaki en buyuk anlamli hane sayisi (ilk node satirlarindan ornekleme)
        public int MaxSigDigits(int k)
        {
            if (IsPack) return 0;
            int n = (int)Math.Min(End[k] - Off[k], 8L * 1024 * 1024);
            byte[] b = new byte[n];
            using (FileStream fs = OpenRead())
            {
                fs.Seek(Off[k], SeekOrigin.Begin);
                int got = 0;
                while (got < n) { int r = fs.Read(b, got, n - got); if (r <= 0) break; got += r; }
                n = got;
            }
            int d0 = DataOff[k] > 0 ? DataOff[k] : 6;
            int p = 0;
            for (int i = 0; i < d0 && p < n; i++) { while (p < n && b[p] != 10) p++; if (p < n) p++; }
            int best = 0;
            while (p < n)
            {
                int e = p; while (e < n && b[e] != 10) e++;
                int q = p; int tok = 0;
                while (q < e)
                {
                    while (q < e && IsWs(b[q])) q++;
                    int s2 = q; while (q < e && !IsWs(b[q])) q++;
                    if (q > s2) { if (tok > 0 && tok <= NComp) { int d = SigDigits(b, s2, q); if (d > best) best = d; } tok++; }
                }
                p = e + 1;
            }
            return best;
        }

        static int SigDigits(byte[] b, int s, int e)
        {
            int first = -1, last = -1, cnt = 0;
            for (int i = s; i < e; i++)
            {
                byte c = b[i];
                if (c >= (byte)'0' && c <= (byte)'9') { cnt++; if (c != (byte)'0') { if (first < 0) first = cnt; last = cnt; } }
                else if (c == (byte)'.' || (i == s && (c == (byte)'-' || c == (byte)'+'))) continue;
                else break;                     // e / E / d / D / Fortran uslu ('0.5-100')
            }
            return first < 0 ? 0 : last - first + 1;
        }

        internal void InitPack(string path, string key, int ncomp, int prec, int nb, double[] time, bool[] hasT, int[] cas, bool[] hasC, double[] rpm, bool[] hasR,
                               long[] pOff, int[] pLen, int[] pSet, int[] pN, byte[] pPrec, long[] sOff, int[] sLen, int[] sN, long size)
        {
            PackPath = path; Path = path; Key = key; NComp = ncomp; PackPrec = prec;
            for (int i = 0; i < pPrec.Length; i++) if (pPrec[i] == 1) PackPrec = 1; NBlocks = nb; Size = size;
            Time = time; HasTime = hasT; CaseNo = cas; HasCase = hasC; Rpm = rpm; HasRpm = hasR;
            PkOff = pOff; PkLen = pLen; PkSet = pSet; PkN = pN; PkPrec = pPrec; SetOff = sOff; SetLen = sLen; SetN = sN;
        }
    }

    // ======================= .sc03 paketi: TOC / cikarma / acma =======================
    public class PackEntry
    {
        public string Name, Orig, Key;
        public int Type;                // 0 = dosya (deflate), 1 = alan (temp/disp)
        public long Off, Len, Raw;
        public int NComp, Prec, NBlocks;
        public double[] Time, Rpm; public bool[] HasT, HasC, HasR; public int[] Case;
        public long[] POff; public int[] PLen, PSet, PN; public byte[] PPrec;
        public long[] SOff; public int[] SLen, SN;
    }

    public class PackToc
    {
        public string Info = "";
        public long FileLen;
        public List<PackEntry> Entries = new List<PackEntry>();
        public PackEntry Find(string name) { foreach (PackEntry e in Entries) if (e.Name == name) return e; return null; }
    }

    public static class PackIO
    {
        public const string Magic = "SC3PACK1";
        public const string EndMagic = "SC3END!!";

        public static PackToc ReadToc(string path)
        {
            PackToc t = new PackToc();
            using (FileStream fs = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.ReadWrite, 1 << 16))
            {
                t.FileLen = fs.Length;
                if (fs.Length < 40) throw new IOException("Gecersiz .sc03 dosyasi (cok kisa).");
                BinaryReader br = new BinaryReader(fs, Encoding.UTF8);
                if (Encoding.ASCII.GetString(br.ReadBytes(8)) != Magic) throw new IOException("Bu bir .sc03 paketi degil.");
                int ver = br.ReadInt32();
                if (ver != 1 && ver != 2) throw new IOException("Desteklenmeyen .sc03 surumu: " + ver);
                fs.Seek(-16, SeekOrigin.End);
                long tocOff = br.ReadInt64();
                if (Encoding.ASCII.GetString(br.ReadBytes(8)) != EndMagic) throw new IOException(".sc03 dosyasi tamamlanmamis (kayit yarim kalmis olabilir).");
                fs.Seek(tocOff, SeekOrigin.Begin);
                t.Info = br.ReadString();
                int ne = br.ReadInt32();
                for (int i = 0; i < ne; i++)
                {
                    PackEntry e = new PackEntry();
                    e.Name = br.ReadString(); e.Orig = br.ReadString(); e.Type = br.ReadByte();
                    e.Off = br.ReadInt64(); e.Len = br.ReadInt64(); e.Raw = br.ReadInt64();
                    if (e.Type == 1)
                    {
                        e.Key = br.ReadString(); e.NComp = br.ReadInt32(); e.Prec = br.ReadInt32(); e.NBlocks = br.ReadInt32();
                        int nb = e.NBlocks;
                        e.Time = new double[nb]; e.Rpm = new double[nb]; e.HasT = new bool[nb]; e.HasC = new bool[nb]; e.HasR = new bool[nb]; e.Case = new int[nb];
                        e.POff = new long[nb]; e.PLen = new int[nb]; e.PSet = new int[nb]; e.PN = new int[nb]; e.PPrec = new byte[nb];
                        for (int k = 0; k < nb; k++)
                        {
                            e.Time[k] = br.ReadDouble(); e.Rpm[k] = br.ReadDouble(); e.Case[k] = br.ReadInt32();
                            byte fl = br.ReadByte(); e.HasT[k] = (fl & 1) != 0; e.HasC[k] = (fl & 2) != 0; e.HasR[k] = (fl & 4) != 0;
                            e.POff[k] = br.ReadInt64(); e.PLen[k] = br.ReadInt32(); e.PSet[k] = br.ReadInt32(); e.PN[k] = br.ReadInt32();
                            e.PPrec[k] = ver >= 2 ? br.ReadByte() : (byte)e.Prec;
                        }
                        int ns = br.ReadInt32();
                        e.SOff = new long[ns]; e.SLen = new int[ns]; e.SN = new int[ns];
                        for (int s = 0; s < ns; s++) { e.SOff[s] = br.ReadInt64(); e.SLen[s] = br.ReadInt32(); e.SN[s] = br.ReadInt32(); }
                    }
                    t.Entries.Add(e);
                }
            }
            return t;
        }

        public static string InfoText(string path)
        {
            PackToc t = ReadToc(path);
            StringBuilder sb = new StringBuilder();
            sb.Append(t.Info);
            return sb.ToString();
        }

        public static string OrigName(string path, string name)
        {
            PackEntry e = ReadToc(path).Find(name);
            return (e == null || e.Type != 0) ? "" : e.Orig;
        }

        public static bool Has(string path, string name) { return ReadToc(path).Find(name) != null; }

        // paket icindeki dosyayi (mesh / prt) diske acar; orijinal adini dondurur
        public static string Extract(string path, string name, string destDir)
        {
            PackToc t = ReadToc(path);
            PackEntry e = t.Find(name);
            if (e == null || e.Type != 0) return "";
            Directory.CreateDirectory(destDir);
            string dest = System.IO.Path.Combine(destDir, e.Orig);
            using (FileStream fs = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.ReadWrite, 1 << 20))
            {
                fs.Seek(e.Off, SeekOrigin.Begin);
                using (SubStream sub = new SubStream(fs, e.Len))
                using (DeflateStream ds = new DeflateStream(sub, CompressionMode.Decompress))
                using (FileStream o = new FileStream(dest, FileMode.Create, FileAccess.Write, FileShare.Read, 1 << 20))
                {
                    byte[] buf = new byte[1 << 20];
                    while (true) { int r = ds.Read(buf, 0, buf.Length); if (r <= 0) break; o.Write(buf, 0, r); }
                }
            }
            return dest;
        }

        public static FieldFile OpenField(string path, string name)
        {
            PackToc t = ReadToc(path);
            PackEntry e = t.Find(name);
            if (e == null || e.Type != 1) return null;
            FieldFile f = new FieldFile();
            f.InitPack(path, e.Key, e.NComp, e.Prec, e.NBlocks, e.Time, e.HasT, e.Case, e.HasC, e.Rpm, e.HasR, e.POff, e.PLen, e.PSet, e.PN, e.PPrec, e.SOff, e.SLen, e.SN, t.FileLen);
            return f;
        }
    }

    // akisin ilk 'len' baytini gosteren sinirli akis (DeflateStream icin)
    public class SubStream : Stream
    {
        Stream s; long left;
        public SubStream(Stream s, long len) { this.s = s; left = len; }
        public override bool CanRead { get { return true; } }
        public override bool CanSeek { get { return false; } }
        public override bool CanWrite { get { return false; } }
        public override long Length { get { throw new NotSupportedException(); } }
        public override long Position { get { throw new NotSupportedException(); } set { throw new NotSupportedException(); } }
        public override void Flush() { }
        public override int Read(byte[] buffer, int offset, int count)
        {
            if (left <= 0) return 0;
            int r = s.Read(buffer, offset, (int)Math.Min(count, left));
            left -= r; return r;
        }
        public override long Seek(long o, SeekOrigin so) { throw new NotSupportedException(); }
        public override void SetLength(long v) { throw new NotSupportedException(); }
        public override void Write(byte[] b, int o, int c) { throw new NotSupportedException(); }
    }

    // ======================= .sc03 paketi: yazma (surum 2: blok basina hassasiyet, tek gecisli akis modu, cok cekirdek) =======================
    public class PackWriter
    {
        public volatile int ProgressPm;
        public volatile bool Cancel;
        public volatile bool Done;
        public string Error = "";
        public string VerifyText = "";
        public string Note = "";               // pakete yazilan serbest not (ornegin kaynak dosya imzasi)
        public bool VerifyOk;
        public long OutBytes, SrcBytes;
        public long BudgetBytes = 2L * 1024 * 1024 * 1024;   // akis modunda ayni anda bellekte tutulan ham metin ust siniri
        public int Workers = 0;                // 0 = islemci cekirdek sayisi (en fazla 16)

        string outPath, meshPath, prtPath;
        FieldFile[] ff; string[] names, keys, srcPaths; int[] ncomps; int mode;
        FileStream fs; object fsLock = new object();
        long totalWork, doneWork;

        class Rec { public double Time, Rpm; public int Case, Set, N, Len; public bool HasT, HasC, HasR; public long Off; public byte Prec; }
        class FW
        {
            public List<Rec> recs = new List<Rec>();
            public List<long> sOff = new List<long>(); public List<int> sLen = new List<int>(), sN = new List<int>(); public List<int[]> sets = new List<int[]>();
            public Table first; public int nComp; public string key; public int nCompact, nFull;
        }
        FW[] fw;

        class Job { public int fi; public Rec rec; public byte[] buf; public int len, d0; public bool isFirst; }
        Queue<Job> q = new Queue<Job>(); object qLock = new object(); long inflight; bool readersDone; int active;
        Exception werr;

        // mode: 0 = otomatik (float32 birebir tutuyorsa float32, tutmuyorsa double), 1 = hep double, 2 = hep float32 (kayipli olabilir)
        public static PackWriter Create(string outPath, string meshPath, string prtPath, FieldFile temp, FieldFile disp, int mode)
        {
            PackWriter w = new PackWriter();
            w.outPath = outPath; w.meshPath = meshPath; w.prtPath = string.IsNullOrEmpty(prtPath) ? "" : prtPath; w.mode = mode;
            List<FieldFile> l = new List<FieldFile>(); List<string> n = new List<string>();
            if (temp != null) { l.Add(temp); n.Add("temp"); }
            if (disp != null) { l.Add(disp); n.Add("disp"); }
            w.ff = l.ToArray(); w.names = n.ToArray();
            return w;
        }

        // Kaynak metin dosyalari dogrudan, TEK GECISTE okunur ve cevrilir (once tarama yok)
        public static PackWriter CreateStream(string outPath, string meshPath, string prtPath, string tempPath, string dispPath, int mode)
        {
            PackWriter w = new PackWriter();
            w.outPath = outPath; w.meshPath = meshPath; w.prtPath = string.IsNullOrEmpty(prtPath) ? "" : prtPath; w.mode = mode;
            List<string> n = new List<string>(), p = new List<string>(), k = new List<string>(); List<int> c = new List<int>();
            if (!string.IsNullOrEmpty(tempPath)) { n.Add("temp"); p.Add(tempPath); k.Add("TEMPERATURES"); c.Add(1); }
            if (!string.IsNullOrEmpty(dispPath)) { n.Add("disp"); p.Add(dispPath); k.Add("DEFLECTIONS"); c.Add(3); }
            w.names = n.ToArray(); w.srcPaths = p.ToArray(); w.keys = k.ToArray(); w.ncomps = c.ToArray();
            return w;
        }

        void Bump(long n)
        {
            long d = System.Threading.Interlocked.Add(ref doneWork, n);
            ProgressPm = (int)Math.Min(990, 990.0 * d / Math.Max(1, totalWork));
        }

        int NWorkers() { return Workers > 0 ? Workers : Math.Max(2, Math.Min(16, Environment.ProcessorCount)); }

        public void Run()
        {
            try
            {
                string tmp = outPath + ".tmp";
                totalWork = new FileInfo(meshPath).Length + (prtPath.Length > 0 ? new FileInfo(prtPath).Length : 0);
                int nf = names.Length;
                if (srcPaths != null) { foreach (string sp in srcPaths) totalWork += new FileInfo(sp).Length; }
                else
                    for (int i = 0; i < ff.Length; i++)
                        for (int k = 0; k < ff[i].NBlocks; k++) totalWork += ff[i].IsPack ? ff[i].PackBlockBytes(k) : (ff[i].End[k] - ff[i].Off[k]);
                SrcBytes = totalWork;
                fw = new FW[nf];
                for (int i = 0; i < nf; i++) { fw[i] = new FW(); fw[i].key = srcPaths != null ? keys[i] : ff[i].Key; fw[i].nComp = srcPaths != null ? ncomps[i] : ff[i].NComp; }
                List<PackEntry> files = new List<PackEntry>();
                using (fs = new FileStream(tmp, FileMode.Create, FileAccess.ReadWrite, FileShare.Read, 1 << 20))
                {
                    BinaryWriter bw = new BinaryWriter(fs, Encoding.UTF8);
                    bw.Write(Encoding.ASCII.GetBytes(PackIO.Magic)); bw.Write((int)2); bw.Flush();
                    files.Add(PackFile("mesh", meshPath));
                    if (prtPath.Length > 0) files.Add(PackFile("prt", prtPath));
                    if (srcPaths != null) RunStream(); else RunFields();
                    if (werr != null) throw werr;
                    if (!Cancel)
                    {
                        long tocOff = fs.Position;
                        bw.Write("SC03 pack v2; fields=" + string.Join(",", names) + "; mode=" + (mode == 1 ? "double" : (mode == 2 ? "float32" : "auto")) + "; created=" + DateTime.Now.ToString("yyyy-MM-dd HH:mm") + (Note.Length > 0 ? "; " + Note : ""));
                        bw.Write(files.Count + names.Length);
                        foreach (PackEntry e in files) { bw.Write(e.Name); bw.Write(e.Orig); bw.Write((byte)0); bw.Write(e.Off); bw.Write(e.Len); bw.Write(e.Raw); }
                        for (int i = 0; i < names.Length; i++)
                        {
                            FW w = fw[i];
                            bw.Write(names[i]); bw.Write(names[i]); bw.Write((byte)1); bw.Write((long)0); bw.Write((long)0); bw.Write((long)0);
                            bw.Write(w.key == null ? "" : w.key); bw.Write(w.nComp); bw.Write((int)0); bw.Write(w.recs.Count);
                            foreach (Rec r in w.recs)
                            {
                                bw.Write(r.Time); bw.Write(r.Rpm); bw.Write(r.Case);
                                bw.Write((byte)((r.HasT ? 1 : 0) | (r.HasC ? 2 : 0) | (r.HasR ? 4 : 0)));
                                bw.Write(r.Off); bw.Write(r.Len); bw.Write(r.Set); bw.Write(r.N); bw.Write(r.Prec);
                            }
                            bw.Write(w.sOff.Count);
                            for (int s = 0; s < w.sOff.Count; s++) { bw.Write(w.sOff[s]); bw.Write(w.sLen[s]); bw.Write(w.sN[s]); }
                        }
                        bw.Write(tocOff); bw.Write(Encoding.ASCII.GetBytes(PackIO.EndMagic));
                        bw.Flush();
                    }
                }
                if (Cancel) { try { File.Delete(tmp); } catch { } Done = true; return; }
                if (File.Exists(outPath)) File.Delete(outPath);
                File.Move(tmp, outPath);
                OutBytes = new FileInfo(outPath).Length;
                ProgressPm = 995;
                Verify();
                ProgressPm = 1000;
            }
            catch (Exception ex) { Error = ex.Message; try { File.Delete(outPath + ".tmp"); } catch { } }
            Done = true;
        }

        PackEntry PackFile(string name, string path)
        {
            PackEntry e = new PackEntry(); e.Name = name; e.Orig = System.IO.Path.GetFileName(path);
            e.Raw = new FileInfo(path).Length;
            lock (fsLock)
            {
                e.Off = fs.Position;
                using (FileStream src = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.ReadWrite, 1 << 20))
                using (DeflateStream ds = new DeflateStream(fs, CompressionLevel.Fastest, true))
                {
                    byte[] buf = new byte[1 << 20];
                    while (true) { int r = src.Read(buf, 0, buf.Length); if (r <= 0) break; ds.Write(buf, 0, r); Bump(r); if (Cancel) break; }
                }
                fs.Flush();
                e.Len = fs.Position - e.Off;
            }
            return e;
        }

        static bool SameIds(int[] a, int[] b) { if (a.Length != b.Length) return false; for (int i = 0; i < a.Length; i++) if (a[i] != b[i]) return false; return true; }

        static byte[] Deflate(byte[] raw)
        {
            MemoryStream ms = new MemoryStream(raw.Length / 2 + 64);
            using (DeflateStream ds = new DeflateStream(ms, CompressionLevel.Fastest, true)) ds.Write(raw, 0, raw.Length);
            return ms.ToArray();
        }

        static bool AllExact(Table t, int nc, int digits)
        {
            int n = t.N;
            for (int c = 0; c < nc; c++)
            {
                double[] col = t.Cols[c];
                for (int i = 0; i < n; i++) { double v = col[i]; if (FieldFile.RD((float)v, digits) != v) return false; }
            }
            return true;
        }

        // blogu ham bayta cevirir; prec: 0 = float32 (6 hane), 2 = float32 (7 hane), 1 = double
        static byte[] Encode(Table t, int nc, int mode, out byte prec)
        {
            int n = t.N;
            if (mode == 1) prec = 1;
            else if (mode == 2) prec = 0;
            else { prec = 0; if (!AllExact(t, nc, 6)) { prec = 2; if (!AllExact(t, nc, 7)) prec = 1; } }
            byte[] raw = new byte[n * nc * (prec == 1 ? 8 : 4)];
            for (int c = 0; c < nc; c++)
            {
                double[] col = t.Cols[c];
                if (prec == 1) Buffer.BlockCopy(col, 0, raw, c * n * 8, n * 8);
                else
                {
                    float[] fl = new float[n];
                    for (int i = 0; i < n; i++) fl[i] = (float)col[i];
                    Buffer.BlockCopy(fl, 0, raw, c * n * 4, n * 4);
                }
            }
            return raw;
        }

        // bloku kodlar, sikistirir ve pakete yazar
        void Store(int fi, Rec r, Table t)
        {
            FW w = fw[fi];
            byte prec;
            byte[] comp = Deflate(Encode(t, w.nComp, mode, out prec));
            int si = -1;
            lock (w)
            {
                for (int s = 0; s < w.sets.Count; s++) if (SameIds(w.sets[s], t.Ids)) { si = s; break; }
                if (si < 0)
                {
                    si = w.sets.Count; w.sets.Add(t.Ids);
                    int n = t.N; int[] d = new int[n]; int prev = 0;
                    for (int i = 0; i < n; i++) { d[i] = t.Ids[i] - prev; prev = t.Ids[i]; }
                    byte[] rb = new byte[n * 4]; Buffer.BlockCopy(d, 0, rb, 0, rb.Length);
                    byte[] cb = Deflate(rb);
                    lock (fsLock) { w.sOff.Add(fs.Position); fs.Write(cb, 0, cb.Length); w.sLen.Add(cb.Length); w.sN.Add(n); }
                }
                if (prec == 1) w.nFull++; else w.nCompact++;
            }
            lock (fsLock) { r.Off = fs.Position; fs.Write(comp, 0, comp.Length); }
            r.Len = comp.Length; r.Set = si; r.N = t.N; r.Prec = prec;
        }

        // ---------- mod 1: hazir FieldFile'lardan (taranmis metin veya baska paket) ----------
        void RunFields()
        {
            for (int i = 0; i < ff.Length; i++)
            {
                FieldFile f = ff[i];
                for (int k = 0; k < f.NBlocks; k++)
                {
                    Rec r = new Rec(); r.Time = f.Time[k]; r.Rpm = f.Rpm[k]; r.Case = f.CaseNo[k]; r.HasT = f.HasTime[k]; r.HasC = f.HasCase[k]; r.HasR = f.HasRpm[k];
                    fw[i].recs.Add(r);
                }
            }
            List<int> fi = new List<int>(), bi = new List<int>();
            for (int i = 0; i < ff.Length; i++) for (int k = 0; k < ff[i].NBlocks; k++) { fi.Add(i); bi.Add(k); }
            int next = -1;
            int nw = NWorkers();
            System.Threading.Thread[] th = new System.Threading.Thread[nw];
            for (int t = 0; t < nw; t++)
            {
                th[t] = new System.Threading.Thread(delegate()
                {
                    try
                    {
                        while (!Cancel)
                        {
                            int j = System.Threading.Interlocked.Increment(ref next);
                            if (j >= fi.Count) break;
                            FieldFile f = ff[fi[j]];
                            int k = bi[j];
                            long srcBytes = f.IsPack ? f.PackBlockBytes(k) : (f.End[k] - f.Off[k]);
                            Table tb = f.Read(k);
                            Store(fi[j], fw[fi[j]].recs[k], tb);
                            Bump(srcBytes);
                        }
                    }
                    catch (Exception ex) { werr = ex; Cancel = true; }
                });
                th[t].Start();
            }
            for (int t = 0; t < nw; t++) th[t].Join();
        }

        // ---------- mod 2: metin dosyalari tek geciste ----------
        void RunStream()
        {
            int nw = NWorkers();
            System.Threading.Thread[] wt = new System.Threading.Thread[nw];
            for (int t = 0; t < nw; t++)
            {
                wt[t] = new System.Threading.Thread(WorkerLoop);
                wt[t].Start();
            }
            System.Threading.Thread[] rt = new System.Threading.Thread[names.Length];
            for (int i = 0; i < names.Length; i++)
            {
                int fi = i;
                rt[i] = new System.Threading.Thread(delegate()
                {
                    try { ReadSource(fi); }
                    catch (Exception ex) { werr = ex; Cancel = true; }
                });
                rt[i].Start();
            }
            for (int i = 0; i < rt.Length; i++) rt[i].Join();
            lock (qLock) { readersDone = true; System.Threading.Monitor.PulseAll(qLock); }
            for (int t = 0; t < nw; t++) wt[t].Join();
        }

        void WorkerLoop()
        {
            try
            {
                while (true)
                {
                    Job j;
                    lock (qLock)
                    {
                        while (q.Count == 0 && !readersDone && !Cancel) System.Threading.Monitor.Wait(qLock, 200);
                        if (q.Count == 0 || Cancel) return;
                        j = q.Dequeue(); active++;
                    }
                    Table t = FieldFile.ParseBlock(j.buf, j.len, j.d0, fw[j.fi].nComp);
                    if (j.isFirst) fw[j.fi].first = t;
                    Store(j.fi, j.rec, t);
                    Bump(j.len);
                    lock (qLock) { inflight -= j.len; active--; System.Threading.Monitor.PulseAll(qLock); }
                }
            }
            catch (Exception ex) { werr = ex; Cancel = true; lock (qLock) { System.Threading.Monitor.PulseAll(qLock); } }
        }

        void Enqueue(Job j)
        {
            lock (qLock)
            {
                while (!Cancel && inflight > 0 && inflight + j.len > BudgetBytes) System.Threading.Monitor.Wait(qLock, 100);
                if (Cancel) return;
                q.Enqueue(j); inflight += j.len;
                System.Threading.Monitor.PulseAll(qLock);
            }
        }

        static int FindKey(byte[] b, int from, int to, byte[] kb)
        {
            int kl = kb.Length; byte k0 = kb[0];
            int last = to - kl;
            for (int i = from; i <= last; i++)
            {
                if (b[i] != k0) continue;
                if (i > 0 && b[i - 1] != 10 && b[i - 1] != 13) continue;
                bool ok = true;
                for (int j = 1; j < kl; j++) if (b[i + j] != kb[j]) { ok = false; break; }
                if (ok) return i;
            }
            return -1;
        }

        static byte[] Grow(byte[] b, int blen, long need)
        {
            long cap = Math.Max(need, (long)b.Length * 3 / 2);
            if (cap > int.MaxValue - 64) cap = int.MaxValue - 64;
            if (need > cap) throw new IOException("Bir .temp / .disp blogu 2 GB'tan buyuk; desteklenmiyor.");
            byte[] nb = new byte[cap];
            Buffer.BlockCopy(b, 0, nb, 0, blen);
            return nb;
        }

        void Emit(int fi, byte[] buf, int len, bool first)
        {
            FW w = fw[fi];
            FieldFile h = new FieldFile();
            h.Time = new double[1]; h.HasTime = new bool[1]; h.CaseNo = new int[1]; h.HasCase = new bool[1]; h.Rpm = new double[1]; h.HasRpm = new bool[1]; h.DataOff = new int[1];
            h.ParseHeader(Encoding.ASCII.GetString(buf, 0, Math.Min(len, 1200)), 0);
            Rec r = new Rec(); r.Time = h.Time[0]; r.HasT = h.HasTime[0]; r.Case = h.CaseNo[0]; r.HasC = h.HasCase[0]; r.Rpm = h.Rpm[0]; r.HasR = h.HasRpm[0];
            lock (w) { w.recs.Add(r); }
            Job j = new Job(); j.fi = fi; j.rec = r; j.buf = buf; j.len = len; j.d0 = h.DataOff[0] > 0 ? h.DataOff[0] : 6; j.isFirst = first;
            Enqueue(j);
        }

        void ReadSource(int fi)
        {
            byte[] kb = Encoding.ASCII.GetBytes(keys[fi]);
            int kl = kb.Length;
            const int CH = 32 * 1024 * 1024;
            byte[] rd = new byte[CH];
            byte[] blk = new byte[2 * CH]; int blen = 0; bool started = false; int lastSize = 0; int nemit = 0;
            using (FileStream src = new FileStream(srcPaths[fi], FileMode.Open, FileAccess.Read, FileShare.ReadWrite, 1 << 20, FileOptions.SequentialScan))
            {
                while (!Cancel)
                {
                    int got = 0;
                    while (got < CH) { int r = src.Read(rd, got, CH - got); if (r <= 0) break; got += r; }
                    if (got <= 0) break;
                    if (blen + got > blk.Length) blk = Grow(blk, blen, (long)blen + got);
                    Buffer.BlockCopy(rd, 0, blk, blen, got);
                    int oldLen = blen; blen += got;
                    int pos = Math.Max(oldLen - kl + 1, 0);
                    while (true)
                    {
                        int p = FindKey(blk, pos, blen, kb);
                        if (p < 0) break;
                        if (p == 0) { started = true; pos = kl; continue; }
                        if (started) { Emit(fi, blk, p, nemit == 0); nemit++; lastSize = p; }
                        long cap = Math.Max((long)blen - p + CH, (long)lastSize + lastSize / 16 + CH);
                        if (cap > int.MaxValue - 64) cap = int.MaxValue - 64;
                        byte[] nb = new byte[cap];
                        Buffer.BlockCopy(blk, p, nb, 0, blen - p);
                        blen -= p; blk = nb; started = true; pos = kl;
                        if (Cancel) return;
                    }
                }
                if (!Cancel && started && blen > 0) { Emit(fi, blk, blen, nemit == 0); nemit++; }
            }
        }

        // yazilan paketten ornek bloklari kontrol eder
        void Verify()
        {
            StringBuilder sb = new StringBuilder();
            bool allOk = true;
            for (int i = 0; i < names.Length; i++)
            {
                FieldFile pk = PackIO.OpenField(outPath, names[i]);
                FW w = fw[i];
                int nb = w.recs.Count;
                if (nb == 0) { sb.Append(names[i] + ": blok bulunamadi\n"); allOk = false; continue; }
                string st = nb + " blok (float32: " + w.nCompact + ", double: " + w.nFull + ")";
                if (srcPaths != null)
                {
                    Table b = pk.Read(0), a = w.first;
                    bool same = a != null && a.N == b.N && SameIds(a.Ids, b.Ids);
                    if (same) for (int c = 0; c < w.nComp && same; c++) for (int r = 0; r < a.N; r++) if (a.Cols[c][r] != b.Cols[c][r]) { same = false; break; }
                    if (!same) allOk = false;
                    sb.Append(names[i] + ": " + st + "; ilk blok paketten geri okundu: " + (same ? "birebir ayni" : "FARKLI") + "\n");
                    w.first = null;
                }
                else
                {
                    int[] pick = nb >= 3 ? new int[] { 0, nb / 2, nb - 1 } : (nb == 2 ? new int[] { 0, 1 } : new int[] { 0 });
                    long tot = 0, eq = 0; double maxRel = 0; bool idsOk = true;
                    foreach (int k in pick)
                    {
                        Table a = ff[i].Read(k), b = pk.Read(k);
                        if (a.N != b.N || !SameIds(a.Ids, b.Ids)) { idsOk = false; continue; }
                        for (int c = 0; c < ff[i].NComp; c++)
                            for (int r = 0; r < a.N; r++)
                            {
                                tot++; double x = a.Cols[c][r], y = b.Cols[c][r];
                                if (x == y) eq++;
                                else { double d = Math.Abs(x - y) / Math.Max(Math.Abs(x), 1e-300); if (d > maxRel) maxRel = d; }
                            }
                    }
                    if (!idsOk || eq != tot) allOk = false;
                    sb.Append(names[i] + ": " + st + "; " + pick.Length + " blok karsilastirildi, node numaralari " + (idsOk ? "ayni" : "FARKLI") + ", degerler birebir esit: %" +
                              (tot == 0 ? "0" : (100.0 * eq / tot).ToString("F4", CultureInfo.InvariantCulture)) + ", en buyuk goreli fark: " + maxRel.ToString("E2", CultureInfo.InvariantCulture) + "\n");
                }
            }
            VerifyText = sb.ToString();
            VerifyOk = allOk;
        }
    }
}
'''

_NATIVE_FIELD = {"type": None, "tried": False, "err": u"", "lock": threading.Lock()}


def native_field_type():
    """.temp / .disp okuyucusunu (C#, SC3F.FieldFile) AYRI bir parca olarak bir kez derler. Python yedegi YOK: derlenemezse None, okuma hata verir."""
    st = _NATIVE_FIELD
    with st["lock"]:
        if st["tried"]:
            return st["type"]
        st["tried"] = True
        try:
            clr.AddReference("System")
            from Microsoft.CSharp import CSharpCodeProvider
            from System.CodeDom.Compiler import CompilerParameters
            cp = CompilerParameters()
            cp.GenerateInMemory = True
            cp.GenerateExecutable = False
            cp.CompilerOptions = "/optimize+"
            cp.ReferencedAssemblies.Add("System.dll")
            cp.ReferencedAssemblies.Add("System.Core.dll")
            res = CSharpCodeProvider().CompileAssemblyFromSource(cp, SC3_FIELD_SRC)
            if res.Errors.HasErrors:
                st["err"] = u"; ".join(unicode(e) for e in list(res.Errors)[:3])
                return None
            clr.AddReference(res.CompiledAssembly)
            import SC3F
            st["type"] = SC3F.FieldFile
            st["io"] = SC3F.PackIO
            st["pw"] = SC3F.PackWriter
        except Exception as ex:
            st["err"] = unicode(ex)
            st["type"] = None
        return st["type"]


class FieldFile(object):
    """.temp / .disp dosyasi: tarama ve blok ayristirma C#'ta (SC3F.FieldFile); Python sadece sonucu tutar. Python yedegi yoktur."""

    def __init__(self, path, kind, progress=None, pack=None):
        F = native_field_type()
        if F is None:
            raise RuntimeError(u"C# field reader (.temp / .disp) could not be compiled; there is no Python fallback:\n%s" % _NATIVE_FIELD["err"])
        self.path = path
        self.kind = kind
        self.ncomp = KINDS[kind]["ncomp"]
        self.F = F
        if pack:                                      # .sc03 paketinden: tarama yok, blok tablosu pakette hazir
            f = _NATIVE_FIELD["io"].OpenField(pack, kind)
            if f is None:
                raise RuntimeError(u"The .sc03 package has no %s data." % kind)
            if progress is not None:
                progress(1.0, u"Opening %s data ... 100%%" % kind)
        else:
            f = F.Create(path, KINDS[kind]["key"], self.ncomp)
            err = []

            def run():
                try:
                    f.Run()
                except Exception as ex:                  # is parcaciginda olusan hata ana akisa tasinir
                    err.append(ex)
            th = threading.Thread(target=run)
            th.daemon = True
            th.start()
            while th.is_alive():                         # tarama C#'ta kosarken yuzde gosterilir
                if progress is not None:
                    frac = f.ProgressPm / 1000.0
                    if not progress(frac, u"Scanning %s file ... %d%%" % (kind, int(frac * 100))):
                        f.Cancel = True
                        th.join()
                        raise Cancelled()
                time.sleep(0.03)
            th.join()
            if err:
                raise err[0]
            if f.Cancelled:
                raise Cancelled()
            if progress is not None:
                progress(1.0, u"Scanning %s file ... 100%%" % kind)
        self.f = f
        self.block_of = {}
        for k in range(self.f.NBlocks):
            if self.f.HasTime[k]:
                self.block_of[self.f.Time[k]] = k
        self.times = sorted(self.block_of.keys())
        self._cache = {}
        self._order = []

    def info(self, t):
        k = self.block_of[t]
        f = self.f
        return (f.CaseNo[k] if f.HasCase[k] else None), (f.Rpm[k] if f.HasRpm[k] else None)

    def is_cached(self, t):
        return t in self._cache

    def table(self, t):
        """Bir time'in C# tablosu (son 2 time onbellekte)."""
        tb = self._cache.get(t)
        if tb is None:
            tb = self.f.Read(self.block_of[t])
            self._cache[t] = tb
            self._order.append(t)
            if len(self._order) > 2:
                self._cache.pop(self._order.pop(0), None)
        return tb

    def scalar(self, t, comp):
        """{node: deger}; comp = sutun indeksi veya -1 (vektor buyuklugu)."""
        tb = self.table(t)
        if comp >= 0:
            vn = tb.Cols[comp]
        elif self.ncomp == 3:
            vn = self.F.Mag3(tb)
        else:
            vn = tb.Cols[0]
        ids, vals = list(tb.Ids), list(vn)
        m = ScalarMap(zip(ids, vals))
        m.ids, m.vals = ids, vals
        m.ids_net, m.vals_net = tb.Ids, vn            # motora dogrudan (kopyasiz) gider
        return m

    def block_nodes(self, t, nids, comps):
        """Sadece verilen node'larin degerleri: her comp icin bir liste (nids sirasinda; yoksa None)."""
        tb = self.table(t)
        n = len(nids)
        found = System.Array[bool]([False] * n)
        res = self.F.Lookup(tb, System.Array[int](list(nids)), System.Array[int](list(comps)), found)
        return [[(res[j][i] if found[i] else None) for i in range(n)] for j in range(len(comps))]

    def node_values(self, t, nid):
        """Tek node'un tum sutunlari (tuple) - probe icin."""
        tb = self.table(t)
        i = tb.IndexOf(nid)
        if i < 0:
            return None
        return tuple(tb.Cols[c][i] for c in range(self.ncomp))

# ---------------------------------------------------------------
# Model (elemanlar + renk icin alt poligonlar)
# ---------------------------------------------------------------
def build_elem(eid, ids, xy):
    cnt = len(ids)
    if cnt in (3, 6):
        nc, kind = 3, "tri"
    elif cnt in (4, 8):
        nc, kind = 4, "quad"
    else:
        return None
    if any(i not in xy for i in ids):
        return None
    corners = ids[:nc]
    mids = None
    if cnt > nc:                                  # orta node'lar: en yakin kenar ortasina gore sirala
        rest = list(ids[nc:])
        mids = []
        for e in range(nc):
            a, b = xy[corners[e]], xy[corners[(e + 1) % nc]]
            mx, my = (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0
            best = min(rest, key=lambda r: math.hypot(xy[r][0] - mx, xy[r][1] - my))
            rest.remove(best)
            mids.append(best)
    return {"id": eid, "kind": kind, "corners": corners, "mids": mids,
            "nodes": list(corners) + (list(mids) if mids else [])}


def tessellate(el, xy, nt=SUB_TRI, nq=SUB_QUAD):
    """Elemani kucuk poligonlara boler; her birinin merkezindeki sekil fonksiyonu agirliklari saklanir
    (renk = agirliklar x node sicakliklari)."""
    kind, md = el["kind"], el["mids"]
    P = [xy[i] for i in el["nodes"]]
    CS = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    MS = [(0, -1), (1, 0), (0, 1), (-1, 0)]

    def shp(a, b):
        if kind == "tri":
            L0, L1, L2 = 1.0 - a - b, a, b
            if md:
                return [L0 * (2 * L0 - 1), L1 * (2 * L1 - 1), L2 * (2 * L2 - 1),
                        4 * L0 * L1, 4 * L1 * L2, 4 * L2 * L0]
            return [L0, L1, L2]
        if md:
            w = [0.25 * (1 + a * cx) * (1 + b * cy) * (a * cx + b * cy - 1) for cx, cy in CS]
            for mx, my in MS:
                w.append(0.5 * (1 - a * a) * (1 + b * my) if mx == 0 else 0.5 * (1 + a * mx) * (1 - b * b))
            return w
        return [0.25 * (1 + a * cx) * (1 + b * cy) for cx, cy in CS]

    def pt(a, b):
        w = shp(a, b)
        X = sum(wi * p[0] for wi, p in zip(w, P))
        Y = sum(wi * p[1] for wi, p in zip(w, P))
        return (X, -Y)                            # cizim koordinati: yatay = model X, dikey = model Y (yukari)

    subs = []

    def add(verts):
        ca = sum(v[0] for v in verts) / float(len(verts))
        cb = sum(v[1] for v in verts) / float(len(verts))
        subs.append({"pts": [pt(a, b) for (a, b) in verts], "w": shp(ca, cb), "ci": 256})

    if kind == "tri":
        n = nt
        f = 1.0 / n
        for i in range(n):
            for j in range(n - i):
                add([(i * f, j * f), ((i + 1) * f, j * f), (i * f, (j + 1) * f)])
                if i + j < n - 1:
                    add([((i + 1) * f, j * f), ((i + 1) * f, (j + 1) * f), (i * f, (j + 1) * f)])
    else:
        n = nq
        f = 2.0 / n
        for i in range(n):
            for j in range(n):
                x0, x1, y0, y1 = -1 + i * f, -1 + (i + 1) * f, -1 + j * f, -1 + (j + 1) * f
                add([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    el["cw"] = shp(1.0 / 3.0, 1.0 / 3.0) if kind == "tri" else shp(0.0, 0.0)      # eleman merkezindeki sekil fonksiyonlari
    el["subs"] = subs
    el["cpoly"] = [(xy[c][0], -xy[c][1]) for c in el["corners"]]
    el["ci"] = 256
    el["hid"] = False
    el["c"] = (sum(p[0] for p in el["cpoly"]) / len(el["cpoly"]), sum(p[1] for p in el["cpoly"]) / len(el["cpoly"]))
    cn, ms = el["corners"], md
    ring = []
    for e in range(len(cn)):
        ring.append(xy[cn[e]])
        if ms:
            ring.append(xy[ms[e]])
    el["outline"] = [(p[0], -p[1]) for p in ring]
    xs = [p[0] for sp in subs for p in sp["pts"]]
    ys = [p[1] for sp in subs for p in sp["pts"]]
    el["bb"] = (min(xs), max(xs), min(ys), max(ys))


# ---------------------------------------------------------------
# Renk skalasi
# ---------------------------------------------------------------
def jet(t):
    t = max(0.0, min(1.0, t))
    r = min(1.0, max(0.0, 1.5 - abs(4 * t - 3)))
    g = min(1.0, max(0.0, 1.5 - abs(4 * t - 2)))
    b = min(1.0, max(0.0, 1.5 - abs(4 * t - 1)))
    return Color.FromArgb(int(r * 255), int(g * 255), int(b * 255))


def clampf(v):
    return max(-1.0e6, min(1.0e6, v))


# ---------------------------------------------------------------
# Gorunum
# ---------------------------------------------------------------
MIP_MAX = 4096                 # on-hesaplanmis genel gorunumun (mip) en buyuk kenari [piksel]
MIP_MIN_ELEMS = 15000          # bundan kucuk modellerde mip kullanilmaz
BULK_HIDE = 3000               # bu kadar elemandan fazlasi gizlenirken / gosterilirken toplu (hizli) yol kullanilir


def point_in_poly(x, y, pts):
    inside = False
    n = len(pts)
    j = n - 1
    for i in range(n):
        xi, yi = pts[i]
        xj, yj = pts[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


class SceneView(Panel):
    """Cizim:
    - MIP: tum modelin sabit cozunurlukte (en fazla 4096 px) cizilmis hali. Uzaklastirilmis gorunumde (buyuk modellerde)
      zoom / pan sadece bu resmi olcekler / kaydirir.
    - CACHE: yakinlastirilmis gorunumde ekranda gorunen elemanlarin cizimi.
    Bu resimlerin ASIL cizimi ARKA PLAN thread'inde yapilir: zoom / pan sirasinda arayuz hic beklemez, eski resim
    olceklenip kaydirilarak gosterilir, yeni net resim hazir olunca yerine gecer. Zoom animasyonludur.
    Secim / probe isaretleri her zaman ustten cizilir."""
    def __init__(self, owner):
        Panel.__init__(self)
        self.owner = owner
        self.DoubleBuffered = True
        self.bg = Color.FromArgb(22, 24, 28)
        self.BackColor = self.bg
        self.model = None
        self.dn = {}                                  # node -> cizim koordinati
        self._ngrid = None
        self._egrid = None
        self._grid_thread = None
        self._cell = 1.0
        self.avg_el = 1.0
        self.sel = set()
        self.s = 1.0
        self.px = self.py = self.cx = self.cy = 0.0
        self.rot = 0.0                                # gorunum donusu (radyan, Z ekseni etrafinda, saat yonu)
        self.R2 = (1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0)      # 2D: modelin X / Y eksenleri etrafindaki donusu (3x3)
        self._rot_target = None
        self.mesh_on = False                          # varsayilan kapali (daha hizli)
        self.nodes_on = False                         # node noktalarini goster / sakla (varsayilan kapali)
        self.box_mode = False
        self.hide_mode = False
        self.hide_stack = []
        self.hid_nodes = set()
        self.node_cnt = None
        self.n_hidden = 0
        self.probe_on = False
        self.unsel_mode = False
        self.probes = []
        self.probe_text = {}
        self.title = u""
        self.off = 0.0
        self._btn = None
        self.tmap = {}
        self.vmin, self.vmax = 0.0, 1.0
        self.has_t = False
        self._down = self._pan = self._rb = None
        self._drag = False
        self._fit_pending = False
        self._last = None
        # --- arka plan cizim durumu ---
        self._content_gen = 0                         # renk / gizleme / mesh cizgisi degisince artar
        self._view_gen = 0                            # zoom / pan / boyut degisince artar
        self._img2_px = None                          # son resmin piksel dizisi (kendi olcekleyicimiz icin) + boyutu
        self._img2_pw = self._img2_ph = 0
        self._bk_px = None                            # hareket sirasinda arkada tutulan onceki resim
        self._bk_w = self._bk_h = 0
        self._bk_xf = None
        self._moving = False                          # gorunum su an degisiyor (hareket durana kadar cizim baslamaz)
        self._cache = None
        self._cache_cgen = -1
        self._cache_sig = None
        self._cs = 1.0
        self._cxf = None
        self._mip = None
        self._mip_cgen = -1
        self._mip_ok = False
        self._mip_ms = 1.0                            # mip olcegi [piksel / model birimi]
        self._mip_rot = None                          # mip'in cizildigi gorunum matrisi
        self._mip_xf = None
        self._mip_w = self._mip_h = 0
        self._leg_bmp = None                          # renk cubugu onbellegi
        self._leg_key = None
        self.fac = 1.0                                # goruntulenen deger = ham deger * fac + off
        self.dext = None                              # (min, min node, max, max node): gorunen node'larin veri uclari
        self.minmax_on = True                         # ekrandaki node'larda MAX / MIN etiketi
        self._mm = None                               # ekrandaki node'larin (min node, min, max node, max) sonucu
        self._mm_sig = None
        self._mm_job = None
        self.pend = set()                             # tiklanmis ama listeye EKLENMEMIS (gecici, sari) node'lar
        self.listed_on = False                        # listedeki node'lari ekranda yesil goster (varsayilan kapali)
        self.vis_nodes = None                         # gizleme varken gorunen node'lar (onbellek)
        self._job = None
        self._result = None
        self._anim = None
        self._timer = Timer()
        self._timer.Interval = 150
        self._timer.Tick += self._on_timer
        self._poll = Timer()
        self._poll.Interval = 16                      # hareket sirasinda yeni kare hazir olunca hemen alinsin
        self._poll.Tick += self._on_poll
        self._poll.Start()
        self._anim_timer = Timer()
        self._anim_timer.Interval = 15                        # Windows en az ~15 ms'ye yuvarlar; animasyon zamana baglidir, kare atlasa da akici kalir
        self._anim_timer.Tick += self._on_anim
        # --- cizim nesneleri (bir kez uretilir, her paint'te yeniden yaratilmaz) ---
        self.brushes = [SolidBrush(jet(i / 255.0)) for i in range(256)] + [SolidBrush(Color.LightGray)]
        self.f_ui = Font("Segoe UI", 8.5)
        self.f_lab = Font("Segoe UI", 7.5)
        self.b_dark = SolidBrush(Color.FromArgb(40, 40, 40))
        self.b_green = SolidBrush(Color.FromArgb(0, 200, 110))
        self.p_glow = Pen(Color.FromArgb(0, 120, 60), 1.5)
        self.f_leg_title = Font("Segoe UI", 15.0, FontStyle.Bold)
        self.f_leg = Font("Segoe UI", 12.0, FontStyle.Bold)
        self.f_probe = Font("Segoe UI", 9.5, FontStyle.Bold)
        self.f_axis = Font("Segoe UI", 15.0, FontStyle.Bold)
        self.b_leg_bg = SolidBrush(Color.FromArgb(225, 255, 255, 255))
        self.b_probe_bg = SolidBrush(Color.FromArgb(240, 255, 255, 215))
        self.p_probe = Pen(Color.FromArgb(200, 0, 160), 2.0)
        self.b_black = SolidBrush(Color.Black)
        self.b_dim = SolidBrush(Color.FromArgb(170, 176, 186))
        self.b_orange = SolidBrush(Color.DarkOrange)
        self.b_red = SolidBrush(Color.Firebrick)
        self.p_gray = Pen(Color.Gray, 1.0)
        self.p_black = Pen(Color.Black, 1.0)
        self.p_axx = Pen(Color.FromArgb(255, 70, 70), 3.0)
        self.p_axy = Pen(Color.FromArgb(70, 220, 100), 3.0)
        self.b_axx = SolidBrush(Color.FromArgb(255, 70, 70))
        self.b_axy = SolidBrush(Color.FromArgb(70, 220, 100))
        self.b_white = SolidBrush(Color.White)
        self.b_cmin = SolidBrush(Color.FromArgb(30, 70, 210))
        self.b_cmax = SolidBrush(Color.FromArgb(200, 30, 30))
        self.b_mmax = SolidBrush(Color.FromArgb(215, 45, 45))
        self.b_mmin = SolidBrush(Color.FromArgb(40, 95, 220))
        self.p_mmax = Pen(Color.FromArgb(255, 120, 120), 3.0)
        self.p_mmin = Pen(Color.FromArgb(120, 170, 255), 3.0)
        self.b_btn = SolidBrush(Color.FromArgb(58, 64, 76))
        self.p_btn = Pen(Color.FromArgb(130, 138, 150), 1.0)
        self.f_btn = Font("Segoe UI", 13.0, FontStyle.Bold)
        self.b_pend = SolidBrush(Color.FromArgb(255, 205, 40))
        self.p_pend = Pen(Color.FromArgb(150, 100, 0), 1.5)
        self.sf_c = StringFormat()
        self.sf_c.Alignment = StringAlignment.Center
        self.sf_c.LineAlignment = StringAlignment.Center
        self.p_rb_o = Pen(Color.DarkOrange, 1.0)
        self.p_rb_o.DashStyle = DashStyle.Dash
        self.p_rb_r = Pen(Color.Firebrick, 1.0)
        self.p_rb_r.DashStyle = DashStyle.Dash
        self.Paint += self._paint
        self.MouseDown += self._mdown
        self.MouseMove += self._mmove
        self.MouseUp += self._mup
        self.MouseWheel += self._wheel
        self.MouseEnter += lambda s, e: self.Focus()
        self.Resize += self._on_resize

    # ----- model / renkler -----
    def set_model(self, model):
        self._content_gen += 1                        # calisan cizimleri iptal eder
        self._view_gen += 1
        self.model = model
        self.dn = dict((nid, (xy[0], -xy[1])) for nid, xy in model["nodes"].items() if nid in model["used"])
        els = model["elems"]
        sample = els[:2000]
        self.avg_el = max(sum(e["bb"][1] - e["bb"][0] for e in sample) / float(len(sample)), 1e-12)
        self._cell = self.avg_el
        self._ngrid = self._egrid = None
        th = threading.Thread(target=self._build_grids, args=(model, self.dn, self._cell))   # tiklama gridleri arka planda
        th.daemon = True
        self._grid_thread = th
        th.start()
        self.sel = set()
        self.pend = set()
        self.vis_nodes = None
        self.hide_stack = []
        self.hid_nodes = set()
        self.node_cnt = None
        self.n_hidden = 0
        self.probes = []
        self.probe_text = {}
        self.has_t = False
        self._mm = None
        self._mm_sig = None
        x0, x1, y0, y1 = model["box"]
        bw, bh = max(x1 - x0, 1e-12), max(y1 - y0, 1e-12)
        self._mip_ms = MIP_MAX / max(bw, bh)
        self._mip_ok = len(els) > MIP_MIN_ELEMS
        for b in (self._cache, self._mip):
            if b is not None:
                b.Dispose()
        self._cache = self._mip = None
        self._cache_cgen = self._mip_cgen = -1
        self._cache_sig = None
        self._result = None
        self._anim = None
        self.R2 = (1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0)
        self._fit_pending = True
        self.Invalidate()

    def set_field(self, tmap, vmin, vmax, off, title, fac=1.0, ext=None):
        self.tmap, self.vmin, self.vmax, self.off, self.title = tmap, vmin, vmax, off, title
        self.fac = fac
        self.dext = ext
        self.has_t = True
        self.mark_dirty()

    def clear_field(self):
        self.has_t = False
        self.tmap = {}
        self.dext = None
        self._mm = None
        self._mm_sig = None
        self.mark_dirty()

    def mark_dirty(self):
        self._content_gen += 1
        self.Invalidate()

    # ----- eleman gizleme -----
    def _ensure_node_cnt(self):
        if self.node_cnt is None:
            cnt = {}
            for el in self.model["elems"]:
                if not el["hid"]:
                    for n in el["nodes"]:
                        cnt[n] = cnt.get(n, 0) + 1
            self.node_cnt = cnt

    def _recompute_hid_nodes(self):
        """Toplu gizleme / gosterme: gorunen node kumesi bir turda yeniden kurulur (eleman eleman guncellemeden cok hizli)."""
        vis = set()
        for el in self.model["elems"]:
            if not el["hid"]:
                vis.update(el["nodes"])
        self.vis_nodes = vis
        self.hid_nodes = self.model["used"] - vis
        self.node_cnt = None

    def visible_nodes(self):
        """Gizlenmemis elemanlara ait node'lar."""
        if self.n_hidden == 0:
            return self.model["used"]
        if self.vis_nodes is None:
            vis = set()
            for el in self.model["elems"]:
                if not el["hid"]:
                    vis.update(el["nodes"])
            self.vis_nodes = vis
        return self.vis_nodes

    def _hide_elems(self, els):
        new = [e for e in els if not e["hid"]]
        if not new:
            return
        if len(new) <= BULK_HIDE:
            self._ensure_node_cnt()                      # sayaclar gizlemeden ONCE (gorunen elemanlara gore) kurulur
            cnt = self.node_cnt
            for e in new:
                e["hid"] = True
                for n in e["nodes"]:
                    c = cnt.get(n, 0) - 1
                    cnt[n] = c
                    if c <= 0:
                        self.hid_nodes.add(n)
            self.vis_nodes = None
        else:
            for e in new:
                e["hid"] = True
            self._recompute_hid_nodes()
        self.hide_stack.append(new)
        self.owner.push_hide()
        self.n_hidden += len(new)
        self.mark_dirty()
        self.owner.hidden_changed("hide")

    def _unhide(self, els):
        els = [e for e in els if e["hid"]]
        if not els:
            return
        if len(els) <= BULK_HIDE:
            self._ensure_node_cnt()
            cnt = self.node_cnt
            for e in els:
                e["hid"] = False
                self.n_hidden -= 1
                for n in e["nodes"]:
                    cnt[n] = cnt.get(n, 0) + 1
                    self.hid_nodes.discard(n)
            self.vis_nodes = None
        else:
            for e in els:
                e["hid"] = False
            self.n_hidden -= len(els)
            self._recompute_hid_nodes()

    def hide_nodes(self, keep):
        """Secili node'lari kullanan tum elemanlari gizler (node'lar da gizlenmis olur)."""
        els = [el for el in self.model["elems"] if not el["hid"] and not keep.isdisjoint(el["nodes"])]
        self._hide_elems(els)
        return len(els)

    def hide_others(self, keep):
        """Secili node'lara dokunmayan (node'larindan hicbiri secili olmayan) tum elemanlari gizler. -> gizlenen sayisi"""
        els = [el for el in self.model["elems"] if not el["hid"] and keep.isdisjoint(el["nodes"])]
        self._hide_elems(els)
        return len(els)

    def undo_hide(self):
        if self.hide_stack:
            g = self.hide_stack.pop()
            self._unhide(g)
            self.mark_dirty()
            self.owner.hidden_changed("unhide")

    def unhide_all(self):
        """Hepsini goster: tek turda bayraklar sifirlanir (eleman eleman guncelleme yok)."""
        if self.hide_stack or self.n_hidden:
            for el in self.model["elems"]:
                el["hid"] = False
            self.hide_stack = []
            self.n_hidden = 0
            self.hid_nodes = set()
            self.vis_nodes = None
            self.node_cnt = None
            self.owner.hides_cleared()
            self.mark_dirty()
            self.owner.hidden_changed("unhide")

    # ----- gridler (ilk kullanimda kurulur) -----
    def _build_grids(self, model, dn, c):
        """Node ve eleman icin tiklama gridleri (arka plan thread'inde kurulur)."""
        try:
            ng = {}
            for nid, (x, y) in dn.items():
                ng.setdefault((int(math.floor(x / c)), int(math.floor(y / c))), []).append(nid)
            eg = {}
            for k, el in enumerate(model["elems"]):
                x0, x1, y0, y1 = el["bb"]
                for a in range(int(math.floor(x0 / c)), int(math.floor(x1 / c)) + 1):
                    for b in range(int(math.floor(y0 / c)), int(math.floor(y1 / c)) + 1):
                        eg.setdefault((a, b), []).append(k)
            if self.model is model:
                self._ngrid, self._egrid = ng, eg
        except Exception:
            pass

    def _ensure_grids(self):
        if self._ngrid is not None:
            return
        self.Cursor = Cursors.WaitCursor
        try:
            th = self._grid_thread
            if th is not None and th.is_alive():
                th.join()
            if self._ngrid is None:
                self._build_grids(self.model, self.dn, self._cell)
        finally:
            self._restore_cursor()

    def _restore_cursor(self):
        self.Cursor = Cursors.Hand if self.hide_mode else (Cursors.Cross if (self.box_mode or self.probe_on or self.unsel_mode) else Cursors.Default)

    # ----- gorunum degisimi -----
    def _view_changed(self):
        self._view_gen += 1
        self._moving = True
        self._timer.Stop()
        self._timer.Start()
        self.Invalidate()

    def _on_timer(self, sender, e):                   # hareket durdu (150 ms) -> net cizim baslayabilir
        self._timer.Stop()
        self._moving = False
        self.Invalidate()

    def _on_resize(self, sender, e):
        W, H = self.Width, self.Height
        if (self._last is not None and not self._fit_pending and W > 50 and H > 50
                and self._last[0] > 50 and self._last[1] > 50):
            r = min(float(W) / self._last[0], float(H) / self._last[1])
            self.s *= r
            self.px *= r
            self.py *= r
        if W > 0 and H > 0:
            self._last = (W, H)
        self._view_changed()

    def _L(self):
        """Birim olcekli gorunum matrisi (taban koordinati -> ekran yonu): X / Y ekseni donusu (R2) ve ekran duzlemi donusu (rot)."""
        R = self.R2
        a00, a01, a10, a11 = R[0], -R[1], -R[3], R[4]             # taban Y'si asagi bakar: F * A * F
        c, sn = math.cos(self.rot), math.sin(self.rot)
        return (a00 * c + a01 * sn, -a00 * sn + a01 * c, a10 * c + a11 * sn, -a10 * sn + a11 * c)

    def _mat(self):
        L = self._L()
        s = self.s
        return (s * L[0], s * L[1], s * L[2], s * L[3])

    def rotate_axis(self, axis, deg):
        """Modeli GLOBAL X (0) / Y (1) ekseni etrafinda deg derece doner (sag el kurali); ekran merkezindeki nokta merkezde kalir."""
        if self.model is None:
            return
        self.cx, self.cy = self._to_base(self.Width / 2.0, self.Height / 2.0, self._xf())
        self.px = self.py = 0.0
        self._anim = None
        self.R2 = _ortho(_mmul(self.R2, _rot_axis(axis, math.radians(deg))))
        self._view_changed()

    def _xf(self):
        """Taban (model cizim) koordinatindan ekrana: ekran = M * taban + o  -> (m00, m01, m10, m11, ox, oy)."""
        m00, m01, m10, m11 = self._mat()
        ox = self.Width / 2.0 + self.px - (m00 * self.cx + m01 * self.cy)
        oy = self.Height / 2.0 + self.py - (m10 * self.cx + m11 * self.cy)
        return (m00, m01, m10, m11, ox, oy)

    def _to_base(self, x, y, xf):
        m00, m01, m10, m11, ox, oy = xf
        det = m00 * m11 - m01 * m10
        if abs(det) < 1e-12:
            det = 1e-12
        dx, dy = x - ox, y - oy
        return ((m11 * dx - m01 * dy) / det, (-m10 * dx + m00 * dy) / det)

    def _visible_box(self):
        """Gizlenmemis elemanlarin siniri (Fit bunu sigdirir); gizleme yoksa tum model."""
        if self.n_hidden == 0:
            return self.model["box"]
        x0 = x1 = y0 = y1 = None
        for el in self.model["elems"]:
            if el["hid"]:
                continue
            a0, a1, b0, b1 = el["bb"]
            if x0 is None:
                x0, x1, y0, y1 = a0, a1, b0, b1
            else:
                if a0 < x0:
                    x0 = a0
                if a1 > x1:
                    x1 = a1
                if b0 < y0:
                    y0 = b0
                if b1 > y1:
                    y1 = b1
        return (x0, x1, y0, y1) if x0 is not None else self.model["box"]

    def fit_all(self):
        if self.model is None:
            return
        x0, x1, y0, y1 = self._visible_box()
        self.cx, self.cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        L = self._L()
        pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        xs = [L[0] * (x - self.cx) + L[1] * (y - self.cy) for x, y in pts]
        ys = [L[2] * (x - self.cx) + L[3] * (y - self.cy) for x, y in pts]
        bw, bh = max(xs) - min(xs), max(ys) - min(ys)
        big = max(bw, bh, 1e-12)
        bw, bh = max(bw, 0.25 * big), max(bh, 0.25 * big)
        self.s = min((self.Width - 40.0) / (bw * 1.1), (self.Height - 170.0) / (bh * 1.1))
        self.px = 0.0
        self.py = -55.0                                # model biraz yukari: altta renk cubugu icin yer
        self._anim = None
        self._view_changed()

    def zoom(self, f, mx, my):
        """Animasyonlu zoom: hedef olcek birikir, imlecin altindaki nokta sabit kalir."""
        bx, by = self._to_base(mx, my, self._xf())
        base = self._anim["target"] if self._anim is not None else self.s
        self._anim = {"mx": float(mx), "my": float(my), "Xa": bx, "Ya": by, "target": max(1e-9, base * f),
                      "s0": self.s, "t0": time.time(), "T": ZOOM_SECONDS}
        self._anim_timer.Start()

    def _anim_state(self, s):
        """Zoom animasyonunda olcek s iken (px, py): imlecin altindaki nokta sabit kalir."""
        a = self._anim
        L = self._L()
        m00, m01, m10, m11 = s * L[0], s * L[1], s * L[2], s * L[3]
        dx, dy = a["Xa"] - self.cx, a["Ya"] - self.cy
        return (a["mx"] - self.Width / 2.0 - (m00 * dx + m01 * dy), a["my"] - self.Height / 2.0 - (m10 * dx + m11 * dy))

    def _at_target(self, fn):
        """fn()'i animasyonun HEDEF gorunumunde calistirir (yoksa guncel gorunumde): hedef konum onceden cizilsin diye."""
        if self._anim is None:
            return fn()
        s0, px0, py0 = self.s, self.px, self.py
        try:
            self.s = self._anim["target"]
            self.px, self.py = self._anim_state(self.s)
            return fn()
        finally:
            self.s, self.px, self.py = s0, px0, py0

    def _on_anim(self, sender, e):
        a = self._anim
        rt = self._rot_target
        if a is None and rt is None:
            self._anim_timer.Stop()
            return
        if rt is not None:
            d = rt - self.rot
            if abs(d) < 0.01:
                self.rot = rt % (2.0 * math.pi)
                self._rot_target = None
            else:
                self.rot += d * 0.35
        if a is not None:
            p = (time.time() - a["t0"]) / a["T"]
            if p >= 1.0:
                new, done = a["target"], True
            else:
                q = 1.0 - (1.0 - p) ** 3                              # yavaslayarak biten (ease-out) hareket, sure sabit
                new, done = a["s0"] * (a["target"] / a["s0"]) ** q, False
            self.s = new
            self.px, self.py = self._anim_state(new)
            if done:
                self._anim = None
        self._view_changed()
        if self._anim is None and self._rot_target is None:
            self._anim_timer.Stop()

    # ----- cizim: agir isler ARKA PLAN thread'inde -----
    # MIP: tum modelin sabit cozunurlukte (en fazla 4096 px) cizilmis hali (uzaklastirilmis gorunum).
    # CACHE: yakinlastirilmis gorunumde ekranda gorunen elemanlarin cizimi.
    # Yeni resim hazirlanirken eski resim olceklenip kaydirilarak gosterilir; hazir olunca yerine gecer.
    def _use_mip(self):
        return self._mip_ok and self.s <= self._mip_ms * 1.02

    def _mip_geom_for(self, L):
        """Mip bitmap'inin boyutu ve donusumu; gorunum matrisi mip'e GOMULUR, boylece zoom / pan hizli (eksene paralel) cizilir."""
        x0, x1, y0, y1 = self.model["box"]
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        ms = self._mip_ms
        pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        xs = [L[0] * (x - cx) + L[1] * (y - cy) for x, y in pts]
        ys = [L[2] * (x - cx) + L[3] * (y - cy) for x, y in pts]
        mw = int((max(xs) - min(xs)) * ms) + 3
        mh = int((max(ys) - min(ys)) * ms) + 3
        ox = 1.0 - ms * (L[0] * cx + L[1] * cy) - ms * min(xs)
        oy = 1.0 - ms * (L[2] * cx + L[3] * cy) - ms * min(ys)
        return mw, mh, (ms * L[0], ms * L[1], ms * L[2], ms * L[3], ox, oy)

    def _sig(self):
        return (self.s, self._L(), self.px, self.py, self.cx, self.cy, self.Width, self.Height)

    def _need_render(self):
        if self.model is None or self.Width < 10 or self.Height < 10 or self._moving:
            return None
        if self._use_mip():
            if self._mip is None or self._mip_cgen != self._content_gen or self._mip_rot != self._L():
                return "mip"
            return None
        if self._cache is None or self._cache_cgen != self._content_gen or self._cache_sig != self._sig():
            return "cache"
        return None

    def _start_job(self, kind):
        if kind == "mip":
            mw, mh, mxf = self._mip_geom_for(self._L())
            job = {"kind": "mip", "s": self._mip_ms, "xf": mxf, "W": mw, "H": mh, "rot": self._L()}
        else:
            job = {"kind": "cache", "s": self.s, "xf": self._xf(), "W": self.Width, "H": self.Height, "sig": self._sig()}
        job["cgen"] = self._content_gen
        job["vgen"] = self._view_gen
        job["alive"] = True
        job["has_t"], job["tmap"] = self.has_t, self.tmap                  # alan verisi: renkler cizim thread'inde hesaplanir
        job["vmin"], job["vmax"] = self.vmin, self.vmax
        self._job = job
        th = threading.Thread(target=self._run_job, args=(job,))
        th.daemon = True
        th.start()

    def _run_job(self, job):
        bmp = None
        try:
            bmp = Bitmap(job["W"], job["H"])
            g = Graphics.FromImage(bmp)
            try:
                g.Clear(self.bg)
                ok = self._draw_model(g, job["xf"], float(job["W"]), float(job["H"]), job["kind"] == "mip", job)
            finally:
                g.Dispose()
            if ok:
                self._result = (job, bmp)
                bmp = None
        except Exception:
            pass
        finally:
            if bmp is not None:
                bmp.Dispose()
            job["alive"] = False

    def _on_poll(self, sender, e):
        try:
            r = self._result
            if r is not None:
                self._result = None
                job, bmp = r
                if job["cgen"] != self._content_gen or self.model is None:
                    bmp.Dispose()
                elif job["kind"] == "mip":
                    old = self._mip
                    self._mip, self._mip_cgen = bmp, job["cgen"]
                    self._mip_rot, self._mip_xf, self._mip_w, self._mip_h = job["rot"], job["xf"], job["W"], job["H"]
                    if old is not None:
                        old.Dispose()
                    self.Invalidate()
                else:
                    old = self._cache
                    self._cache, self._cache_cgen, self._cache_sig = bmp, job["cgen"], job["sig"]
                    self._cs, self._cxf = job["s"], job["xf"]
                    if old is not None:
                        old.Dispose()
                    self.Invalidate()
            if self._job is not None and not self._job["alive"]:
                self._job = None
                self.Invalidate()
            if self._job is None:
                k = self._need_render()
                if k is not None:
                    self._start_job(k)
                    self.Invalidate()
        except Exception:
            pass

    def _minmax_items(self):
        """Gizlenmemis TUM node'larin max / min'i (renk skalasiyla ayni; zoom'dan bagimsiz). Node ekranda degilse etiket cizilmez."""
        ext = self.dext
        if ext is None or ext[1] is None or ext[3] is None:
            return None
        return (ext[1], ext[0], ext[3], ext[2])

    def _draw_callout(self, g, sx, sy, txt, bb, pp, up):
        """Mechanical gibi Max / Min etiketi: node'da isaret noktasi, cizgi ve renkli etiket kutusu (daire yok). Etiket node'a gore SABIT uzaklikta
        durur (kenarlara sigmazsa sadece kutu iceri alinir, cizgi node'a baglanir)."""
        W, H = float(self.Width), float(self.Height)
        sz = g.MeasureString(txt, self.f_probe)
        bw, bh = sz.Width + 12.0, sz.Height + 5.0
        bx = sx + 26.0
        by = sy - 32.0 - bh if up else sy + 32.0
        bx = min(max(4.0, bx), max(4.0, W - bw - 4.0))
        by = min(max(4.0, by), max(4.0, H - bh - 4.0))
        lx = min(max(sx, bx), bx + bw)
        ly = min(max(sy, by), by + bh)
        pw = self.__dict__.get("_p_white")
        if pw is None:
            pw = self._p_white = Pen(Color.White, 1.0)
        g.DrawLine(pp, sx, sy, lx, ly)
        g.FillEllipse(bb, sx - 4.0, sy - 4.0, 8.0, 8.0)
        g.DrawEllipse(pw, sx - 4.0, sy - 4.0, 8.0, 8.0)
        g.FillRectangle(bb, bx, by, bw, bh)
        g.DrawRectangle(pw, bx, by, bw, bh)
        g.DrawString(txt, self.f_probe, self.b_white, bx + 6.0, by + 2.5)

    def _draw_minmax(self, g):
        if not (self.minmax_on and self.has_t):
            return
        mm = self._minmax_items()
        if mm is None:
            return
        m00, m01, m10, m11, ox, oy = self._xf()
        W, H = float(self.Width), float(self.Height)
        nlo, vlo, nhi, vhi = mm
        for tag, nid, v, bb, pp, up in ((u"Max", nhi, vhi, self.b_mmax, self.p_mmax, True), (u"Min", nlo, vlo, self.b_mmin, self.p_mmin, False)):
            p = self.dn.get(nid)
            if p is None or nid in self.hid_nodes or v is None:
                continue
            sx, sy = m00 * p[0] + m01 * p[1] + ox, m10 * p[0] + m11 * p[1] + oy
            if sx < 0.0 or sx > W or sy < 0.0 or sy > H:
                continue
            self._draw_callout(g, sx, sy, u"%s  %.5g   [%d]" % (tag, v * self.fac + self.off, nid), bb, pp, up)

    def _blit(self, g, img, iw, ih, ixf, region=True):
        """img (piksel koordinati ixf ile taban koordinatina bagli) resmini guncel gorunume basar.
        Eksene paralelse (donus ayni) hizli dikdortgen cizimi, degilse paralelkenar cizimi."""
        xf = self._xf()
        W, H = float(self.Width), float(self.Height)
        if region:
            us, vs = [], []
            for (sx, sy) in ((0.0, 0.0), (W, 0.0), (W, H), (0.0, H)):      # ekran kosellerinin resim pikseli karsiligi
                bx, by = self._to_base(sx, sy, xf)
                us.append(ixf[0] * bx + ixf[1] * by + ixf[4])
                vs.append(ixf[2] * bx + ixf[3] * by + ixf[5])
            a0, a1 = max(0.0, min(us)), min(float(iw), max(us))
            b0, b1 = max(0.0, min(vs)), min(float(ih), max(vs))
        else:
            a0, a1, b0, b1 = 0.0, float(iw), 0.0, float(ih)
        if a1 <= a0 or b1 <= b0:
            return

        def fwd(u, v):
            bx, by = self._to_base(u, v, ixf)
            return (xf[0] * bx + xf[1] * by + xf[4], xf[2] * bx + xf[3] * by + xf[5])
        p00, p10, p01 = fwd(a0, b0), fwd(a1, b0), fwd(a0, b1)
        src = RectangleF(a0, b0, a1 - a0, b1 - b0)
        if abs(p10[1] - p00[1]) < 1e-6 and abs(p01[0] - p00[0]) < 1e-6 and p10[0] > p00[0] and p01[1] > p00[1]:
            g.DrawImage(img, RectangleF(p00[0], p00[1], p10[0] - p00[0], p01[1] - p00[1]), src, GraphicsUnit.Pixel)
        else:
            g.DrawImage(img, System.Array[PointF]([PointF(p00[0], p00[1]), PointF(p10[0], p10[1]), PointF(p01[0], p01[1])]),
                        src, GraphicsUnit.Pixel)

    @staticmethod
    def _interp(g, xf, ixf):
        """Resim ekrana yaklasik 1:1 basiliyorsa en yakin komsu (cok hizli), degilse bilinear."""
        try:
            r = math.sqrt(abs(xf[0] * xf[3] - xf[1] * xf[2]) / max(1e-30, abs(ixf[0] * ixf[3] - ixf[1] * ixf[2])))
        except Exception:
            r = 2.0
        g.InterpolationMode = InterpolationMode.NearestNeighbor if 0.8 < r < 1.3 else InterpolationMode.Bilinear

    def _covers(self, iw, ih, ixf):
        """Resim guncel gorunumde tum pencereyi kapliyor mu (eksene paralel degilse False)."""
        xf = self._xf()
        def fwd(u, v):
            bx, by = self._to_base(u, v, ixf)
            return (xf[0] * bx + xf[1] * by + xf[4], xf[2] * bx + xf[3] * by + xf[5])
        p00, p10, p01 = fwd(0.0, 0.0), fwd(float(iw), 0.0), fwd(0.0, float(ih))
        if abs(p10[1] - p00[1]) > 1e-6 or abs(p01[0] - p00[0]) > 1e-6 or p10[0] <= p00[0] or p01[1] <= p00[1]:
            return False
        return p00[0] <= 0.5 and p00[1] <= 0.5 and p10[0] >= self.Width - 0.5 and p01[1] >= self.Height - 0.5

    def _draw_mip(self, g):
        if self._mip is None or self._mip_xf is None:
            return
        g.InterpolationMode = InterpolationMode.Bilinear
        self._blit(g, self._mip, self._mip_w, self._mip_h, self._mip_xf, True)

    def _draw_cache(self, g):
        """Eski cache resmini guncel gorunume (olcek / kaydirma / donus) cevirerek basar."""
        if self._cache is None or self._cxf is None:
            return
        g.InterpolationMode = InterpolationMode.Bilinear
        self._blit(g, self._cache, self._cache.Width, self._cache.Height, self._cxf, False)

    def _draw_base(self, g):
        """Hazir olan en iyi resmi gosterir (hazir degilse eskisini cevirerek); yeni resim arka planda hazirlanir."""
        if self._use_mip():
            if self._mip is not None:
                self._draw_mip(g)
            elif self._cache is not None:
                self._draw_cache(g)
            return
        if self._cache is not None:
            if self._cache_sig == self._sig() and self._cache_cgen == self._content_gen:
                g.DrawImage(self._cache, 0, 0)
            else:
                r = self.s / self._cs
                if (0.2 < r < 5.0) or self._mip is None:
                    self._draw_cache(g)
                else:
                    self._draw_mip(g)
        elif self._mip is not None:
            self._draw_mip(g)

    def _paint(self, sender, e):
        g = e.Graphics
        if self._fit_pending and self.Width > 60 and self.Height > 60:
            self._fit_pending = False
            self.fit_all()
        g.Clear(self.bg)
        if self.model is None:
            g.DrawString(u"Mesh / Temp / Disp dosyasi yuklenmedi.", self.f_ui, self.b_dim, 8.0, 8.0)
            return
        try:
            self._draw_base(g)
            self._draw_selection(g)
            self._draw_probes(g)
        except Exception as ex:
            g.DrawString(u"Draw error: %s" % str(ex), self.f_ui, self.b_red, 8.0, 24.0)
        g.SmoothingMode = SmoothingMode.AntiAlias
        self._draw_minmax(g)
        if self.has_t:
            self._draw_legend(g, self.f_ui)
        if self._rb is not None:
            x0, y0, x1, y1 = self._rb
            g.DrawRectangle(self.p_rb_r if self.unsel_mode else self.p_rb_o, min(x0, x1), min(y0, y1), abs(x1 - x0), abs(y1 - y0))
        self._draw_axes(g)

    def _draw_model(self, g, xf, W, H, mip, job):
        """ARKA PLAN thread'inde calisir (kendi firca / kalemlerini kullanir). Degisiklik olursa False doner (iptal).
        Eleman renkleri burada, sadece cizilen elemanlar icin hesaplanir (alan / time degisimi arayuzu bekletmez)."""
        g.SmoothingMode = SmoothingMode.HighSpeed
        br = [SolidBrush(jet(i / 255.0)) for i in range(256)] + [SolidBrush(Color.LightGray)]
        pm = Pen(Color.FromArgb(70, 70, 70), 1.0)
        mesh_on = self.mesh_on
        has_t = job["has_t"]
        get = job["tmap"].get
        vmin = job["vmin"]
        rng = job["vmax"] - vmin
        m00, m01, m10, m11, ox, oy = xf
        s = math.sqrt(abs(m00 * m11 - m01 * m10))
        gc, gv = job["cgen"], job["vgen"]
        is_cache = not mip
        bx_, by_ = [], []                                              # gorunur alanin taban koordinatindaki sinirlari
        for (sx, sy) in ((-2.0, -2.0), (W + 2.0, -2.0), (W + 2.0, H + 2.0), (-2.0, H + 2.0)):
            b = self._to_base(sx, sy, xf)
            bx_.append(b[0])
            by_.append(b[1])
        vx0, vx1, vy0, vy1 = min(bx_), max(bx_), min(by_), max(by_)

        def ci_of(ws, tv):
            T = 0.0
            for w, v in zip(ws, tv):
                T += w * v
            if rng <= 0:
                return 128
            c = int(255 * (T - vmin) / rng)
            return 0 if c < 0 else (255 if c > 255 else c)
        n = 0
        for el in self.model["elems"]:
            n += 1
            if (n & 511) == 0:
                if self._content_gen != gc or (is_cache and self._view_gen != gv):
                    return False
            if el["hid"]:
                continue
            x0, x1, y0, y1 = el["bb"]
            if x1 < vx0 or x0 > vx1 or y1 < vy0 or y0 > vy1:
                continue
            px = max(x1 - x0, y1 - y0) * s                         # en uzun kenar (ince / uzun elemanlar kaybolmasin)
            ok = False
            if has_t:
                tv = [get(i) for i in el["nodes"]]
                ok = None not in tv
            if px < 1.0:
                ci = ci_of(el["cw"], tv) if ok else 256
                g.FillRectangle(br[ci], m00 * x0 + m01 * y0 + ox - 0.5, m10 * x0 + m11 * y0 + oy - 0.5, 1.6, 1.6)
                continue
            if px < 6.0:
                ci = ci_of(el["cw"], tv) if ok else 256
                pts = System.Array[PointF]([PointF(clampf(m00 * p[0] + m01 * p[1] + ox), clampf(m10 * p[0] + m11 * p[1] + oy)) for p in el["cpoly"]])
                g.FillPolygon(br[ci], pts)
            else:
                for sp in el["subs"]:
                    ci = ci_of(sp["w"], tv) if ok else 256
                    pts = System.Array[PointF]([PointF(clampf(m00 * p[0] + m01 * p[1] + ox), clampf(m10 * p[0] + m11 * p[1] + oy)) for p in sp["pts"]])
                    g.FillPolygon(br[ci], pts)
            if mesh_on and px >= 4.0:
                ring = System.Array[PointF]([PointF(clampf(m00 * p[0] + m01 * p[1] + ox), clampf(m10 * p[0] + m11 * p[1] + oy)) for p in el["outline"]])
                g.DrawPolygon(pm, ring)
        if mip or not self.nodes_on:
            return True
        g.SmoothingMode = SmoothingMode.AntiAlias
        if self.avg_el * s >= 4.0:                                 # node noktalari (Nodes: ON ve yeterince yakinlasinca)
            dark = SolidBrush(Color.FromArgb(40, 40, 40))
            hid = self.hid_nodes
            vis = []
            for nid, (x, y) in self.dn.items():
                sx, sy = m00 * x + m01 * y + ox, m10 * x + m11 * y + oy
                if -10 <= sx <= W + 10 and -10 <= sy <= H + 10 and nid not in hid:
                    vis.append((sx, sy))
            if len(vis) <= 20000:
                for sx, sy in vis:
                    g.FillRectangle(dark, sx - 1.5, sy - 1.5, 3.0, 3.0)
        return True

    def _draw_selection(self, g):
        """Sari = tiklanmis ama listeye eklenmemis (gecici); yesil = listeye eklenmis."""
        show_sel = self.listed_on and bool(self.sel)
        if not self.pend and not show_sel:
            return
        if self._moving and ((len(self.sel) if show_sel else 0) + len(self.pend)) > 1500:     # hareket sirasinda buyuk secim isaretleri atlanir (akici zoom)
            return
        m00, m01, m10, m11, ox, oy = self._xf()
        W, H = float(self.Width), float(self.Height)
        dn = self.dn
        hid = self.hid_nodes
        g.SmoothingMode = SmoothingMode.AntiAlias
        for grp, brush, pen in ((self.pend, self.b_pend, self.p_pend), (self.sel if self.listed_on else (), self.b_green, self.p_glow)):
            if not grp:
                continue
            vis = []
            for nid in grp:
                p = dn.get(nid)
                if p is None or nid in hid:
                    continue
                sx, sy = m00 * p[0] + m01 * p[1] + ox, m10 * p[0] + m11 * p[1] + oy
                if -10 <= sx <= W + 10 and -10 <= sy <= H + 10:
                    vis.append((sx, sy))
            if len(vis) > 3000:
                for sx, sy in vis:
                    g.FillRectangle(brush, sx - 2.0, sy - 2.0, 4.0, 4.0)
            else:
                for sx, sy in vis:
                    g.FillEllipse(brush, sx - 5.5, sy - 5.5, 11.0, 11.0)
                    g.DrawEllipse(pen, sx - 5.5, sy - 5.5, 11.0, 11.0)

    def _draw_probes(self, g):
        if not self.probes:
            return
        m00, m01, m10, m11, ox, oy = self._xf()
        W, H = float(self.Width), float(self.Height)
        g.SmoothingMode = SmoothingMode.AntiAlias
        for nid in self.probes:
            p = self.dn.get(nid)
            if p is None or nid in self.hid_nodes:
                continue
            sx, sy = m00 * p[0] + m01 * p[1] + ox, m10 * p[0] + m11 * p[1] + oy
            g.DrawEllipse(self.p_probe, sx - 7.0, sy - 7.0, 14.0, 14.0)
            lines = self.probe_text.get(nid) or [u"Node %d" % nid]
            w, h = 0.0, 0.0
            hs = []
            for ln in lines:
                sz = g.MeasureString(ln, self.f_probe)
                w = max(w, sz.Width)
                h += sz.Height
                hs.append(sz.Height)
            bx = min(max(4.0, sx + 12.0), max(4.0, W - w - 14.0))
            by = min(max(4.0, sy - h - 10.0), max(4.0, H - h - 10.0))
            g.FillRectangle(self.b_probe_bg, bx, by, w + 8.0, h + 4.0)
            g.DrawRectangle(self.p_probe, bx, by, w + 8.0, h + 4.0)
            yy = by + 2.0
            for ln, hh in zip(lines, hs):
                g.DrawString(ln, self.f_probe, self.b_dark, bx + 4.0, yy)
                yy += hh

    def _arrow(self, g, pen, brush, ox, oy, dx, dy, L, label):
        tx, ty = ox + dx * L, oy + dy * L
        g.DrawLine(pen, ox, oy, tx, ty)
        qx, qy = -dy, dx
        g.FillPolygon(brush, System.Array[PointF]([PointF(tx + dx * 10.0, ty + dy * 10.0),
                                                   PointF(tx - dx * 3.0 + qx * 6.0, ty - dy * 3.0 + qy * 6.0),
                                                   PointF(tx - dx * 3.0 - qx * 6.0, ty - dy * 3.0 - qy * 6.0)]))
        g.DrawString(label, self.f_axis, brush, tx + dx * 20.0 - 9.0, ty + dy * 20.0 - 13.0)

    def _draw_axes(self, g):
        """Sol altta eksen takimi: X (kirmizi), Y (yesil); model donunce / egilince birlikte doner."""
        H = float(self.Height)
        ox, oy, L = 76.0, H - 76.0, 38.0
        M = self._L()                                    # taban (X, -Y) -> ekran yonu
        g.SmoothingMode = SmoothingMode.AntiAlias
        self._arrow(g, self.p_axx, self.b_axx, ox, oy, -M[1], -M[3], L, u"X")       # X = radyal: dikey eksen
        self._arrow(g, self.p_axy, self.b_axy, ox, oy, M[0], M[2], L, u"Y")         # Y = eksenel: yatay eksen

    def _draw_legend(self, g, f):
        """Yatay renk cubugu ekranin altinda. Ustte: ne gosterildigi (buyuk) ve SABIT Min / Max (gorunen node'larin veri uclari);
        cubugun altinda: renk skalasi etiketleri (skala her time / gizleme degisiminde otomatik: mavi = min, kirmizi = max).
        Cubuk bir bitmap'e bir kez cizilir, her paint'te tek DrawImage ile basilir."""
        W, H = float(self.Width), float(self.Height)
        M = 64.0
        LH = 120
        avail = max(2.0 * M + 80.0, W - 150.0 - 16.0)
        pw = min(avail, 780.0 + 2.0 * M)
        bw = pw - 2.0 * M
        px0 = 150.0 + (avail - pw) / 2.0
        top = H - LH
        fac, off = self.fac, self.off
        key = (self.title, round(self.vmin, 9), round(self.vmax, 9), round(off, 6), round(fac, 9), self.dext, int(pw))
        if key != self._leg_key or self._leg_bmp is None:
            if self._leg_bmp is not None:
                self._leg_bmp.Dispose()
            bmp = Bitmap(int(pw), LH)
            lg = Graphics.FromImage(bmp)
            try:
                lg.Clear(Color.FromArgb(236, 255, 255, 255))
                lg.SmoothingMode = SmoothingMode.AntiAlias
                lg.DrawString(self.title, self.f_leg_title, self.b_black, 14.0, 4.0)
                if self.dext is not None:
                    smin = u"Min  %.5g" % (self.dext[0] * fac + off)
                    smax = u"Max  %.5g" % (self.dext[2] * fac + off)
                    lg.DrawString(smin, self.f_leg, self.b_cmin, M, 34.0)
                    szx = lg.MeasureString(smax, self.f_leg)
                    lg.DrawString(smax, self.f_leg, self.b_cmax, M + bw - szx.Width, 34.0)
                yb, bh = 66.0, 20.0
                n = 128
                seg = bw / n
                for k in range(n):
                    ci = int(255 * k / float(n - 1))
                    lg.FillRectangle(self.brushes[ci], M + k * seg, yb, seg + 1.0, bh)
                lg.DrawRectangle(self.p_gray, M, yb, bw, bh)
                for frac in (0.0, 0.25, 0.5, 0.75, 1.0):
                    val = (self.vmin + (self.vmax - self.vmin) * frac) * fac + off
                    xx = M + bw * frac
                    lg.DrawLine(self.p_black, xx, yb + bh, xx, yb + bh + 5.0)
                    txt = u"%.5g" % val
                    sz = lg.MeasureString(txt, self.f_leg)
                    lx = max(2.0, min(xx - sz.Width / 2.0, pw - sz.Width - 2.0))
                    lg.DrawString(txt, self.f_leg, self.b_black, lx, yb + bh + 5.0)
            finally:
                lg.Dispose()
            self._leg_bmp, self._leg_key = bmp, key
        g.DrawImage(self._leg_bmp, int(px0), int(top))

    # ----- mouse -----
    def _wheel(self, sender, e):
        self.zoom(1.25 if e.Delta > 0 else 0.8, e.X, e.Y)

    def _mdown(self, sender, e):
        self._anim = None
        if self._rot_target is not None:
            self.rot = self._rot_target % (2.0 * math.pi)
            self._rot_target = None
        if e.Button == MouseButtons.Left or e.Button == MouseButtons.Right:
            self._down = (e.X, e.Y, self.px, self.py)
            self._drag = False
            self._btn = e.Button
        elif e.Button == MouseButtons.Middle:
            self._pan = (e.X, e.Y, self.px, self.py)
            self.Cursor = Cursors.SizeAll

    def _mmove(self, sender, e):
        if self._pan is not None:
            x0, y0, p0x, p0y = self._pan
            self.px, self.py = p0x + (e.X - x0), p0y + (e.Y - y0)
            self._view_changed()
            return
        if self._down is None:
            return
        x0, y0, p0x, p0y = self._down
        if not self._drag and math.hypot(e.X - x0, e.Y - y0) > 4:
            self._drag = True
        if not self._drag:
            return
        if self._btn == MouseButtons.Right:                                  # kutu secim: sadece sag tus
            self._rb = (x0, y0, e.X, e.Y)
            self.Invalidate()
        else:
            self.px, self.py = p0x + (e.X - x0), p0y + (e.Y - y0)
            self._view_changed()

    def _mup(self, sender, e):
        if e.Button == MouseButtons.Middle:
            self._pan = None
            self._restore_cursor()
            return
        if self._down is None:
            return
        x0, y0 = self._down[0], self._down[1]
        if self._drag and self._rb is not None:
            xa, xb = sorted((x0, e.X))
            ya, yb = sorted((y0, e.Y))
            m00, m01, m10, m11, ox, oy = self._xf()
            if self.hide_mode:
                hit = []
                for el in self.model["elems"]:
                    if el["hid"]:
                        continue
                    cx, cy = el["c"]
                    sx, sy = m00 * cx + m01 * cy + ox, m10 * cx + m11 * cy + oy
                    if xa <= sx <= xb and ya <= sy <= yb:
                        hit.append(el)
                self._hide_elems(hit)
            elif self.unsel_mode:
                hit = set()
                for nid in (self.sel | self.pend):
                    p = self.dn.get(nid)
                    if p is None:
                        continue
                    sx, sy = m00 * p[0] + m01 * p[1] + ox, m10 * p[0] + m11 * p[1] + oy
                    if xa <= sx <= xb and ya <= sy <= yb:
                        hit.add(nid)
                if hit:
                    self.owner.push_undo()
                    self.sel -= hit
                    self.pend -= hit
                    self.owner.selection_changed()
            else:
                hid = self.hid_nodes
                hit = set()
                for nid, (x, y) in self.dn.items():
                    sx, sy = m00 * x + m01 * y + ox, m10 * x + m11 * y + oy
                    if xa <= sx <= xb and ya <= sy <= yb and nid not in hid:
                        hit.add(nid)
                new = hit - self.sel - self.pend                      # kutu secim: gecici (sari) isaret
                if new:
                    self.owner.push_undo()
                    self.pend |= new
                    self.owner.selection_changed()
        elif not self._drag and self._btn == MouseButtons.Left:
            if self.hide_mode:
                el = self._pick_elem(x0, y0)
                if el is not None:
                    self._hide_elems([el])
            elif self.probe_on:
                nid = self._find_node(x0, y0)
                if nid is not None:
                    self.owner.probe_toggle(nid)
            elif self.unsel_mode:
                nid = self._find_node(x0, y0, self.sel | self.pend)
                if nid is not None:
                    self.owner.push_undo()
                    self.sel.discard(nid)
                    self.pend.discard(nid)
                    self.owner.selection_changed()
            else:
                self._pick(x0, y0)
        self._btn = None
        self._down = None
        self._drag = False
        self._rb = None
        self.Invalidate()

    def _pick_elem(self, mx, my):
        self._ensure_grids()
        X, Y = self._to_base(mx, my, self._xf())
        c = self._cell
        els = self.model["elems"]
        best = None
        for k in self._egrid.get((int(math.floor(X / c)), int(math.floor(Y / c))), []):
            e = els[k]
            if e["hid"]:
                continue
            x0, x1, y0, y1 = e["bb"]
            if x0 <= X <= x1 and y0 <= Y <= y1 and point_in_poly(X, Y, e["cpoly"]):
                best = e
        return best

    def _find_node(self, mx, my, only=None):
        """Imlece en yakin (gorunen) node id'si (12 px icinde) veya None."""
        self._ensure_grids()
        xf = self._xf()
        m00, m01, m10, m11, ox, oy = xf
        X, Y = self._to_base(mx, my, xf)
        cell = self._cell
        k = int(math.ceil((12.0 / self.s) / cell))
        if (2 * k + 1) ** 2 > 600:
            cands = list(self.dn.keys())
        else:
            ci, cj = int(math.floor(X / cell)), int(math.floor(Y / cell))
            cands = []
            for a in range(ci - k, ci + k + 1):
                for b in range(cj - k, cj + k + 1):
                    lst = self._ngrid.get((a, b))
                    if lst:
                        cands.extend(lst)
        hid = self.hid_nodes
        best, bn = 12.0, None
        for nid in cands:
            if nid in hid or (only is not None and nid not in only):
                continue
            x, y = self.dn[nid]
            d = math.hypot(m00 * x + m01 * y + ox - mx, m10 * x + m11 * y + oy - my)
            if d < best:
                best, bn = d, nid
        return bn

    def _pick(self, mx, my):
        """Tiklama: node GECICI (sari) isaretlenir / isareti kalkar; zaten listede olana dokunmaz.
        Node olmayan bos bir yere tiklamak gecici (sari) secimi iptal eder."""
        bn = self._find_node(mx, my)
        if bn is None:
            if self.pend:
                self.owner.push_undo()
                self.pend = set()
                self.owner.selection_changed(False)
            return
        if self.listed_on and bn in self.sel:
            return
        self.owner.push_undo()
        if bn in self.pend:
            self.pend.discard(bn)
        else:
            self.pend.add(bn)
        self.owner.selection_changed(False)

# ---------------------------------------------------------------
# 3D = NODE BULUTU: Z koordinati olan mesh 3D sayilir; elemanlar okunmaz, sadece node'lar cizilir
# ---------------------------------------------------------------
import array as _arrmod
_arr = _arrmod.array
PREVIEW_POINTS = 30000         # donerken cizilen en fazla nokta sayisi (hareket bitince TUM node'lar cizilir)
PREVIEW_SCALE = 0.5                                  # zoom / kaydirma / donme sirasindaki onizleme karesinin cozunurluk orani
ZOOM_SECONDS = 0.17                                   # tekerlek adimi zoom animasyonunun suresi
BIG_SEL = 3000                 # bundan fazla secili node: secim renkleri cizimin icine islenir

class NodeTable(object):
    """Node koordinatlari (kompakt diziler). nodes[nid] -> (X, Y, Z). Numaralar 1..N ardisiksa dict kullanilmaz."""
    def __init__(self, ids, X, Y, Z):
        self.ids, self.X, self.Y, self.Z = ids, X, Y, Z
        n = len(ids)
        self.first = ids[0] if n else 1
        c = True
        first = self.first
        for i in range(n):
            if ids[i] != first + i:
                c = False
                break
        self.contig = c
        self._map = None

    def index(self, nid):
        if self.contig:
            i = nid - self.first
            return i if 0 <= i < len(self.ids) else -1
        if self._map is None:
            self._map = dict((v, i) for i, v in enumerate(self.ids))
        return self._map.get(nid, -1)

    def id_of(self, i):
        return i + self.first if self.contig else self.ids[i]

    def __getitem__(self, nid):
        i = self.index(nid)
        if i < 0:
            raise KeyError(nid)
        return (self.X[i], self.Y[i], self.Z[i])

    def __contains__(self, nid):
        return self.index(nid) >= 0

    def __len__(self):
        return len(self.ids)

    def keys(self):
        return self.ids

class AllNodes(object):
    """Modeldeki tum node'lar (model['used']): uyelik testi ve uzunluk."""
    def __init__(self, nt):
        self.nt = nt

    def __contains__(self, nid):
        return self.nt.index(nid) >= 0

    def __len__(self):
        return len(self.nt)

    def __iter__(self):
        return iter(self.nt.ids)

class ElemCount(object):
    def __init__(self, n):
        self.n = n

    def __len__(self):
        return self.n


def _mmul(A, B):
    return tuple(A[3 * i] * B[j] + A[3 * i + 1] * B[3 + j] + A[3 * i + 2] * B[6 + j] for i in range(3) for j in range(3))

def _rot_axis(axis, a):
    """Eksen (0 = X, 1 = Y, 2 = Z) etrafinda a radyan donus matrisi (sag el kurali)."""
    c, s_ = math.cos(a), math.sin(a)
    if axis == 0:
        return (1.0, 0.0, 0.0, 0.0, c, -s_, 0.0, s_, c)
    if axis == 1:
        return (c, 0.0, s_, 0.0, 1.0, 0.0, -s_, 0.0, c)
    return (c, -s_, 0.0, s_, c, 0.0, 0.0, 0.0, 1.0)

def _ortho(R):
    """Tekrarlanan carpimlardaki kucuk sapmayi giderir (satirlari birim ve dik yapar)."""
    def nrm(v):
        L = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]) or 1.0
        return (v[0] / L, v[1] / L, v[2] / L)

    def crs(a, b):
        return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    z = nrm(R[6:9])
    x = nrm(crs(R[3:6], z))
    y = crs(z, x)
    return x + y + z

def _R_azel(az, el):
    ca, sa = math.cos(az), math.sin(az)
    ce, se = math.cos(el), math.sin(el)
    return (ca, -sa, 0.0, se * sa, se * ca, ce, -ce * sa, -ce * ca, se)

def _look(zv, up):
    z = tuple(float(v) for v in zv)
    x = (up[1] * z[2] - up[2] * z[1], up[2] * z[0] - up[0] * z[2], up[0] * z[1] - up[1] * z[0])
    y = (z[1] * x[2] - z[2] * x[1], z[2] * x[0] - z[0] * x[2], z[0] * x[1] - z[1] * x[0])
    return _ortho(x + y + z)

def _coeffs(R, s, W, H, pan, ctr):
    """Model (X, Y, Z) -> ekran: sx = a0 X + a1 Y + a2 Z + a3, sy = b0 ..., derinlik = c0 ... (ortografik izdusum)."""
    cx, cy, cz = ctr
    ox, oy = W / 2.0 + pan[0], H / 2.0 + pan[1]
    return ((s * R[0], s * R[1], s * R[2], ox - s * (R[0] * cx + R[1] * cy + R[2] * cz)),
            (-s * R[3], -s * R[4], -s * R[5], oy + s * (R[3] * cx + R[4] * cy + R[5] * cz)),
            (R[6], R[7], R[8], -(R[6] * cx + R[7] * cy + R[8] * cz)))


def _same_R(A, B):
    return max(abs(A[i] - B[i]) for i in range(9)) < 1e-9

def jet_rgb(t):
    t = max(0.0, min(1.0, t))
    r = min(1.0, max(0.0, 1.5 - abs(4 * t - 3)))
    g = min(1.0, max(0.0, 1.5 - abs(4 * t - 2)))
    b = min(1.0, max(0.0, 1.5 - abs(4 * t - 1)))
    return (int(r * 255), int(g * 255), int(b * 255))

class NodeKeys(object):
    """view.dn yerine: Select all icin node numaralari (.keys())."""
    def __init__(self, nt):
        self.nt = nt

    def keys(self):
        return self.nt.ids

    def __len__(self):
        return len(self.nt)

class HidNodesCloud(object):
    """view.hid_nodes: gizlenen node'lar."""
    def __init__(self, view):
        self.v = view

    def __contains__(self, nid):
        v = self.v
        if v.n_hidden == 0 or v.nhid is None:
            return False
        i = v.model["nodes"].index(nid)
        return i < 0 or bool(v.nhid[i])

class PointCloudView(SceneView):
    """3D gorunum = NODE BULUTU: her node bir nokta (elemanlar / yuzeyler kullanilmaz). Yazilim z-tamponu: ayni piksel hucresine dusen
    noktalardan en yakin olan cizilir (ic node'lar on yuzeyin arkasinda gizlenir). Renk = contour, hafif derinlik golgesi. Gizleme node'lari
    gizler. Sol tus surukle = dondur, orta tus (veya Ctrl+sol) = kaydir, tekerlek = zoom, sag tus surukle = kutu secim, tiklama = node sec.
    Dondururken seyreltilmis (az noktali) hizli onizleme, durunca tum noktalar."""
    def __init__(self, owner):
        SceneView.__init__(self, owner)
        self.R = _R_azel(math.radians(-35.0), math.radians(28.0))       # gorunum (dondurme) matrisi: satirlar = ekran sag, yukari, kameraya
        self.s3 = 1.0                                 # piksel / model birimi
        self.pan3 = [0.0, -40.0]
        self.ctr3 = (0.0, 0.0, 0.0)
        self.rad3 = 1.0
        self._z3 = None                               # zoom animasyonu
        self._img3_px = None                          # son resmin piksel dizisi + boyutu (kendi olcekleyicimiz icin)
        self._img3_pw = self._img3_ph = 0
        self._bk3_px = None                           # hareket sirasinda arkada tutulan onceki resim (+ boyutu, imzasi, olcegi)
        self._bk3_w = self._bk3_h = 0
        self._bk3_sig = None
        self._bk3_k = 1.0
        self._img3 = None
        self._img3_sig = None
        self._img3_mode = None
        self._img3_cgen = -1
        self._img3_hv = -1
        self._img3_selv = None
        self._img3_big = False
        self._job3 = None
        self._res3 = None
        self._n_full = None                           # son TAM cizimde ekrandaki (gizlenmemis) node sayisi
        self.sel_version = 0                          # secim her degistiginde artar (ViewerForm.selection_changed)
        self._hide_ver = 0
        self._g3 = None
        self.nhid = None                              # node gizli bayragi (bytearray)
        self.p_azz = Pen(Color.FromArgb(90, 150, 255), 3.0)
        self.b_azz = SolidBrush(Color.FromArgb(90, 150, 255))
        self.hid_nodes = HidNodesCloud(self)

    def _selsig(self):
        return (self.sel_version, self.listed_on)

    def _bigsel(self):
        return (len(self.pend) + (len(self.sel) if self.listed_on else 0)) > BIG_SEL

    def _rot9(self):
        return self.R

    def _vsig3(self):
        return (self.R, self.s3, self.pan3[0], self.pan3[1], self.ctr3, self.Width, self.Height)

    def _aff(self, sig=None):
        """Son cizimin (resim) guncel gorunume (kaydirma / zoom) donusumu: (olcek, ofset x, ofset y)."""
        if sig is None:
            sig = self._img3_sig
        if sig is None:
            return (1.0, 0.0, 0.0)
        R0, s_img, px_img, py_img, ctr, W0, H0 = sig
        if _same_R(R0, self.R) and ctr == self.ctr3 and W0 == self.Width and H0 == self.Height:
            r = self.s3 / s_img
            cxs, cys = self.Width / 2.0, self.Height / 2.0
            return (r, cxs + self.pan3[0] - r * (cxs + px_img), cys + self.pan3[1] - r * (cys + py_img))
        return (1.0, 0.0, 0.0)

    def project(self, X, Y, Z):
        """Model noktasi -> ekran (x, y, derinlik) (guncel gorunum)."""
        r = self._rot9()
        cx, cy, cz = self.ctr3
        x, y, z = X - cx, Y - cy, Z - cz
        return (self.Width / 2.0 + self.pan3[0] + self.s3 * (r[0] * x + r[1] * y + r[2] * z),
                self.Height / 2.0 + self.pan3[1] - self.s3 * (r[3] * x + r[4] * y + r[5] * z),
                r[6] * x + r[7] * y + r[8] * z)

    def _commit_hide(self):
        self._hide_ver += 1
        self._vis_cache = None
        self.mark_dirty()

    def visible_nodes(self):
        nt = self.model["nodes"]
        return [nt.id_of(i) for i in self._visible_node_indices()]

    def _visible_box3(self):
        m = self.model
        if self.n_hidden == 0:
            return m["box3"]
        nt = m["nodes"]
        idx = list(self._visible_node_indices())
        if not idx:
            return m["box3"]
        xs = [nt.X[i] for i in idx]
        ys = [nt.Y[i] for i in idx]
        zs = [nt.Z[i] for i in idx]
        return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))

    def fit_all(self):
        """Ekranda kalan (gizlenmemis) kismi sigdirir."""
        if self.model is None:
            return
        x0, x1, y0, y1, z0, z1 = self._visible_box3()
        self.ctr3 = ((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0)
        self.rad3 = max(0.5 * math.sqrt((x1 - x0) ** 2 + (y1 - y0) ** 2 + (z1 - z0) ** 2), 1e-12)
        self.s3 = 0.5 * min(self.Width - 40.0, self.Height - 170.0) / self.rad3
        self.pan3 = [0.0, -50.0]
        self._z3 = None
        self._view_changed()

    def rotate_axis(self, axis, deg):
        """Modeli GLOBAL X / Y / Z ekseni (0 / 1 / 2) etrafinda deg derece doner (sag el kurali: + = o eksenin ucundan bakinca saat yonu tersi)."""
        if self.model is None:
            return
        self._z3 = None
        self.R = _ortho(_mmul(self.R, _rot_axis(axis, math.radians(deg))))
        self._view_changed()

    def set_preset(self, name):
        """iso, +x, -x, +y, -y, +z, -z: kamera o eksenin o tarafindan bakar."""
        if name == "iso":
            self.R = _R_azel(math.radians(-35.0), math.radians(28.0))
        else:
            sg = 1.0 if name[0] == "+" else -1.0
            ax = name[1]
            zv = {"x": (sg, 0.0, 0.0), "y": (0.0, sg, 0.0), "z": (0.0, 0.0, sg)}[ax]
            self.R = _look(zv, (0.0, 1.0, 0.0) if ax == "z" else (0.0, 0.0, 1.0))
        self.fit_all()

    def zoom(self, f, mx, my):
        """Animasyonlu zoom (zamana bagli): hedef olcek birikir, imlecin altindaki nokta sabit kalir."""
        z = self._z3
        base = z["tgt"] if z is not None else self.s3
        self._z3 = {"t0": time.time(), "s0": self.s3, "tgt": max(1e-9, base * f), "mx": float(mx), "my": float(my),
                    "pan0": (self.pan3[0], self.pan3[1]), "T": ZOOM_SECONDS}
        self._anim_timer.Start()

    def _z3_pan(self, s):
        z = self._z3
        k = s / z["s0"]
        dx, dy = z["mx"] - self.Width / 2.0, z["my"] - self.Height / 2.0
        return [dx - (dx - z["pan0"][0]) * k, dy - (dy - z["pan0"][1]) * k]

    def _on_anim(self, sender, e):
        z = self._z3
        if z is None:
            self._anim_timer.Stop()
            return
        p = (time.time() - z["t0"]) / z["T"]
        if p >= 1.0:
            s, done = z["tgt"], True
        else:
            q = 1.0 - (1.0 - p) ** 3
            s, done = z["s0"] * (z["tgt"] / z["s0"]) ** q, False
        self.pan3 = self._z3_pan(s)
        self.s3 = s
        if done:
            self._z3 = None
            self._anim_timer.Stop()
        self._view_changed()

    def _psig3(self):
        """Animasyon varsa HEDEF gorunumun imzasi (hedef onceden cizilir), yoksa guncel imza."""
        z = self._z3
        if z is None:
            return self._vsig3()
        p = self._z3_pan(z["tgt"])
        return (self.R, z["tgt"], p[0], p[1], self.ctr3, self.Width, self.Height)

    def _on_resize(self, sender, e):
        self._view_changed()

    def _wheel(self, sender, e):
        self.zoom(1.2 if e.Delta > 0 else 1.0 / 1.2, e.X, e.Y)

    def _need_render3(self):
        if self.model is None or self.Width < 10 or self.Height < 10:
            return None
        if self._img3 is None:
            return "preview"                           # ilk resim: once hizli onizleme, sonra tum node'lar
        same = (self._img3_sig == self._psig3() and self._img3_cgen == self._content_gen and self._img3_hv == self._hide_ver)
        seldirty = (self._img3_big or self._bigsel()) and self._img3_selv != self._selsig()
        if same and not seldirty and (self._img3_mode == "full" or self._moving):
            return None
        return "preview" if (self._moving or seldirty) else "full"

    def _run_job3(self, job):
        bmp = None
        try:
            bmp = Bitmap(job["W"], job["H"])
            g = Graphics.FromImage(bmp)
            try:
                g.Clear(self.bg)
                res = self._draw_faces(g, job)
            finally:
                g.Dispose()
            if res is not None:
                self._res3 = (job, bmp, res)
                bmp = None
        except Exception:
            pass
        finally:
            if bmp is not None:
                bmp.Dispose()
            job["alive"] = False


    def _on_poll(self, sender, e):
        try:
            r = self._res3
            if r is not None:
                self._res3 = None
                job, bmp, res = r
                ok = self.model is not None and job["cgen"] == self._content_gen and res["hv"] == self._hide_ver
                if ok and job["mode"] == "full" and job["sig"] != self._vsig3():
                    ok = False
                if ok:
                    old, old_sig, old_k, old_cg = self._img3, self._img3_sig, getattr(self, "_img3_k", 1.0), self._img3_cgen
                    old_px = (self._img3_px, self._img3_pw, self._img3_ph)
                    self._img3, self._img3_sig, self._img3_mode, self._img3_cgen = bmp, job["sig"], job["mode"], job["cgen"]
                    self._img3_hv = res["hv"]
                    self._img3_k = res.get("k", 1.0)
                    self._img3_px, self._img3_pw, self._img3_ph = res.get("px"), res.get("pw", 0), res.get("ph", 0)
                    if self._bk3_px is not None:
                        self._recycle_px(self._bk3_px)
                        self._bk3_px = None
                    self._img3_selv, self._img3_big = job["selv"], job["bigsel"]
                    if job["mode"] == "full":
                        self._mm = res["mm"] if (self.minmax_on and self.has_t) else None
                        self._n_full = res["n"]
                    if old_px[0] is not None:
                        if job["mode"] == "preview" and old_sig is not None and old_cg == job["cgen"]:
                            self._bk3_px, self._bk3_w, self._bk3_h, self._bk3_sig, self._bk3_k = old_px[0], old_px[1], old_px[2], old_sig, old_k
                        else:
                            self._recycle_px(old_px[0])
                    if old is not None:
                        self._recycle(old)
                    self.Invalidate()
                else:
                    self._recycle(bmp)
                    if res.get("px") is not None:
                        self._recycle_px(res["px"])
            if self._job3 is not None and not self._job3["alive"]:
                self._job3 = None
            if self._job3 is None and self.model is not None:
                mode = self._need_render3()
                if mode is not None:
                    self._start_job3(mode)
        except Exception:
            pass

    def _draw_img3(self, g):
        if self._img3 is None:
            return
        r, ox, oy = self._aff()
        k = getattr(self, "_img3_k", 1.0)                                   # k < 1: resim yari cozunurlukte (onizleme), buyutulerek cizilir
        if k >= 1.0 and abs(r - 1.0) < 1e-9 and abs(ox) < 1e-6 and abs(oy) < 1e-6:
            g.CompositingMode = CompositingMode.SourceCopy
            g.DrawImage(self._img3, 0, 0)
            g.CompositingMode = CompositingMode.SourceOver
            return
        W, H = float(self.Width), float(self.Height)
        covers = ox <= 0.5 and oy <= 0.5 and ox + self._img3.Width * r / k >= W - 0.5 and oy + self._img3.Height * r / k >= H - 0.5
        if self._img3_px is not None and _NATIVE["fx"] is not None:
            def aff(r_, ox_, oy_, k_):
                q = k_ / r_
                return (q, 0.0, 0.0, q, -ox_ * q + 0.5 * q, -oy_ * q + 0.5 * q)
            layers = []
            if self._bk3_px is not None and not covers:
                r2, ox2, oy2 = self._aff(self._bk3_sig)
                layers.append((self._bk3_px, self._bk3_w, self._bk3_h, aff(r2, ox2, oy2, self._bk3_k), True))
            layers.append((self._img3_px, self._img3_pw, self._img3_ph, aff(r, ox, oy, k), not layers))
            self._present(g, layers)
        else:
            g.InterpolationMode = InterpolationMode.Bilinear
            g.DrawImage(self._img3, RectangleF(ox, oy, self._img3.Width * r / k, self._img3.Height * r / k))

    def _paint(self, sender, e):
        g = e.Graphics
        if self._fit_pending and self.Width > 60 and self.Height > 60:
            self._fit_pending = False
            self.fit_all()
        g.Clear(self.bg)
        if self.model is None:
            g.DrawString(u"Mesh / Temp / Disp dosyasi yuklenmedi.", self.f_ui, self.b_dim, 8.0, 8.0)
            return
        try:
            self._draw_img3(g)
            self._draw_selection(g)
            self._draw_probes(g)
        except Exception as ex:
            g.DrawString(u"Draw error: %s" % str(ex), self.f_ui, self.b_red, 8.0, 24.0)
        g.SmoothingMode = SmoothingMode.AntiAlias
        self._draw_minmax(g)
        if self.has_t:
            self._draw_legend(g, self.f_ui)
        if self._rb is not None:
            x0, y0, x1, y1 = self._rb
            g.DrawRectangle(self.p_rb_r if self.unsel_mode else self.p_rb_o, min(x0, x1), min(y0, y1), abs(x1 - x0), abs(y1 - y0))
        self._draw_axes(g)
        if self._n_full is not None:
            tag = u""
            if getattr(self, "cloud", None) is None and _NATIVE["err"]:
                tag = u"   [fast engine OFF: %s]" % _NATIVE["err"][:90]
            g.DrawString(u"Nodes on screen: %d  |  total: %d%s" % (self._n_full, self.model["nn"] - self.n_hidden, tag), self.f_ui, self.b_dim, 8.0, 6.0)

    def _scr(self, nid):
        """Node'un GUNCEL gorunumdeki ekran konumu (gizliyse None). Cizimden bagimsiz, dogrudan izdusum."""
        nt = self.model["nodes"]
        i = nt.index(nid)
        if i < 0 or (self.nhid is not None and self.nhid[i]):
            return None
        return self.project(nt.X[i], nt.Y[i], nt.Z[i])

    def _draw_selection(self, g):
        show_sel = self.listed_on and bool(self.sel)
        if not self.pend and not show_sel:
            return
        if self._bigsel() or self._img3_big:                   # cok sayida secili node: renkler cizimin icine islenir
            return
        W, H = float(self.Width), float(self.Height)
        g.SmoothingMode = SmoothingMode.AntiAlias
        for grp, brush, pen in ((self.pend, self.b_pend, self.p_pend), (self.sel if self.listed_on else (), self.b_green, self.p_glow)):
            for nid in grp:
                p = self._scr(nid)
                if p is not None and -10 <= p[0] <= W + 10 and -10 <= p[1] <= H + 10:
                    g.FillEllipse(brush, p[0] - 5.5, p[1] - 5.5, 11.0, 11.0)
                    g.DrawEllipse(pen, p[0] - 5.5, p[1] - 5.5, 11.0, 11.0)

    def _draw_probes(self, g):
        if not self.probes:
            return
        W, H = float(self.Width), float(self.Height)
        g.SmoothingMode = SmoothingMode.AntiAlias
        for nid in self.probes:
            p = self._scr(nid)
            if p is None:
                continue
            sx, sy = p[0], p[1]
            g.DrawEllipse(self.p_probe, sx - 7.0, sy - 7.0, 14.0, 14.0)
            lines = self.probe_text.get(nid) or [u"Node %d" % nid]
            w, h = 0.0, 0.0
            hs = []
            for ln in lines:
                sz = g.MeasureString(ln, self.f_probe)
                w = max(w, sz.Width)
                h += sz.Height
                hs.append(sz.Height)
            bx = min(max(4.0, sx + 12.0), max(4.0, W - w - 14.0))
            by = min(max(4.0, sy - h - 10.0), max(4.0, H - h - 10.0))
            g.FillRectangle(self.b_probe_bg, bx, by, w + 8.0, h + 4.0)
            g.DrawRectangle(self.p_probe, bx, by, w + 8.0, h + 4.0)
            yy = by + 2.0
            for ln, hh in zip(lines, hs):
                g.DrawString(ln, self.f_probe, self.b_dark, bx + 4.0, yy)
                yy += hh

    def _draw_minmax(self, g):
        if not (self.minmax_on and self.has_t):
            return
        mm = self._minmax_items()
        if mm is None:
            return
        W, H = float(self.Width), float(self.Height)
        nlo, vlo, nhi, vhi = mm
        for tag, nid, v, bb, pp, up in ((u"Max", nhi, vhi, self.b_mmax, self.p_mmax, True), (u"Min", nlo, vlo, self.b_mmin, self.p_mmin, False)):
            p = self._scr(nid)
            if p is None or v is None or p[0] < 0.0 or p[0] > W or p[1] < 0.0 or p[1] > H:
                continue
            self._draw_callout(g, p[0], p[1], u"%s  %.5g   [%d]" % (tag, v * self.fac + self.off, nid), bb, pp, up)

    def _draw_axes(self, g):
        """Sol altta 3 eksenli takim (X kirmizi, Y yesil, Z mavi); gorunume gore doner."""
        H = float(self.Height)
        ox, oy, L = 76.0, H - 76.0, 38.0
        r = self._rot9()
        g.SmoothingMode = SmoothingMode.AntiAlias
        self._arrow(g, self.p_axx, self.b_axx, ox, oy, r[0], -r[3], L, u"X")
        self._arrow(g, self.p_axy, self.b_axy, ox, oy, r[1], -r[4], L, u"Y")
        self._arrow(g, self.p_azz, self.b_azz, ox, oy, r[2], -r[5], L, u"Z")

    def _mdown(self, sender, e):
        if self._z3 is not None:                                       # tutulan zoom animasyonu: oldugu yerde dur
            self._z3 = None
        self._g3 = {"x": e.X, "y": e.Y, "b": e.Button, "R": self.R, "px": self.pan3[0], "py": self.pan3[1],
                    "drag": False, "ctrl": (Control.ModifierKeys & Keys.Control) == Keys.Control}

    def _mmove(self, sender, e):
        g3 = self._g3
        if g3 is None:
            return
        dx, dy = e.X - g3["x"], e.Y - g3["y"]
        if not g3["drag"] and math.hypot(dx, dy) > 4:
            g3["drag"] = True
        if not g3["drag"]:
            return
        b = g3["b"]
        if b == MouseButtons.Right:
            self._rb = (g3["x"], g3["y"], e.X, e.Y)
            self.Invalidate()
        elif b == MouseButtons.Middle or g3["ctrl"]:
            self.pan3 = [g3["px"] + dx, g3["py"] + dy]
            self._view_changed()
        else:
            self.R = _ortho(_mmul(_rot_axis(0, dy * 0.008), _mmul(_rot_axis(1, dx * 0.008), g3["R"])))      # ekranin yatay / dikey ekseni etrafinda
            self._view_changed()

    def _mup(self, sender, e):
        g3 = self._g3
        if g3 is None:
            return
        self._g3 = None
        x0, y0 = g3["x"], g3["y"]
        if g3["drag"] and self._rb is not None and g3["b"] == MouseButtons.Right:
            xa, xb = sorted((x0, e.X))
            ya, yb = sorted((y0, e.Y))
            self._box_action(xa, xb, ya, yb)
        elif not g3["drag"] and g3["b"] == MouseButtons.Left:
            if self.hide_mode:
                el = self._pick_elem(x0, y0)
                if el is not None:
                    self._hide_elems([el])
            elif self.probe_on:
                nid = self._find_node(x0, y0)
                if nid is not None:
                    self.owner.probe_toggle(nid)
            elif self.unsel_mode:
                nid = self._find_node(x0, y0, self.sel | self.pend)
                if nid is not None:
                    self.owner.push_undo()
                    self.sel.discard(nid)
                    self.pend.discard(nid)
                    self.owner.selection_changed()
            else:
                self._pick(x0, y0)
        self._rb = None
        self.Invalidate()

    def _find_node(self, mx, my, only=None):
        """Imlece en yakin node (12 px icinde; arkada kalanlar dahil hepsi); esitlikte one olan. Guncel gorunumle dogrudan hesaplanir."""
        nt = self.model["nodes"]
        (a0, a1, a2, a3), (b0, b1, b2, b3), (c0, c1, c2, c3) = _coeffs(self.R, self.s3, self.Width, self.Height, self.pan3, self.ctr3)
        nh = self.nhid
        best, bn, bz = 12.0, None, None
        for i, (x, y, z) in enumerate(zip(nt.X, nt.Y, nt.Z)):
            dx = a0 * x + a1 * y + a2 * z + a3 - mx
            if dx > 12.0 or dx < -12.0:
                continue
            dy = b0 * x + b1 * y + b2 * z + b3 - my
            if dy > 12.0 or dy < -12.0 or nh[i]:
                continue
            d = math.hypot(dx, dy)
            if d > best + 1e-9:
                continue
            nid = nt.id_of(i)
            if only is not None and nid not in only:
                continue
            dep = c0 * x + c1 * y + c2 * z
            if d < best - 1e-9 or bn is None or dep > bz:
                best, bn, bz = d, nid, dep
        return bn

    def _nodes_in_box(self, xa, xb, ya, yb):
        """Ekran koordinatlarinda [xa,xb] x [ya,yb] kutusundaki TUM (gizlenmemis) node indeksleri. Her seferinde guncel gorunumle tum node'lar
        projekte edilir: onizleme / eski cizim sonucu kullanilmaz, derinlikten bagimsiz."""
        nt = self.model["nodes"]
        (a0, a1, a2, a3), (b0, b1, b2, b3), c = _coeffs(self.R, self.s3, self.Width, self.Height, self.pan3, self.ctr3)
        nh = self.nhid
        out = []
        for i, (x, y, z) in enumerate(zip(nt.X, nt.Y, nt.Z)):
            u = a0 * x + a1 * y + a2 * z + a3
            if u < xa or u > xb:
                continue
            w = b0 * x + b1 * y + b2 * z + b3
            if w < ya or w > yb:
                continue
            if nh[i]:
                continue
            out.append(i)
        return out

    def _box_action(self, xa, xb, ya, yb):
        """Sag tus kutusu: Hide modunda kutudaki node'lari gizler; Unselect modunda secimden cikarir; yoksa gecici (sari) secer. Kutudaki TUM node'lar."""
        nt = self.model["nodes"]
        inside = self._nodes_in_box(xa, xb, ya, yb)
        if self.hide_mode:
            self._hide_elems(inside)
            return
        inside = set(nt.id_of(i) for i in inside)
        if self.unsel_mode:
            hit = inside & (self.sel | self.pend)
            if hit:
                self.owner.push_undo()
                self.sel -= hit
                self.pend -= hit
                self.owner.selection_changed()
        else:
            new = inside - self.sel - self.pend
            if new:
                self.owner.push_undo()
                self.pend |= new
                self.owner.selection_changed()

    def set_model(self, model):
        self._content_gen += 1
        self._view_gen += 1
        self.model = model
        self.dn = NodeKeys(model["nodes"])
        self.sel = set()
        self.pend = set()
        self.vis_nodes = None
        self.hide_stack = []
        self.nhid = bytearray(model["nn"])
        self.n_hidden = 0
        self._hide_ver += 1
        self.probes = []
        self.probe_text = {}
        self.has_t = False
        self._mm = None
        self._mm_sig = None
        self._n_full = None
        if self._img3 is not None:
            self._img3.Dispose()
        self._img3 = None
        self._img3_sig = None
        self._img3_selv = None
        self._fit_pending = True
        self.Invalidate()

    def _hide_elems(self, idxs):
        nh = self.nhid
        new = [i for i in idxs if not nh[i]]
        if not new:
            return
        self.hide_stack.append(bytearray(nh))
        if len(self.hide_stack) > 25:
            del self.hide_stack[0]
        for i in new:
            nh[i] = 1
        self.n_hidden += len(new)
        self.owner.push_hide()
        self._commit_hide()
        self.owner.hidden_changed("hide")

    def undo_hide(self):
        if not self.hide_stack:
            return
        self.nhid = self.hide_stack.pop()
        self.n_hidden = sum(self.nhid)
        self._commit_hide()
        self.owner.hidden_changed("undo")

    def unhide_all(self):
        if self.n_hidden == 0:
            return
        self.nhid = bytearray(self.model["nn"])
        self.n_hidden = 0
        self.hide_stack = []
        self.owner.hides_cleared()
        self._commit_hide()
        self.owner.hidden_changed("unhide")

    def hide_others(self, keep):
        nt = self.model["nodes"]
        kidx = set(nt.index(n) for n in keep)
        kidx.discard(-1)
        if not kidx:
            return 0
        old = self.n_hidden
        self.hide_stack.append(bytearray(self.nhid))
        if len(self.hide_stack) > 25:
            del self.hide_stack[0]
        nh = bytearray([1]) * self.model["nn"]
        for i in kidx:
            nh[i] = 0
        self.nhid = nh
        self.n_hidden = self.model["nn"] - len(kidx)
        self.owner.push_hide()
        self._commit_hide()
        self.owner.hidden_changed("hide")
        return max(0, self.n_hidden - old)

    def _visible_node_indices(self):
        nn = self.model["nn"]
        if self.n_hidden == 0:
            return range(nn)
        nh = self.nhid
        return [i for i in range(nn) if not nh[i]]

    def _pick_elem(self, mx, my):
        nid = self._find_node(mx, my)
        return None if nid is None else self.model["nodes"].index(nid)

    def _start_job3(self, mode):
        nt = self.model["nodes"]
        ps = self._psig3()                                            # zoom animasyonunda hedef gorunum cizilir
        job = {"mode": mode, "sig": ps, "rot": self._rot9(), "s": ps[1], "pan": (ps[2], ps[3]),
               "ctr": self.ctr3, "W": self.Width, "H": self.Height, "cgen": self._content_gen, "hv": self._hide_ver,
               "vgen": self._view_gen, "has_t": self.has_t, "tmap": self.tmap, "vmin": self.vmin, "vmax": self.vmax,
               "first": nt.first, "contig": nt.contig, "nhid": self.nhid, "rad": self.rad3,
               "pend": self.pend, "sel": self.sel, "showsel": self.listed_on, "bigsel": self._bigsel(), "selv": self._selsig(),
               "track": False, "alive": True}
        self._job3 = job
        th = threading.Thread(target=self._run_job3, args=(job,))
        th.daemon = True
        th.start()

    def _draw_faces(self, g, job):
        """(adi eski: _run_job3 cagirir) TUM gizlenmemis node'lari izdusumle ve ciz. Ayni pikselde, ayni renk / derinlik katmaninda olan node'lar gorsel olarak
        ayni oldugu icin tek cizilir (secim bundan ETKILENMEZ: secim tum node'lar uzerinden ayrica yapilir). Iptalde None."""
        m = self.model
        nt = m["nodes"]
        NX, NY, NZ, ids = nt.X, nt.Y, nt.Z, nt.ids
        first, contig = job["first"], job["contig"]
        nn = m["nn"]
        nh = job["nhid"]
        (a0, a1, a2, a3), (b0, b1, b2, b3), (c0, c1, c2, c3) = _coeffs(job["rot"], job["s"], job["W"], job["H"], job["pan"], job["ctr"])
        W, H = job["W"], job["H"]
        has_t = job["has_t"]
        get = job["tmap"].get
        vmin = job["vmin"]
        rng = job["vmax"] - vmin
        gc, gv = job["cgen"], job["vgen"]
        preview = job["mode"] == "preview"
        pend, sel, showsel, big = job["pend"], job["sel"], job["showsel"], job["bigsel"]
        track = has_t and job["track"] and not preview
        rad = job["rad"] if job["rad"] > 0 else 1.0
        zlo, zk = -rad, 7.0 / (2.0 * rad)
        step = 1
        ps = 3.0 if nn <= 250000 else 2.0
        if preview and nn > PREVIEW_POINTS:
            step = int(math.ceil(nn / float(PREVIEW_POINTS)))
            ps = min(8.0, 2.0 + 0.8 * math.sqrt(step))
        hp = ps * 0.5
        groups = {}
        seen = {}
        lo = hi = None
        nlo = nhi = None
        ic = 0
        count = 0
        for i in range(0, nn, step):
            ic += 1
            if (ic & 131071) == 0 and (self._content_gen != gc or (not preview and self._view_gen != gv)):
                return None
            if nh[i]:
                continue
            x, y, z = NX[i], NY[i], NZ[i]
            sx = a0 * x + a1 * y + a2 * z + a3
            if sx < 0.0 or sx >= W:
                continue
            sy = b0 * x + b1 * y + b2 * z + b3
            if sy < 0.0 or sy >= H:
                continue
            count += 1
            nid = i + first if contig else ids[i]
            ci = 256
            if big and nid in pend:
                ci = 257
            elif big and showsel and nid in sel:
                ci = 258
            elif has_t:
                v = get(nid)
                if v is not None:
                    ci = 128 if rng <= 0 else int(255 * (v - vmin) / rng)
                    ci = 0 if ci < 0 else (255 if ci > 255 else ci)
                    if track:
                        if lo is None or v < lo:
                            lo, nlo = v, nid
                        if hi is None or v > hi:
                            hi, nhi = v, nid
            li = int((c0 * x + c1 * y + c2 * z + c3 - zlo) * zk)
            li = 0 if li < 0 else (7 if li > 7 else li)
            k = (li, ci)
            st = seen.get(k)
            pk = int(sy) * 8192 + int(sx)
            if st is None:
                seen[k] = st = set()
                groups[k] = []
            elif pk in st:
                continue
            st.add(pk)
            groups[k].append(RectangleF(sx - hp, sy - hp, ps, ps))
        g.SmoothingMode = SmoothingMode.HighSpeed
        for k in sorted(groups):                              # uzaktan yakina (derinlik katmanlari)
            li, ci = k
            if ci == 257:
                base, kk = (255, 215, 0), 1.0
            elif ci == 258:
                base, kk = (60, 200, 90), 1.0
            else:
                base = (190, 192, 198) if ci == 256 else jet_rgb(ci / 255.0)
                kk = 0.65 + 0.35 * li / 7.0
            b = SolidBrush(Color.FromArgb(int(base[0] * kk), int(base[1] * kk), int(base[2] * kk)))
            g.FillRectangles(b, System.Array[RectangleF](groups[k]))
            b.Dispose()
        mm = (nlo, lo, nhi, hi) if lo is not None else None
        return {"mm": mm, "n": count, "hv": job["hv"]}


# ---------------------------------------------------------------
# HIZLI MOTOR (C#): 3D node bulutu ve 2D mesh icin okuma, cizim, secim, gizleme - derlenmis kod (milyonlarca node / elemanda Python'dan yuzlerce kat
# hizli). Calisma aninda Mechanical'in kendi .NET derleyicisiyle (CSharpCodeProvider) derlenir; derlenemezse Python yoluna dusulur.
# ---------------------------------------------------------------
SC3_NATIVE_SRC = r'''using System;
using System.IO;
using System.Collections.Generic;
using System.Globalization;
using System.Text.RegularExpressions;

namespace SC3
{
    public static class Fio
    {
        static readonly Regex numRe = new Regex(@"[-+]?(?:\d+\.\d*|\.\d+|\d+)(?:[EeDd][-+]?\d+)?", RegexOptions.Compiled);
        static readonly Regex fortRe = new Regex(@"^([-+]?\d*\.?\d+)([-+]\d+)$", RegexOptions.Compiled);
        public static readonly char[] seps = new char[] { ' ', '\t' };

        public static bool ParseNum(string s, out double v)
        {
            s = s.Replace('d', 'E').Replace('D', 'E');
            if (double.TryParse(s, NumberStyles.Float, CultureInfo.InvariantCulture, out v)) return true;
            Match m = fortRe.Match(s);
            if (m.Success)
                return double.TryParse(m.Groups[1].Value + "E" + m.Groups[2].Value, NumberStyles.Float, CultureInfo.InvariantCulture, out v);
            v = 0.0;
            return false;
        }

        // koordinat satiri: once bosluga gore, olmazsa (bitisik yazilmis sayilar) regex ile
        public static bool ParseXyz(string line, out double x, out double y, out double z)
        {
            x = y = z = 0.0;
            string[] t = line.Split(seps, StringSplitOptions.RemoveEmptyEntries);
            double[] v = new double[3];
            int n = 0;
            bool ok = true;
            for (int i = 0; i < t.Length; i++)
            {
                double d;
                if (!ParseNum(t[i], out d)) { ok = false; break; }
                if (n < 3) v[n] = d;
                n++;
            }
            if (!ok || n < 2)
            {
                n = 0;
                MatchCollection mc = numRe.Matches(line);
                for (int i = 0; i < mc.Count; i++)
                {
                    double d;
                    if (!ParseNum(mc[i].Value, out d)) { n = 0; break; }
                    if (n < 3) v[n] = d;
                    n++;
                }
            }
            if (n < 2) return false;
            x = v[0]; y = v[1]; z = n > 2 ? v[2] : 0.0;
            return true;
        }
    }

    // Node secimi (bit bayraklari): 1 = gecici (sari), 2 = listede (yesil). Hem 3D bulut hem 2D mesh kullanir; hepsi derlenmis kodda
    // (milyonlarca node'da Python kumeleri yerine).
    public abstract class SelBase
    {
        public int N;
        public int[] Ids;
        public byte[] Sel;
        public abstract bool NodeVisible(int i);

        public int SelCount(int mask)
        {
            int n = 0;
            for (int i = 0; i < N; i++) if ((Sel[i] & mask) != 0) n++;
            return n;
        }
        public bool SelHas(int mask, int i) { return i >= 0 && i < N && (Sel[i] & mask) != 0; }
        public void SelSetOne(int mask, int i, bool on)
        {
            if (i < 0 || i >= N) return;
            if (on) Sel[i] |= (byte)mask; else Sel[i] &= (byte)~mask;
        }
        public void SelClear(int mask) { byte m = (byte)~mask; for (int i = 0; i < N; i++) Sel[i] &= m; }
        // idx'teki node'lara bit ekler (excl bitlerinden birine sahip olanlar haric); eklenen sayisi
        public int SelAddIdx(int mask, int[] idx, int excl)
        {
            int n = 0;
            for (int k = 0; k < idx.Length; k++)
            {
                int i = idx[k];
                if (i < 0 || i >= N || (Sel[i] & excl) != 0 || (Sel[i] & mask) != 0) continue;
                Sel[i] |= (byte)mask; n++;
            }
            return n;
        }
        public int SelRemoveIdx(int mask, int[] idx)
        {
            int n = 0;
            for (int k = 0; k < idx.Length; k++)
            {
                int i = idx[k];
                if (i < 0 || i >= N || (Sel[i] & mask) == 0) continue;
                Sel[i] &= (byte)~mask; n++;
            }
            return n;
        }
        public int SelOrMask(int dst, int src)
        {
            int n = 0;
            for (int i = 0; i < N; i++) if ((Sel[i] & src) != 0 && (Sel[i] & dst) == 0) { Sel[i] |= (byte)dst; n++; }
            return n;
        }
        public int SelAndNotMask(int dst, int src)
        {
            int n = 0;
            for (int i = 0; i < N; i++) if ((Sel[i] & src) != 0 && (Sel[i] & dst) != 0) { Sel[i] &= (byte)~dst; n++; }
            return n;
        }
        public int SelMove(int from, int to)
        {
            int n = 0;
            for (int i = 0; i < N; i++) if ((Sel[i] & from) != 0) { Sel[i] = (byte)((Sel[i] & ~from) | to); n++; }
            return n;
        }
        // gorunen tum node'lara bit ekler (excl bitlerine sahip olanlar haric)
        public int SelAllVisible(int mask, int excl)
        {
            int n = 0;
            for (int i = 0; i < N; i++) if (NodeVisible(i) && (Sel[i] & excl) == 0) { Sel[i] |= (byte)mask; n++; }
            return n;
        }
        public byte[] SelSnapshot() { return (byte[])Sel.Clone(); }
        public void SelRestore(byte[] s) { Buffer.BlockCopy(s, 0, Sel, 0, N); }
        public int[] SelIndices(int mask)
        {
            List<int> r = new List<int>();
            for (int i = 0; i < N; i++) if ((Sel[i] & mask) != 0) r.Add(i);
            return r.ToArray();
        }
        public int[] SelIds(int mask)
        {
            List<int> r = new List<int>();
            for (int i = 0; i < N; i++) if ((Sel[i] & mask) != 0) r.Add(Ids[i]);
            return r.ToArray();
        }
        // en kucuk k node numarasi (artan)
        public int[] SelSmallestIds(int mask, int k)
        {
            int[] all = SelIds(mask);
            if (all.Length <= k) { Array.Sort(all); return all; }
            Array.Sort(all);
            int[] r = new int[k];
            Array.Copy(all, r, k);
            return r;
        }
    }
}


namespace SC3
{
    // SC03 3D node bulutu motoru: node okuma, izdusum + z-tamponlu cizim (piksel dizisine), kutu / tiklama secimi, gizleme.
    // Saf yonetilen kod (System.Drawing yok); Python tarafi piksel dizisini Bitmap'e kopyalar.
    public sealed class Cloud : SelBase
    {
        public double[] X, Y, Z;
        public int First;
        public bool Contig;
        public byte[] Hidden;
        public float[] Vals;
        public int BadCount;
        public string BadSample = "";
        public bool Is3D;
        public double MinX, MaxX, MinY, MaxY, MinZ, MaxZ;
        public int LastCount, LastMinIdx, LastMaxIdx;
        public float[] ZBuf;
        public int NE;                  // 3D domain: eleman sayisi (LoadElements cagrilinca)
        public int[] EId;
        public int[] Conn;              // eleman basina 8 node indeksi (-1 = yok)
        public int[] AllConn;           // eleman basina 20'ye kadar node indeksi (orta node'lar dahil; -1 = yok)
        public int[] NodeEl;            // node basina bir eleman (ilk bulunan; -1 = hicbiri)
        public float[] NCat;            // varsa: node basina domain / component renk numarasi + 0.5 (NaN = gri)
        public int[] CatPal;            // 256 renk (ARGB)
        public byte[] NFace;            // varsa: 1 olan node'lar sari tonla vurgulanir (secili domain / component)
        Dictionary<int, int> map;
        readonly object sync = new object();

        public override bool NodeVisible(int i) { return Hidden[i] == 0; }

        // Mesh dosyasinin SADECE node bolumunu okur (eleman kaydina "2" gelince durur).
        public static Cloud Load(string path)
        {
            List<int> ids = new List<int>(1 << 20);
            List<double> xs = new List<double>(1 << 20), ys = new List<double>(1 << 20), zs = new List<double>(1 << 20);
            int bad = 0;
            string sample = "";
            using (StreamReader sr = new StreamReader(path, System.Text.Encoding.ASCII, false, 1 << 20))
            {
                string ln;
                while ((ln = sr.ReadLine()) != null)
                {
                    string[] t = ln.Split(Fio.seps, StringSplitOptions.RemoveEmptyEntries);
                    if (t.Length == 0) continue;
                    if (t[0] == "2" && t.Length >= 2) break;
                    if (t[0] == "1" && t.Length >= 2)
                    {
                        string cl = sr.ReadLine();
                        string gl = sr.ReadLine();
                        if (cl == null || gl == null) break;
                        int id;
                        double x, y, z;
                        if (int.TryParse(t[1], NumberStyles.Integer, CultureInfo.InvariantCulture, out id) && Fio.ParseXyz(cl, out x, out y, out z))
                        {
                            ids.Add(id); xs.Add(x); ys.Add(y); zs.Add(z);
                        }
                        else
                        {
                            bad++;
                            if (sample.Length == 0) { sample = ln.TrimEnd() + "\n" + cl.TrimEnd(); if (sample.Length > 200) sample = sample.Substring(0, 200); }
                        }
                    }
                }
            }
            Cloud c = new Cloud();
            c.N = ids.Count;
            c.Ids = ids.ToArray(); c.X = xs.ToArray(); c.Y = ys.ToArray(); c.Z = zs.ToArray();
            c.BadCount = bad; c.BadSample = sample;
            c.Init();
            return c;
        }

        // 3D domain icin: .mesh'teki eleman kayitlari (eleman basina ilk 8 node; node indekslerine cevrilir). Eleman sayisini dondurur.
        public int LoadElements(string path)
        {
            List<int> eid = new List<int>(1 << 18), conn = new List<int>(1 << 21);
            using (StreamReader sr = new StreamReader(path, System.Text.Encoding.ASCII, false, 1 << 20))
            {
                string ln;
                while ((ln = sr.ReadLine()) != null)
                {
                    string[] t = ln.Split(Fio.seps, StringSplitOptions.RemoveEmptyEntries);
                    if (t.Length < 2) continue;
                    if (t[0] == "1") { sr.ReadLine(); sr.ReadLine(); continue; }
                    if (t[0] != "2") continue;
                    string hl = sr.ReadLine();
                    if (hl == null) break;
                    string[] h = hl.Split(Fio.seps, StringSplitOptions.RemoveEmptyEntries);
                    int cnt, e;
                    if (h.Length == 0 || !int.TryParse(h[0], NumberStyles.Integer, CultureInfo.InvariantCulture, out cnt)
                        || !int.TryParse(t[1], NumberStyles.Integer, CultureInfo.InvariantCulture, out e)) continue;
                    int[] row = new int[20];
                    for (int k = 0; k < 20; k++) row[k] = -1;
                    int got = 0;
                    while (got < cnt)
                    {
                        string nl = sr.ReadLine();
                        if (nl == null) break;
                        string[] q = nl.Split(Fio.seps, StringSplitOptions.RemoveEmptyEntries);
                        for (int k = 0; k < q.Length; k++)
                        {
                            if (got < 20) { int idv; row[got] = int.TryParse(q[k], NumberStyles.Integer, CultureInfo.InvariantCulture, out idv) ? IndexOf(idv) : -1; }
                            got++;
                        }
                    }
                    eid.Add(e);
                    for (int k = 0; k < 20; k++) conn.Add(row[k]);
                }
            }
            NE = eid.Count; EId = eid.ToArray(); AllConn = conn.ToArray();
            Conn = new int[NE * 8];
            for (int e0 = 0; e0 < NE; e0++) for (int k = 0; k < 8; k++) Conn[e0 * 8 + k] = AllConn[e0 * 20 + k];
            NodeEl = new int[N];
            for (int i = 0; i < N; i++) NodeEl[i] = -1;
            for (int e2 = 0; e2 < NE; e2++)
                for (int k = 0; k < 20; k++) { int nd = AllConn[e2 * 20 + k]; if (nd >= 0 && NodeEl[nd] < 0) NodeEl[nd] = e2; }
            return NE;
        }

        // Python tarafindan dizilerle de kurulabilir (test / yedek yol)
        public static Cloud FromArrays(int[] ids, double[] x, double[] y, double[] z)
        {
            Cloud c = new Cloud();
            c.N = ids.Length; c.Ids = ids; c.X = x; c.Y = y; c.Z = z;
            c.Init();
            return c;
        }

        void Init()
        {
            Hidden = new byte[N];
            Sel = new byte[N];
            Vals = new float[N];
            for (int i = 0; i < N; i++) Vals[i] = float.NaN;
            First = N > 0 ? Ids[0] : 1;
            Contig = true;
            for (int i = 0; i < N; i++) if (Ids[i] != First + i) { Contig = false; break; }
            if (!Contig)
            {
                map = new Dictionary<int, int>(N);
                for (int i = 0; i < N; i++) map[Ids[i]] = i;
            }
            if (N > 0)
            {
                MinX = MaxX = X[0]; MinY = MaxY = Y[0]; MinZ = MaxZ = Z[0];
                for (int i = 1; i < N; i++)
                {
                    if (X[i] < MinX) MinX = X[i]; if (X[i] > MaxX) MaxX = X[i];
                    if (Y[i] < MinY) MinY = Y[i]; if (Y[i] > MaxY) MaxY = Y[i];
                    if (Z[i] < MinZ) MinZ = Z[i]; if (Z[i] > MaxZ) MaxZ = Z[i];
                }
                double ext = Math.Max(Math.Max(MaxX - MinX, MaxY - MinY), 1e-12);
                Is3D = (MaxZ - MinZ) > 1e-9 * ext;
            }
        }

        public int IndexOf(int id)
        {
            if (Contig) { int i = id - First; return (i >= 0 && i < N) ? i : -1; }
            int j;
            return map.TryGetValue(id, out j) ? j : -1;
        }

        public int[] IndexMany(int[] ids)
        {
            int[] r = new int[ids.Length];
            for (int k = 0; k < ids.Length; k++) r[k] = IndexOf(ids[k]);
            return r;
        }

        public int[] IdsOf(int[] idx)
        {
            int[] r = new int[idx.Length];
            for (int k = 0; k < idx.Length; k++) r[k] = Ids[idx[k]];
            return r;
        }

        // ---------------- degerler / secim / gizleme ----------------
        public void SetValues(int[] ids, double[] vals)
        {
            lock (sync)
            {
                for (int i = 0; i < N; i++) Vals[i] = float.NaN;
                for (int k = 0; k < ids.Length; k++) { int i = IndexOf(ids[k]); if (i >= 0) Vals[i] = (float)vals[k]; }
            }
        }

        public void ClearValues()
        {
            lock (sync) { for (int i = 0; i < N; i++) Vals[i] = float.NaN; }
        }

        public int HideIdx(int[] idx)
        {
            int n = 0;
            lock (sync) { for (int k = 0; k < idx.Length; k++) { int i = idx[k]; if (i >= 0 && i < N && Hidden[i] == 0) { Hidden[i] = 1; n++; } } }
            return n;
        }

        public int HideAllExcept(int[] keep)
        {
            lock (sync)
            {
                for (int i = 0; i < N; i++) Hidden[i] = 1;
                for (int k = 0; k < keep.Length; k++) { int i = keep[k]; if (i >= 0 && i < N) Hidden[i] = 0; }
            }
            return CountHidden();
        }

        public void ClearHidden() { lock (sync) { Array.Clear(Hidden, 0, N); } }

        public int CountHidden()
        {
            int n = 0;
            for (int i = 0; i < N; i++) if (Hidden[i] != 0) n++;
            return n;
        }

        public byte[] CopyHidden() { lock (sync) { return (byte[])Hidden.Clone(); } }

        public void SetHidden(byte[] h) { lock (sync) { Buffer.BlockCopy(h, 0, Hidden, 0, N); } }

        public int[] HiddenIds()
        {
            List<int> r = new List<int>();
            for (int i = 0; i < N; i++) if (Hidden[i] != 0) r.Add(Ids[i]);
            return r.ToArray();
        }

        // gizlenmemis node'larin sinir kutusu: minx, maxx, miny, maxy, minz, maxz (gizlenmemis yoksa null)
        public double[] VisibleBounds()
        {
            double[] b = null;
            for (int i = 0; i < N; i++)
            {
                if (Hidden[i] != 0) continue;
                if (b == null) b = new double[] { X[i], X[i], Y[i], Y[i], Z[i], Z[i] };
                else
                {
                    if (X[i] < b[0]) b[0] = X[i]; if (X[i] > b[1]) b[1] = X[i];
                    if (Y[i] < b[2]) b[2] = Y[i]; if (Y[i] > b[3]) b[3] = Y[i];
                    if (Z[i] < b[4]) b[4] = Z[i]; if (Z[i] > b[5]) b[5] = Z[i];
                }
            }
            return b;
        }

        // ---------------- izdusum katsayilari ----------------
        // sx = a0 X + a1 Y + a2 Z + a3 ; sy = b0 X + ... ; derinlik = c0 X + ...  (R: 9 sayi, satirlar = ekran sag, yukari, kameraya)
        static double[] Coeffs(double[] R, double s, double W, double H, double panX, double panY, double cx, double cy, double cz)
        {
            double ox = W / 2.0 + panX, oy = H / 2.0 + panY;
            return new double[] {
                s * R[0], s * R[1], s * R[2], ox - s * (R[0] * cx + R[1] * cy + R[2] * cz),
                -s * R[3], -s * R[4], -s * R[5], oy + s * (R[3] * cx + R[4] * cy + R[5] * cz),
                R[6], R[7], R[8], -(R[6] * cx + R[7] * cy + R[8] * cz) };
        }

        // ---------------- cizim ----------------
        // px: W*H ARGB; palette: 256 renk (contour). TUM gizlenmemis node'lar; piksel basina en yakin (z-tampon).
        public int Render(int[] px, int W, int H, double[] R, double s, double panX, double panY, double cx, double cy, double cz,
                          int ps, int bg, int[] palette, bool hasT, double vmin, double vmax, bool bigSel, bool showSel, double rad, bool track)
        {
            lock (sync)
            {
                int total = W * H;
                if (ZBuf == null || ZBuf.Length != total) ZBuf = new float[total];
                float[] zb = ZBuf;
                for (int i = 0; i < total; i++) { px[i] = bg; zb[i] = float.NegativeInfinity; }
                double[] k = Coeffs(R, s, W, H, panX, panY, cx, cy, cz);
                double a0 = k[0], a1 = k[1], a2 = k[2], a3 = k[3], b0 = k[4], b1 = k[5], b2 = k[6], b3 = k[7], c0 = k[8], c1 = k[9], c2 = k[10], c3 = k[11];
                double rng = vmax - vmin;
                double r2 = rad > 0 ? 2.0 * rad : 2.0;
                int count = 0;
                int minI = -1, maxI = -1;
                float lo = float.MaxValue, hi = float.MinValue;
                int off0 = -((ps - 1) / 2);
                int yellow = unchecked((int)0xFFFFD700), green = unchecked((int)0xFF3CC85A), gray = unchecked((int)0xFFBEC0C6);
                for (int i = 0; i < N; i++)
                {
                    if (Hidden[i] != 0) continue;
                    double x = X[i], y = Y[i], z = Z[i];
                    double sx = a0 * x + a1 * y + a2 * z + a3;
                    if (sx < 0.0 || sx >= W) continue;
                    double sy = b0 * x + b1 * y + b2 * z + b3;
                    if (sy < 0.0 || sy >= H) continue;
                    count++;
                    double d = c0 * x + c1 * y + c2 * z + c3;
                    int col;
                    bool shade = true;
                    byte sf = Sel[i];
                    if (bigSel && (sf & 1) != 0) { col = yellow; shade = false; }
                    else if (bigSel && showSel && (sf & 2) != 0) { col = green; shade = false; }
                    else
                    {
                        col = gray;
                        if (NCat != null)
                        {
                            float cv = NCat[i];
                            if (!float.IsNaN(cv) && CatPal != null) col = CatPal[((int)cv) & 255];
                        }
                        else if (hasT)
                        {
                            float v = Vals[i];
                            if (!float.IsNaN(v))
                            {
                                int ci = rng <= 0 ? 128 : (int)(255.0 * (v - vmin) / rng);
                                if (ci < 0) ci = 0; else if (ci > 255) ci = 255;
                                col = palette[ci];
                                if (track)
                                {
                                    if (v < lo) { lo = v; minI = i; }
                                    if (v > hi) { hi = v; maxI = i; }
                                }
                            }
                        }
                    }
                    if (shade)
                    {
                        if (NFace != null && NFace[i] != 0)
                            col = unchecked((int)0xFF000000) | (((((col >> 16) & 255) + 255) / 2) << 16) | (((((col >> 8) & 255) + 215) / 2) << 8) | (((col & 255) + 0) / 2);
                        double t = (d + rad) / r2;
                        if (t < 0.0) t = 0.0; else if (t > 1.0) t = 1.0;
                        double f = 0.65 + 0.35 * t;
                        int r = (int)(((col >> 16) & 255) * f), g = (int)(((col >> 8) & 255) * f), b = (int)((col & 255) * f);
                        col = unchecked((int)0xFF000000) | (r << 16) | (g << 8) | b;
                    }
                    int ix = (int)sx + off0, iy = (int)sy + off0;
                    float fd = (float)d;
                    for (int yy = iy; yy < iy + ps; yy++)
                    {
                        if (yy < 0 || yy >= H) continue;
                        int row = yy * W;
                        for (int xx = ix; xx < ix + ps; xx++)
                        {
                            if (xx < 0 || xx >= W) continue;
                            int p = row + xx;
                            if (fd > zb[p]) { zb[p] = fd; px[p] = col; }
                        }
                    }
                }
                LastCount = count; LastMinIdx = minI; LastMaxIdx = maxI;
                return count;
            }
        }

        // ---------------- secim (cizimden bagimsiz, guncel gorunumle) ----------------
        public int[] BoxSelect(double[] R, double s, double W, double H, double panX, double panY, double cx, double cy, double cz,
                               double xa, double xb, double ya, double yb)
        {
            double[] k = Coeffs(R, s, W, H, panX, panY, cx, cy, cz);
            double a0 = k[0], a1 = k[1], a2 = k[2], a3 = k[3], b0 = k[4], b1 = k[5], b2 = k[6], b3 = k[7];
            List<int> r = new List<int>();
            for (int i = 0; i < N; i++)
            {
                double x = X[i], y = Y[i], z = Z[i];
                double u = a0 * x + a1 * y + a2 * z + a3;
                if (u < xa || u > xb) continue;
                double w = b0 * x + b1 * y + b2 * z + b3;
                if (w < ya || w > yb) continue;
                if (Hidden[i] != 0) continue;
                r.Add(i);
            }
            return r.ToArray();
        }

        // imlece en yakin node (rad piksel icinde); esitlikte one olan. Yoksa -1.
        public int Pick(double[] R, double s, double W, double H, double panX, double panY, double cx, double cy, double cz, double mx, double my, double rad)
        {
            double[] k = Coeffs(R, s, W, H, panX, panY, cx, cy, cz);
            double a0 = k[0], a1 = k[1], a2 = k[2], a3 = k[3], b0 = k[4], b1 = k[5], b2 = k[6], b3 = k[7], c0 = k[8], c1 = k[9], c2 = k[10];
            double best = rad, bz = 0.0;
            int bi = -1;
            for (int i = 0; i < N; i++)
            {
                double x = X[i], y = Y[i], z = Z[i];
                double dx = a0 * x + a1 * y + a2 * z + a3 - mx;
                if (dx > rad || dx < -rad) continue;
                double dy = b0 * x + b1 * y + b2 * z + b3 - my;
                if (dy > rad || dy < -rad || Hidden[i] != 0) continue;
                double d = Math.Sqrt(dx * dx + dy * dy);
                if (d > best + 1e-9) continue;
                double dep = c0 * x + c1 * y + c2 * z;
                if (bi < 0 || d < best - 1e-9 || dep > bz) { best = d; bi = i; bz = dep; }
            }
            return bi;
        }

        // gizlenmemis node'lar arasinda degeri olanlarin min / max node indeksi: {minIdx, maxIdx} (yoksa -1)
        public int[] Extremes()
        {
            int mi = -1, ma = -1;
            float lo = float.MaxValue, hi = float.MinValue;
            for (int i = 0; i < N; i++)
            {
                if (Hidden[i] != 0) continue;
                float v = Vals[i];
                if (float.IsNaN(v)) continue;
                if (v < lo) { lo = v; mi = i; }
                if (v > hi) { hi = v; ma = i; }
            }
            return new int[] { mi, ma };
        }

        // gorunum penceresindeki [0,W) x [0,H) gizlenmemis node'lar arasinda degeri olanlarin min / max node indeksi: {minIdx, maxIdx} (yoksa -1)
        public int[] MinMaxOnScreen(double[] R, double s, double W, double H, double panX, double panY, double cx, double cy, double cz)
        {
            double[] k = Coeffs(R, s, W, H, panX, panY, cx, cy, cz);
            double a0 = k[0], a1 = k[1], a2 = k[2], a3 = k[3], b0 = k[4], b1 = k[5], b2 = k[6], b3 = k[7];
            int mi = -1, ma = -1;
            float lo = float.MaxValue, hi = float.MinValue;
            for (int i = 0; i < N; i++)
            {
                if (Hidden[i] != 0) continue;
                float v = Vals[i];
                if (float.IsNaN(v)) continue;
                double x = X[i], y = Y[i], z = Z[i];
                double u = a0 * x + a1 * y + a2 * z + a3;
                if (u < 0.0 || u >= W) continue;
                double w = b0 * x + b1 * y + b2 * z + b3;
                if (w < 0.0 || w >= H) continue;
                if (v < lo) { lo = v; mi = i; }
                if (v > hi) { hi = v; ma = i; }
            }
            return new int[] { mi, ma };
        }
    }
}


namespace SC3
{
    // 2D mesh motoru: node + eleman okuma, eleman cizimi (konturlu, yazilim rasterizer), gizleme, secim, tiklama.
    // Taban koordinati = (X, -Y) (ekranda Y yukari). Ekran = M * taban + o.
    public sealed class Mesh2D : SelBase
    {
        public double[] X, Y;
        public int First;
        public bool Contig;
        Dictionary<int, int> map;
        public int NE;
        public int[] Conn;      // eleman basina 8: koseler (nc) + orta node'lar (nc, varsa), kalani -1
        public byte[] Nc;       // 3 / 4
        public byte[] HasMid;
        public int[] EId;
        public byte[] EHid;
        public int[] NCnt;      // node basina gorunen eleman sayisi
        public byte[] Used;
        public float[] Vals;
        public byte[] EFace;    // varsa: 1 olan elemanlar sari tonla vurgulanir (domain / component 'yuzu' secimi)
        public byte[] EList;    // varsa: 1 olan elemanlar YESIL tonla vurgulanir (listeye eklenmis domain / component'ler; 'Show listed' acikken)
        public float[] EVal;    // varsa: eleman basina sabit deger (domain / component renkleri); Vals yerine kullanilir
        public double[] Bb;     // eleman basina 4: x0, x1, y0, y1 (taban)
        public double[] Cen;    // eleman basina 2: kose cokgeninin merkezi (taban)
        public double AvgEl, BoxX0, BoxX1, BoxY0, BoxY1;
        public int Skipped, BadNodes;
        public int HiddenElems;
        double[] SX, SY;
        readonly object sync = new object();

        public override bool NodeVisible(int i) { return Used[i] != 0 && NCnt[i] > 0; }

        public int IndexOf(int id)
        {
            if (Contig) { int i = id - First; return (i >= 0 && i < N) ? i : -1; }
            int j;
            return map.TryGetValue(id, out j) ? j : -1;
        }
        public int[] IndexMany(int[] ids)
        {
            int[] r = new int[ids.Length];
            for (int k = 0; k < ids.Length; k++) r[k] = IndexOf(ids[k]);
            return r;
        }
        public int[] IdsOf(int[] idx)
        {
            int[] r = new int[idx.Length];
            for (int k = 0; k < idx.Length; k++) r[k] = Ids[idx[k]];
            return r;
        }

        // ---------------- okuma ----------------
        public static Mesh2D Load(string path)
        {
            List<int> ids = new List<int>(1 << 18);
            List<double> xs = new List<double>(1 << 18), ys = new List<double>(1 << 18);
            List<int> rawIds = new List<int>(1 << 20), rawOff = new List<int>(1 << 18), rawEid = new List<int>(1 << 18);
            int bad = 0;
            using (StreamReader sr = new StreamReader(path, System.Text.Encoding.ASCII, false, 1 << 20))
            {
                string ln;
                while ((ln = sr.ReadLine()) != null)
                {
                    string[] t = ln.Split(Fio.seps, StringSplitOptions.RemoveEmptyEntries);
                    if (t.Length < 2) continue;
                    int k0;
                    if (!int.TryParse(t[0], NumberStyles.Integer, CultureInfo.InvariantCulture, out k0)) continue;
                    if (k0 == 1)
                    {
                        string cl = sr.ReadLine();
                        string gl = sr.ReadLine();
                        if (cl == null || gl == null) break;
                        int id; double x, y, z;
                        if (int.TryParse(t[1], NumberStyles.Integer, CultureInfo.InvariantCulture, out id) && Fio.ParseXyz(cl, out x, out y, out z))
                        { ids.Add(id); xs.Add(x); ys.Add(y); }
                        else bad++;
                    }
                    else if (k0 == 2)
                    {
                        string hl = sr.ReadLine();
                        if (hl == null) break;
                        string[] ht = hl.Split(Fio.seps, StringSplitOptions.RemoveEmptyEntries);
                        int cnt, eid;
                        if (ht.Length == 0 || !int.TryParse(ht[0], NumberStyles.Integer, CultureInfo.InvariantCulture, out cnt) || !int.TryParse(t[1], NumberStyles.Integer, CultureInfo.InvariantCulture, out eid)) continue;
                        int start = rawIds.Count;
                        bool ok = true;
                        int got = 0;
                        while (got < cnt)
                        {
                            string nl = sr.ReadLine();
                            if (nl == null) { ok = false; break; }
                            string[] nt = nl.Split(Fio.seps, StringSplitOptions.RemoveEmptyEntries);
                            for (int q = 0; q < nt.Length && got < cnt; q++)
                            {
                                int v;
                                if (!int.TryParse(nt[q], NumberStyles.Integer, CultureInfo.InvariantCulture, out v)) { ok = false; break; }
                                rawIds.Add(v); got++;
                            }
                            if (!ok) break;
                        }
                        if (!ok) { rawIds.RemoveRange(start, rawIds.Count - start); continue; }
                        rawOff.Add(start); rawEid.Add(eid);
                    }
                }
            }
            Mesh2D m = new Mesh2D();
            m.N = ids.Count; m.Ids = ids.ToArray(); m.X = xs.ToArray(); m.Y = ys.ToArray(); m.BadNodes = bad;
            m.InitNodes();
            m.BuildElements(rawIds, rawOff, rawEid);
            return m;
        }

        void InitNodes()
        {
            First = N > 0 ? Ids[0] : 1;
            Contig = true;
            for (int i = 0; i < N; i++) if (Ids[i] != First + i) { Contig = false; break; }
            if (!Contig) { map = new Dictionary<int, int>(N); for (int i = 0; i < N; i++) map[Ids[i]] = i; }
            Sel = new byte[N]; Used = new byte[N]; NCnt = new int[N]; Vals = new float[N];
            for (int i = 0; i < N; i++) Vals[i] = float.NaN;
        }

        void BuildElements(List<int> raw, List<int> off, List<int> eids)
        {
            int ne = off.Count;
            List<int> conn = new List<int>(ne * 8), eid = new List<int>(ne);
            List<byte> nc = new List<byte>(ne), hm = new List<byte>(ne);
            int skipped = 0;
            int[] rest = new int[4];
            for (int e = 0; e < ne; e++)
            {
                int s = off[e];
                int cnt = (e + 1 < ne ? off[e + 1] : raw.Count) - s;
                int c, mids;
                if (cnt == 3 || cnt == 6) c = 3; else if (cnt == 4 || cnt == 8) c = 4; else { skipped++; continue; }
                mids = cnt - c;
                int[] ix = new int[cnt];
                bool ok = true;
                for (int k = 0; k < cnt; k++) { ix[k] = IndexOf(raw[s + k]); if (ix[k] < 0) { ok = false; break; } }
                if (!ok) { skipped++; continue; }
                int[] row = new int[8];
                for (int k = 0; k < 8; k++) row[k] = -1;
                for (int k = 0; k < c; k++) row[k] = ix[k];
                if (mids > 0)
                {
                    bool[] used = new bool[mids];
                    for (int k = 0; k < c; k++)
                    {
                        int a = ix[k], b = ix[(k + 1) % c];
                        double mx = (X[a] + X[b]) / 2.0, my = (Y[a] + Y[b]) / 2.0;
                        int best = -1; double bd = double.MaxValue;
                        for (int q = 0; q < mids; q++)
                        {
                            if (used[q]) continue;
                            int n = ix[c + q];
                            double d = Math.Sqrt((X[n] - mx) * (X[n] - mx) + (Y[n] - my) * (Y[n] - my));
                            if (d < bd) { bd = d; best = q; }
                        }
                        used[best] = true;
                        row[c + k] = ix[c + best];
                    }
                }
                for (int k = 0; k < 8; k++) conn.Add(row[k]);
                eid.Add(eids[e]); nc.Add((byte)c); hm.Add((byte)(mids > 0 ? 1 : 0));
            }
            NE = eid.Count; Skipped = skipped;
            Conn = conn.ToArray(); EId = eid.ToArray(); Nc = nc.ToArray(); HasMid = hm.ToArray();
            EHid = new byte[NE]; Bb = new double[NE * 4]; Cen = new double[NE * 2];
            double x0 = double.MaxValue, x1 = double.MinValue, y0 = double.MaxValue, y1 = double.MinValue;
            double sumw = 0; int nw = Math.Min(NE, 2000);
            for (int e = 0; e < NE; e++)
            {
                double bx0 = double.MaxValue, bx1 = double.MinValue, by0 = double.MaxValue, by1 = double.MinValue, cx = 0, cy = 0;
                for (int k = 0; k < 8; k++)
                {
                    int n = Conn[e * 8 + k];
                    if (n < 0) continue;
                    double bx = X[n], by = -Y[n];
                    if (bx < bx0) bx0 = bx; if (bx > bx1) bx1 = bx; if (by < by0) by0 = by; if (by > by1) by1 = by;
                    if (k < Nc[e]) { cx += bx; cy += by; }
                    Used[n] = 1; NCnt[n]++;
                }
                Bb[e * 4] = bx0; Bb[e * 4 + 1] = bx1; Bb[e * 4 + 2] = by0; Bb[e * 4 + 3] = by1;
                Cen[e * 2] = cx / Nc[e]; Cen[e * 2 + 1] = cy / Nc[e];
                if (bx0 < x0) x0 = bx0; if (bx1 > x1) x1 = bx1; if (by0 < y0) y0 = by0; if (by1 > y1) y1 = by1;
                if (e < nw) sumw += bx1 - bx0;
            }
            AvgEl = Math.Max(nw > 0 ? sumw / nw : 1.0, 1e-12);
            BoxX0 = x0; BoxX1 = x1; BoxY0 = y0; BoxY1 = y1;
        }

        // ---------------- degerler ----------------
        public void SetValues(int[] ids, double[] vals)
        {
            lock (sync)
            {
                for (int i = 0; i < N; i++) Vals[i] = float.NaN;
                for (int k = 0; k < ids.Length; k++) { int i = IndexOf(ids[k]); if (i >= 0) Vals[i] = (float)vals[k]; }
            }
        }
        public void ClearValues() { lock (sync) { for (int i = 0; i < N; i++) Vals[i] = float.NaN; } }
        public int[] Extremes()
        {
            int mi = -1, ma = -1; float lo = float.MaxValue, hi = float.MinValue;
            for (int i = 0; i < N; i++)
            {
                if (!NodeVisible(i)) continue;
                float v = Vals[i];
                if (float.IsNaN(v)) continue;
                if (v < lo) { lo = v; mi = i; }
                if (v > hi) { hi = v; ma = i; }
            }
            return new int[] { mi, ma };
        }

        // ---------------- gizleme ----------------
        void Recount()
        {
            Array.Clear(NCnt, 0, N);
            int h = 0;
            for (int e = 0; e < NE; e++)
            {
                if (EHid[e] != 0) { h++; continue; }
                for (int k = 0; k < 8; k++) { int n = Conn[e * 8 + k]; if (n >= 0) NCnt[n]++; }
            }
            HiddenElems = h;
        }
        public int HideElems(int[] idx)
        {
            int n = 0;
            lock (sync)
            {
                for (int q = 0; q < idx.Length; q++)
                {
                    int e = idx[q];
                    if (e < 0 || e >= NE || EHid[e] != 0) continue;
                    EHid[e] = 1; n++;
                    for (int k = 0; k < 8; k++) { int nd = Conn[e * 8 + k]; if (nd >= 0) NCnt[nd]--; }
                }
                HiddenElems += n;
            }
            return n;
        }
        // secili node'lara dokunmayan gorunen elemanlari gizler; gizlenen sayisi
        public int HideOthers(int[] keepNodes)
        {
            byte[] keep = new byte[N];
            for (int q = 0; q < keepNodes.Length; q++) { int i = keepNodes[q]; if (i >= 0 && i < N) keep[i] = 1; }
            List<int> hide = new List<int>();
            for (int e = 0; e < NE; e++)
            {
                if (EHid[e] != 0) continue;
                bool touch = false;
                for (int k = 0; k < 8; k++) { int n = Conn[e * 8 + k]; if (n >= 0 && keep[n] != 0) { touch = true; break; } }
                if (!touch) hide.Add(e);
            }
            return HideElems(hide.ToArray());
        }
        // secili node'lardan en az birine dokunan gorunen elemanlari gizler; gizlenen sayisi
        public int HideTouching(int[] nodes)
        {
            byte[] mark = new byte[N];
            for (int q = 0; q < nodes.Length; q++) { int i = nodes[q]; if (i >= 0 && i < N) mark[i] = 1; }
            List<int> hide = new List<int>();
            for (int e = 0; e < NE; e++)
            {
                if (EHid[e] != 0) continue;
                for (int k = 0; k < 8; k++) { int n = Conn[e * 8 + k]; if (n >= 0 && mark[n] != 0) { hide.Add(e); break; } }
            }
            return HideElems(hide.ToArray());
        }
        public void UnhideAll() { lock (sync) { Array.Clear(EHid, 0, NE); Recount(); } }
        public byte[] CopyEHid() { lock (sync) { return (byte[])EHid.Clone(); } }
        public void SetEHid(byte[] h) { lock (sync) { Buffer.BlockCopy(h, 0, EHid, 0, NE); Recount(); } }
        // gizlenmemis elemanlarin sinir kutusu (taban): x0, x1, y0, y1 (yoksa null)
        public double[] VisibleBox()
        {
            double[] b = null;
            for (int e = 0; e < NE; e++)
            {
                if (EHid[e] != 0) continue;
                double a0 = Bb[e * 4], a1 = Bb[e * 4 + 1], c0 = Bb[e * 4 + 2], c1 = Bb[e * 4 + 3];
                if (b == null) b = new double[] { a0, a1, c0, c1 };
                else { if (a0 < b[0]) b[0] = a0; if (a1 > b[1]) b[1] = a1; if (c0 < b[2]) b[2] = c0; if (c1 > b[3]) b[3] = c1; }
            }
            return b;
        }
        public int[] VisibleNodeIds()
        {
            List<int> r = new List<int>();
            for (int i = 0; i < N; i++) if (NodeVisible(i)) r.Add(Ids[i]);
            return r.ToArray();
        }
        public bool IsNodeVisible(int i) { return i >= 0 && i < N && NodeVisible(i); }

        // ---------------- secim / tiklama (ekran = M * taban + o) ----------------
        public int[] BoxNodes(double m00, double m01, double m10, double m11, double ox, double oy, double xa, double xb, double ya, double yb)
        {
            List<int> r = new List<int>();
            for (int i = 0; i < N; i++)
            {
                if (!NodeVisible(i)) continue;
                double bx = X[i], by = -Y[i];
                double sx = m00 * bx + m01 * by + ox;
                if (sx < xa || sx > xb) continue;
                double sy = m10 * bx + m11 * by + oy;
                if (sy < ya || sy > yb) continue;
                r.Add(i);
            }
            return r.ToArray();
        }
        // maske ait (secili) node'lar arasinda en yakin; mask = 0 -> hepsi
        public int PickNode(double m00, double m01, double m10, double m11, double ox, double oy, double mx, double my, double rad, int mask)
        {
            double best = rad; int bi = -1;
            for (int i = 0; i < N; i++)
            {
                if (!NodeVisible(i)) continue;
                if (mask != 0 && (Sel[i] & mask) == 0) continue;
                double bx = X[i], by = -Y[i];
                double dx = m00 * bx + m01 * by + ox - mx;
                if (dx > rad || dx < -rad) continue;
                double dy = m10 * bx + m11 * by + oy - my;
                if (dy > rad || dy < -rad) continue;
                double d = Math.Sqrt(dx * dx + dy * dy);
                if (d <= best) { best = d; bi = i; }
            }
            return bi;
        }
        public int[] ElemsInBox(double m00, double m01, double m10, double m11, double ox, double oy, double xa, double xb, double ya, double yb)
        {
            List<int> r = new List<int>();
            for (int e = 0; e < NE; e++)
            {
                if (EHid[e] != 0) continue;
                double cx = Cen[e * 2], cy = Cen[e * 2 + 1];
                double sx = m00 * cx + m01 * cy + ox, sy = m10 * cx + m11 * cy + oy;
                if (sx >= xa && sx <= xb && sy >= ya && sy <= yb) r.Add(e);
            }
            return r.ToArray();
        }
        public int PickElem(double m00, double m01, double m10, double m11, double ox, double oy, double mx, double my)
        {
            double det = m00 * m11 - m01 * m10;
            if (Math.Abs(det) < 1e-12) det = 1e-12;
            double dx = mx - ox, dy = my - oy;
            double X0 = (m11 * dx - m01 * dy) / det, Y0 = (-m10 * dx + m00 * dy) / det;
            int best = -1;
            for (int e = 0; e < NE; e++)
            {
                if (EHid[e] != 0) continue;
                if (X0 < Bb[e * 4] || X0 > Bb[e * 4 + 1] || Y0 < Bb[e * 4 + 2] || Y0 > Bb[e * 4 + 3]) continue;
                int c = Nc[e];
                bool inside = false;
                int j = c - 1;
                for (int i = 0; i < c; i++)
                {
                    double xi = X[Conn[e * 8 + i]], yi = -Y[Conn[e * 8 + i]], xj = X[Conn[e * 8 + j]], yj = -Y[Conn[e * 8 + j]];
                    if ((yi > Y0) != (yj > Y0) && X0 < (xj - xi) * (Y0 - yi) / (yj - yi) + xi) inside = !inside;
                    j = i;
                }
                if (inside) best = e;
            }
            return best;
        }
        // ekrandaki (pencere icindeki) gorunen node'lar arasinda degeri olanlarin min / max node indeksi
        public int[] MinMaxOnScreen(double m00, double m01, double m10, double m11, double ox, double oy, double W, double H)
        {
            int mi = -1, ma = -1; float lo = float.MaxValue, hi = float.MinValue;
            for (int i = 0; i < N; i++)
            {
                if (!NodeVisible(i)) continue;
                float v = Vals[i];
                if (float.IsNaN(v)) continue;
                double bx = X[i], by = -Y[i];
                double sx = m00 * bx + m01 * by + ox;
                if (sx < 0 || sx > W) continue;
                double sy = m10 * bx + m11 * by + oy;
                if (sy < 0 || sy > H) continue;
                if (v < lo) { lo = v; mi = i; }
                if (v > hi) { hi = v; ma = i; }
            }
            return new int[] { mi, ma };
        }

        // ---------------- sekil fonksiyonlari ----------------
        static readonly double[] CSx = { -1, 1, 1, -1 }, CSy = { -1, -1, 1, 1 };
        static readonly double[] MSx = { 0, 1, 0, -1 }, MSy = { -1, 0, 1, 0 };
        // w: kose (nc) + orta (nc) agirliklari
        static void Shape(int nc, bool mid, double a, double b, double[] w)
        {
            if (nc == 3)
            {
                double L0 = 1.0 - a - b, L1 = a, L2 = b;
                if (mid)
                {
                    w[0] = L0 * (2 * L0 - 1); w[1] = L1 * (2 * L1 - 1); w[2] = L2 * (2 * L2 - 1);
                    w[3] = 4 * L0 * L1; w[4] = 4 * L1 * L2; w[5] = 4 * L2 * L0;
                }
                else { w[0] = L0; w[1] = L1; w[2] = L2; }
                return;
            }
            if (mid)
            {
                for (int k = 0; k < 4; k++) w[k] = 0.25 * (1 + a * CSx[k]) * (1 + b * CSy[k]) * (a * CSx[k] + b * CSy[k] - 1);
                for (int k = 0; k < 4; k++)
                    w[4 + k] = MSx[k] == 0 ? 0.5 * (1 - a * a) * (1 + b * MSy[k]) : 0.5 * (1 + a * MSx[k]) * (1 - b * b);
            }
            else for (int k = 0; k < 4; k++) w[k] = 0.25 * (1 + a * CSx[k]) * (1 + b * CSy[k]);
        }

        // ---------------- cizim ----------------
        int[] cpx; int cW, cH, cBg; double cVmin, cRng; int[] cPal; bool cGray; int cFace;
        static int Tint(int c, int f)
        {
            return f == 2 ? unchecked((int)0xFF2BD34F) : unchecked((int)0xFFFFD700);          // duz parlak renk (1: sari = secim, 2: yesil = listede): alttaki renkten bagimsiz
        }
        static readonly int LightGray = unchecked((int)0xFFD3D3D3);

        int ColorOf(double v)
        {
            if (cRng <= 0) return cPal[128];
            int ci = (int)(255.0 * (v - cVmin) / cRng);
            return cPal[ci < 0 ? 0 : (ci > 255 ? 255 : ci)];
        }

        // ucgen: tepe degerleri v0..v2 (gray ise duz gri); baricentrik dolgu (kenarda ufak tolerans)
        void FillTri(double x0, double y0, double v0, double x1, double y1, double v1, double x2, double y2, double v2, bool gray)
        {
            double minx = Math.Min(x0, Math.Min(x1, x2)), maxx = Math.Max(x0, Math.Max(x1, x2));
            double miny = Math.Min(y0, Math.Min(y1, y2)), maxy = Math.Max(y0, Math.Max(y1, y2));
            int ix0 = (int)Math.Floor(minx - 0.5); int ix1 = (int)Math.Ceiling(maxx + 0.5);
            int iy0 = (int)Math.Floor(miny - 0.5); int iy1 = (int)Math.Ceiling(maxy + 0.5);
            if (ix0 < 0) ix0 = 0; if (iy0 < 0) iy0 = 0; if (ix1 > cW - 1) ix1 = cW - 1; if (iy1 > cH - 1) iy1 = cH - 1;
            if (ix1 < ix0 || iy1 < iy0) return;
            double den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2);
            if (Math.Abs(den) < 1e-12)
            {
                int col = gray ? LightGray : ColorOf((v0 + v1 + v2) / 3.0);
                int cx = (int)((x0 + x1 + x2) / 3.0), cy = (int)((y0 + y1 + y2) / 3.0);
                if (cx >= 0 && cx < cW && cy >= 0 && cy < cH) cpx[cy * cW + cx] = col;
                return;
            }
            double id = 1.0 / den;
            const double tol = -0.02;
            int flat = gray ? LightGray : 0;
            for (int y = iy0; y <= iy1; y++)
            {
                double py = y + 0.5;
                int row = y * cW;
                for (int x = ix0; x <= ix1; x++)
                {
                    double pxx = x + 0.5;
                    double w0 = ((y1 - y2) * (pxx - x2) + (x2 - x1) * (py - y2)) * id;
                    if (w0 < tol) continue;
                    double w1 = ((y2 - y0) * (pxx - x2) + (x0 - x2) * (py - y2)) * id;
                    if (w1 < tol) continue;
                    double w2 = 1.0 - w0 - w1;
                    if (w2 < tol) continue;
                    int cc = gray ? flat : ColorOf(w0 * v0 + w1 * v1 + w2 * v2);
                    cpx[row + x] = cFace != 0 ? Tint(cc, cFace) : cc;
                }
            }
        }

        void Line(double xa, double ya, double xb, double yb, int col)
        {
            int x0 = (int)xa, y0 = (int)ya, x1 = (int)xb, y1 = (int)yb;
            if (Math.Abs(x0) > 20000 || Math.Abs(y0) > 20000 || Math.Abs(x1) > 20000 || Math.Abs(y1) > 20000) return;
            int dx = Math.Abs(x1 - x0), dy = -Math.Abs(y1 - y0), sx = x0 < x1 ? 1 : -1, sy = y0 < y1 ? 1 : -1, err = dx + dy;
            while (true)
            {
                if (x0 >= 0 && x0 < cW && y0 >= 0 && y0 < cH) cpx[y0 * cW + x0] = col;
                if (x0 == x1 && y0 == y1) break;
                int e2 = 2 * err;
                if (e2 >= dy) { err += dy; x0 += sx; }
                if (e2 <= dx) { err += dx; y0 += sy; }
            }
        }

        void Square(double x, double y, int r, int col)
        {
            int ix = (int)x, iy = (int)y;
            for (int yy = iy - r; yy <= iy + r; yy++)
            {
                if (yy < 0 || yy >= cH) continue;
                for (int xx = ix - r; xx <= ix + r; xx++) if (xx >= 0 && xx < cW) cpx[yy * cW + xx] = col;
            }
        }

        public int Render(int[] px, int W, int H, double m00, double m01, double m10, double m11, double ox, double oy, int bg, int[] palette,
                          bool hasT, double vmin, double vmax, bool meshOn, bool nodesOn, bool bigSel, bool showSel)
        {
            lock (sync)
            {
                cpx = px; cW = W; cH = H; cBg = bg; cPal = palette; cVmin = vmin; cRng = vmax - vmin;
                int total = W * H;
                for (int i = 0; i < total; i++) px[i] = bg;
                if (SX == null || SX.Length != N) { SX = new double[N]; SY = new double[N]; }
                for (int i = 0; i < N; i++)
                {
                    double bx = X[i], by = -Y[i];
                    SX[i] = m00 * bx + m01 * by + ox; SY[i] = m10 * bx + m11 * by + oy;
                }
                double sc = Math.Sqrt(Math.Abs(m00 * m11 - m01 * m10));
                int drawn = 0;
                double[] w = new double[8];
                double[] ex = new double[8], ey = new double[8], ev = new double[8];
                int meshCol = unchecked((int)0xFF464646);
                for (int e = 0; e < NE; e++)
                {
                    if (EHid[e] != 0) continue;
                    cFace = (EFace != null && EFace[e] != 0) ? 1 : ((EList != null && EList[e] != 0) ? 2 : 0);
                    int nc = Nc[e];
                    bool mid = HasMid[e] != 0;
                    int nn = mid ? 2 * nc : nc;
                    double minx = double.MaxValue, maxx = double.MinValue, miny = double.MaxValue, maxy = double.MinValue;
                    bool ok = hasT;
                    for (int k = 0; k < nn; k++)
                    {
                        int n = Conn[e * 8 + k];
                        double sx = SX[n], sy = SY[n];
                        ex[k] = sx; ey[k] = sy;
                        if (sx < minx) minx = sx; if (sx > maxx) maxx = sx; if (sy < miny) miny = sy; if (sy > maxy) maxy = sy;
                        if (ok) { float v = EVal != null ? EVal[e] : Vals[n]; if (float.IsNaN(v)) ok = false; else ev[k] = v; }
                    }
                    if (maxx < -2 || minx > W + 2 || maxy < -2 || miny > H + 2) continue;
                    drawn++;
                    double size = Math.Max(maxx - minx, maxy - miny);
                    bool gray = !ok;
                    if (size < 1.0)
                    {
                        double cv = 0;
                        if (ok) { Shape(nc, mid, nc == 3 ? 1.0 / 3.0 : 0.0, nc == 3 ? 1.0 / 3.0 : 0.0, w); for (int k = 0; k < nn; k++) cv += w[k] * ev[k]; }
                        int cx = (int)((minx + maxx) * 0.5), cy = (int)((miny + maxy) * 0.5);
                        if (cx >= 0 && cx < W && cy >= 0 && cy < H) px[cy * W + cx] = cFace != 0 ? Tint(0, cFace) : (gray ? LightGray : ColorOf(cv));
                        continue;
                    }
                    if (size < 6.0)
                    {
                        double cv = 0;
                        if (ok) { Shape(nc, mid, nc == 3 ? 1.0 / 3.0 : 0.0, nc == 3 ? 1.0 / 3.0 : 0.0, w); for (int k = 0; k < nn; k++) cv += w[k] * ev[k]; }
                        FillTri(ex[0], ey[0], cv, ex[1], ey[1], cv, ex[2], ey[2], cv, gray);
                        if (nc == 4) FillTri(ex[0], ey[0], cv, ex[2], ey[2], cv, ex[3], ey[3], cv, gray);
                    }
                    else if (nc == 3 && !mid)
                    {
                        FillTri(ex[0], ey[0], ev[0], ex[1], ey[1], ev[1], ex[2], ey[2], ev[2], gray);
                    }
                    else
                    {
                        int n = mid ? (size < 20.0 ? 2 : 4) : (nc == 3 ? 1 : (size < 20.0 ? 2 : 4));
                        // parametrik izgara: ucgen icin (i,j) i+j<=n, dortgen icin (i,j) 0..n
                        int m = n + 1;
                        double[] gx = new double[m * m], gy = new double[m * m], gv = new double[m * m];
                        bool[] has = new bool[m * m];
                        for (int i = 0; i < m; i++)
                            for (int j = 0; j < m; j++)
                            {
                                if (nc == 3 && i + j > n) continue;
                                double a, b;
                                if (nc == 3) { a = (double)i / n; b = (double)j / n; }
                                else { a = -1.0 + 2.0 * i / n; b = -1.0 + 2.0 * j / n; }
                                Shape(nc, mid, a, b, w);
                                double sx = 0, sy = 0, sv = 0;
                                for (int k = 0; k < nn; k++) { sx += w[k] * ex[k]; sy += w[k] * ey[k]; if (ok) sv += w[k] * ev[k]; }
                                gx[i * m + j] = sx; gy[i * m + j] = sy; gv[i * m + j] = sv; has[i * m + j] = true;
                            }
                        for (int i = 0; i < n; i++)
                            for (int j = 0; j < n; j++)
                            {
                                if (nc == 3)
                                {
                                    if (i + j > n - 1) continue;
                                    int p00 = i * m + j, p10 = (i + 1) * m + j, p01 = i * m + j + 1;
                                    FillTri(gx[p00], gy[p00], gv[p00], gx[p10], gy[p10], gv[p10], gx[p01], gy[p01], gv[p01], gray);
                                    if (i + j < n - 1)
                                    {
                                        int p11 = (i + 1) * m + j + 1;
                                        FillTri(gx[p10], gy[p10], gv[p10], gx[p11], gy[p11], gv[p11], gx[p01], gy[p01], gv[p01], gray);
                                    }
                                }
                                else
                                {
                                    int p00 = i * m + j, p10 = (i + 1) * m + j, p01 = i * m + j + 1, p11 = (i + 1) * m + j + 1;
                                    FillTri(gx[p00], gy[p00], gv[p00], gx[p10], gy[p10], gv[p10], gx[p11], gy[p11], gv[p11], gray);
                                    FillTri(gx[p00], gy[p00], gv[p00], gx[p11], gy[p11], gv[p11], gx[p01], gy[p01], gv[p01], gray);
                                }
                            }
                    }
                    if (meshOn && size >= 4.0)
                    {
                        for (int k = 0; k < nc; k++)
                        {
                            int kn = (k + 1) % nc;
                            if (mid)
                            {
                                Line(ex[k], ey[k], ex[nc + k], ey[nc + k], meshCol);
                                Line(ex[nc + k], ey[nc + k], ex[kn], ey[kn], meshCol);
                            }
                            else Line(ex[k], ey[k], ex[kn], ey[kn], meshCol);
                        }
                    }
                }
                if (nodesOn && AvgEl * sc >= 4.0)
                {
                    int dark = unchecked((int)0xFF282828), cnt = 0;
                    for (int i = 0; i < N; i++) if (NodeVisible(i) && SX[i] >= -10 && SX[i] <= W + 10 && SY[i] >= -10 && SY[i] <= H + 10) { cnt++; if (cnt > 20000) break; }
                    if (cnt <= 20000)
                        for (int i = 0; i < N; i++) if (NodeVisible(i) && SX[i] >= -10 && SX[i] <= W + 10 && SY[i] >= -10 && SY[i] <= H + 10) Square(SX[i], SY[i], 1, dark);
                }
                if (bigSel)
                {
                    int yellow = unchecked((int)0xFFFFD700), green = unchecked((int)0xFF3CC85A);
                    for (int i = 0; i < N; i++)
                    {
                        byte sf = Sel[i];
                        if (sf == 0 || !NodeVisible(i)) continue;
                        if ((sf & 1) != 0) Square(SX[i], SY[i], 2, yellow);
                        else if (showSel && (sf & 2) != 0) Square(SX[i], SY[i], 2, green);
                    }
                }
                return drawn;
            }
        }
    }
}


namespace SC3
{
    public static class Fx
    {
        // dst piksel (x,y) -> src (u,v) = (a00*x + a01*y + t0, a10*x + a11*y + t1)  (t0 / t1 piksel merkezi icin ayarlidir).
        // fill: src disinda kalan piksellere bg yazilir; aksi halde dst'ye dokunulmaz (ustteki katman). 16.16 sabit nokta; bilinear: paketlenmis kanal karisimi.
        public static void Warp(int[] src, int sw, int sh, double a00, double a01, double a10, double a11, double t0, double t1,
                                int[] dst, int W, int H, bool fill, int bg, bool bilinear)
        {
            const double K = 65536.0;
            int du = (int)Math.Round(a00 * K), dv = (int)Math.Round(a10 * K);
            int SW = sw << 16, SH = sh << 16, MAXU = (sw - 1) << 16, MAXV = (sh - 1) << 16;
            for (int y = 0; y < H; y++)
            {
                int U = (int)Math.Round((a01 * y + t0) * K), V = (int)Math.Round((a11 * y + t1) * K);
                int row = y * W;
                if (!bilinear)
                {
                    for (int x = 0; x < W; x++, U += du, V += dv)
                    {
                        if (U < 0 || V < 0 || U >= SW || V >= SH) { if (fill) dst[row + x] = bg; continue; }
                        dst[row + x] = src[(V >> 16) * sw + (U >> 16)];
                    }
                }
                else
                {
                    for (int x = 0; x < W; x++, U += du, V += dv)
                    {
                        if (U < 0 || V < 0 || U >= SW || V >= SH) { if (fill) dst[row + x] = bg; continue; }
                        int fu = U - 32768, fv = V - 32768;
                        if (fu < 0) fu = 0; else if (fu > MAXU) fu = MAXU;
                        if (fv < 0) fv = 0; else if (fv > MAXV) fv = MAXV;
                        int x0 = fu >> 16, y0 = fv >> 16;
                        int x1 = x0 + 1 < sw ? x0 + 1 : x0, y1 = y0 + 1 < sh ? y0 + 1 : y0;
                        uint wx = (uint)((fu >> 8) & 255), wy = (uint)((fv >> 8) & 255);
                        int r0 = y0 * sw, r1 = y1 * sw;
                        uint a = (uint)src[r0 + x0], b = (uint)src[r0 + x1], c = (uint)src[r1 + x0], d = (uint)src[r1 + x1];
                        uint top = (((a & 0xFF00FFu) * (256 - wx) + (b & 0xFF00FFu) * wx) >> 8) & 0xFF00FFu | (((a & 0xFF00u) * (256 - wx) + (b & 0xFF00u) * wx) >> 8) & 0xFF00u;
                        uint bot = (((c & 0xFF00FFu) * (256 - wx) + (d & 0xFF00FFu) * wx) >> 8) & 0xFF00FFu | (((c & 0xFF00u) * (256 - wx) + (d & 0xFF00u) * wx) >> 8) & 0xFF00u;
                        uint o = (((top & 0xFF00FFu) * (256 - wy) + (bot & 0xFF00FFu) * wy) >> 8) & 0xFF00FFu | (((top & 0xFF00u) * (256 - wy) + (bot & 0xFF00u) * wy) >> 8) & 0xFF00u;
                        dst[row + x] = unchecked((int)(o | 0xFF000000u));
                    }
                }
            }
        }
    }
}
'''

_NATIVE = {"type": None, "mesh2d": None, "fx": None, "tried": False, "err": u"", "lock": threading.Lock()}
SEL_PEND, SEL_LIST = 1, 2


def native_cloud_type():
    """C# motorunu (SC3.Cloud / SC3.Mesh2D) bir kez derler; olmazsa None (uygulama Python yolunu kullanir)."""
    st = _NATIVE
    with st["lock"]:
        if st["tried"]:
            return st["type"]
        st["tried"] = True
        try:
            clr.AddReference("System")
            from Microsoft.CSharp import CSharpCodeProvider
            from System.CodeDom.Compiler import CompilerParameters
            cp = CompilerParameters()
            cp.GenerateInMemory = True
            cp.GenerateExecutable = False
            cp.CompilerOptions = "/optimize+"
            cp.ReferencedAssemblies.Add("System.dll")
            cp.ReferencedAssemblies.Add("System.Core.dll")
            res = CSharpCodeProvider().CompileAssemblyFromSource(cp, SC3_NATIVE_SRC)
            if res.Errors.HasErrors:
                st["err"] = u"; ".join(unicode(e) for e in list(res.Errors)[:3])
                return None
            clr.AddReference(res.CompiledAssembly)
            import SC3
            st["type"] = SC3.Cloud
            st["mesh2d"] = SC3.Mesh2D
            st["fx"] = SC3.Fx
        except Exception as ex:
            st["err"] = unicode(ex)
            st["type"] = None
            st["mesh2d"] = None
        return st["type"]


class NativeNodeTable(object):
    """C# motorundaki node'lar (NodeTable ile ayni arayuz): nodes[nid] -> (X, Y, Z)."""
    def __init__(self, cloud):
        self.c = cloud
        self.X, self.Y, self.Z, self.ids = cloud.X, cloud.Y, cloud.Z, cloud.Ids
        self.first = cloud.First
        self.contig = bool(cloud.Contig)

    def index(self, nid):
        return self.c.IndexOf(nid)

    def id_of(self, i):
        return i + self.first if self.contig else self.ids[i]

    def __getitem__(self, nid):
        i = self.c.IndexOf(nid)
        if i < 0:
            raise KeyError(nid)
        return (self.X[i], self.Y[i], self.Z[i])

    def __contains__(self, nid):
        return self.c.IndexOf(nid) >= 0

    def __len__(self):
        return self.c.N

    def keys(self):
        return self.ids


def cloud_model_native(cloud):
    nt = NativeNodeTable(cloud)
    return {"is3d": True, "nodes": nt, "nn": cloud.N, "ne": 0, "used": AllNodes(nt), "elems": ElemCount(0), "skipped": 0,
            "counts": {}, "bad": {}, "cloud": cloud,
            "box3": (cloud.MinX, cloud.MaxX, cloud.MinY, cloud.MaxY, cloud.MinZ, cloud.MaxZ)}


class Native2DNodes(object):
    """2D mesh'in node'lari (C# motorunda): nodes[nid] -> (X, Y, 0)."""
    def __init__(self, mesh):
        self.m = mesh
        self.X, self.Y, self.ids = mesh.X, mesh.Y, mesh.Ids

    def index(self, nid):
        return self.m.IndexOf(nid)

    def id_of(self, i):
        return self.ids[i]

    def __getitem__(self, nid):
        i = self.m.IndexOf(nid)
        if i < 0:
            raise KeyError(nid)
        return (self.X[i], self.Y[i], 0.0)

    def __contains__(self, nid):
        return self.m.IndexOf(nid) >= 0

    def __len__(self):
        return self.m.N

    def keys(self):
        return self.ids


class UsedNodes2D(object):
    """model['used']: en az bir elemana ait node'lar."""
    def __init__(self, mesh):
        self.m = mesh

    def __contains__(self, nid):
        i = self.m.IndexOf(nid)
        return i >= 0 and self.m.Used[i] != 0

    def __len__(self):
        return sum(1 for v in self.m.Used if v)


class NodeBase2D(object):
    """view.dn (2D): node -> taban koordinati (X, -Y)."""
    def __init__(self, mesh):
        self.m = mesh

    def get(self, nid, default=None):
        m = self.m
        i = m.IndexOf(nid)
        if i < 0 or m.Used[i] == 0:
            return default
        return (m.X[i], -m.Y[i])

    def __getitem__(self, nid):
        p = self.get(nid)
        if p is None:
            raise KeyError(nid)
        return p

    def __contains__(self, nid):
        return self.get(nid) is not None

    def keys(self):
        return self.m.VisibleNodeIds()

    def items(self):
        m = self.m
        return [(m.Ids[i], (m.X[i], -m.Y[i])) for i in range(m.N) if m.Used[i]]


class HidNodes2D(object):
    """view.hid_nodes (2D): hicbir gorunen elemana ait olmayan node'lar."""
    def __init__(self, mesh):
        self.m = mesh

    def __contains__(self, nid):
        i = self.m.IndexOf(nid)
        return i < 0 or not self.m.IsNodeVisible(i)


def mesh_model_native(mesh):
    return {"mesh2": mesh, "nodes": Native2DNodes(mesh), "elems": ElemCount(mesh.NE), "used": UsedNodes2D(mesh), "skipped": mesh.Skipped,
            "box": (mesh.BoxX0, mesh.BoxX1, mesh.BoxY0, mesh.BoxY1)}


class ScalarMap(dict):
    """{node: deger}; .ids / .vals: ayni veri liste olarak (C# motoruna hizli aktarim icin)."""
    pass


class NSet(object):
    """Motordaki secim bayraklarini (bit) Python kumesi gibi gosterir; milyonlarca node'da bile hizli (islemler derlenmis kodda)."""
    def __init__(self, view, mask):
        self.v, self.mask = view, mask

    def __len__(self):
        return self.v.engine.SelCount(self.mask)

    def __nonzero__(self):
        return self.v.engine.SelCount(self.mask) > 0
    __bool__ = __nonzero__

    def __contains__(self, nid):
        e = self.v.engine
        i = e.IndexOf(nid)
        return i >= 0 and e.SelHas(self.mask, i)

    def __iter__(self):
        return iter(list(self.v.engine.SelIds(self.mask)))

    def add(self, nid):
        e = self.v.engine
        e.SelSetOne(self.mask, e.IndexOf(nid), True)

    def discard(self, nid):
        e = self.v.engine
        e.SelSetOne(self.mask, e.IndexOf(nid), False)

    def clear(self):
        self.v.engine.SelClear(self.mask)

    def smallest(self, k):
        return list(self.v.engine.SelSmallestIds(self.mask, k))

    def _idx(self, other):
        e = self.v.engine
        return e.IndexMany(System.Array[int](list(other)))

    def __ior__(self, other):
        e = self.v.engine
        if isinstance(other, NSet):
            e.SelOrMask(self.mask, other.mask)
        else:
            e.SelAddIdx(self.mask, self._idx(other), 0)
        return self

    def __isub__(self, other):
        e = self.v.engine
        if isinstance(other, NSet):
            e.SelAndNotMask(self.mask, other.mask)
        else:
            e.SelRemoveIdx(self.mask, self._idx(other))
        return self

    def __or__(self, other):
        return set(self) | set(other)

    def __and__(self, other):
        return set(self) & set(other)

    def __sub__(self, other):
        return set(self) - set(other)

    def copy(self):
        return set(self)


class NativeSelMixin(object):
    """Hizli gorunumlerde secim (sari = gecici, yesil = listede) motordaki bit bayraklariyla tutulur; view.sel / view.pend kume gibi kullanilir."""
    nat_sel = False
    engine = None

    def _nat_init(self, engine):
        self.engine = engine
        self._nset_pend = NSet(self, SEL_PEND)
        self._nset_sel = NSet(self, SEL_LIST)
        self.nat_sel = True
        engine.SelClear(3)
        self._vals_for = None

    def _nat_assign(self, nset, value):
        if value is nset:
            return
        e = self.engine
        e.SelClear(nset.mask)
        if isinstance(value, NSet):
            e.SelOrMask(nset.mask, value.mask)
        elif value:
            e.SelAddIdx(nset.mask, e.IndexMany(System.Array[int](list(value))), 0)

    def _get_pend(self):
        return self._nset_pend if self.nat_sel else self.__dict__.get("_pend_plain", set())

    def _get_sel(self):
        return self._nset_sel if self.nat_sel else self.__dict__.get("_sel_plain", set())

    pend = property(_get_pend)
    sel = property(_get_sel)

    def __setattr__(self, name, value):
        """view.pend = ... / view.sel = ... atamalari (kume gibi): hizli modda motordaki bayraklara yazilir."""
        if name == "pend" or name == "sel":
            if self.nat_sel:
                self._nat_assign(self._nset_pend if name == "pend" else self._nset_sel, value)
            else:
                self.__dict__["_pend_plain" if name == "pend" else "_sel_plain"] = value
            return
        super(NativeSelMixin, self).__setattr__(name, value)

    def sel_snapshot(self):
        return self.engine.SelSnapshot()

    def sel_restore(self, snap):
        self.engine.SelRestore(snap)

    def sel_select_all(self):
        self.engine.SelClear(SEL_PEND)
        self.engine.SelAllVisible(SEL_PEND, SEL_LIST if self.listed_on else 0)

    def sel_indices(self):
        return self.engine.SelIndices(SEL_PEND | SEL_LIST)

    def ensure_values(self, tmap):
        """Alan degerlerini (renk) motora aktarir (ayni veri icin bir kez)."""
        if self.engine is None or tmap is self._vals_for:
            return
        idn = getattr(tmap, "ids_net", None)
        if idn is not None:
            self.engine.SetValues(idn, tmap.vals_net)       # C# okuyucunun dizileri kopyasiz
        else:
            ids = getattr(tmap, "ids", None)
            vals = getattr(tmap, "vals", None)
            if ids is None:
                ids, vals = list(tmap.keys()), list(tmap.values())
            self.engine.SetValues(System.Array[int](ids), System.Array[float](vals))
        self._vals_for = tmap

    def _palette(self):
        if self.__dict__.get("_pal") is None:
            vals = []
            for i in range(256):
                r, g, b = jet_rgb(i / 255.0)
                a = (255 << 24) | (r << 16) | (g << 8) | b
                vals.append(a - (1 << 32) if a >= (1 << 31) else a)
            self._pal = System.Array[int](vals)
        return self._pal

    def _take_bmp(self, W, H):
        pool = self.__dict__.setdefault("_bpool", [])
        lk = self.__dict__.setdefault("_bplock", threading.Lock())
        with lk:
            for b in pool:
                if b.Width == W and b.Height == H:
                    pool.remove(b)
                    return b
        return Bitmap(W, H, PixelFormat.Format32bppPArgb)

    def _recycle(self, b):
        """Artik gosterilmeyen bitmap'i havuza koyar (ayni boyutta yeni resim gelince yeniden kullanilir)."""
        if b is None:
            return
        pool = self.__dict__.setdefault("_bpool", [])
        lk = self.__dict__.setdefault("_bplock", threading.Lock())
        with lk:
            pool.append(b)
            while len(pool) > 3:
                try:
                    pool.pop(0).Dispose()
                except Exception:
                    pass

    def _take_px(self, n):
        pool = self.__dict__.setdefault("_xpool", [])
        lk = self.__dict__.setdefault("_bplock", threading.Lock())
        with lk:
            for a in pool:
                if len(a) == n:
                    pool.remove(a)
                    return a
        return System.Array.CreateInstance(System.Int32, n)

    def _recycle_px(self, a):
        if a is None:
            return
        pool = self.__dict__.setdefault("_xpool", [])
        lk = self.__dict__.setdefault("_bplock", threading.Lock())
        with lk:
            pool.append(a)
            while len(pool) > 4:
                pool.pop(0)

    @staticmethod
    def _src_affine(xf, ixf):
        """Ekran pikseli -> resim pikseli donusumu (a00, a01, a10, a11, t0, t1); xf: taban->ekran, ixf: taban->resim."""
        m00, m01, m10, m11, ox, oy = xf
        det = m00 * m11 - m01 * m10
        if abs(det) < 1e-18:
            det = 1e-18
        i00, i01, i10, i11 = m11 / det, -m01 / det, -m10 / det, m00 / det
        n00, n01, n10, n11, px, py = ixf
        a00, a01 = n00 * i00 + n01 * i10, n00 * i01 + n01 * i11
        a10, a11 = n10 * i00 + n11 * i10, n10 * i01 + n11 * i11
        t0 = px - (a00 * ox + a01 * oy) + 0.5 * (a00 + a01)
        t1 = py - (a10 * ox + a11 * oy) + 0.5 * (a10 + a11)
        return (a00, a01, a10, a11, t0, t1)

    def _present(self, g, layers):
        """layers: [(px, sw, sh, A, fill)] alttan uste. Kareyi KENDI kodumuzla (C#) olusturur ve 1:1 basar (GDI+ olcekli cizimi cok yavas)."""
        W, H = self.Width, self.Height
        if W < 2 or H < 2:
            return
        n = W * H
        fr = self.__dict__.get("_fr_px")
        if fr is None or len(fr) != n or self._fr_bmp.Width != W:
            fr = self._fr_px = System.Array.CreateInstance(System.Int32, n)
            if self.__dict__.get("_fr_bmp") is not None:
                self._fr_bmp.Dispose()
            self._fr_bmp = Bitmap(W, H, PixelFormat.Format32bppPArgb)
        fx = _NATIVE["fx"]
        bg = self.bg.ToArgb()
        for (px, sw, sh, A, fill) in layers:
            bil = math.sqrt(abs(A[0] * A[3] - A[1] * A[2])) < 0.85               # buyutme: bilinear, kucultme / ~1: en yakin komsu
            fx.Warp(px, sw, sh, A[0], A[1], A[2], A[3], A[4], A[5], fr, W, H, fill, bg, bil)
        bd = self._fr_bmp.LockBits(Rectangle(0, 0, W, H), ImageLockMode.WriteOnly, PixelFormat.Format32bppPArgb)
        Marshal.Copy(fr, 0, bd.Scan0, n)
        self._fr_bmp.UnlockBits(bd)
        g.CompositingMode = CompositingMode.SourceCopy
        g.DrawImage(self._fr_bmp, 0, 0)
        g.CompositingMode = CompositingMode.SourceOver

    def _copy_bitmap(self, px, W, H):
        bmp = self._take_bmp(W, H)                       # pikseller opak: Argb degerleri PArgb ile aynidir
        bd = bmp.LockBits(Rectangle(0, 0, W, H), ImageLockMode.WriteOnly, PixelFormat.Format32bppPArgb)
        Marshal.Copy(px, 0, bd.Scan0, W * H)
        bmp.UnlockBits(bd)
        return bmp


class FastCloudView(NativeSelMixin, PointCloudView):
    """PointCloudView'in C# motorlu hali: cizim, kutu / tiklama secimi, secim bayraklari, gizleme derlenmis kodda; her karede TUM node'lar cizilir
    (seyreltme yok). Motor yoksa (model 'cloud' icermiyorsa) ust sinifin Python yolu kullanilir."""
    def __init__(self, owner):
        PointCloudView.__init__(self, owner)
        self.cloud = None
        self.click_kind = 0                       # Domain paneli: 0 = node, 1 = tiklanan domain'in tumu, 2 = component'in tumu
        self.cat_on = False
        self.cat_pal = None
        self._hov_e = -2
        self._hov_t = 0.0

    # ----- Domain paneli (3D: node tabanli) -----
    def set_face(self, mask):
        """Node basina 0 / 1 (byte[]): 1 olanlar sari tonla vurgulanir; None = vurgu yok."""
        if self.cloud is None:
            return False
        self.cloud.NFace = mask
        self._content_gen += 1
        self.Invalidate()
        return True

    def set_list_face(self, mask):
        return True                               # 3D'de listeye alinan domain'in node'lari zaten listede

    def set_cat(self, vals):
        """Node basina renk degerleri (float[]: renk numarasi + 0.5); None = normal gorunum."""
        if self.cloud is None:
            return False
        if self.cat_pal is None:
            pv = []
            for i in range(256):
                r, g, b = CAT_COLS[i % len(CAT_COLS)]
                a = (255 << 24) | (r << 16) | (g << 8) | b
                pv.append(a - (1 << 32) if a >= (1 << 31) else a)
            self.cat_pal = System.Array[int](pv)
        self.cloud.CatPal = self.cat_pal
        self.cloud.NCat = vals
        self.cat_on = vals is not None
        self._content_gen += 1
        self.Invalidate()
        return True

    def _pick_el(self, mx, my):
        """Imlecin altindaki node'un elemani (domain icin); yoksa None."""
        c = self.cloud
        if c is None or c.NodeEl is None:
            return None
        R, s, W, H, px, py, cx, cy, cz = self._vp()
        i = c.Pick(R, s, W, H, px, py, cx, cy, cz, mx, my, 12.0)
        if i < 0:
            return None
        e = c.NodeEl[i]
        return None if e < 0 else e

    def _mmove(self, sender, e):
        PointCloudView._mmove(self, sender, e)
        if self.click_kind and self.cloud is not None and self._g3 is None:
            now = time.time()
            if now - self._hov_t < 0.08:
                return
            self._hov_t = now
            el = self._pick_el(e.X, e.Y)
            k = -1 if el is None else el
            if k != self._hov_e:
                self._hov_e = k
                self.owner.dom_hover(el, self.click_kind)

    def _mup(self, sender, e):
        g3 = self._g3
        if (self.click_kind and self.cloud is not None and g3 is not None and not g3["drag"] and g3["b"] == MouseButtons.Left
                and not (self.hide_mode or self.probe_on or self.unsel_mode)):
            self._g3 = None
            self._rb = None
            if not self.owner.dom_click(self._pick_el(g3["x"], g3["y"]), self.click_kind, (Control.ModifierKeys & Keys.Control) == Keys.Control):
                self._pick(g3["x"], g3["y"])
            self.Invalidate()
            return
        PointCloudView._mup(self, sender, e)
        self._pal = None
        self._px = None
        self._vals_for = None

    def set_model(self, model):
        PointCloudView.set_model(self, model)
        self.cloud = model.get("cloud")
        self._vals_for = None
        if self.cloud is not None:
            self._nat_init(self.cloud)
            self.nhid = self.cloud.Hidden                   # byte[]: Python'dan nhid[i] ile okunabilir
            self.n_hidden = 0
        else:
            self.nat_sel = False
            self.engine = None

    def set_field(self, tmap, vmin, vmax, off, title, fac=1.0, ext=None):
        self.ensure_values(tmap)
        PointCloudView.set_field(self, tmap, vmin, vmax, off, title, fac, ext)

    def clear_field(self):
        if self.cloud is not None:
            self.cloud.ClearValues()
            self._vals_for = None
        PointCloudView.clear_field(self)

    # ----- cizim -----
    def _need_render3(self):
        if self.cloud is None:
            return PointCloudView._need_render3(self)
        if self.model is None or self.Width < 10 or self.Height < 10:
            return None
        same = (self._img3 is not None and self._img3_sig == self._psig3() and self._img3_cgen == self._content_gen
                and self._img3_hv == self._hide_ver)
        seldirty = self._img3_selv != self._selsig() and (self._img3_big or self._bigsel())          # sayim sadece secim degistiyse
        if same and not seldirty and (self._img3_mode == "full" or self._moving):
            return None
        return "preview" if self._moving else "full"           # 'preview' = hareket sirasindaki kare (eski olsa da gosterilir); yine TUM node'lar cizilir

    def _run_job3(self, job):
        if self.cloud is None:
            return PointCloudView._run_job3(self, job)
        bmp = None
        arr = None
        try:
            c = self.cloud
            W, H = job["W"], job["H"]
            nn = self.model["nn"]
            sx, sy = job["pan"]
            cx, cy, cz = job["ctr"]
            f = PREVIEW_SCALE if job["mode"] == "preview" else 1.0
            dot = 3 if nn <= 250000 else 2
            s_ = job["s"]
            if f < 1.0:
                W, H = max(16, int(W * f)), max(16, int(H * f))
                s_, sx, sy, dot = s_ * f, sx * f, sy * f, max(1, (dot + 1) // 2)
            px = arr = self._take_px(W * H)
            n = c.Render(px, W, H, System.Array[float](list(job["rot"])), s_, sx, sy, cx, cy, cz,
                         dot, self.bg.ToArgb(), self._palette(), bool(job["has_t"]), job["vmin"], job["vmax"],
                         bool(job["bigsel"]), bool(job["showsel"]), job["rad"], bool(job["track"] and job["has_t"]))
            if self._content_gen != job["cgen"] or (job["mode"] == "full" and self._view_gen != job["vgen"]):
                return                                              # arada veri / (duran gorunumde) gorunum degisti: bu kare atilir
            bmp = self._copy_bitmap(px, W, H)
            mm = None
            if job["track"] and job["has_t"] and c.LastMinIdx >= 0 and c.LastMaxIdx >= 0:
                nt = self.model["nodes"]
                a, b = nt.id_of(c.LastMinIdx), nt.id_of(c.LastMaxIdx)
                get = job["tmap"].get
                mm = (a, get(a), b, get(b))
            self._res3 = (job, bmp, {"mm": mm, "n": n, "hv": job["hv"], "k": f, "px": arr, "pw": W, "ph": H})
            bmp = None
            arr = None
        except Exception:
            pass
        finally:
            if bmp is not None:
                self._recycle(bmp)
            if arr is not None:
                self._recycle_px(arr)
            job["alive"] = False

    # ----- secim (cizimden bagimsiz, tum node'lar; secim bayraklari motorda) -----
    def _vp(self):
        sx, sy = self.pan3
        cx, cy, cz = self.ctr3
        return (System.Array[float](list(self.R)), self.s3, float(self.Width), float(self.Height), sx, sy, cx, cy, cz)

    def _nodes_in_box(self, xa, xb, ya, yb):
        if self.cloud is None:
            return PointCloudView._nodes_in_box(self, xa, xb, ya, yb)
        R, s, W, H, px, py, cx, cy, cz = self._vp()
        return self.cloud.BoxSelect(R, s, W, H, px, py, cx, cy, cz, xa, xb, ya, yb)             # int[] node indeksleri

    def _box_action(self, xa, xb, ya, yb):
        if self.cloud is None:
            return PointCloudView._box_action(self, xa, xb, ya, yb)
        inside = self._nodes_in_box(xa, xb, ya, yb)
        if self.hide_mode:
            self._hide_elems(inside)
            return
        snap = self.cloud.SelSnapshot()
        n = self.cloud.SelRemoveIdx(3, inside) if self.unsel_mode else self.cloud.SelAddIdx(SEL_PEND, inside, SEL_LIST if self.listed_on else 0)
        if n:
            self.owner.push_undo_data(snap)
            self.owner.selection_changed(False)

    def _find_node(self, mx, my, only=None):
        if self.cloud is None or only is not None:
            return PointCloudView._find_node(self, mx, my, only)
        R, s, W, H, px, py, cx, cy, cz = self._vp()
        i = self.cloud.Pick(R, s, W, H, px, py, cx, cy, cz, mx, my, 12.0)
        return None if i < 0 else self.model["nodes"].id_of(i)

    # ----- gizleme (motorda) -----
    def _push_snapshot(self):
        self.hide_stack.append(self.cloud.CopyHidden())
        if len(self.hide_stack) > 25:
            del self.hide_stack[0]

    def _hide_elems(self, idxs):
        if self.cloud is None:
            return PointCloudView._hide_elems(self, idxs)
        arr = idxs if hasattr(idxs, "Length") else System.Array[int](list(idxs))
        self._push_snapshot()
        n = self.cloud.HideIdx(arr)
        if n == 0:
            self.hide_stack.pop()
            return
        self.n_hidden += n
        self.owner.push_hide()
        self._commit_hide()
        self.owner.hidden_changed("hide")

    def undo_hide(self):
        if self.cloud is None:
            return PointCloudView.undo_hide(self)
        if not self.hide_stack:
            return
        self.cloud.SetHidden(self.hide_stack.pop())
        self.n_hidden = self.cloud.CountHidden()
        self._commit_hide()
        self.owner.hidden_changed("undo")

    def unhide_all(self):
        if self.cloud is None:
            return PointCloudView.unhide_all(self)
        if self.n_hidden == 0:
            return
        self.cloud.ClearHidden()
        self.n_hidden = 0
        self.hide_stack = []
        self.owner.hides_cleared()
        self._commit_hide()
        self.owner.hidden_changed("unhide")

    def hide_others_idx(self, kidx):
        """Verilen node indekslerine (secili) dokunmayanlari gizler; gizlenen sayisi."""
        old = self.n_hidden
        self._push_snapshot()
        self.n_hidden = self.cloud.HideAllExcept(kidx)
        self.owner.push_hide()
        self._commit_hide()
        self.owner.hidden_changed("hide")
        return max(0, self.n_hidden - old)

    def hide_others(self, keep):
        if self.cloud is None:
            return PointCloudView.hide_others(self, keep)
        kidx = self.cloud.IndexMany(System.Array[int](list(keep)))
        if not any(i >= 0 for i in kidx):
            return 0
        return self.hide_others_idx(kidx)

    def _visible_box3(self):
        if self.cloud is None or self.n_hidden == 0:
            return PointCloudView._visible_box3(self)
        b = self.cloud.VisibleBounds()
        return self.model["box3"] if b is None else tuple(b)


class FastSceneView(NativeSelMixin, SceneView):
    """2D gorunumun C# motorlu hali: elemanlar (konturlu), mesh cizgileri, node noktalari motorda cizilir; gizleme, secim, tiklama motorda.
    Her karede yeniden cizilir (mip / onbellek yok). Motor yoksa (model 'mesh2' icermiyorsa) eski Python yolu kullanilir."""
    def __init__(self, owner):
        SceneView.__init__(self, owner)
        self.mesh = None
        self.sel_version = 0
        self._img2 = None
        self._img2_sig = None
        self._img2_mode = None
        self._img2_cgen = -1
        self._img2_xf = None
        self._img2_selv = None
        self._img2_big = False
        self._px = None
        self._pal = None
        self._vals_for = None
        self.cat_on = False                       # domain / component renkleri (eleman basina sabit renk)
        self.click_kind = 0                       # Domain paneli: 0 = node, 1 = tiklanan domain'in tumu, 2 = component'in tumu
        self._hov_e = -2
        self.cat_pal = None

    def set_face(self, mask):
        """Eleman basina 0 / 1 (motordaki byte[]): 1 olanlar sari tonla vurgulanir; None = vurgu yok."""
        if self.mesh is None:
            return False
        self.mesh.EFace = mask
        self.mark_dirty()
        return True

    def set_list_face(self, mask):
        """Listeye eklenmis domain / component'lerin elemanlari (motordaki byte[]): 'Show listed' acikken YESIL vurgulanir."""
        self._facel = mask
        return self._apply_list()

    def _apply_list(self):
        if self.mesh is None:
            return False
        self.mesh.EList = getattr(self, "_facel", None) if self.listed_on else None
        self.mark_dirty()
        return True

    def set_cat(self, vals):
        """Eleman basina renk degerleri (motordaki float[]); None = normal gorunum."""
        if self.mesh is None:
            return False
        self.mesh.EVal = vals
        self.cat_on = vals is not None
        if self.cat_pal is None:
            pv = []
            for i in range(256):
                r, g, b = CAT_COLS[i % len(CAT_COLS)]
                a = (255 << 24) | (r << 16) | (g << 8) | b
                pv.append(a - (1 << 32) if a >= (1 << 31) else a)
            self.cat_pal = System.Array[int](pv)
        self.mark_dirty()
        return True

    def _selsig(self):
        return (self.sel_version, self.listed_on)

    def _bigsel2(self):
        return (len(self.pend) + (len(self.sel) if self.listed_on else 0)) > BIG_SEL

    def set_model(self, model):
        m = model.get("mesh2")
        self.mesh = m
        if m is None:
            self.nat_sel = False
            self.engine = None
            return SceneView.set_model(self, model)
        self._content_gen += 1
        self._view_gen += 1
        self.model = model
        self.dn = NodeBase2D(m)
        self.avg_el = m.AvgEl
        self._cell = self.avg_el
        self._ngrid = self._egrid = None
        self._grid_thread = None
        self._nat_init(m)
        self.vis_nodes = None
        self.hide_stack = []
        self.hid_nodes = HidNodes2D(m)
        self.node_cnt = None
        self.n_hidden = 0
        self.probes = []
        self.probe_text = {}
        self.has_t = False
        self._mm = None
        self._mm_sig = None
        self._mip_ok = False
        for b in (self._cache, self._mip, self._img2):
            if b is not None:
                b.Dispose()
        self._cache = self._mip = self._img2 = None
        self._img2_sig = None
        self._img2_selv = None
        self._cache_cgen = self._mip_cgen = -1
        self._cache_sig = None
        self._result = None
        self._anim = None
        self.R2 = (1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0)
        self._fit_pending = True
        self.Invalidate()

    def set_field(self, tmap, vmin, vmax, off, title, fac=1.0, ext=None):
        if self.mesh is not None:
            self.ensure_values(tmap)
        SceneView.set_field(self, tmap, vmin, vmax, off, title, fac, ext)

    def clear_field(self):
        if self.mesh is not None:
            self.mesh.ClearValues()
            self._vals_for = None
        SceneView.clear_field(self)

    # ----- gizleme (motorda) -----
    def _push_snapshot(self):
        self.hide_stack.append(self.mesh.CopyEHid())
        if len(self.hide_stack) > 25:
            del self.hide_stack[0]

    def _hide_elems(self, els):
        if self.mesh is None:
            return SceneView._hide_elems(self, els)
        arr = els if hasattr(els, "Length") else System.Array[int](list(els))
        self._push_snapshot()
        n = self.mesh.HideElems(arr)
        if n == 0:
            self.hide_stack.pop()
            return
        self.n_hidden = self.mesh.HiddenElems
        self.owner.push_hide()
        self.mark_dirty()
        self.owner.hidden_changed("hide")

    def undo_hide(self):
        if self.mesh is None:
            return SceneView.undo_hide(self)
        if not self.hide_stack:
            return
        self.mesh.SetEHid(self.hide_stack.pop())
        self.n_hidden = self.mesh.HiddenElems
        self.mark_dirty()
        self.owner.hidden_changed("unhide")

    def unhide_all(self):
        if self.mesh is None:
            return SceneView.unhide_all(self)
        if self.hide_stack or self.n_hidden:
            self.mesh.UnhideAll()
            self.hide_stack = []
            self.n_hidden = 0
            self.owner.hides_cleared()
            self.mark_dirty()
            self.owner.hidden_changed("unhide")

    def hide_others_idx(self, kidx):
        """Verilen node indekslerine (secili) dokunmayan elemanlari gizler; gizlenen eleman sayisi."""
        self._push_snapshot()
        n = self.mesh.HideOthers(kidx)
        if n == 0:
            self.hide_stack.pop()
            return 0
        self.n_hidden = self.mesh.HiddenElems
        self.owner.push_hide()
        self.mark_dirty()
        self.owner.hidden_changed("hide")
        return n

    def hide_nodes_idx(self, kidx):
        self._push_snapshot()
        n = self.mesh.HideTouching(kidx)
        if n == 0:
            self.hide_stack.pop()
            return 0
        self.n_hidden = self.mesh.HiddenElems
        self.owner.push_hide()
        self.mark_dirty()
        self.owner.hidden_changed("hide")
        return n

    def hide_nodes(self, keep):
        if self.mesh is None:
            return SceneView.hide_nodes(self, keep)
        return self.hide_nodes_idx(self.mesh.IndexMany(System.Array[int](list(keep))))

    def hide_others(self, keep):
        if self.mesh is None:
            return SceneView.hide_others(self, keep)
        kidx = self.mesh.IndexMany(System.Array[int](list(keep)))
        return self.hide_others_idx(kidx)

    def visible_nodes(self):
        if self.mesh is None:
            return SceneView.visible_nodes(self)
        return list(self.mesh.VisibleNodeIds())

    def _visible_box(self):
        if self.mesh is None or self.n_hidden == 0:
            return SceneView._visible_box(self)
        b = self.mesh.VisibleBox()
        return self.model["box"] if b is None else tuple(b)

    # ----- cizim (arka plan, motorda) -----
    def _need_render(self):
        if self.mesh is None:
            return SceneView._need_render(self)
        if self.model is None or self.Width < 10 or self.Height < 10:
            return None
        same = self._img2 is not None and self._img2_sig == self._at_target(self._sig) and self._img2_cgen == self._content_gen
        seldirty = self._img2_selv != self._selsig() and (self._img2_big or self._bigsel2())
        if same and not seldirty and (self._img2_mode == "full" or self._moving):
            return None
        return "preview" if self._moving else "full"           # 'preview' = hareket sirasindaki kare (eski olsa da gosterilir)

    def _start_job(self, kind):
        if self.mesh is None:
            return SceneView._start_job(self, kind)
        job = {"mode": kind, "xf": self._at_target(self._xf), "W": self.Width, "H": self.Height, "sig": self._at_target(self._sig), "cgen": self._content_gen,
               "vgen": self._view_gen, "alive": True, "has_t": self.has_t, "tmap": self.tmap, "vmin": self.vmin, "vmax": self.vmax,
               "mesh_on": self.mesh_on, "nodes_on": self.nodes_on, "bigsel": self._bigsel2(), "showsel": self.listed_on,
               "selv": self._selsig(), "track": False, "cat": self.cat_on}
        self._job = job
        th = threading.Thread(target=self._run_job, args=(job,))
        th.daemon = True
        th.start()

    def _run_job(self, job):
        if self.mesh is None:
            return SceneView._run_job(self, job)
        bmp = None
        arr = None
        try:
            System.Threading.Thread.CurrentThread.Priority = System.Threading.ThreadPriority.BelowNormal      # arayuz is parcacigi onde kalsin
            m = self.mesh
            W, H = job["W"], job["H"]
            m00, m01, m10, m11, ox, oy = job["xf"]
            has_t, pal, vmin, vmax = bool(job["has_t"]), self._palette(), job["vmin"], job["vmax"]
            if job.get("cat") and self.cat_pal is not None:
                has_t, pal, vmin, vmax = True, self.cat_pal, 0.0, 255.0          # domain / component renkleri: eleman basina sabit
            f = PREVIEW_SCALE if job["mode"] == "preview" else 1.0              # hareket sirasinda yari cozunurlukte cizilir (4 kat hizli)
            if f < 1.0:
                W, H = max(16, int(W * f)), max(16, int(H * f))
                m00, m01, m10, m11, ox, oy = m00 * f, m01 * f, m10 * f, m11 * f, ox * f, oy * f
            px = arr = self._take_px(W * H)
            n = m.Render(px, W, H, m00, m01, m10, m11, ox, oy, self.bg.ToArgb(), pal, has_t, vmin,
                         vmax, bool(job["mesh_on"]), bool(job["nodes_on"]), bool(job["bigsel"]), bool(job["showsel"]))
            if self._content_gen != job["cgen"]:
                return
            bmp = self._copy_bitmap(px, W, H)
            mm = None
            if job["track"] and job["has_t"] and not job.get("cat"):
                ei = m.MinMaxOnScreen(m00, m01, m10, m11, ox, oy, float(W), float(H))
                if ei[0] >= 0 and ei[1] >= 0:
                    a, b = m.Ids[ei[0]], m.Ids[ei[1]]
                    get = job["tmap"].get
                    mm = (a, get(a), b, get(b))
            self._result = (job, bmp, {"mm": mm, "n": n, "ixf": (m00, m01, m10, m11, ox, oy), "px": arr, "pw": W, "ph": H})
            bmp = None
            arr = None
        except Exception:
            pass
        finally:
            if bmp is not None:
                self._recycle(bmp)
            if arr is not None:
                self._recycle_px(arr)
            job["alive"] = False

    def _on_poll(self, sender, e):
        if self.mesh is None:
            return SceneView._on_poll(self, sender, e)
        try:
            r = self._result
            if r is not None:
                self._result = None
                job, bmp, res = r
                if job["cgen"] != self._content_gen or self.model is None:
                    self._recycle(bmp)
                    self._recycle_px(res["px"])
                else:
                    old, old_xf, old_cg = self._img2, self._img2_xf, self._img2_cgen
                    old_px = (self._img2_px, self._img2_pw, self._img2_ph)
                    self._img2_px, self._img2_pw, self._img2_ph = res["px"], res["pw"], res["ph"]
                    self._img2, self._img2_sig, self._img2_mode, self._img2_cgen = bmp, job["sig"], job["mode"], job["cgen"]
                    self._img2_xf, self._img2_selv, self._img2_big = res["ixf"], job["selv"], job["bigsel"]
                    if job["mode"] == "full":
                        self._mm = res["mm"] if (self.minmax_on and self.has_t) else None
                    if self._bk_px is not None:
                        self._recycle_px(self._bk_px)
                        self._bk_px = None
                    if old_px[0] is not None:
                        if job["mode"] == "preview" and old_cg == job["cgen"] and old_xf is not None and old is not None:
                            self._bk_px, self._bk_w, self._bk_h, self._bk_xf = old_px[0], old_px[1], old_px[2], old_xf     # hareket sirasinda: eski resim arkada kalir (kenarlar bos gorunmesin)
                        else:
                            self._recycle_px(old_px[0])
                    if old is not None:
                        self._recycle(old)
                    self.Invalidate()
            if self._job is not None and not self._job["alive"]:
                self._job = None
            if self._job is None and self.model is not None:
                k = self._need_render()
                if k is not None:
                    self._start_job(k)
        except Exception:
            pass

    def _draw_base(self, g):
        if self.mesh is None:
            return SceneView._draw_base(self, g)
        if self._img2 is None:
            return
        if self._img2_sig == self._sig() and self._img2_cgen == self._content_gen and self._img2_mode == "full":
            g.CompositingMode = CompositingMode.SourceCopy
            g.DrawImage(self._img2, 0, 0)                                  # durgun gorunum: 1:1 (hizli yol)
            g.CompositingMode = CompositingMode.SourceOver
        elif self._img2_px is not None and _NATIVE["fx"] is not None:
            xf_ = self._xf()
            layers = []
            if self._bk_px is not None and not self._covers(self._img2_pw, self._img2_ph, self._img2_xf):
                layers.append((self._bk_px, self._bk_w, self._bk_h, self._src_affine(xf_, self._bk_xf), True))
            layers.append((self._img2_px, self._img2_pw, self._img2_ph, self._src_affine(xf_, self._img2_xf), not layers))
            self._present(g, layers)
        else:
            g.InterpolationMode = InterpolationMode.Bilinear
            self._blit(g, self._img2, self._img2.Width, self._img2.Height, self._img2_xf, False)

    def _draw_selection(self, g):
        if self.mesh is None:
            return SceneView._draw_selection(self, g)
        show_sel = self.listed_on and len(self.sel) > 0
        if len(self.pend) == 0 and not show_sel:
            return
        if self._bigsel2() or self._img2_big:                  # cok sayida secili node: isaretler cizimin icine islenir
            return
        m00, m01, m10, m11, ox, oy = self._xf()
        W, H = float(self.Width), float(self.Height)
        dn = self.dn
        hid = self.hid_nodes
        g.SmoothingMode = SmoothingMode.AntiAlias
        for grp, brush, pen in ((self.pend, self.b_pend, self.p_pend), (self.sel if self.listed_on else (), self.b_green, self.p_glow)):
            for nid in grp:
                p = dn.get(nid)
                if p is None or nid in hid:
                    continue
                sx, sy = m00 * p[0] + m01 * p[1] + ox, m10 * p[0] + m11 * p[1] + oy
                if -10 <= sx <= W + 10 and -10 <= sy <= H + 10:
                    g.FillEllipse(brush, sx - 5.5, sy - 5.5, 11.0, 11.0)
                    g.DrawEllipse(pen, sx - 5.5, sy - 5.5, 11.0, 11.0)

    # ----- tiklama / kutu (motorda) -----
    def _find_node(self, mx, my, only=None):
        if self.mesh is None:
            return SceneView._find_node(self, mx, my, only)
        m00, m01, m10, m11, ox, oy = self._xf()
        i = self.mesh.PickNode(m00, m01, m10, m11, ox, oy, mx, my, 12.0, 0 if only is None else 3)       # only: secili node'lar arasinda
        return None if i < 0 else self.mesh.Ids[i]

    def _pick_elem(self, mx, my):
        if self.mesh is None:
            return SceneView._pick_elem(self, mx, my)
        m00, m01, m10, m11, ox, oy = self._xf()
        e = self.mesh.PickElem(m00, m01, m10, m11, ox, oy, mx, my)
        return None if e < 0 else e

    def _mmove(self, sender, e):
        SceneView._mmove(self, sender, e)
        if self.click_kind and self.mesh is not None and self._down is None and self._pan is None:
            el = self._pick_elem(e.X, e.Y)
            k = -1 if el is None else el
            if k != self._hov_e:
                self._hov_e = k
                self.owner.dom_hover(el, self.click_kind)

    def _mup(self, sender, e):
        if self.mesh is None:
            return SceneView._mup(self, sender, e)
        if e.Button == MouseButtons.Middle:
            self._pan = None
            self._restore_cursor()
            return
        if self._down is None:
            return
        x0, y0 = self._down[0], self._down[1]
        m = self.mesh
        if self._drag and self._rb is not None:
            xa, xb = sorted((x0, e.X))
            ya, yb = sorted((y0, e.Y))
            m00, m01, m10, m11, ox, oy = self._xf()
            if self.hide_mode:
                self._hide_elems(m.ElemsInBox(m00, m01, m10, m11, ox, oy, xa, xb, ya, yb))
            else:
                idx = m.BoxNodes(m00, m01, m10, m11, ox, oy, xa, xb, ya, yb)
                snap = m.SelSnapshot()
                n = m.SelRemoveIdx(3, idx) if self.unsel_mode else m.SelAddIdx(SEL_PEND, idx, SEL_LIST if self.listed_on else 0)
                if n:
                    self.owner.push_undo_data(snap)
                    self.owner.selection_changed(False)
        elif not self._drag and self._btn == MouseButtons.Left:
            if self.hide_mode:
                el = self._pick_elem(x0, y0)
                if el is not None:
                    self._hide_elems([el])
            elif self.probe_on:
                nid = self._find_node(x0, y0)
                if nid is not None:
                    self.owner.probe_toggle(nid)
            elif self.unsel_mode:
                nid = self._find_node(x0, y0, True)
                if nid is not None:
                    self.owner.push_undo()
                    self.sel.discard(nid)
                    self.pend.discard(nid)
                    self.owner.selection_changed()
            elif self.click_kind and self.owner.dom_click(self._pick_elem(x0, y0), self.click_kind,
                                                           (Control.ModifierKeys & Keys.Control) == Keys.Control):
                pass                                          # tum domain / component secildi
            else:
                self._pick(x0, y0)
        self._btn = None
        self._down = None
        self._drag = False
        self._rb = None
        self.Invalidate()



# ---------------------------------------------------------------
# Pencere
# ---------------------------------------------------------------
def pick_open(title, flt, current=u""):
    d = OpenFileDialog()
    d.Title = title
    d.Filter = flt
    try:
        if current and System.IO.File.Exists(current):
            d.InitialDirectory = System.IO.Path.GetDirectoryName(current)
    except Exception:
        pass
    if d.ShowDialog() == DialogResult.OK:
        return d.FileName
    return None


# ---------------------------------------------------------------
# Domain dosyalari (.prt + DOMNAMES) ve mesh'teki eleman -> domain baglantisi   (DOMAIN TEST 1)
# ---------------------------------------------------------------
NCOLS = 14                                      # eleman kaydinda taranan sutunlar: 1. satir 3..10. token + 2. satir 2..7. token


def _toint(x):
    try:
        return int(x)
    except ValueError:
        return None


def _colname(c):
    return u"line 1, token %d" % (c + 3) if c < 8 else u"line 2, token %d" % (c - 8 + 2)


def parse_prt_domains(path):
    """.prt (ANALYSIS SUMMARY) -> {domain no: {"comp", "mat", "kin", "name"}}  (DOMAINS tablosu: Domain Component Material Kinematics Name)."""
    out = {}
    insec = False
    for ln in read_lines(path):
        s = ln.strip()
        if not insec:
            if s == u"DOMAINS":
                insec = True
            continue
        if not s:
            continue
        if s.startswith(u"DOMAIN THICKNESSES") or s.startswith(u"MASS PROPERTIES"):
            break
        t = s.split()
        if len(t) < 5 or not (t[0].isdigit() and t[1].isdigit()):
            continue
        out[int(t[0])] = {"comp": int(t[1]), "mat": t[2], "kin": u" ".join(t[3:-1]), "name": t[-1]}
    return out


SC3_DOM_SRC = r'''using System;
using System.Collections.Generic;
using System.Globalization;

namespace SC3D
{
    public static class DomHelp
    {
        // edom[e] = e. elemanin domain numarasi (-1 = yok); conn = eleman basina 8 node indeksi (-1 = yok)
        public static int[] Adjacency(int[] conn, int ne, int[] edom)
        {
            long cnt = 0;
            for (int e = 0; e < ne; e++)
            {
                if (edom[e] < 0) continue;
                for (int k = 0; k < 8; k++) if (conn[e * 8 + k] >= 0) cnt++;
            }
            long[] keys = new long[cnt];
            long p = 0;
            for (int e = 0; e < ne; e++)
            {
                int d = edom[e];
                if (d < 0) continue;
                for (int k = 0; k < 8; k++)
                {
                    int nd = conn[e * 8 + k];
                    if (nd >= 0) { keys[p] = (((long)nd) << 32) | (long)d; p++; }
                }
            }
            Array.Sort(keys);
            HashSet<long> pairs = new HashSet<long>();
            long i = 0;
            while (i < keys.Length)
            {
                int node = (int)(keys[i] >> 32);
                long j = i;
                while (j < keys.Length && (int)(keys[j] >> 32) == node) j++;
                if (j - i > 1)
                {
                    for (long a = i; a < j; a++)
                    {
                        int da = (int)(keys[a] & 0xFFFFFFFFL);
                        if (a > i && da == (int)(keys[a - 1] & 0xFFFFFFFFL)) continue;
                        for (long b = a + 1; b < j; b++)
                        {
                            int db = (int)(keys[b] & 0xFFFFFFFFL);
                            if (db != da) pairs.Add((((long)da) << 32) | (long)db);
                        }
                    }
                }
                i = j;
            }
            int[] r = new int[pairs.Count * 2];
            int q = 0;
            foreach (long pr in pairs)
            {
                r[q] = (int)(pr >> 32);
                r[q + 1] = (int)(pr & 0xFFFFFFFFL);
                q += 2;
            }
            return r;
        }

        // keep[d] = true olan domain'lerin elemanlarindaki tum node'lara 'mask' bitini koyar; yeni isaretlenen node sayisi
        public static int Select(int[] conn, int ne, int[] edom, bool[] keep, byte[] sel, int mask)
        {
            byte m = (byte)mask;
            int cnt = 0;
            for (int e = 0; e < ne; e++)
            {
                int d = edom[e];
                if (d < 0 || d >= keep.Length || !keep[d]) continue;
                for (int k = 0; k < 8; k++)
                {
                    int nd = conn[e * 8 + k];
                    if (nd >= 0 && (sel[nd] & m) == 0) { sel[nd] = (byte)(sel[nd] | m); cnt++; }
                }
            }
            return cnt;
        }

        // keep[d] = true olan domain'lerin farkli node sayisi
        public static int[] ElemsIn(int[] edom, int ne, bool[] keep)
        {
            int c = 0;
            for (int e = 0; e < ne; e++) { int d = edom[e]; if (d >= 0 && d < keep.Length && keep[d]) c++; }
            int[] r = new int[c]; c = 0;
            for (int e = 0; e < ne; e++) { int d = edom[e]; if (d >= 0 && d < keep.Length && keep[d]) r[c++] = e; }
            return r;
        }

        public static byte[] ElemMaskV(int[] edom, int ne, bool[] keep, byte val)
        {
            byte[] r = new byte[ne];
            for (int e = 0; e < ne; e++) { int d = edom[e]; if (d >= 0 && d < keep.Length && keep[d]) r[e] = val; }
            return r;
        }

        public static byte[] OrMask(byte[] a, byte[] b)
        {
            if (a == null) return b;
            if (b == null) return a;
            byte[] r = new byte[a.Length];
            for (int e = 0; e < r.Length; e++) r[e] = (byte)((a[e] != 0 || (e < b.Length && b[e] != 0)) ? 1 : 0);
            return r;
        }

        public static byte[] ElemMask(int[] edom, int ne, bool[] keep)
        {
            byte[] r = new byte[ne];
            for (int e = 0; e < ne; e++) { int d = edom[e]; if (d >= 0 && d < keep.Length && keep[d]) r[e] = 1; }
            return r;
        }

        public static int Count(int[] conn, int ne, int[] edom, bool[] keep, int n)
        {
            bool[] seen = new bool[n];
            int cnt = 0;
            for (int e = 0; e < ne; e++)
            {
                int d = edom[e];
                if (d < 0 || d >= keep.Length || !keep[d]) continue;
                for (int k = 0; k < 8; k++)
                {
                    int nd = conn[e * 8 + k];
                    if (nd >= 0 && !seen[nd]) { seen[nd] = true; cnt++; }
                }
            }
            return cnt;
        }

        // keep'te OLMAYAN domain'lerin eleman indeksleri (gizlemek icin)
        public static int[] NotIn(int[] edom, int ne, bool[] keep)
        {
            List<int> r = new List<int>();
            for (int e = 0; e < ne; e++)
            {
                int d = edom[e];
                if (d < 0 || d >= keep.Length || !keep[d]) r.Add(e);
            }
            return r.ToArray();
        }

        // 'mask' bitli (secili) node'lar: domain basina farkli secili node sayisi (dizi uzunlugu ndom + 1)
        public static int[] PickedCounts(int[] conn, int ne, int[] edom, byte[] sel, int mask, int ndom)
        {
            byte m = (byte)mask;
            int[] cnt = new int[ndom + 1];
            HashSet<long> seen = new HashSet<long>();
            for (int e = 0; e < ne; e++)
            {
                int d = edom[e];
                if (d < 0 || d > ndom) continue;
                for (int k = 0; k < 8; k++)
                {
                    int nd = conn[e * 8 + k];
                    if (nd >= 0 && (sel[nd] & m) != 0)
                    {
                        long key = (((long)nd) << 32) | (long)d;
                        if (seen.Add(key)) cnt[d]++;
                    }
                }
            }
            return cnt;
        }

        public static int Select(int[] conn, int cs, int ne, int[] edom, bool[] keep, byte[] sel, int mask)
        {
            byte m = (byte)mask;
            int cnt = 0;
            for (int e = 0; e < ne; e++)
            {
                int d = edom[e];
                if (d < 0 || d >= keep.Length || !keep[d]) continue;
                for (int k = 0; k < cs; k++)
                {
                    int nd = conn[e * cs + k];
                    if (nd >= 0 && (sel[nd] & m) == 0) { sel[nd] = (byte)(sel[nd] | m); cnt++; }
                }
            }
            return cnt;
        }

        public static int Count(int[] conn, int cs, int ne, int[] edom, bool[] keep, int n)
        {
            bool[] seen = new bool[n];
            int cnt = 0;
            for (int e = 0; e < ne; e++)
            {
                int d = edom[e];
                if (d < 0 || d >= keep.Length || !keep[d]) continue;
                for (int k = 0; k < cs; k++)
                {
                    int nd = conn[e * cs + k];
                    if (nd >= 0 && !seen[nd]) { seen[nd] = true; cnt++; }
                }
            }
            return cnt;
        }

        public static int[] PickedCounts(int[] conn, int cs, int ne, int[] edom, byte[] sel, int mask, int ndom)
        {
            byte m = (byte)mask;
            int[] cnt = new int[ndom + 1];
            HashSet<long> seen = new HashSet<long>();
            for (int e = 0; e < ne; e++)
            {
                int d = edom[e];
                if (d < 0 || d > ndom) continue;
                for (int k = 0; k < cs; k++)
                {
                    int nd = conn[e * cs + k];
                    if (nd >= 0 && (sel[nd] & m) != 0)
                    {
                        long key = (((long)nd) << 32) | (long)d;
                        if (seen.Add(key)) cnt[d]++;
                    }
                }
            }
            return cnt;
        }

        // 3D: eleman degerlerini node'lara tasir (node'u iceren ilk elemanin degeri; hicbiri yoksa NaN)
        public static float[] ElemToNode(float[] ev, int[] conn, int ne, int n)
        {
            float[] r = new float[n];
            for (int i = 0; i < n; i++) r[i] = float.NaN;
            for (int e = 0; e < ne; e++)
            {
                float v = ev[e];
                if (float.IsNaN(v)) continue;
                for (int k = 0; k < 20; k++) { int nd = conn[e * 20 + k]; if (nd >= 0 && float.IsNaN(r[nd])) r[nd] = v; }
            }
            return r;
        }

        // keep'teki domain'lerin elemanlarindaki node'lar = 1
        public static byte[] FaceNodes(int[] conn, int ne, int[] edom, bool[] keep, int n)
        {
            byte[] r = new byte[n];
            for (int e = 0; e < ne; e++)
            {
                int d = edom[e];
                if (d < 0 || d >= keep.Length || !keep[d]) continue;
                for (int k = 0; k < 20; k++) { int nd = conn[e * 20 + k]; if (nd >= 0) r[nd] = 1; }
            }
            return r;
        }

        // keep'teki domain'lerin hicbir elemanina ait OLMAYAN node'lar (Hide others icin)
        public static int[] NodesNotIn(int[] conn, int ne, int[] edom, bool[] keep, int n)
        {
            byte[] f = FaceNodes(conn, ne, edom, keep, n);
            List<int> r = new List<int>();
            for (int i = 0; i < n; i++) if (f[i] == 0) r.Add(i);
            return r.ToArray();
        }

        // keep'teki domain'lerin TUM node'lari (ortak arayuz node'lari dahil) - Hide domain icin
        public static int[] NodesIn(int[] conn, int ne, int[] edom, bool[] keep, int n)
        {
            byte[] f = FaceNodes(conn, ne, edom, keep, n);
            List<int> r = new List<int>();
            for (int i = 0; i < n; i++) if (f[i] != 0) r.Add(i);
            return r.ToArray();
        }

        // keep'teki domain'lerin node'lari, ama keep disindaki (ya da domain'i olmayan) bir elemanda da kullanilanlar haric (Hide icin)
        public static int[] NodesOnlyIn(int[] conn, int ne, int[] edom, bool[] keep, int n)
        {
            byte[] f = FaceNodes(conn, ne, edom, keep, n);
            for (int e = 0; e < ne; e++)
            {
                int d = edom[e];
                if (d >= 0 && d < keep.Length && keep[d]) continue;
                for (int k = 0; k < 20; k++) { int nd = conn[e * 20 + k]; if (nd >= 0) f[nd] = 0; }
            }
            List<int> r = new List<int>();
            for (int i = 0; i < n; i++) if (f[i] != 0) r.Add(i);
            return r.ToArray();
        }

        // ---------------- .mesh'ten eleman -> domain (hizli okuma) ----------------
        public const int NC = 14;                       // sutunlar: 1. satir 3..10. token (8) + 2. satir 2..7. token (6); sayi degilse int.MinValue
        static readonly char[] Seps = new char[] { ' ', '\t' };

        public sealed class DomScan
        {
            public int NE;
            public int[] Eid;
            public int[] Cols;                          // NE * NC
        }

        static int ParseOr(string s)
        {
            int v;
            return int.TryParse(s, NumberStyles.Integer, CultureInfo.InvariantCulture, out v) ? v : int.MinValue;
        }

        public static DomScan Scan(string path)
        {
            List<int> eids = new List<int>(1 << 18);
            List<int> cols = new List<int>(1 << 22);
            using (System.IO.StreamReader sr = new System.IO.StreamReader(path, System.Text.Encoding.ASCII, false, 1 << 20))
            {
                string ln;
                while ((ln = sr.ReadLine()) != null)
                {
                    string[] t = ln.Split(Seps, StringSplitOptions.RemoveEmptyEntries);
                    if (t.Length < 2) continue;
                    if (t[0] == "1")
                    {
                        sr.ReadLine();
                        sr.ReadLine();
                    }
                    else if (t[0] == "2")
                    {
                        string hl = sr.ReadLine();
                        if (hl == null) break;
                        string[] h = hl.Split(Seps, StringSplitOptions.RemoveEmptyEntries);
                        int cnt, eid;
                        if (h.Length == 0 || !int.TryParse(h[0], NumberStyles.Integer, CultureInfo.InvariantCulture, out cnt)
                            || !int.TryParse(t[1], NumberStyles.Integer, CultureInfo.InvariantCulture, out eid)) continue;
                        int got = 0;
                        while (got < cnt)
                        {
                            string nl = sr.ReadLine();
                            if (nl == null) break;
                            got += nl.Split(Seps, StringSplitOptions.RemoveEmptyEntries).Length;
                        }
                        eids.Add(eid);
                        for (int k = 0; k < 8; k++) cols.Add(2 + k < t.Length ? ParseOr(t[2 + k]) : int.MinValue);
                        for (int k = 0; k < 6; k++) cols.Add(1 + k < h.Length ? ParseOr(h[1 + k]) : int.MinValue);
                    }
                }
            }
            DomScan r = new DomScan();
            r.NE = eids.Count;
            r.Eid = eids.ToArray();
            r.Cols = cols.ToArray();
            return r;
        }

        // sutun basina 4 sayi: {tamami sayi mi (1/0), farkli deger sayisi, en kucuk, en buyuk}
        public static int[] ColStats(int[] cols, int ne)
        {
            int[] r = new int[NC * 4];
            for (int c = 0; c < NC; c++)
            {
                HashSet<int> set = new HashSet<int>();
                int mn = int.MaxValue, mx = int.MinValue;
                bool ok = ne > 0;
                for (int e = 0; e < ne; e++)
                {
                    int v = cols[e * NC + c];
                    if (v == int.MinValue) { ok = false; break; }
                    set.Add(v);
                    if (v < mn) mn = v;
                    if (v > mx) mx = v;
                }
                r[c * 4] = ok ? 1 : 0;
                r[c * 4 + 1] = set.Count;
                r[c * 4 + 2] = ok ? mn : 0;
                r[c * 4 + 3] = ok ? mx : 0;
            }
            return r;
        }

        // motordaki eleman sirasina (meshEid) gore domain dizisi (-1 = yok)
        public static int[] MapDomains(int[] meshEid, int[] eid, int[] cols, int col)
        {
            Dictionary<int, int> map = new Dictionary<int, int>(eid.Length);
            for (int i = 0; i < eid.Length; i++) if (!map.ContainsKey(eid[i])) map[eid[i]] = i;
            int[] r = new int[meshEid.Length];
            for (int e = 0; e < meshEid.Length; e++)
            {
                int row;
                if (map.TryGetValue(meshEid[e], out row))
                {
                    int v = cols[row * NC + col];
                    r[e] = v == int.MinValue ? -1 : v;
                }
                else r[e] = -1;
            }
            return r;
        }

        public static int MaxOf(int[] a)
        {
            int m = -1;
            for (int i = 0; i < a.Length; i++) if (a[i] > m) m = a[i];
            return m;
        }

        public static int[] CountDom(int[] edom, int maxd)
        {
            int[] r = new int[maxd + 1];
            for (int e = 0; e < edom.Length; e++) { int d = edom[e]; if (d >= 0 && d <= maxd) r[d]++; }
            return r;
        }

        // eleman basina renk degeri: cat[d] + 0.5 (cat < 0 / domain yok = NaN -> gri)
        public static float[] ElemVals(int[] edom, int[] cat)
        {
            float[] r = new float[edom.Length];
            for (int e = 0; e < edom.Length; e++)
            {
                int d = edom[e];
                if (d < 0 || d >= cat.Length || cat[d] < 0) r[e] = float.NaN;
                else r[e] = cat[d] + 0.5f;
            }
            return r;
        }
    }
}
'''

_NATIVE_DOM = {"type": None, "tried": False, "err": u"", "lock": threading.Lock()}


def native_dom_type():
    """Domain yardimcisini (C#, SC3D.DomHelp) AYRI bir parca olarak bir kez derler; olmazsa None (Python yolu kullanilir, ana motor etkilenmez)."""
    st = _NATIVE_DOM
    with st["lock"]:
        if st["tried"]:
            return st["type"]
        st["tried"] = True
        try:
            clr.AddReference("System")
            from Microsoft.CSharp import CSharpCodeProvider
            from System.CodeDom.Compiler import CompilerParameters
            cp = CompilerParameters()
            cp.GenerateInMemory = True
            cp.GenerateExecutable = False
            cp.CompilerOptions = "/optimize+"
            cp.ReferencedAssemblies.Add("System.dll")
            cp.ReferencedAssemblies.Add("System.Core.dll")
            res = CSharpCodeProvider().CompileAssemblyFromSource(cp, SC3_DOM_SRC)
            if res.Errors.HasErrors:
                st["err"] = u"; ".join(unicode(e) for e in list(res.Errors)[:3])
                return None
            clr.AddReference(res.CompiledAssembly)
            import SC3D
            st["type"] = SC3D.DomHelp
        except Exception as ex:
            st["err"] = unicode(ex)
            st["type"] = None
        return st["type"]


CAT_COLS = [                                  # mat renkler: mavi, mor, pembe, kahverengi, krem, kirmizi-turuncu, yesil, turkuaz, gri; parlak sari yok (sari yalniz secim vurgusu)
    (70, 110, 170), (30, 60, 120), (120, 170, 215), (45, 125, 160), (110, 80, 160), (150, 110, 185),
    (190, 170, 215), (80, 50, 110), (205, 120, 150), (230, 170, 190), (175, 60, 110), (200, 90, 170),
    (120, 80, 55), (165, 120, 85), (90, 60, 45), (190, 150, 110), (235, 225, 200), (215, 200, 170),
    (180, 70, 65), (140, 40, 50), (205, 110, 70), (220, 150, 100), (90, 140, 95), (50, 100, 70),
    (140, 185, 150), (70, 150, 130), (60, 140, 150), (110, 190, 195), (110, 120, 130), (170, 175, 180),
    (60, 70, 85), (150, 90, 120), (100, 100, 160), (85, 120, 120)]


def _cdist(c1, c2):
    """Iki renk arasi algisal uzaklik (redmean agirlikli RGB)."""
    r1, g1, b1 = c1
    r2, g2, b2 = c2
    rm = (r1 + r2) / 2.0
    dr, dg, db = r1 - r2, g1 - g2, b1 - b2
    return ((2 + rm / 256.0) * dr * dr + 4 * dg * dg + (2 + (255 - rm) / 256.0) * db * db) ** 0.5


def _greedy(nodes, adj):
    """Renk atamasi: komsular birbirine en UZAK (en farkli) renkleri alsin; komsunun komsusu da dikkate alinir; esitlikte az kullanilan renk."""
    K = len(CAT_COLS)
    D = [[_cdist(CAT_COLS[i], CAT_COLS[j]) for j in range(K)] for i in range(K)]
    cat, use = {}, [0] * K
    for x in sorted(nodes, key=lambda y: (-len(adj.get(y, ())), y)):
        n1 = set(cat[y] for y in adj.get(x, ()) if y in cat)
        n2 = set()
        for y in adj.get(x, ()):
            for z in adj.get(y, ()):
                if z != x and z in cat and z not in adj.get(x, ()):
                    n2.add(cat[z])
        best, bs = 0, None
        for c in range(K):
            if c in n1:
                score = -1.0
            else:
                d1 = min([D[c][k] for k in n1]) if n1 else 1e9
                d2 = min([D[c][k] for k in n2]) * 1.6 if n2 else 1e9
                score = min(d1, d2, 1e8) - (0.0 if c not in n2 else 60.0)
            key = (score, -use[c])
            if bs is None or key > bs:
                best, bs = c, key
        cat[x] = best
        use[best] += 1
    return cat


class DomainModel(object):
    """Domain bilgisi: eleman -> domain, domain -> node'lar, node -> domain'ler, domain komsulugu (ortak node)."""
    MODES = [u"This domain\nonly",
             u"This domain +\nneighbouring domains\n(shared nodes)",
             u"All connected\ndomains\n(shared nodes)",
             u"Whole component\n(same component\nnumber in .prt)",
             u"Connected domains\nin the same\ncomponent"]

    def __init__(self, prt):
        self.prt = prt or {}
        self.has_comp = bool(self.prt)
        self.n_elems = 0
        self.mesh_path = u""
        self.dom_cat, self.comp_cat = None, None
        self.cols = []                            # sayisal sutunlarin ozeti
        self.col = None
        self.adj, self.dom_ecount = {}, {}
        self.native, self.edom, self.H, self.maxdom = False, None, None, 0

    def native_load(self, mesh, H, path):
        """Hizli yol: .mesh'ten eleman -> domain okumasi, sutun secimi, komsuluk C#'ta; Python'da eleman / node dongusu yok."""
        sc = H.Scan(path)
        self.mesh_path, self.n_elems = path, sc.NE
        st = H.ColStats(sc.Cols, sc.NE)
        ndom = max(self.prt) if self.prt else 0
        cols = []
        for c in range(NCOLS):
            if st[c * 4]:
                n, mn, mx = st[c * 4 + 1], st[c * 4 + 2], st[c * 4 + 3]
                cols.append({"col": c, "name": _colname(c), "n": n, "mn": mn, "mx": mx, "valid": n >= 2 and mn >= 1 and (ndom == 0 or mx <= ndom)})
        self.cols = cols
        best = None
        for d in cols:
            if d["valid"] and (best is None or d["n"] > best["n"]):
                best = d
        if best is None:
            for d in cols:
                if best is None or d["n"] > best["n"]:
                    best = d
        if best is None:
            self.col = None
            return
        self.col = best["col"]
        self.edom = H.MapDomains(mesh.EId, sc.Eid, sc.Cols, self.col)
        self.maxdom = max(H.MaxOf(self.edom), 0)
        cnt = H.CountDom(self.edom, self.maxdom)
        self.dom_ecount = dict((d, cnt[d]) for d in range(len(cnt)) if cnt[d] > 0)
        pairs = H.Adjacency(mesh.Conn, mesh.NE, self.edom)
        adj = {}
        for i in range(0, len(pairs), 2):
            a, b = pairs[i], pairs[i + 1]
            adj.setdefault(a, set()).add(b)
            adj.setdefault(b, set()).add(a)
        self.adj = adj
        self.H = H
        self.native = True

    def build_cats(self):
        """Domain / component renk numaralari: komsu olanlar farkli renk (acgozlu boyama)."""
        if self.dom_cat is not None:
            return
        self.dom_cat = _greedy(list(self.dom_ecount), self.adj)
        cadj = {}
        if self.has_comp:
            for a, ss in self.adj.items():
                ca = self.comp(a)
                for b in ss:
                    cb = self.comp(b)
                    if ca != cb:
                        cadj.setdefault(ca, set()).add(cb)
            self.comp_cat = _greedy(sorted(set(self.comp(d) for d in self.dom_ecount)), cadj)
        else:
            self.comp_cat = {}

    def name(self, d):
        p = self.prt.get(d)
        if p is not None:
            return p["name"]
        return u"D%d" % d

    def comp(self, d):
        p = self.prt.get(d)
        return p["comp"] if p is not None else None

    def label(self, d):
        p = self.prt.get(d)
        if p is None:
            return u"%s   (domain %d)" % (self.name(d), d)
        return u"%s   (domain %d | comp %d | %s)" % (p["name"], d, p["comp"], p["mat"])

    def body(self, start, mode):
        """Baslangic domain'lerinden mod'a gore domain kumesi."""
        start = set(start)
        if not start or mode == 0:
            return start
        if mode == 1:
            r = set(start)
            for d in start:
                r |= self.adj.get(d, set())
            return r
        comps = set(self.comp(d) for d in start)
        if mode == 3:
            return set(d for d in self.dom_ecount if self.comp(d) in comps)
        same = (mode == 4)
        seen, stack = set(start), list(start)
        while stack:
            d = stack.pop()
            for q in self.adj.get(d, ()):
                if q in seen or (same and self.comp(q) not in comps):
                    continue
                seen.add(q)
                stack.append(q)
        return seen

    def summary(self):
        s = [u"Elements read: %d" % self.n_elems]
        if self.prt:
            s.append(u".prt: %d domains, %d components" % (len(self.prt), len(set(p["comp"] for p in self.prt.values()))))
        if self.col is None:
            s.append(u"Domain number in the .mesh element records: NOT FOUND")
        else:
            c = [d for d in self.cols if d["col"] == self.col][0]
            s.append(u"Domain number read from the .mesh: %s (%d different values, %d-%d)%s" % (c["name"], c["n"], c["mn"], c["mx"], u"" if c["valid"] else u"  [NOT plausible - domains may be wrong]"))
            s.append(u"Domains with elements: %d | domains sharing nodes: %d | %s" % (len(self.dom_ecount), len(self.adj), u"C#"))
        return u"\n".join(s)


class ProgressForm(Form):
    """Uzun islemler icin ilerleme penceresi (Cancel ile iptal edilebilir). update() False donerse iptal edilmistir."""
    def __init__(self, title):
        self.Text = title
        self.ClientSize = Size(520, 112)
        self.StartPosition = FormStartPosition.CenterScreen
        self.FormBorderStyle = FormBorderStyle.FixedDialog
        self.ControlBox = False
        self.TopMost = True
        self.cancelled = False
        self._t = 0.0
        self.lbl = Label()
        self.lbl.SetBounds(12, 12, 496, 36)
        self.Controls.Add(self.lbl)
        self.bar = ProgressBar()
        self.bar.Minimum = 0
        self.bar.Maximum = 100
        self.bar.SetBounds(12, 54, 496, 18)
        self.Controls.Add(self.bar)
        b = Button()
        b.Text = u"Cancel"
        b.SetBounds(420, 78, 88, 26)
        b.Click += self._cancel
        self.Controls.Add(b)

    def _cancel(self, sender, e):
        self.cancelled = True

    def update(self, frac, text=None):
        now = time.time()
        if now - self._t > 0.08 or frac >= 1.0:
            self._t = now
            if text is not None:
                self.lbl.Text = text
            self.bar.Value = max(0, min(100, int(frac * 100)))
            Application.DoEvents()
        return not self.cancelled


class OpenForm(Form):
    """Ana pencerenin 'Open' dugmesi: .mesh (+ .temp / .disp / .prt) veya kayitli .sc03 secer. Ana pencereyle ayni koyu tema."""
    def __init__(self, mesh_path, temp_path, disp_path, prt_path, files_cb, pack_cb):
        self.files_cb = files_cb
        self.pack_cb = pack_cb
        self.Text = TITLE + u" - Open"
        app_icon(self)
        self.ShowInTaskbar = False
        self.BackColor = rgb(C_WIN)
        self.ClientSize = Size(690, 380)
        self.StartPosition = FormStartPosition.CenterParent
        self.FormBorderStyle = FormBorderStyle.FixedDialog
        self.MaximizeBox = False
        self.MinimizeBox = False
        bar = Panel()
        bar.BackColor = rgb(GRP["hide"])
        bar.SetBounds(0, 0, 690, 4)
        self.Controls.Add(bar)
        self._lbl(u"Open files", 20, 16, 400, 28, bold=True, size=14.0)
        self._lbl(u"Choose the Ansys files, or open a saved .sc03 package.", 20, 46, 650, 20, muted=True, size=9.5)
        self.tbMesh = self._row(u".mesh", 82, mesh_path, u"Mesh files (*.mesh)|*.mesh|All files (*.*)|*.*", True)
        self.tbTemp = self._row(u".temp", 128, temp_path, u"Temp files (*.temp)|*.temp|All files (*.*)|*.*", False)
        self.tbDisp = self._row(u".disp", 174, disp_path, u"Disp files (*.disp)|*.disp|All files (*.*)|*.*", False)
        self.tbPrt = self._row(u".prt", 220, prt_path, u"Prt files (*.prt)|*.prt|All files (*.*)|*.*", False)
        self._lbl(u".mesh is required; .temp and .disp are optional (at least one). The .prt file (2D) enables the Domain button. Clear a box to skip a file.",
                  20, 262, 650, 36, muted=True, size=9.0)
        self.cbConv = CheckBox()
        self.cbConv.Text = u"Convert to .sc03 first and open that (recommended: the .sc03 is saved next to the .temp / .disp and opens instantly next time)"
        self.cbConv.Checked = True
        self.cbConv.BackColor = rgb(C_WIN)
        self.cbConv.ForeColor = rgb(C_TEXT)
        self.cbConv.Font = Font("Segoe UI", 9.5)
        self.cbConv.SetBounds(20, 296, 650, 40)
        self.Controls.Add(self.cbConv)
        self._btn(u"Open .sc03 ...", 20, 338, 150, 32, self._open_pack, "sel")
        ok = self._btn(u"Load", 482, 338, 90, 32, self._ok, "view", True)
        cn = self._btn(u"Cancel", 580, 338, 90, 32, lambda s, e: self.Close(), None)
        self.AcceptButton = ok
        self.CancelButton = cn

    def _lbl(self, text, x, y, w, h, muted=False, bold=False, size=10.0):
        l = Label()
        l.AutoSize = False
        l.Text = text
        l.SetBounds(x, y, w, h)
        l.BackColor = rgb(C_WIN)
        l.ForeColor = rgb(C_MUTED if muted else C_TEXT)
        l.Font = Font("Segoe UI", size, FontStyle.Bold if bold else FontStyle.Regular)
        self.Controls.Add(l)
        return l

    def _btn(self, text, x, y, w, h, handler, grp, solid=False):
        b = Button()
        b.Text = text
        b.SetBounds(x, y, w, h)
        b.FlatStyle = FlatStyle.Flat
        b.UseVisualStyleBackColor = False
        c = GRP[grp] if grp else C_BORDER
        b.BackColor = rgb(c if solid else mixc(c, C_CARD, 0.35) if grp else C_CARD)
        b.ForeColor = rgb((255, 255, 255) if solid else C_TEXT)
        b.FlatAppearance.BorderColor = rgb(mixc(c, C_CARD, 0.65) if grp else C_BORDER)
        b.Font = Font("Segoe UI", 10.0, FontStyle.Bold if solid else FontStyle.Regular)
        b.Click += handler
        self.Controls.Add(b)
        return b

    def _row(self, text, y, value, flt, is_mesh):
        self._lbl(text, 20, y + 5, 70, 22, bold=True)
        tb = TextBox()
        tb.Text = value
        tb.BackColor = rgb(C_COMBO)
        tb.ForeColor = rgb(C_TEXT)
        tb.BorderStyle = BorderStyle.FixedSingle
        tb.Font = Font("Segoe UI", 10.5)
        tb.SetBounds(96, y + 2, 468, 28)
        self.Controls.Add(tb)

        def click(s, e):
            cur = tb.Text.strip().strip('"') or self.tbMesh.Text.strip().strip('"')
            f = pick_open(u"Select " + text + u" file", flt, cur)
            if f:
                tb.Text = f
                if is_mesh:
                    self._autofill(f)
        self._btn(u"Browse...", 574, y + 1, 96, 30, click, None)
        return tb

    def _autofill(self, mesh):
        """.mesh secilince ayni adli .temp / .disp / .prt dosyalari (varsa, kutu bossa) otomatik doldurulur."""
        try:
            base = System.IO.Path.Combine(System.IO.Path.GetDirectoryName(mesh), System.IO.Path.GetFileNameWithoutExtension(mesh))
            for tb, ext in ((self.tbTemp, u".temp"), (self.tbDisp, u".disp"), (self.tbPrt, u".prt")):
                if not tb.Text.strip() and System.IO.File.Exists(base + ext):
                    tb.Text = base + ext
        except Exception:
            pass

    def _open_pack(self, s=None, e=None):
        p = pick_open(u"Open .sc03 package", u"SC03 packages (*.sc03;*.sc3)|*.sc03;*.sc3|All files (*.*)|*.*", u"")
        if not p:
            return
        self.Enabled = False
        ok = False
        try:
            ok = self.pack_cb(p)
        finally:
            self.Enabled = True
        if ok:
            self.DialogResult = DialogResult.OK

    def _ok(self, s=None, e=None):
        m = self.tbMesh.Text.strip().strip('"')
        t = self.tbTemp.Text.strip().strip('"')
        d = self.tbDisp.Text.strip().strip('"')
        prt = self.tbPrt.Text.strip().strip('"')
        if not m or not System.IO.File.Exists(m):
            MessageBox.Show(u"The .mesh file is not chosen or was not found.", TITLE, MessageBoxButtons.OK, MessageBoxIcon.Warning)
            return
        if not t and not d:
            MessageBox.Show(u"Choose at least one .temp or .disp file.", TITLE, MessageBoxButtons.OK, MessageBoxIcon.Warning)
            return
        for path, nm in ((t, u".temp"), (d, u".disp"), (prt, u".prt")):
            if path and not System.IO.File.Exists(path):
                MessageBox.Show(u"The %s file was not found." % nm, TITLE, MessageBoxButtons.OK, MessageBoxIcon.Warning)
                return
        self.Enabled = False                          # yukleme sirasinda cift tiklama olmasin
        ok = False
        try:
            ok = self.files_cb(m, t, d, prt, bool(self.cbConv.Checked))
        finally:
            self.Enabled = True
        if ok:
            self.DialogResult = DialogResult.OK


class SaveForm(Form):
    """Save as .sc03: hedef dosya + hassasiyet (Compact float32 / Full double). Kaynaktaki hane sayisina gore oneri yapar."""
    def __init__(self, default_path, digits, src_is_pack):
        self.Text = TITLE + u" - Save as .sc03"
        self.ClientSize = Size(620, 330)
        self.StartPosition = FormStartPosition.CenterScreen
        self.FormBorderStyle = FormBorderStyle.FixedDialog
        self.MaximizeBox = False
        self.MinimizeBox = False
        self.out_path = u""
        self.prec = 0
        l = Label()
        l.Text = u"Save to:"
        l.SetBounds(12, 16, 80, 20)
        self.Controls.Add(l)
        self.tb = TextBox()
        self.tb.Text = default_path
        self.tb.SetBounds(90, 12, 430, 24)
        self.Controls.Add(self.tb)
        b = Button()
        b.Text = u"Browse..."
        b.SetBounds(530, 11, 80, 26)
        b.Click += self._browse
        self.Controls.Add(b)
        info = Label()
        info.Text = u"How the numbers are stored. Both choices keep every value exactly; they differ only in file size and speed."
        info.SetBounds(12, 50, 596, 36)
        self.Controls.Add(info)
        self.rb0 = RadioButton()
        self.rb0.Text = u"Automatic (recommended)  -  each block is stored as float32 when that reproduces the source numbers exactly, otherwise as double. Smallest lossless file."
        self.rb0.SetBounds(20, 94, 580, 40)
        self.Controls.Add(self.rb0)
        self.rb1 = RadioButton()
        self.rb1.Text = u"Full  -  everything as double (15 digits). About 1.6x larger; no checks needed."
        self.rb1.SetBounds(20, 140, 580, 40)
        self.Controls.Add(self.rb1)
        self.rb0.Checked = True
        self.rb1.Checked = False
        n = Label()
        n.Text = (u"The mesh and the .prt are stored as they are (compressed). After saving, some blocks are read back from the package and compared "
                  u"with the source; the result is shown.")
        n.SetBounds(12, 196, 596, 54)
        self.Controls.Add(n)
        ok = Button()
        ok.Text = u"Save"
        ok.SetBounds(430, 280, 85, 30)
        ok.Click += self._ok
        self.Controls.Add(ok)
        cn = Button()
        cn.Text = u"Cancel"
        cn.SetBounds(525, 280, 85, 30)
        cn.Click += lambda s_, e_: self.Close()
        self.Controls.Add(cn)
        self.AcceptButton = ok
        self.CancelButton = cn

    def _browse(self, sender, e):
        d = SaveFileDialog()
        d.Title = u"Save as .sc03"
        d.Filter = u"SC03 packages (*.sc03)|*.sc03|All files (*.*)|*.*"
        d.FileName = self.tb.Text
        if d.ShowDialog() == DialogResult.OK:
            self.tb.Text = d.FileName

    def _ok(self, sender, e):
        p = self.tb.Text.strip().strip('"')
        if not p:
            return
        if not p.lower().endswith(u".sc03"):
            p += u".sc03"
        self.out_path = p
        self.prec = 0 if self.rb0.Checked else 1
        self.DialogResult = DialogResult.OK
        self.Close()


class ExportForm(Form):
    """Export penceresi: solda TEK time listesi (Shift = aralik, Ctrl = tek tek), ortada ekle / cikar butonlari,
    sagda export edilecek time'lar. Altta ne export edilecegi isaretlenir (Temp ve / veya Disp, varsayilan ikisi de bos).
    Kayit adi bir kez sorulur; sonuna _temp / _disp eklenerek iki ayri dosya yazilir."""
    def __init__(self, owner):
        self.owner = owner
        self.Text = TITLE + u" - Export TXT"
        self.ClientSize = Size(910, 558)
        self.StartPosition = FormStartPosition.CenterParent
        self.FormBorderStyle = FormBorderStyle.FixedDialog
        self.MaximizeBox = False
        self.MinimizeBox = False
        self.chosen = set()                      # secilen time'lar
        self._left = []
        self._right = []
        self._lkind = []                         # sol listedeki her satir icin 0 = tam eslesme / filtre yok, 1 = yaklasik eslesme
        self._pasted = None                      # filtre: [(deger, yazilan metin)]; None = filtre yok
        self._bad = []                           # sayiya cevrilemeyen yapistirilan parcalar
        self._fstat = {}                         # orijinal time -> (tur, yazilan metin)
        self._miss = []                          # hic eslesmeyen yapistirilan degerler
        self._lofs = 0                           # sol listenin ustundeki kirmizi (eslesmeyen) satir sayisi
        self._pgen = 0
        self._rsig = None
        tset = set()
        if owner.tf is not None:
            tset.update(owner.tf.times)
        if owner.df is not None:
            tset.update(owner.df.times)
        self.all_times = sorted(tset)
        has_t = owner.tf is not None
        has_d = owner.df is not None
        self.lblSel = Label()
        self.lblSel.AutoSize = False
        self.lblSel.SetBounds(12, 10, 886, 18)
        self.Controls.Add(self.lblSel)
        gl = GroupBox()
        gl.Text = u"Times  (Shift = range, Ctrl = single, then press  >  )"
        gl.SetBounds(10, 34, 400, 318)
        self.Controls.Add(gl)
        self.gl = gl
        self._gl_hint = u"  (Shift = range, Ctrl = single, then press  >  )"
        self.lblLcnt = self._mk_lbl(gl, u"", 8, 295, 384)
        self.lbL = ListBox()
        self.lbL.DrawMode = DrawMode.OwnerDrawFixed                      # yaklasik eslesmeler renkli gosterilir
        self.lbL.DrawItem += self._draw_left
        self.lbL.SelectionMode = SelectionMode.MultiExtended
        self.lbL.SetBounds(8, 20, 384, 270)
        gl.Controls.Add(self.lbL)
        for text, y, h in ((u">", 100, self._add_sel), (u">>", 136, self._add_all),
                           (u"<", 196, self._remove_sel), (u"<<", 232, self._remove_all)):
            b = Button()
            b.Text = text
            b.SetBounds(418, y, 64, 30)
            b.Click += (lambda hh: (lambda s_, e_: hh()))(h)
            self.Controls.Add(b)
        gr = GroupBox()
        gr.Text = u"To export  (Shift / Ctrl, then press  <  to remove)"
        gr.SetBounds(490, 34, 400, 318)
        self.Controls.Add(gr)
        self.gr = gr
        self._gr_hint = u"  (Shift / Ctrl, then press  <  to remove)"
        self.lblRcnt = self._mk_lbl(gr, u"", 8, 295, 384)
        self.lbR = ListBox()
        self.lbR.SelectionMode = SelectionMode.MultiExtended
        self.lbR.SetBounds(8, 20, 384, 270)
        gr.Controls.Add(self.lbR)
        self.chkFilter = CheckBox()                                  # filtre alani istenince acilir, pencere asagi buyur
        self.chkFilter.Text = u"Filter times  (paste a column from Excel)"
        self.chkFilter.SetBounds(14, 356, 330, 22)
        self.chkFilter.CheckedChanged += lambda s_, e_: self._toggle_filter()
        self.Controls.Add(self.chkFilter)
        gf = GroupBox()
        gf.Text = u"Filter times  -  paste a column from Excel, press Filter (matches against the times shown above)"
        gf.SetBounds(10, 382, 880, 330)
        gf.Visible = False
        self.Controls.Add(gf)
        self.gf = gf
        self.tbPaste = TextBox()
        self.tbPaste.Multiline = True
        self.tbPaste.ScrollBars = ScrollBars.Vertical
        self.tbPaste.AcceptsReturn = True
        self.tbPaste.WordWrap = False
        self.tbPaste.SetBounds(8, 18, 300, 282)
        gf.Controls.Add(self.tbPaste)
        self.lblPcnt = self._mk_lbl(gf, u"Pasted: 0 values", 8, 304, 300)
        self.tbPaste.TextChanged += lambda s_, e_: self._paste_count()
        bf = Button()
        bf.Text = u"Filter"
        bf.SetBounds(316, 18, 90, 30)
        bf.Click += lambda s_, e_: self._apply_filter()
        gf.Controls.Add(bf)
        bx = Button()
        bx.Text = u"Clear filter"
        bx.SetBounds(316, 54, 90, 30)
        bx.Click += lambda s_, e_: self._clear_filter()
        gf.Controls.Add(bx)
        self.rtbRep = RichTextBox()
        self.rtbRep.ReadOnly = True
        self.rtbRep.BackColor = Color.White
        self.rtbRep.ScrollBars = RichTextBoxScrollBars.Vertical
        self.rtbRep.SetBounds(414, 18, 456, 300)
        gf.Controls.Add(self.rtbRep)
        go = GroupBox()
        go.Text = u"Export"
        go.SetBounds(10, 382, 880, 122)
        self.go = go
        self.Controls.Add(go)
        # --- Temp ---
        self.chkT = self._mk_chk(go, u"Temp", 10, 22, 62, False)
        self.chkT.Enabled = has_t
        self.lblTU = self._mk_lbl(go, u"Temp unit:", 90, 26, 66)
        self.cbTU = self._mk_combo(go, 160, 22, 64, [u"C", u"K"])
        # --- Disp ---
        self.chkD = self._mk_chk(go, u"Disp", 10, 56, 62, False)
        self.chkD.Enabled = has_d
        self.lblDC = self._mk_lbl(go, u"Disp columns:", 90, 60, 86)
        self.chkUX = self._mk_chk(go, u"UX", 180, 56, 52, True)
        self.chkUY = self._mk_chk(go, u"UY", 236, 56, 52, True)
        self.chkUZ = self._mk_chk(go, u"UZ", 292, 56, 52, bool(owner.is3d))
        self.chkUZ.Visible = bool(owner.is3d)                                  # UZ sadece 3D modelde
        self.chkUS = self._mk_chk(go, u"USUM", 348, 56, 70, False)
        self.lblDU = self._mk_lbl(go, u"Disp unit:", 440, 60, 64)
        self.cbDU = self._mk_combo(go, 508, 56, 70, [u"mm", u"m"])
        # --- ortak ---
        self._mk_lbl(go, u"Separator:", 10, 94, 70)
        self.cbSep = self._mk_combo(go, 84, 90, 90, [u"Tab", u"Space", u"Comma"])
        self._mk_lbl(go, u"Time shift (s):", 196, 94, 92)
        self.tbShift = TextBox()
        self.tbShift.Text = u"%.6g" % owner.time_shift          # ana penceredeki Time shift ile acilir
        self.tbShift.SetBounds(292, 90, 70, 24)
        go.Controls.Add(self.tbShift)
        self._mk_lbl(go, u"Renames times in the file only (e.g. 3 or -3)", 370, 94, 360)
        self.tbShift.TextChanged += lambda s_, e_: self._refresh_lists()
        self.chkT.CheckedChanged += lambda s_, e_: self._enable()
        self.chkD.CheckedChanged += lambda s_, e_: self._enable()
        be = Button()
        be.Text = u"Export..."
        be.SetBounds(710, 514, 110, 32)
        self.be = be
        be.Click += lambda s_, e_: self._do_export()
        self.Controls.Add(be)
        bc = Button()
        bc.Text = u"Close"
        bc.SetBounds(830, 514, 60, 32)
        self.bc = bc
        bc.Click += lambda s_, e_: self.Close()
        self.Controls.Add(bc)
        self.CancelButton = bc
        self._enable()
        self._refresh_label()
        self._refresh_lists()
        self._layout_export()

    def _layout_export(self):
        """Filtre kapaliyken kisa pencere; acilinca pencere asagi buyur (ekrana sigmazsa filtre alani kisalir)."""
        y = 382
        fh = 330
        if self.chkFilter.Checked:
            wa = Screen.FromControl(self).WorkingArea
            fh = max(150, min(330, wa.Height - 90 - 558 - 6))
            self.gf.SetBounds(10, y, 880, fh)
            self.tbPaste.SetBounds(8, 18, 300, fh - 48)
            self.lblPcnt.SetBounds(8, fh - 26, 300, 18)
            self.rtbRep.SetBounds(414, 18, 456, fh - 26)
            self.gf.Visible = True
            y += fh + 6
        else:
            self.gf.Visible = False
        self.go.SetBounds(10, y, 880, 122)
        self.be.SetBounds(710, y + 132, 110, 32)
        self.bc.SetBounds(830, y + 132, 60, 32)
        self.ClientSize = Size(910, y + 132 + 32 + 12)
        wa = Screen.FromControl(self).WorkingArea
        self.Top = max(wa.Top, min(self.Top, wa.Bottom - self.Height))

    def _paste_count(self):
        vals, bad = self._parse_paste(self.tbPaste.Text)
        self.lblPcnt.Text = u"Pasted: %d value(s)" % len(vals) + (u"   (not a number: %d)" % len(bad) if bad else u"")

    def _toggle_filter(self):
        if not self.chkFilter.Checked and self._pasted is not None:
            self._clear_filter()                                          # filtre kapatilinca tum time'lar geri gelir
        self._layout_export()

    def _mk_lbl(self, parent, text, x, y, w):
        l = Label()
        l.AutoSize = False
        l.Text = text
        l.SetBounds(x, y, w, 18)
        parent.Controls.Add(l)
        return l

    def _mk_chk(self, parent, text, x, y, w, checked):
        c = CheckBox()
        c.Text = text
        c.SetBounds(x, y, w, 22)
        c.Checked = checked
        parent.Controls.Add(c)
        return c

    def _mk_combo(self, parent, x, y, w, items):
        c = ComboBox()
        c.DropDownStyle = ComboBoxStyle.DropDownList
        c.SetBounds(x, y, w, 24)
        for it in items:
            c.Items.Add(it)
        c.SelectedIndex = 0
        parent.Controls.Add(c)
        return c

    def _enable(self):
        """Temp secenekleri Temp isaretliyse, Disp secenekleri (UX / UY / USUM, birim) Disp isaretliyse aktif."""
        t, d = self.chkT.Checked, self.chkD.Checked
        for c in (self.lblTU, self.cbTU):
            c.Enabled = t
        for c in (self.lblDC, self.chkUX, self.chkUY, self.chkUZ, self.chkUS, self.lblDU, self.cbDU):
            c.Enabled = d

    def _refresh_label(self):
        self.lblSel.Text = u"Selected nodes to export: %d" % len(self.owner.view.sel)

    def _refresh_lists(self):
        sh = self._shift_value()
        filt = self._pasted is not None
        if filt:
            self._render_report(sh)
        self._left = [t for t in self.all_times if t not in self.chosen and (not filt or t in self._fstat)]
        self._lkind = [self._fstat[t][0] if filt else 0 for t in self._left]
        self._right = sorted(self.chosen)
        ltxt = []
        top = []
        self._lofs = len(top)
        for t, k in zip(self._left, self._lkind):
            if k == 1:
                ltxt.append(u"t = %.6g s     (~ pasted %s)" % (t + sh, self._fstat[t][1]))
            else:
                ltxt.append(u"t = %.6g s" % (t + sh))                    # iki liste de shift'li time'i gosterir (secim orijinal time'a gore)
        ltxt = top + ltxt
        self._lkind = [2] * len(top) + self._lkind
        rtxt = [u"t = %.6g s" % (t + sh) for t in self._right]
        for lb, txt in ((self.lbL, ltxt), (self.lbR, rtxt)):
            lb.BeginUpdate()
            try:
                lb.Items.Clear()
                lb.Items.AddRange(System.Array[object](txt))
            finally:
                lb.EndUpdate()
        nl, nr = len(self._left), len(self._right)
        if filt:
            self.gl.Text = u"Times: %d (filtered from %d)" % (nl, len([t for t in self.all_times if t not in self.chosen])) + self._gl_hint
            self.lblLcnt.Text = u"%d time(s) shown (filtered)" % nl
        else:
            self.gl.Text = u"Times: %d" % nl + self._gl_hint
            self.lblLcnt.Text = u"%d time(s)" % nl
        self.gr.Text = u"To export: %d" % nr + self._gr_hint
        self.lblRcnt.Text = u"%d time(s) to export" % nr

    # ----- time filtresi (Excel'den yapistirma) -----
    def _draw_left(self, sender, e):
        i = e.Index
        if i < 0 or i >= self.lbL.Items.Count:
            return
        e.DrawBackground()
        sel = (e.State & DrawItemState.Selected) == DrawItemState.Selected
        kind = self._lkind[i] if i < len(self._lkind) else 0
        br = SystemBrushes.HighlightText if sel else (Brushes.DarkOrange if kind == 1 else (Brushes.Firebrick if kind == 2 else SystemBrushes.ControlText))
        e.Graphics.DrawString(self.lbL.Items[i].ToString(), e.Font, br, float(e.Bounds.X + 2), float(e.Bounds.Y))
        e.DrawFocusRectangle()

    def _parse_paste(self, text):
        """Yapistirilan metni sayilara cevirir: bosluk / satir / tab / noktali virgul ayirir; tek virgul + nokta yok = ondalik virgul (123,4)."""
        vals, bad = [], []
        for tok in re.split(r"[\s;]+", text.strip()):
            if not tok:
                continue
            parts = [tok]
            if u"," in tok:
                if u"." not in tok and tok.count(u",") == 1:
                    parts = [tok.replace(u",", u".")]
                else:
                    parts = [x for x in tok.split(u",") if x]
            for x in parts:
                try:
                    v = float(x)
                    if v != v or abs(v) == float("inf"):
                        raise ValueError
                    vals.append((v, x))
                except Exception:
                    bad.append(x)
        return vals, bad

    def _apply_filter(self):
        vals, bad = self._parse_paste(self.tbPaste.Text)
        if not vals and not bad:
            self._clear_filter()
            return
        self._pasted = vals
        self._bad = bad
        self._pgen += 1
        self._match(self._shift_value())              # eslestirme SADECE simdi (o anki shift'e gore); sonra shift degisse de ayni time'lar kalir
        self._refresh_lists()

    def _clear_filter(self):
        self._pasted = None
        self._bad = []
        self._fstat = {}
        self._miss = []
        self._pgen += 1
        self._rsig = None
        self.tbPaste.Text = u""
        self.rtbRep.Clear()
        self._refresh_lists()

    def _match(self, sh):
        """Yapistirilan degerleri, Filter'a basildigi andaki shift'li time'larla eslestirir (shift 0 ise orijinal time'larla):
        tam esit = normal, yakin ama farkli = uyari, uzak = bulunamadi. Sonuc time'lar orijinal time cinsinden saklanir."""
        D = [t + sh for t in self.all_times]
        fstat, miss = {}, []
        for v, raw in self._pasted:
            if not D:
                miss.append((v, u"%s  (no time to match)" % raw))
                continue
            k = bisect.bisect_left(D, v)
            j = min([q for q in (k - 1, k) if 0 <= q < len(D)], key=lambda q: abs(D[q] - v))
            d = abs(D[j] - v)
            if d <= 1e-6 * max(1.0, abs(v)):
                kind = 0
            else:
                gaps = [abs(D[j] - D[q]) for q in (j - 1, j + 1) if 0 <= q < len(D)]
                lim = max(0.01 * abs(v), 0.01)
                if gaps:
                    lim = min(lim, 0.5 * min(gaps))
                kind = 1 if d <= lim else -1
            if kind < 0:
                miss.append((v, u"%s  (no time close enough)" % raw))
                continue
            t = self.all_times[j]
            old = fstat.get(t)
            if old is None:
                fstat[t] = (kind, raw, v)
            elif old[0] == 1 and kind == 0:                    # tam eslesme yaklasik olanin yerini alir
                miss.append((old[2], u"%s  (same time as %s)" % (old[1], raw)))
                fstat[t] = (kind, raw, v)
            else:                                              # ayni time'a ikinci deger: eslesmemis
                miss.append((v, u"%s  (same time as %s)" % (raw, old[1])))
        self._fstat = fstat
        self._miss = miss
        self._rsig = None

    def _render_report(self, sh):
        """Rapor kutusu: eslesme sonucu sabit kalir, gosterilen time'lar o anki shift'e gore yazilir."""
        sig = (sh, self._pgen)
        if sig == self._rsig:
            return
        self._rsig = sig
        fstat, miss = self._fstat, self._miss
        nex = len([t for t in fstat if fstat[t][0] == 0])
        nap = len(fstat) - nex
        nm = len(miss) + len(self._bad)
        r = self.rtbRep
        r.Clear()
        self._rep(u"Pasted values: %d   -   %d time found\n" % (len(self._pasted), len(fstat)), Color.Black)
        self._rep(u"Exact: %d" % nex, Color.ForestGreen)
        self._rep(u"     Approximate: %d" % nap, Color.DarkOrange)
        self._rep(u"     Not matched: %d\n\n" % nm, Color.Firebrick if nm else Color.ForestGreen)
        ent = []                                              # (siralama degeri, tur, metin): hepsi kendi saniye sirasinda
        for t in fstat:
            kind, raw, v = fstat[t]
            d = t + sh
            if kind == 0:
                ent.append((d, 0, u"%.6g   exact" % d, Color.ForestGreen))
            else:
                ent.append((d, 1, u"%s  ->  %.6g   approximate" % (raw, d), Color.DarkOrange))
        for v, txt in miss:
            ent.append((v, 2, u"%s   NOT MATCHED" % txt, Color.Firebrick))
        ent.sort(key=lambda e_: (e_[0], e_[1]))
        for e_ in ent:
            self._rep(e_[2] + u"\n", e_[3])
        for raw in self._bad:
            self._rep(u"%s   NOT A NUMBER (ignored)\n" % raw, Color.Firebrick)

    def _rep(self, text, color):
        r = self.rtbRep
        r.SelectionStart = r.TextLength
        r.SelectionLength = 0
        r.SelectionColor = color
        r.AppendText(text)

    def _shift_value(self):
        """Time shift kutusu: bos / gecersiz -> 0.0 (gecersizlik export'ta ayrica uyarilir)."""
        try:
            return float(self.tbShift.Text.strip().replace(u",", u"."))
        except Exception:
            return 0.0

    def _shift_ok(self):
        t = self.tbShift.Text.strip()
        if not t:
            return True
        try:
            float(t.replace(u",", u"."))
            return True
        except Exception:
            return False

    def _add_sel(self):
        for i in [i - self._lofs for i in self.lbL.SelectedIndices]:
            if 0 <= i < len(self._left):
                self.chosen.add(self._left[i])
        self._refresh_lists()

    def _add_all(self):
        self.chosen.update(self._left)                   # filtre varken sadece soldaki (eslesen) time'lar
        self._refresh_lists()

    def _remove_sel(self):
        for i in [i for i in self.lbR.SelectedIndices]:
            if 0 <= i < len(self._right):
                self.chosen.discard(self._right[i])
        self._refresh_lists()

    def _remove_all(self):
        self.chosen = set()
        self._refresh_lists()

    def _do_export(self):
        if not self._shift_ok():
            MessageBox.Show(u"Time shift gecerli bir sayi olmali (ornek: 3 veya -3).", TITLE, MessageBoxButtons.OK, MessageBoxIcon.Warning)
            return
        comps = []
        if self.chkUX.Checked:
            comps.append(u"UX")
        if self.chkUY.Checked:
            comps.append(u"UY")
        if self.chkUZ.Checked and self.chkUZ.Visible:
            comps.append(u"UZ")
        if self.chkUS.Checked:
            comps.append(u"USUM")
        opts = {"times": sorted(self.chosen),
                "shift": self._shift_value(),
                "do_temp": self.chkT.Checked,
                "do_disp": self.chkD.Checked,
                "comps": comps,
                "disp_unit": u"m" if self.cbDU.SelectedIndex == 1 else u"mm",
                "temp_unit": u"K" if self.cbTU.SelectedIndex == 1 else u"C",
                "sep": [u"\t", u"  ", u","][max(0, self.cbSep.SelectedIndex)]}
        self.owner.run_export(opts)
        self._refresh_label()


# ---------------------------------------------------------------
# Koyu tema renkleri / sol arac seridi dugmesi
# ---------------------------------------------------------------
C_WIN = (22, 24, 28)
C_PANEL = (33, 37, 43)
C_CARD = (44, 49, 57)
C_BORDER = (70, 77, 88)
C_TEXT = (232, 235, 240)
C_MUTED = (150, 158, 170)
C_COMBO = (30, 34, 40)
GRP = {"view": (41, 121, 214), "sel": (38, 158, 98), "hide": (232, 126, 30), "tool": (140, 80, 200),
       "exp": (0, 150, 160), "file": (110, 120, 135)}
TOPH, RAILW, SIDEW = 72, 116, 382
DOMW = 272                     # Domain paneli genisligi
SIDEMIN = 382                  # sag panel bundan dar olamaz (yazilar ust uste binmesin)
_BR, _PN = {}, {}


def rgb(t):
    return Color.FromArgb(t[0], t[1], t[2])


def mixc(c, bg, a):
    return tuple(int(bg[i] * (1.0 - a) + c[i] * a) for i in range(3))


def brush_of(t):
    b = _BR.get(t)
    if b is None:
        b = _BR[t] = SolidBrush(rgb(t))
    return b


def pen_of(t, w=1.0):
    k = (t, w)
    p_ = _PN.get(k)
    if p_ is None:
        p_ = _PN[k] = Pen(rgb(t), w)
    return p_


class RailButton(Panel):
    """Sol arac seridi dugmesi: ustte buyuk simge, altta kucuk etiket. toggle ise set_on() ile vurgulanir."""
    def __init__(self, glyph, text, grp, handler):
        Panel.__init__(self)
        self.DoubleBuffered = True
        self.glyph, self.text_, self.grp = glyph, text, grp
        self.on = False
        self._hover = False
        self._down = False
        self._handler = handler
        self.Cursor = Cursors.Hand
        self.f_g = Font("Segoe UI Symbol", 15.0)
        self.f_gs = Font("Segoe UI Symbol", 11.5)
        self.f_t = Font("Segoe UI", 7.5, FontStyle.Bold)
        self.sf = StringFormat()
        self.sf.Alignment = StringAlignment.Center
        self.sf.LineAlignment = StringAlignment.Center
        self.Paint += self._paint
        self.MouseEnter += lambda s, e: self._set(hover=True)
        self.MouseLeave += lambda s, e: self._set(hover=False, down=False)
        self.MouseDown += lambda s, e: self._set(down=True)
        self.MouseUp += self._up

    def _set(self, hover=None, down=None):
        if hover is not None:
            self._hover = hover
        if down is not None:
            self._down = down
        self.Invalidate()

    def _up(self, sender, e):
        was = self._down
        self._down = False
        self.Invalidate()
        if was and 0 <= e.X <= self.Width and 0 <= e.Y <= self.Height:
            self._handler()

    def set_on(self, on):
        self.on = on
        self.Invalidate()

    def _paint(self, sender, e):
        g = e.Graphics
        W, H = self.Width, self.Height
        c = GRP[self.grp]
        if self.on:
            fill, border, fg, tx = c, mixc(c, (255, 255, 255), 0.45), (255, 255, 255), (255, 255, 255)
        else:
            a = 0.52 if self._down else (0.40 if self._hover else 0.26)
            fill, border = mixc(c, C_CARD, a), mixc(c, C_CARD, 0.62)
            fg, tx = mixc(c, (255, 255, 255), 0.55), (222, 226, 234)
        g.Clear(rgb(C_PANEL))
        g.FillRectangle(brush_of(fill), 0, 0, W - 1, H - 1)
        g.DrawRectangle(pen_of(border, 1.0), 0, 0, W - 1, H - 1)
        small = H < 46
        lh = 14 if small else 17
        g.DrawString(self.glyph, self.f_gs if small else self.f_g, brush_of(fg), RectangleF(0.0, 1.0, float(W), float(H - lh)), self.sf)
        g.DrawString(self.text_, self.f_t, brush_of(tx), RectangleF(0.0, float(H - lh), float(W), 15.0), self.sf)


def app_icon(form):
    """Exe olarak calisirken (SC03_EXE ortam degiskeni) pencere / gorev cubugu ikonu exe'nin ikonu olur; Mechanical icinde dokunulmaz."""
    try:
        import os
        ok = False
        try:                                      # once exe'nin icine gomulu sc03.ico (yoldan bagimsiz, her pencerede ayni ikon)
            asm = System.Reflection.Assembly.GetEntryAssembly()
            if asm is not None:
                for nm in asm.GetManifestResourceNames():
                    if nm.lower().endswith("sc03.ico"):
                        st = asm.GetManifestResourceStream(nm)
                        form.Icon = System.Drawing.Icon(st)
                        ok = True
                        break
        except Exception:
            ok = False
        if not ok:
            p = os.environ.get("SC03_EXE")
            if p and os.path.exists(p):
                form.Icon = System.Drawing.Icon.ExtractAssociatedIcon(p)
    except Exception:
        pass


def force_taskbar(form):
    """Ansys'e bagli (owner'li) pencerelerde gorev cubugu dugmesi bazen cikmaz: pencere stiline APPWINDOW eklenir."""
    try:
        form.ShowInTaskbar = True
    except Exception:
        pass
    try:
        import ctypes
        u = ctypes.windll.user32
        h = int(form.Handle.ToInt64())
        st = u.GetWindowLongW(h, -20)
        u.SetWindowLongW(h, -20, (st | 0x00040000) & ~0x00000080)      # WS_EX_APPWINDOW acik, TOOLWINDOW kapali
    except Exception:
        pass


def _short(v):
    """Koordinat metni: gereksiz sifirsiz (5.10000 -> 5.1)."""
    t = u"%.5f" % v
    t = t.rstrip(u"0").rstrip(u".")
    return u"0" if t in (u"", u"-0") else t


def _reported(fn):
    """C# tarafinda hata olursa sessiz kalmasin: hata penceresi gosterir (Python yedegi yok)."""
    def w(self, *a, **k):
        try:
            return fn(self, *a, **k)
        except Cancelled:
            raise
        except Exception as ex:
            MessageBox.Show(u"%s:\n%s" % (fn.__name__, ex), TITLE + u" - C# error", MessageBoxButtons.OK, MessageBoxIcon.Error)
    w.__name__ = fn.__name__
    return w


class DomainPanel(Panel):
    """Domain / body paneli (ana pencerenin sag tarafina yapisik). Kaynak: secili node'larin domain'leri / tum domain'ler / tum component'ler; ustte domain secim dugmeleri; renklendirme; secme / sadece goster."""
    MODE_TXT = {0: u"Only this\ndomain", 1: u"This domain +\ntouching domains", 2: u"All connected\ndomains", 3: u"Whole\ncomponent",
                4: u"Connected domains\nof the same component"}
    MAXSHOW = 300                                 # 'picked nodes' listesinde en cok bu kadar domain gosterilir (gerisi hep dahil sayilir)

    def __init__(self, owner):
        Panel.__init__(self)
        self.owner = owner
        self.dm = owner.dom
        self.rows = []                            # (anahtar, yazi, (r, g, b) ya da None)
        self.cur = set()
        self._upd = False
        self.busy = False
        self.nshow = 0
        self._nk = None
        self._nv = 0
        self.source = 0                           # 0 = secili node'lar, 1 = tum domain'ler, 2 = tum component'ler
        self.cat_kind = None                      # ekranda renklendirme: None / 0 = domain / 1 = component
        self.face_nodes = 0                       # domain / component yuzu seciliyken: node sayisi ('Add to list' icin)
        self.click_kind = 0                       # ekrana tiklama: 0 = node, 1 = tum domain, 2 = tum component
        self.picked = set()                       # ekrana tiklayarak secilen domain / component anahtarlari
        self._hov = None
        self._tm = Timer()
        self._tm.Interval = 150
        self._tm.Tick += lambda s_, e_: self._tick()
        self.mode = 4 if self.dm.has_comp else 2
        self.BackColor = rgb(C_PANEL)
        self.ForeColor = rgb(C_TEXT)
        self.Visible = False
        self.Width = DOMW
        X, IW = 8, DOMW - 16
        t_ = self._lab(u"Domain / body", X, 6, 150, 22)
        t_.Font = Font("Segoe UI", 10.5, FontStyle.Bold)
        self._btn(u"Hide \u25c2", DOMW - 8 - 72, 5, 72, owner.domain_clicked, h=24)
        self.lblHover = self._lab(u"Under the mouse: -", X, 32, IW, 16)
        self.lblHover.ForeColor = rgb(C_MUTED)
        self._lab(u"Select by:", X, 54, IW, 16)
        w3 = (IW - 8) // 3
        self.kbtns = []
        for i, t_ in enumerate((u"Node", u"Domain", u"Component")):
            if i == 2 and not self.dm.has_comp:
                break
            self.kbtns.append(self._btn(t_, X + (w3 + 4) * i, 72, w3, (lambda k=i: self._set_click(k)), h=34))
        self._lab(u"Include:", X, 112, IW, 16)
        self.mbtns = []
        w2 = (IW - 4) // 2
        self.mode_ids = [0, 1, 4, 3] if self.dm.has_comp else [0, 1, 2]
        for i, mid in enumerate(self.mode_ids):
            self.mbtns.append(self._btn(self.MODE_TXT[mid], X + (w2 + 4) * (i % 2), 130 + 52 * (i // 2), w2, (lambda k=i: self._set_mode(k)), h=48))
        self.lblInfo = self._lab(u"", X, 238, IW, 44)
        self.lbStart = ListBox()
        self.lbStart.SelectionMode = SelectionMode.MultiExtended
        self.lbStart.DrawMode = DrawMode.OwnerDrawFixed
        self.lbStart.ItemHeight = 18
        self.lbStart.HorizontalScrollbar = True
        self.lbStart.BackColor = rgb(C_COMBO)
        self.lbStart.ForeColor = rgb(C_TEXT)
        self.lbStart.DrawItem += lambda s_, e_: self._draw_item(e_)
        self.lbStart.SelectedIndexChanged += lambda s_, e_: self._recalc()
        self.Controls.Add(self.lbStart)
        self.lblRes = self._lab(u"", X, 0, IW, 32)
        self.tbRes = TextBox()
        self.tbRes.Multiline = True
        self.tbRes.ReadOnly = True
        self.tbRes.ScrollBars = ScrollBars.Vertical
        self.tbRes.Font = Font("Consolas", 9.0)
        self.tbRes.BackColor = rgb(C_COMBO)
        self.tbRes.ForeColor = rgb(C_TEXT)
        self.Controls.Add(self.tbRes)
        self.Resize += lambda s_, e_: self._relayout()
        self._style()

    def _relayout(self):
        H, X, IW = self.Height, 8, DOMW - 16
        if H < 400:
            return
        bot = H - 8
        top = 286
        lh = max(54, int((bot - top) * 0.5))
        self.lbStart.SetBounds(X, top, IW, lh)
        self.lblRes.SetBounds(X, top + lh + 4, IW, 32)
        rt = top + lh + 38
        self.tbRes.SetBounds(X, rt, IW, max(30, bot - rt))

    def hide_panel(self):
        """Paneli gizler: renkler ve ekrana tiklayarak secim modu kapanir."""
        try:
            self._tm.Stop()
        except Exception:
            pass
        try:
            self.owner._rail_dom_on(False)
        except Exception:
            pass
        try:
            v = self.owner.view
            v.click_kind = 0
            if self.cat_kind is not None:
                v.set_cat(None)
        except Exception:
            pass
        self.cat_kind = None
        self.click_kind = 0
        self.picked = set()
        self._face(None)
        self.face_nodes = 0
        self._style()
        self.Visible = False
        self.owner.update_add_button()
        self.owner._layout()

    # ----- ekrana tiklayarak domain / component secimi -----
    def _set_click(self, k):
        self.click_kind = k
        self.picked = set()
        self._face(None)
        self.owner.view.click_kind = k
        self._hov = None
        self._set_source(k)                       # Node: secili node'larin domain'leri; Domain / Component: tum liste
        self._colour(None if k == 0 else k - 1)   # Domain / Component: ekran direkt renklenir; Node: renk kapali

    def _dom_of(self, el):
        if el is None:
            return None
        try:
            d = self.dm.edom[el]
        except Exception:
            return None
        return d if (d > 0 and d in self.dm.dom_ecount) else None

    def _key_of(self, el, kind):
        d = self._dom_of(el)
        if d is None:
            return None
        if kind == 2 and self.dm.comp(d) is not None:
            return self.dm.comp(d)
        return d

    def _face(self, body):
        """Domain kumesini ekranda yuz gibi vurgular (motor maskesi); None = vurguyu kaldir."""
        v = self.owner.view
        if not hasattr(v, "set_face"):
            return
        if not body:
            v.set_face(None)
            return
        e = self._eng()
        if e is None:
            return
        try:
            m, H = e
            if self.owner.is3d:
                v.set_face(H.FaceNodes(m.AllConn, m.NE, self.dm.edom, self._keep(), m.N))
            else:
                v.set_face(H.ElemMask(self.dm.edom, m.NE, self._keep()))
        except Exception:
            v.set_face(None)

    def hover(self, el, kind):
        k = self._key_of(el, kind)
        if k == self._hov:
            return
        self._hov = k
        if k is None:
            self.lblHover.Text = u"Under the mouse: -"
        elif kind == 2 and self.dm.has_comp:
            self.lblHover.Text = u"Under the mouse: component %s" % (k,)
        else:
            self.lblHover.Text = u"Under the mouse: " + self.dm.label(k)

    def _clear_pend(self):
        """Ekrandaki sari (gecici) node secimini birakir."""
        o = self.owner
        v = o.view
        if not len(v.pend):
            return
        self.busy = True
        try:
            o.push_undo()
            v.pend = set()
            o.selection_changed(False)
        finally:
            self.busy = False

    @_reported
    def click_pick(self, el, kind, ctrl):
        """Ekrana tiklama: tiklanan elemanin domain'i / component'i secilir (listede de secilir, 'Include' modu uygulanir); Ctrl: ekle / cikar.
        Bos yere tiklama: secimi ve sari node'lari birakir."""
        key = self._key_of(el, kind)
        if key is None:
            if ctrl:
                return True
            self.picked = set()
            self._clear_pend()
        else:
            if ctrl:
                if key in self.picked:
                    self.picked.discard(key)
                else:
                    self.picked.add(key)
            else:
                self.picked = set([key])
                self._clear_pend()
        self._upd = True
        try:
            self.lbStart.ClearSelected()
            first = None
            for i in range(min(self.nshow, len(self.rows))):
                if self.rows[i][0] in self.picked:
                    self.lbStart.SetSelected(i, True)
                    if key is not None and self.rows[i][0] == key:
                        first = i
            if first is not None:
                self.lbStart.TopIndex = max(0, first - 2)
        finally:
            self._upd = False
        self._recalc()
        return True

    def _style(self):
        on, off = rgb(GRP["sel"]), rgb(C_CARD)
        for i, b in enumerate(self.kbtns):
            b.BackColor = on if i == self.click_kind else off
        for i, b in enumerate(self.mbtns):
            b.BackColor = on if (self.mode_ids[i] == self.mode and self.source != 2) else off
            b.Enabled = self.source != 2

    def _set_mode(self, k):
        self.mode = self.mode_ids[k]
        self._style()
        self._recalc()

    def _set_source(self, k):
        self.source = k
        self._style()
        dm = self.dm
        if k == 0:
            self.refresh()
            return
        dm.build_cats()
        rows = []
        if k == 1:
            for d in sorted(dm.dom_ecount, key=lambda x: ((dm.comp(x) if dm.comp(x) is not None else 0), x)):
                rows.append((d, u"%s   [%d elements]" % (dm.label(d), dm.dom_ecount[d]), CAT_COLS[dm.dom_cat.get(d, 0) % len(CAT_COLS)]))
            info = u"All domains: click one here or on the screen (Ctrl+click adds / removes)."
        else:
            cd = {}
            for d in dm.dom_ecount:
                cd.setdefault(dm.comp(d), []).append(d)
            for c in sorted(cd):
                ds = cd[c]
                mats = sorted(set(dm.prt[d]["mat"] for d in ds if d in dm.prt))
                rows.append((c, u"Component %s   (%d domains | %d elements | %s)" % (c, len(ds), sum(dm.dom_ecount[d] for d in ds), u", ".join(mats[:4]) + (u" ..." if len(mats) > 4 else u"")),
                             CAT_COLS[dm.comp_cat.get(c, 0) % len(CAT_COLS)]))
            info = u"All components: click one here or on the screen (Ctrl+click adds / removes)."
        self.lblInfo.Text = info
        self._fill(rows, False)

    def _fill(self, rows, select_all):
        self.rows = rows
        self.nshow = min(len(rows), self.MAXSHOW) if self.source == 0 else len(rows)
        self._upd = True
        self.lbStart.BeginUpdate()
        try:
            self.lbStart.Items.Clear()
            for r in rows[:self.nshow]:
                self.lbStart.Items.Add(r[1])
            if len(rows) > self.nshow:
                self.lbStart.Items.Add(u"... +%d more domains (always included)" % (len(rows) - self.nshow))
            if select_all:
                for i in range(self.nshow):       # farkli yerlerden secilen node'larin TUM domain'leri birlikte secili gelir
                    self.lbStart.SetSelected(i, True)
        finally:
            self.lbStart.EndUpdate()
        self._upd = False
        self._recalc()

    def _draw_item(self, e):
        i = e.Index
        if i < 0:
            return
        e.DrawBackground()
        g = e.Graphics
        r = e.Bounds
        txt = self.lbStart.Items[i] if i < self.lbStart.Items.Count else u""
        if i < len(self.rows) and self.rows[i][2] is not None:
            c = self.rows[i][2]
            br = SolidBrush(Color.FromArgb(c[0], c[1], c[2]))
            g.FillRectangle(br, r.X + 2, r.Y + 2, 14, r.Height - 4)
            br.Dispose()
        tb = SolidBrush(rgb(C_TEXT))
        g.DrawString(txt, e.Font, tb, float(r.X + 22), float(r.Y + 1))
        tb.Dispose()
        e.DrawFocusRectangle()

    def _lab(self, text, x, y, w, h):
        l = Label()
        l.Text = text
        l.SetBounds(x, y, w, h)
        l.ForeColor = rgb(C_TEXT)
        l.Font = Font("Segoe UI", 8.5)
        self.Controls.Add(l)
        return l

    def _btn(self, text, x, y, w, handler, h=34):
        b = Button()
        b.Text = text
        b.SetBounds(x, y, w, h)
        b.FlatStyle = FlatStyle.Flat
        b.BackColor = rgb(C_CARD)
        b.ForeColor = rgb(C_TEXT)
        b.UseVisualStyleBackColor = False
        b.Font = Font("Segoe UI", 8.0)
        b.FlatAppearance.BorderColor = rgb(C_BORDER)
        b.Click += lambda s, e: handler()
        self.Controls.Add(b)
        return b

    # ----- ekranda secim degisince (secili node'lar kaynagi) -----
    def schedule(self):
        """Ekranda secim degisti: hesap hemen degil, kisa bir bekleme sonrasi bir kez yapilir (arka arkaya secimde takilma olmasin)."""
        if self.source != 0:
            return
        try:
            self._tm.Stop()
            self._tm.Start()
        except Exception:
            pass

    def _tick(self):
        self._tm.Stop()
        if self.IsDisposed or not self.Visible or self.busy or self.source != 0:
            return
        self.refresh()

    def _eng(self):
        """(motor mesh'i, C# yardimcisi): hepsi C#; Python yedegi yok."""
        return (self.owner.view.cloud if self.owner.is3d else self.owner.view.mesh), self.dm.H

    def _keep(self):
        n = self.dm.maxdom + 1
        k = System.Array[bool]([False] * n)
        for d in self.cur:
            if 0 <= d < n:
                k[d] = True
        return k

    def _count_nodes(self):
        """Mevcut body'nin farkli node sayisi (ayni body icin onbellekte)."""
        key = frozenset(self.cur)
        if self._nk != key:
            m, H = self._eng()
            self._nk, self._nv = key, H.Count((m.AllConn if self.owner.is3d else m.Conn), 20 if self.owner.is3d else 8, m.NE, self.dm.edom, self._keep(), m.N)
        return self._nv

    @_reported
    def refresh(self):
        """Ekrandaki sari secime gore domain listesini yeniler (sayim C#'ta)."""
        if self.source != 0:
            return
        m, H = self._eng()
        cnt = H.PickedCounts(m.AllConn if self.owner.is3d else m.Conn, 20 if self.owner.is3d else 8, m.NE, self.dm.edom, m.Sel, SEL_PEND, self.dm.maxdom)
        cands = [(d, cnt[d]) for d in range(len(cnt)) if cnt[d] > 0]
        self._set_cands(cands, len(self.owner.view.pend))

    def _set_cands(self, cands, npicked):
        dm = self.dm
        dm.build_cats()
        cands = sorted(cands, key=lambda kv: (-kv[1], kv[0]))
        rows = [(d, u"%s   [%d picked node%s]" % (dm.label(d), k, u"" if k == 1 else u"s"), CAT_COLS[dm.dom_cat.get(d, 0) % len(CAT_COLS)]) for d, k in cands]
        if dm.col is None:
            self.lblInfo.Text = u"No domain number found in the .mesh element records."
        elif not npicked:
            self.lblInfo.Text = u"No node picked yet: pick nodes on the screen (yellow); this panel updates by itself."
        else:
            self.lblInfo.Text = u"Domains of the %d picked node%s (all selected; Ctrl+click to change):" % (npicked, u"" if npicked == 1 else u"s")
        self._fill(rows, True)

    @_reported
    def _recalc(self):
        if self._upd:
            return
        dm = self.dm
        keys = [self.rows[i][0] for i in self.lbStart.SelectedIndices if i < self.nshow]
        if self.source == 0:
            keys += [r[0] for r in self.rows[self.nshow:]]
        if self.source == 2:
            cs = set(keys)
            body = set(d for d in dm.dom_ecount if dm.comp(d) in cs)
        else:
            body = dm.body(keys, self.mode)
        self.cur = body
        if self.source != 0:
            self.picked = set(keys)
            self._face(body if body else None)         # secilen yuz gibi sari vurgulanir; node secimi icin 'Select these nodes'
        ok = len(body) > 0
        if not ok:
            self.face_nodes = 0
            self.lblRes.Text = u"Result: -"
            self.tbRes.Text = u""
            self.owner.update_add_button()
            return
        nel = sum(dm.dom_ecount.get(d, 0) for d in body)
        nnode = self._count_nodes()
        self.face_nodes = nnode if self.source != 0 else 0
        self.owner.update_add_button()
        comps = set(dm.comp(d) for d in body if dm.comp(d) is not None)
        self.lblRes.Text = u"Result: %d domain%s | %s | %d elements | %d nodes" % (
            len(body), u"" if len(body) == 1 else u"s", (u"%d component%s" % (len(comps), u"" if len(comps) == 1 else u"s")) if comps else u"component unknown", nel, nnode)
        order = sorted(body, key=lambda d: (dm.comp(d) if dm.comp(d) is not None else 0, d))
        self.tbRes.Text = u"\r\n".join(dm.label(d) for d in order[:600]) + (u"\r\n... +%d more" % (len(order) - 600) if len(order) > 600 else u"")

    # ----- renklendirme -----
    def _colour(self, kind):
        v = self.owner.view
        if kind is None:
            if hasattr(v, "set_cat"):
                v.set_cat(None)
            self.cat_kind = None
            self._style()
            return
        e = self._eng()
        if e is None or not hasattr(v, "set_cat"):
            MessageBox.Show(u"Renklendirme hizli (C#) motor gerektirir.", TITLE, MessageBoxButtons.OK, MessageBoxIcon.Information)
            return
        if kind == 1 and not self.dm.has_comp:
            MessageBox.Show(u"Component renkleri icin .prt dosyasi gerekir.", TITLE, MessageBoxButtons.OK, MessageBoxIcon.Information)
            return
        try:
            m, H = e
            dm = self.dm
            dm.build_cats()
            cat = [-1] * (dm.maxdom + 1)
            for d in dm.dom_ecount:
                cat[d] = dm.dom_cat.get(d, 0) if kind == 0 else dm.comp_cat.get(dm.comp(d), 0)
            vals = H.ElemVals(dm.edom, System.Array[int](cat))
            if self.owner.is3d:
                vals = H.ElemToNode(vals, m.AllConn, m.NE, m.N)
            if v.set_cat(vals):
                self.cat_kind = kind
                self._style()
        except Exception as ex:
            MessageBox.Show(u"Renklendirme yapilamadi:\n%s" % (ex,), TITLE, MessageBoxButtons.OK, MessageBoxIcon.Warning)

    # ----- eylemler -----
    @_reported
    def face_to_nodes(self):
        """Secili domain / component'in node'larini sari (gecici) node secimine cevirir ('Add to list' bunu listeye alir)."""
        if not self.cur:
            return
        o = self.owner
        v = o.view
        self.busy = True                          # kendi yaptigimiz secim bu paneli yeniden hesaplatmasin
        try:
            m, H = self._eng()
            o.push_undo()
            v.engine.SelClear(SEL_PEND)
            H.Select(m.AllConn if self.owner.is3d else m.Conn, 20 if self.owner.is3d else 8, m.NE, self.dm.edom, self._keep(), m.Sel, SEL_PEND)
            o.selection_changed()
        finally:
            self.busy = False

    def reset_sel(self):
        """Domain / component secimini (yuz vurgusu, liste secimi) birakir."""
        self.picked = set()
        self._upd = True
        try:
            self.lbStart.ClearSelected()
        finally:
            self._upd = False
        self._recalc()

    @_reported
    def hide_body(self, others):
        """Sol seritteki Hide (secili domain / component'i gizle) ve Hide others (digerlerini gizle); node secimi gerekmez."""
        o = self.owner
        v = o.view
        m, H = self._eng()
        keep = self._keep()
        if o.is3d:
            idx = H.NodesNotIn(m.AllConn, m.NE, self.dm.edom, keep, m.N) if others else H.NodesIn(m.AllConn, m.NE, self.dm.edom, keep, m.N)
        else:
            idx = H.NotIn(self.dm.edom, m.NE, keep) if others else H.ElemsIn(self.dm.edom, m.NE, keep)
        if len(idx) == 0:
            MessageBox.Show(u"Gizlenecek eleman yok.", TITLE, MessageBoxButtons.OK, MessageBoxIcon.Information)
            return True
        self.reset_sel()                          # secim kullanildi: yuz vurgusu kalkar
        v._hide_elems(idx)                        # 'Show all' ya da Undo ile geri gelir
        if others:
            o.fit_view()
        return True


ZLOG = {"on": False, "t0": 0.0, "paint": [], "job": [], "anim": []}


def _zl_wrap(cls, name, key, modefn=None):
    orig = cls.__dict__[name]

    def w(self, *a):
        if not ZLOG["on"]:
            return orig(self, *a)
        t0 = time.time()
        try:
            return orig(self, *a)
        finally:
            ZLOG[key].append((t0 - ZLOG["t0"], (time.time() - t0) * 1000.0, modefn(self, a) if modefn else ""))
    setattr(cls, name, w)


def _zl_toggle(owner):
    if not ZLOG["on"]:
        for k in ("paint", "job", "anim"):
            del ZLOG[k][:]
        ZLOG["t0"] = time.time()
        ZLOG["on"] = True
        owner.Text = TITLE + u"   [zoom log ON - Ctrl+Shift+Z to stop]"
        return
    ZLOG["on"] = False
    owner.Text = TITLE

    def st(v):
        v = sorted(v)
        return u"n=%d  med %.1f  p90 %.1f  max %.1f" % (len(v), v[len(v) // 2], v[int(len(v) * 0.9)], v[-1]) if v else u"n=0"
    lines = [u"SC03 zoom log", u"view: %s  size %dx%d" % (u"3D" if owner.is3d else u"2D", owner.view.Width, owner.view.Height)]
    pt = [x[0] * 1000.0 for x in ZLOG["paint"]]
    lines.append(u"paint ms:  " + st([x[1] for x in ZLOG["paint"]]))
    lines.append(u"paint gap ms (fps): " + st([b - a for a, b in zip(pt, pt[1:])]))
    lines.append(u"anim tick ms: " + st([x[1] for x in ZLOG["anim"]]))
    for md in (u"preview", u"full"):
        lines.append(u"render job %s ms: " % md + st([x[1] for x in ZLOG["job"] if x[2] == md]))
    lines.append(u"")
    lines.append(u"last paint timings (t_ms, dur_ms):")
    for x in ZLOG["paint"][-60:]:
        lines.append(u"%d %.1f" % (x[0] * 1000.0, x[1]))
    path = System.IO.Path.Combine(System.IO.Path.GetTempPath(), u"SC03_zoom_log.txt")
    try:
        System.IO.File.WriteAllText(path, u"\r\n".join(lines), System.Text.Encoding.UTF8)
        MessageBox.Show(u"Zoom log written:\n%s" % path, TITLE, MessageBoxButtons.OK, MessageBoxIcon.Information)
    except Exception as ex:
        MessageBox.Show(u"Log could not be written: %s" % ex, TITLE)


try:
    _zl_wrap(SceneView, "_paint", "paint")
    _zl_wrap(PointCloudView, "_paint", "paint")
    _zl_wrap(SceneView, "_on_anim", "anim")
    _zl_wrap(PointCloudView, "_on_anim", "anim")
    _zl_wrap(FastSceneView, "_run_job", "job", lambda self, a: a[0]["mode"])
    _zl_wrap(FastCloudView, "_run_job3", "job", lambda self, a: a[0]["mode"])
except Exception:
    pass


class ViewerForm(Form):
    def __init__(self):
        self.ShowInTaskbar = True
        self.Load += lambda s, e: force_taskbar(self)
        self.Text = TITLE
        app_icon(self)
        self.BackColor = rgb(C_WIN)
        wa = Screen.PrimaryScreen.WorkingArea
        self.ClientSize = Size(int(0.88 * min(1700, wa.Width - 30)), int(min(920, wa.Height - 60)))
        self.MinimumSize = Size(1096, 640)
        self.StartPosition = FormStartPosition.CenterScreen
        self.nodes = {}
        self._pf = None
        self.tf = self.df = None
        self.times = []
        self.fields = []
        self.disp_times = []                  # Time kutusundaki time'lar (secili alanin dosyasindakiler)
        self._shown = False
        self._updating = False
        self.cur_time = None
        self.dom = None                       # DomainModel (domain dosyalari verildiyse)
        self._domform = None
        self.time_shift = 0.0                 # sadece GOSTERIM / export etiketi icin: gosterilen time = dosyadaki time + shift
        self.cur_map = {}
        self.cur_fld = None
        self._unit_mem = {"temp": 0, "disp": 0}     # alan basina son secilen birim (Temp: C / K, Disp: mm / m)
        self._ext_cur = None                        # (alan verisi, veri uclari) onbellegi: Show all hizli
        self.side_w = SIDEW
        self._sdrag = False
        self._undo = []
        self._last_dir = None
        self._export = None
        self._start = None
        self.FormClosed += self._on_closed
        self.mesh_path = self.temp_path = self.disp_path = u""
        self.prt_path = u""
        self.pack_path = u""
        self._tt = ToolTip()
        self.KeyPreview = True
        self.KeyDown += self._on_key
        self.is3d = False
        self.view2d = FastSceneView(self)
        self.view3d = FastCloudView(self)
        th_ = threading.Thread(target=native_cloud_type)            # C# motoru arka planda derlenir
        th_.daemon = True
        th_.start()
        self.view3d.Visible = False
        self.view = self.view2d
        self.top = Panel()
        self.rail = Panel()
        self.side = Panel()
        self.splitter = Panel()                      # sag paneli surukleyerek genisletip daraltmak icin
        self.splitter.BackColor = rgb(C_BORDER)
        self.splitter.Cursor = Cursors.VSplit
        self.splitter.MouseDown += lambda s, e: setattr(self, "_sdrag", True)
        self.splitter.MouseUp += lambda s, e: setattr(self, "_sdrag", False)
        self.splitter.MouseMove += self._split_move
        for c in (self.view2d, self.view3d, self.top, self.rail, self.side, self.splitter):
            self.Controls.Add(c)
        self.Resize += lambda s, e: self._layout()
        self._layout()
        self._build_top()
        self._build_rail()
        self._build_side()
        self._layout_rail()
        self._build_hint()
        self._layout()

    def _layout(self):
        W, H = self.ClientSize.Width, self.ClientSize.Height
        sw = max(SIDEMIN, min(self.side_w, W - RAILW - 320))
        self.side_w = sw
        self.top.SetBounds(0, 0, W, TOPH)
        self.rail.SetBounds(0, TOPH, RAILW, H - TOPH)
        self.side.SetBounds(W - sw, TOPH, sw, H - TOPH)
        self.splitter.SetBounds(W - sw - 6, TOPH, 6, H - TOPH)
        df_ = self.__dict__.get("_domform")
        dw = DOMW if (df_ is not None and df_.Visible) else 0
        if df_ is not None:
            df_.SetBounds(W - sw - 6 - dw, TOPH, DOMW, H - TOPH)
        for v_ in (self.view2d, self.view3d):
            v_.SetBounds(RAILW, TOPH, max(100, W - RAILW - sw - 6 - dw), H - TOPH)
        h_ = self.__dict__.get("lblHint")
        if h_ is not None:
            h_.SetBounds(RAILW, TOPH, max(100, W - RAILW - sw - 6), H - TOPH)
        self._fit_cols()
        if self.__dict__.get("_rail_groups"):
            self._layout_rail()                       # serit yuksekligi pencereye uyar

    def _build_hint(self):
        """Veri yokken gorunum alaninda yonlendirme yazisi (tiklaninca Open acilir)."""
        l = Label()
        l.AutoSize = False
        l.TextAlign = ContentAlignment.MiddleCenter
        l.BackColor = rgb(C_WIN)
        l.ForeColor = rgb(C_MUTED)
        l.Font = Font("Segoe UI", 13.0)
        l.Text = u"No data loaded\r\n\r\nClick  Open  (top left, or press Ctrl+O)\r\nto choose a .mesh with its .temp / .disp files, or a saved .sc03 package."
        l.Cursor = Cursors.Hand
        l.Click += lambda s, e: self.open_clicked()
        self.Controls.Add(l)
        l.BringToFront()
        self.lblHint = l

    def open_clicked(self):
        """Open penceresi (koyu tema). Yeni dosyalar yuklenince mevcut oturumun yerini alir."""
        f = OpenForm(self.mesh_path, self.temp_path, self.disp_path, self.prt_path, self._open_files, self._open_pack)
        try:
            f.ShowDialog(self)
        finally:
            f.Dispose()

    def _open_files(self, m, t, d, prt, conv):
        return self.load_auto(m, t, d, prt, conv)

    def _open_pack(self, path):
        return self.load_pack(path)

    def _split_move(self, sender, e):
        if self._sdrag:
            W = self.ClientSize.Width
            self.side_w = W - (self.splitter.Left + e.X)
            self._layout()

    def _fit_cols(self):
        """Tablonun son (deger) sutunu kalan genisligi doldurur."""
        if not self.__dict__.get("_cols_ready"):
            return
        w = self.lv.Width - (64 + 94 + 94 + self.lv.Columns[3].Width) - 26
        if w >= 70:
            self.lv.Columns[4].Width = w

    # ----- koyu tema yardimcilari -----
    def _dlabel(self, parent, text, x, y, w, h=24, muted=False, ellipsis=False, bold=False, size=10.0):
        l = Label()
        l.AutoSize = False
        l.AutoEllipsis = ellipsis
        l.Text = text
        l.SetBounds(x, y, w, h)
        l.BackColor = parent.BackColor
        l.ForeColor = rgb(C_MUTED if muted else C_TEXT)
        l.Font = Font("Segoe UI", size, FontStyle.Bold if bold else FontStyle.Regular)
        parent.Controls.Add(l)
        return l

    def _dcombo(self, parent, x, y, w):
        c = ComboBox()
        c.DropDownStyle = ComboBoxStyle.DropDownList
        c.FlatStyle = FlatStyle.Flat
        c.BackColor = rgb(C_COMBO)
        c.ForeColor = rgb(C_TEXT)
        c.Font = Font("Segoe UI", 10.5)
        c.SetBounds(x, y, w, 30)
        parent.Controls.Add(c)
        return c

    def _dbtn(self, parent, text, x, y, w, h, handler, grp=None, size=10.0, solid=False):
        b = Button()
        b.Text = text
        b.SetBounds(x, y, w, h)
        b.FlatStyle = FlatStyle.Flat
        b.UseVisualStyleBackColor = False
        c = GRP[grp] if grp else C_CARD
        b.BackColor = rgb(c if solid else mixc(c, C_CARD, 0.35) if grp else C_CARD)
        b.ForeColor = rgb((255, 255, 255) if solid else C_TEXT)
        b.FlatAppearance.BorderColor = rgb(mixc(c, C_CARD, 0.65) if grp else C_BORDER)
        b.Font = Font("Segoe UI", size, FontStyle.Bold if solid else FontStyle.Regular)
        b.Click += handler
        parent.Controls.Add(b)
        return b

    # ----- ust cubuk: Field / Unit / Time / dosyalar -----
    def _build_top(self):
        t = self.top
        t.BackColor = rgb(C_PANEL)
        self._dlabel(t, u"Field", 14, 22, 44, bold=True)
        self.cbField = self._dcombo(t, 62, 18, 190)
        self.cbField.SelectedIndexChanged += lambda s, e: self.field_changed()
        self._dlabel(t, u"Unit", 270, 22, 40, bold=True)
        self.cbUnit = self._dcombo(t, 312, 18, 90)
        self.cbUnit.Items.Add(u"-")
        self.cbUnit.SelectedIndex = 0
        self.cbUnit.Enabled = False
        self.cbUnit.SelectedIndexChanged += lambda s, e: self.unit_changed()
        self._dlabel(t, u"Time [s]", 420, 22, 70, bold=True)
        self.cbTime = self._dcombo(t, 494, 18, 110)
        self.cbTime.Enabled = False
        self.cbTime.SelectedIndexChanged += lambda s, e: self.time_changed()
        self.btnPrev = self._dbtn(t, u"\u25c0", 612, 17, 40, 34, lambda s, e: self.step_time(-1), 'view')
        self.btnNext = self._dbtn(t, u"\u25b6", 658, 17, 40, 34, lambda s, e: self.step_time(1), 'view')
        self.btnPrev.Enabled = False
        self.btnNext.Enabled = False
        self._dlabel(t, u"Time shift", 710, 22, 78, bold=True, size=9.5)
        self.tbTShift = TextBox()
        self.tbTShift.Text = u"0"
        self.tbTShift.BackColor = rgb(C_COMBO)
        self.tbTShift.ForeColor = rgb(C_TEXT)
        self.tbTShift.BorderStyle = BorderStyle.FixedSingle
        self.tbTShift.Font = Font("Segoe UI", 10.5)
        self.tbTShift.SetBounds(790, 19, 56, 28)
        t.Controls.Add(self.tbTShift)
        self._tt.SetToolTip(self.tbTShift, u"Time shift [s]: only changes the time values shown here and written to the export file (e.g. 3 or -3). Data always comes from the original time.")
        self.tbTShift.TextChanged += lambda s, e: self.shift_changed()
        self.lblTinfo = self._dlabel(t, u"", 856, 22, 124, muted=True, size=9.0)
        W = t.Width
        self.lblFiles = self._dlabel(t, u"", 986, 20, max(20, W - 986 - 14), 30, muted=True, ellipsis=True, size=9.0)
        self.lblFiles.Anchor = AnchorStyles.Top | AnchorStyles.Left | AnchorStyles.Right
        self.btnOpen = self._dbtn(t, u"Open", 14, 15, 78, 38, lambda s, e: self.open_clicked(), 'view', size=11.0, solid=True)
        self._tt.SetToolTip(self.btnOpen, u"Open .mesh / .temp / .disp files or a saved .sc03 package (Ctrl+O)")
        for c_ in list(t.Controls):
            if c_ is not self.btnOpen:
                c_.Left += 96
        self.lblFiles.Width = max(20, self.lblFiles.Width - 96)

    # ----- sol arac seridi -----
    def _build_rail(self):
        r = self.rail
        r.BackColor = rgb(C_PANEL)
        r.AutoScroll = True
        self.rb = {}
        # anahtar: (simge, etiket, islev, ipucu, 2D'de gorunur, 3D'de gorunur)
        B = {
            "fit": (u"\u21f1", u"Fit", self.fit_view, u"Fit model to window", 1, 1),
            "mesh": (u"\u25a6", u"Mesh", self.toggle_mesh, u"Show / hide mesh lines", 1, 0),
            "nodes": (u"\u2237", u"Nodes", self.toggle_nodes, u"Show / hide node points", 1, 0),
            "iso": (u"\u25c8", u"Iso", lambda: self._preset("iso"), u"Isometric view", 0, 1),
            "px": (u"+X", u"", lambda: self._preset("+x"), u"View from +X (looking toward -X)", 0, 1),
            "mx": (u"\u2212X", u"", lambda: self._preset("-x"), u"View from -X (looking toward +X)", 0, 1),
            "py": (u"+Y", u"", lambda: self._preset("+y"), u"View from +Y (looking toward -Y)", 0, 1),
            "my": (u"\u2212Y", u"", lambda: self._preset("-y"), u"View from -Y (looking toward +Y)", 0, 1),
            "pz": (u"+Z", u"", lambda: self._preset("+z"), u"View from +Z (looking down, toward -Z)", 0, 1),
            "mz": (u"\u2212Z", u"", lambda: self._preset("-z"), u"View from -Z (looking up, toward +Z)", 0, 1),
            "rotl": (u"\u27f2", u"Rot L", lambda: self.rotate_clicked(-1), u"Rotate by the angle above about the chosen axis (right-hand rule, counter-clockwise)", 1, 1),
            "rotr": (u"\u27f3", u"Rot R", lambda: self.rotate_clicked(1), u"Rotate by the angle above about the chosen axis, the other way (clockwise)", 1, 1),
            "selall": (u"\u2611", u"Select all", self.select_all, u"Pick all (not hidden) nodes (yellow); press Add to list to keep them", 1, 1),
            "undo": (u"\u21b6", u"Undo", self.undo, u"Undo the last selection / hide step (Ctrl+Z)", 1, 1),
            "hide": (u"\u25a8", u"Hide element", self.toggle_hide, u"Click an element (or right-drag a box) to hide it", 1, 0),
            "hidenode": (u"\u25a8", u"Hide node", self.hide_selected_clicked, u"Hide the picked (yellow) nodes together with the elements that use them. With a domain / component picked in the Domain panel: hides it (no node pick needed)", 1, 0),
            "hidesel": (u"\u25a8", u"Hide", self.hide_selected_clicked, u"Hide the picked (yellow) nodes", 0, 1),
            "hideo": (u"\u25e7", u"Hide others", self.hide_others_clicked, u"Hide what does not touch the selected nodes. With a domain / component picked in the Domain panel: hides everything else (no node pick needed)", 1, 1),
            "showall": (u"\u25eb", u"Show all", self.show_all, u"Show all hidden parts again", 1, 1),
            "probe": (u"\u2295", u"Probe", self.toggle_probe, u"Click a node to show its values on the screen", 1, 1),
            "minmax": (u"\u2195", u"Max/Min", self.toggle_minmax, u"Show / hide the MAX and MIN labels of the nodes on the screen", 1, 1),
            "domain": (u"\u25a3", u"Domain", self.domain_clicked, u"Find the domain of the picked (yellow) nodes and the domains connected to it: select / show only those domains (needs the .prt file)", 1, 1)}
        # grup: satirlar (her satir 1 veya 2 dugme; "ROT" = aci / eksen kutulari)
        self._rail_groups = [
            ("view", [("fit",), ("mesh",), ("nodes",)]),
            ("view", [("iso",), ("px", "mx"), ("py", "my"), ("pz", "mz")]),
            ("view", [("ROT",), ("rotl",), ("rotr",)]),
            ("sel", [("selall",), ("undo",)]),
            ("hide", [("hide",), ("hidenode",), ("hidesel",), ("hideo",), ("showall",)]),
            ("tool", [("probe",), ("minmax",), ("domain",)])]
        self._rail_vis = {}
        for key, (glyph, text, handler, tip, v2, v3) in B.items():
            grp = [g_ for g_, rows in self._rail_groups if any(key in row for row in rows)][0]
            b = RailButton(glyph, text, grp, handler)
            r.Controls.Add(b)
            self._tt.SetToolTip(b, tip)
            self.rb[key] = b
            self._rail_vis[key] = (v2, v3)
        self._rail_strips = []
        for grp, rows in self._rail_groups:
            st = Panel()
            st.BackColor = rgb(GRP[grp])
            r.Controls.Add(st)
            self._rail_strips.append(st)
        self.tbAng = TextBox()                                    # donme acisi (derece)
        self.tbAng.Text = u"5"
        self.tbAng.BackColor = rgb(C_COMBO)
        self.tbAng.ForeColor = rgb(C_TEXT)
        self.tbAng.BorderStyle = BorderStyle.FixedSingle
        self.tbAng.Font = Font("Segoe UI", 11.0)
        r.Controls.Add(self.tbAng)
        self._tt.SetToolTip(self.tbAng, u"Rotation angle in degrees (default 5). Type any value.")
        self.lblDeg = self._dlabel(r, u"deg", 0, 0, 36, 20, muted=True, size=9.0)
        self.cbAxis = self._dcombo(r, 0, 0, RAILW - 20)           # 3D: donme ekseni
        for t_ in (u"Axis X", u"Axis Y"):
            self.cbAxis.Items.Add(t_)
        self.cbAxis.SelectedIndex = 0
        self._axis_mode = False
        self._tt.SetToolTip(self.cbAxis, u"The model rotates about this (global) axis")
        self.rb["minmax"].set_on(True)
        self._layout_rail()

    def _layout_rail(self):
        """Gorunur dugmeleri (2D / 3D'ye gore) alt alta dizer; yukseklik pencereye gore ayarlanir, serit kaydirma cubugu cikarmaz."""
        is3 = self.is3d
        for k, b in self.rb.items():
            b.Visible = False
        vis_rows = []
        for gi, (grp, rows) in enumerate(self._rail_groups):
            vr = []
            for row in rows:
                if row[0] == "ROT":
                    vr.append(row)
                else:
                    keys = [k for k in row if self._rail_vis[k][1 if is3 else 0]]
                    if keys:
                        vr.append(tuple(keys))
            vis_rows.append(vr)
        nbtn = sum(1 for vr in vis_rows for row in vr if row[0] != "ROT")
        nrot = sum(1 for vr in vis_rows for row in vr if row[0] == "ROT")
        ngrp = sum(1 for vr in vis_rows if vr)
        avail = max(self.rail.Height, 200)
        fixed = 10 + nrot * 62 + ngrp * 8 + 6
        bh = int((avail - fixed) / float(max(nbtn, 1))) - 4
        bh = max(30, min(52, bh))
        need = fixed + nbtn * (bh + 4) > avail
        self.rail.AutoScroll = need                       # sigiyorsa kaydirma cubugu hic cikmaz
        W1, W2 = RAILW - 20, (RAILW - 20 - 4) // 2
        y = 10
        for (grp, rows), vr, st in zip(self._rail_groups, vis_rows, self._rail_strips):
            y0 = y
            for row in vr:
                if row[0] == "ROT":
                    self.tbAng.SetBounds(12, y, 56, 26)
                    self.lblDeg.SetBounds(74, y + 3, 36, 20)
                    self.cbAxis.SetBounds(12, y + 30, W1, 30)
                    self.tbAng.Visible = self.lblDeg.Visible = self.cbAxis.Visible = True
                    y += 62
                    continue
                for i, k in enumerate(row):
                    b = self.rb[k]
                    if len(row) == 1:
                        b.SetBounds(12, y, W1, bh)
                    else:
                        b.SetBounds(12 + i * (W2 + 4), y, W2, bh)
                    b.Visible = True
                y += bh + 4
            st.Visible = y > y0
            if y > y0:
                st.SetBounds(3, y0, 4, y - y0 - 4)
                y += 8

    def rotate_clicked(self, sign):
        """Rot L (sign -1) / Rot R (+1): acisi kutudan (varsayilan 5), 3D'de secili eksen etrafinda doner."""
        try:
            a = float(self.tbAng.Text.strip().replace(u",", u"."))
        except ValueError:
            MessageBox.Show(u"Rotate angle must be a number (degrees).", TITLE, MessageBoxButtons.OK, MessageBoxIcon.Information)
            return
        ax = self.cbAxis.SelectedIndex if self.is3d else 1 - self.cbAxis.SelectedIndex        # 2D: X (radyal) = dosyadaki Y ekseni
        self.view.rotate_axis(ax, -sign * a)          # Rot L = sag el kurali (+), Rot R = (-)

    # ----- sag panel: secili node tablosu + Export -----
    def _build_side(self):
        s_ = self.side
        s_.BackColor = rgb(C_PANEL)
        H0 = s_.Height
        self.lblSel = self._dlabel(s_, u"Selected nodes (0)", 14, 8, 360, 26, bold=True, size=11.0)
        self.lblSel.Anchor = AnchorStyles.Top | AnchorStyles.Left
        self.btnDiscard = self._dbtn(s_, u"Discard", 12, 76, 190, 30, lambda s, e: self.discard_listed(), 'sel', size=9.5)
        self.btnClearAll = self._dbtn(s_, u"Clear all", 210, 76, 160, 30, lambda s, e: self.clear_sel(), 'sel', size=9.5)
        self._tt.SetToolTip(self.btnDiscard, u"Remove the nodes you highlighted in the list below from the list")
        self._tt.SetToolTip(self.btnClearAll, u"Clear all selections (picked and listed nodes)")
        self.btnAdd = self._dbtn(s_, u"Add to list (0)", 12, 38, 190, 34, lambda s, e: self.add_pending(), 'sel', size=10.0, solid=True)
        self.btnListed = self._dbtn(s_, u"Show listed: OFF", 210, 38, 160, 34, lambda s, e: self.toggle_listed(), 'file', size=10.0)
        self.btnAdd.Enabled = False
        self._tt.SetToolTip(self.btnAdd, u"Add the picked (yellow) nodes to this list. Clicking an empty spot of the view cancels the picks.")
        self._tt.SetToolTip(self.btnListed, u"Show the nodes in this list on the screen as green marks.")
        self.lv = ListView()
        self.lv.View = View.Details
        self.lv.FullRowSelect = True
        self.lv.GridLines = False
        self.lv.HideSelection = False
        self.lv.BorderStyle = getattr(BorderStyle, "None")
        self.lv.BackColor = rgb(C_CARD)
        self.lv.ForeColor = rgb(C_TEXT)
        self.lv.Font = Font("Consolas", 10.0)
        self.lv.Columns.Add(u"Node", 64)
        self.lv.Columns.Add(u"X", 94)
        self.lv.Columns.Add(u"Y", 94)
        self.lv.Columns.Add(u"Z", 0)
        self.lv.Columns.Add(u"Value", 140)
        self.lv.SetBounds(12, 114, s_.Width - 24, H0 - 114 - 76)
        self.lv.Anchor = AnchorStyles.Top | AnchorStyles.Bottom | AnchorStyles.Left | AnchorStyles.Right
        self.lv.OwnerDraw = True
        self.lv.DrawColumnHeader += self._lv_head
        self.lv.DrawItem += self._lv_default
        self.lv.DrawSubItem += self._lv_default
        s_.Controls.Add(self.lv)
        eb = self._dbtn(s_, u"Export TXT\u2026", 12, H0 - 62, s_.Width - 24, 50, lambda s, e: self.open_export(), 'exp', size=13.0, solid=True)
        eb.Anchor = AnchorStyles.Bottom | AnchorStyles.Left | AnchorStyles.Right
        self._cols_ready = True
        self._fit_cols()

    def _lv_head(self, sender, e):
        try:
            e.Graphics.FillRectangle(brush_of((58, 64, 74)), e.Bounds)
            e.Graphics.DrawString(e.Header.Text, Font("Consolas", 10.0, FontStyle.Bold), brush_of(C_TEXT), e.Bounds.X + 4, e.Bounds.Y + 4)
        except Exception:
            e.DrawDefault = True

    def _lv_default(self, sender, e):
        e.DrawDefault = True

    # ----- sol serit islevleri -----
    def fit_view(self):
        self.view.fit_all()

    def toggle_mesh(self):
        v = self.view
        v.mesh_on = not v.mesh_on
        self.rb["mesh"].set_on(v.mesh_on)
        v.mark_dirty()

    def toggle_nodes(self):
        v = self.view
        v.nodes_on = not v.nodes_on
        self.rb["nodes"].set_on(v.nodes_on)
        v.mark_dirty()

    def toggle_minmax(self):
        v = self.view
        v.minmax_on = not v.minmax_on
        self.rb["minmax"].set_on(v.minmax_on)
        v.Invalidate()

    def show_all(self):
        self.view.unhide_all()

    # ----- modlar: Hide elements / Probe / Unselect (ayni anda sadece biri) -----
    def toggle_hide(self):
        self._set_hide(not self.view.hide_mode)

    def _set_hide(self, on):
        v = self.view
        v.hide_mode = on
        self.rb["hide"].set_on(on)
        if on:
            if not self.is3d and not v.mesh_on:
                v.mesh_on = True                       # elemanlari secebilmek icin mesh cizgileri acilir
                self.rb["mesh"].set_on(True)
                v.mark_dirty()
            if v.probe_on:
                self._set_probe(False)
            if v.unsel_mode:
                self._set_unsel(False)
        v._restore_cursor()
        v.Invalidate()

    def toggle_probe(self):
        self._set_probe(not self.view.probe_on)

    def _set_probe(self, on):
        v = self.view
        v.probe_on = on
        self.rb["probe"].set_on(on)
        if on and v.hide_mode:
            self._set_hide(False)
        if on and v.unsel_mode:
            self._set_unsel(False)
        if not on:
            v.probes = []
            v.probe_text = {}
        v._restore_cursor()
        v.Invalidate()

    def _set_unsel(self, on):
        v = self.view
        v.unsel_mode = on
        if "unsel" in self.rb:
            self.rb["unsel"].set_on(on)
        if on:
            if v.hide_mode:
                self._set_hide(False)
            if v.probe_on:
                self._set_probe(False)
        v._restore_cursor()
        v.Invalidate()

    def probe_toggle(self, nid):
        v = self.view
        if nid in v.probes:
            v.probes.remove(nid)
        else:
            v.probes.append(nid)
        self.refresh_probes()

    def _probe_lines(self, nid):
        lines = [u"Node %d" % nid]
        try:
            p3 = self.nodes[nid]
            X, Y = self._xy(p3)
            cs = u"X = %s   Y = %s" % (_short(X), _short(Y))
            if self.is3d:
                cs += u"   Z = %s" % _short(p3[2])
            lines.append(cs)
        except Exception:
            pass
        fld = self.cur_fld if self._shown else None
        if fld is None:
            return lines
        try:
            vals = self._src(fld).node_values(self.cur_time, nid)
        except Exception:
            vals = None
        if vals is None:
            lines.append(u"(no data)")
        elif fld["src"] == "temp":
            off = self._off()
            lines.append(u"T = %.3f %s" % (vals[0] + off, u"K" if off else u"\u00b0C"))
        else:
            f_ = self._dfac()
            if self.is3d:
                ux, uy, uz = vals[0] * f_, vals[1] * f_, vals[2] * f_
            else:
                ux, uy, uz = vals[1] * f_, vals[0] * f_, vals[2] * f_      # 2D: UX = dosyadaki UY (radyal), UY = dosyadaki UX (eksenel)
            if self.is3d:
                lines.append(u"UX %.5g   UY %.5g   UZ %.5g   USUM %.5g  [%s]" % (ux, uy, uz, math.sqrt(ux * ux + uy * uy + uz * uz), u"m" if f_ != 1.0 else u"mm"))
            else:
                lines.append(u"UX %.5g     UY %.5g     USUM %.5g   [%s]" % (ux, uy, math.sqrt(ux * ux + uy * uy + uz * uz), u"m" if f_ != 1.0 else u"mm"))
        return lines

    def refresh_probes(self):
        v = self.view
        v.probe_text = dict((nid, self._probe_lines(nid)) for nid in v.probes)
        v.Invalidate()

    # ----- dosyalar -----
    def _xy(self, p3):
        """Gosterilen / export edilen (X, Y): 3D'de dosyadaki gibi; 2D'de eksenler yer degistirir (X = dosyadaki Y = radyal, Y = dosyadaki X = eksenel)."""
        return (p3[0], p3[1]) if self.is3d else (p3[1], p3[0])

    def _hd0(self):
        """Export / tablo koordinat basligi: 2D -> X_Loc Y_Loc, 3D -> X_Loc Y_Loc Z_Loc."""
        return [u"NodeID", u"X_Loc", u"Y_Loc"] + ([u"Z_Loc"] if self.is3d else [])

    def _preset(self, name):
        if self.is3d:
            self.view3d.set_preset(name)

    def _set_dim_mode(self, is3):
        """2D / 3D gorunum degisimi: aktif gorunum, 3D on ayar dugmeleri, tablodaki Z sutunu."""
        self.is3d = is3
        if is3 and self._domform is not None and self._domform.Visible:
            self._domform.hide_panel()
        self.view = self.view3d if is3 else self.view2d
        self.view2d.Visible = not is3
        self.view3d.Visible = is3
        for v_ in (self.view2d, self.view3d):
            try:
                if v_ is self.view:
                    v_._poll.Start()
                else:
                    v_._poll.Stop()
            except Exception:
                pass
        if is3 != self._axis_mode:                       # eksen listesi: 2D = X Y, 3D = X Y Z
            self._axis_mode = is3
            self.cbAxis.Items.Clear()
            for t_ in ((u"Axis X", u"Axis Y", u"Axis Z") if is3 else (u"Axis X", u"Axis Y")):
                self.cbAxis.Items.Add(t_)
            self.cbAxis.SelectedIndex = 2 if is3 else 0
        self._set_hide(False)
        if is3:
            self._set_unsel(False)
        self._layout_rail()
        self.lv.Columns[3].Width = 94 if is3 else 0
        self.side_w = 470 if is3 else SIDEW              # 3D'de Z sutunu icin panel biraz genis
        self._layout()
        self._layout()
        self._fit_cols()

    def bring_front(self):
        """Dosyalar okununca ana pencere en one gelir (giris penceresi kapaninca odak Mechanical'a kayabildigi icin kisa sure sonra bir kez daha)."""
        def go():
            try:
                if self.WindowState == FormWindowState.Minimized:
                    self.WindowState = FormWindowState.Normal
                self.TopMost = True
                self.TopMost = False
                self.Activate()
                self.BringToFront()
            except Exception:
                pass
        go()
        tm = Timer()
        tm.Interval = 350

        def tick(s_, e_):
            tm.Stop()
            tm.Dispose()
            go()
        tm.Tick += tick
        tm.Start()

    def _on_closed(self, sender, e):
        """Pencere kapaninca buyuk veriler ve cizim kaynaklari birakilir; acik yardimci pencereler de kapatilir."""
        for fm in (self._start, self._export):
            try:
                if fm is not None:
                    fm.Close()
            except Exception:
                pass
        for v in (self.view2d, self.view3d):
            try:
                v._content_gen += 1
                v._view_gen += 1
                for t in (v._timer, v._poll, v._anim_timer):
                    t.Stop()
                for nm in ("_cache", "_mip", "_leg_bmp", "_img3", "_img2"):
                    b = getattr(v, nm, None)
                    if b is not None:
                        b.Dispose()
                    setattr(v, nm, None)
                v.model = None
                v.dn = {}
                v._ngrid = v._egrid = None
            except Exception:
                pass
        self.tf = self.df = None
        self.cur_map = {}

    def _update_files_label(self):
        parts = []
        for pre, path in ((u"Mesh", self.mesh_path), (u"Temp", self.temp_path), (u"Disp", self.disp_path)):
            parts.append(u"%s: %s" % (pre, System.IO.Path.GetFileName(path) if path else u"-"))
        if self.dom is not None:
            parts.append(u"Domains: %d" % len(self.dom.dom_ecount))
        self.lblFiles.Text = u"   |   ".join(parts)
        tip = u"\n".join(p for p in (self.mesh_path, self.temp_path, self.disp_path) if p)
        if self.dom is not None:
            tip += u"\n\n" + self.dom.summary()
        self._tt.SetToolTip(self.lblFiles, tip)

    def load_pack(self, path):
        """.sc03 paketini acar: mesh / .prt gecici klasore acilir (ayni paket tekrar acilirsa yeniden kullanilir), .temp / .disp dogrudan paketten okunur."""
        if native_field_type() is None:
            MessageBox.Show(u"C# reader could not be compiled:\n%s" % _NATIVE_FIELD["err"], TITLE, MessageBoxButtons.OK, MessageBoxIcon.Error)
            return False
        io = _NATIVE_FIELD["io"]
        pf = ProgressForm(u"Opening .sc03 ...")
        pf.Show()
        mesh = prt = u""
        has_t = has_d = False
        err = u""
        try:
            fi = System.IO.FileInfo(path)
            key = (u"%s|%d|%d" % (path.lower(), fi.Length, fi.LastWriteTimeUtc.Ticks)).encode("utf-8")
            d = System.IO.Path.Combine(System.IO.Path.GetTempPath(), u"SC3_pack", u"%08x" % (zlib.crc32(key) & 0xffffffff))
            has_t, has_d = bool(io.Has(path, "temp")), bool(io.Has(path, "disp"))
            outs = {}
            for i, nm in enumerate(("mesh", "prt")):
                pf.update(0.1 + 0.4 * i, u"Unpacking %s ..." % (u"mesh" if nm == "mesh" else u".prt"))
                orig = io.OrigName(path, nm)
                dest = System.IO.Path.Combine(d, orig) if orig else u""
                if dest and System.IO.File.Exists(dest) and System.IO.File.GetLastWriteTimeUtc(dest) >= fi.LastWriteTimeUtc:
                    outs[nm] = dest
                else:
                    outs[nm] = io.Extract(path, nm, d)
            mesh, prt = outs["mesh"], outs["prt"]
            pf.update(1.0, u"Opening ...")
        except Exception as ex:
            err = u"The .sc03 package could not be opened:\n%s" % (ex,)
        finally:
            pf.Close()
        if err or not mesh or not (has_t or has_d):
            MessageBox.Show(err or u"The package has no mesh or no .temp / .disp data.", TITLE, MessageBoxButtons.OK, MessageBoxIcon.Error)
            return False
        return self.load_files(mesh, path if has_t else u"", path if has_d else u"", prt, path)

    def _pack_write(self, out, prec, mesh, prt, tf, df, note, title):
        """Hazir FieldFile'lardan (yuklu oturum) yazar. Donus: (writer, 'ok' / 'cancel' / 'error')."""
        w = _NATIVE_FIELD["pw"].Create(out, mesh, prt or u"", tf.f if tf is not None else None, df.f if df is not None else None, prec)
        w.Note = note
        return self._pack_exec(w, title)

    def _pack_stream(self, out, mode, mesh, prt, temp_path, disp_path, note, title):
        """Kaynak metin dosyalarini TEK GECISTE okuyup paketler (once tarama yok). Donus: (writer, 'ok' / 'cancel' / 'error')."""
        w = _NATIVE_FIELD["pw"].CreateStream(out, mesh, prt or u"", temp_path or u"", disp_path or u"", mode)
        w.Note = note
        return self._pack_exec(w, title)

    def _pack_exec(self, w, title):
        """PackWriter'i is parcaciginda calistirir, ilerleme (yuzde, GB, hiz) gosterir."""
        th = threading.Thread(target=w.Run)
        th.daemon = True
        pf = ProgressForm(title)
        pf.Show()
        th.start()
        t0 = time.time()
        cancelled = False
        name = title.replace(u" ...", u"")
        try:
            while th.is_alive():
                frac = w.ProgressPm / 1000.0
                el = time.time() - t0
                extra = u""
                if frac > 0.02 and el > 1.0:
                    tot = float(w.SrcBytes)
                    extra = u"   %.1f of %.1f GB   %d MB/s   (about %d s left)" % (tot * frac / 1e9, tot / 1e9, int(tot * frac / el / 1e6), int(el * (1.0 - frac) / frac))
                if not pf.update(frac, u"%s %d%%%s" % (name, int(frac * 100), extra)):
                    w.Cancel = True
                    cancelled = True
                    break
                time.sleep(0.05)
            th.join()
        finally:
            pf.Close()
        if cancelled:
            return w, "cancel"
        if w.Error:
            return w, "error"
        return w, "ok"

    @staticmethod
    def _sig_of(paths):
        """Kaynak dosyalarin imzasi (ad | boyut | degisme zamani): ayni dosyalar tekrar secilirse paket yeniden kullanilir."""
        parts = []
        for tag, p in paths:
            if p:
                fi = System.IO.FileInfo(p)
                parts.append(u"%s:%s|%d|%d" % (tag, fi.Name.lower(), fi.Length, fi.LastWriteTimeUtc.Ticks))
        return u"src=" + u";".join(parts)

    def load_auto(self, mesh_path, temp_path, disp_path, prt_path=u"", conv=True):
        """Giris ekraninda Load: once .sc03'e cevir (veya var olan uyan paketi kullan), sonra paketi ac. Cevirme basarisiz olursa dosyalar dogrudan acilir."""
        if not conv or native_field_type() is None or not (temp_path or disp_path):
            return self.load_files(mesh_path, temp_path, disp_path, prt_path)
        io = _NATIVE_FIELD["io"]
        note = u""
        out = u""
        try:
            note = self._sig_of((("m", mesh_path), ("p", prt_path), ("t", temp_path), ("d", disp_path)))
            first = temp_path or disp_path
            out = System.IO.Path.Combine(System.IO.Path.GetDirectoryName(first), System.IO.Path.GetFileNameWithoutExtension(first) + u".sc03")
            if System.IO.File.Exists(out):
                try:
                    if note in unicode(io.InfoText(out)):
                        return self.load_pack(out)                      # ayni kaynaklar: hazir paketi ac
                except Exception:
                    pass
        except Exception as ex:
            return self._auto_fallback(mesh_path, temp_path, disp_path, prt_path, u"Could not prepare the .sc03 conversion:\n%s" % ex)
        # --- disk yeri ---
        try:
            src_total = 0
            for p_ in (mesh_path, prt_path, temp_path, disp_path):
                if p_:
                    src_total += System.IO.FileInfo(p_).Length
            need = int(src_total * 0.25) + 50 * 1024 * 1024
            root = System.IO.Path.GetPathRoot(System.IO.Path.GetFullPath(out))
            if System.IO.DriveInfo(root).AvailableFreeSpace < need:
                alt = System.IO.Path.Combine(System.IO.Path.GetTempPath(), u"SC3_pack", u"auto")
                System.IO.Directory.CreateDirectory(alt)
                out2 = System.IO.Path.Combine(alt, System.IO.Path.GetFileName(out))
                root2 = System.IO.Path.GetPathRoot(System.IO.Path.GetFullPath(out2))
                if System.IO.DriveInfo(root2).AvailableFreeSpace < need:
                    return self._auto_fallback(mesh_path, temp_path, disp_path, prt_path, u"Not enough free disk space for the .sc03 package (about %.1f GB needed)." % (need / 1e9))
                out = out2
        except Exception:
            pass
        # --- tek geciste oku + yaz (+ geri okuma kontrolu; tutmazsa Full ile yeniden) ---
        w, st = None, "error"
        mode = 0
        for attempt in (0, 1):
            w, st = self._pack_stream(out, mode, mesh_path, prt_path, temp_path, disp_path, note, u"Converting to .sc03 ...")
            if st == "error" and attempt == 0 and not System.IO.Path.GetFullPath(out).lower().startswith(System.IO.Path.GetFullPath(System.IO.Path.GetTempPath()).lower()):
                alt = System.IO.Path.Combine(System.IO.Path.GetTempPath(), u"SC3_pack", u"auto")       # klasor yazilamiyorsa gecici klasor
                try:
                    System.IO.Directory.CreateDirectory(alt)
                    out = System.IO.Path.Combine(alt, System.IO.Path.GetFileName(out))
                    w, st = self._pack_stream(out, mode, mesh_path, prt_path, temp_path, disp_path, note, u"Converting to .sc03 ...")
                except Exception:
                    pass
            if st != "ok":
                break
            if mode == 0 and not w.VerifyOk:
                mode = 1                                                 # geri okuma tutmadi: hepsini double yazarak yeniden dene
                continue
            break
        if st == "cancel":
            return False
        if st == "error":
            return self._auto_fallback(mesh_path, temp_path, disp_path, prt_path, u"The .sc03 conversion failed:\n%s" % w.Error)
        self.tf = self.df = None
        return self.load_pack(out)

    def _auto_fallback(self, mesh_path, temp_path, disp_path, prt_path, why):
        MessageBox.Show(why + u"\n\nThe files are opened directly instead.", TITLE, MessageBoxButtons.OK, MessageBoxIcon.Warning)
        return self.load_files(mesh_path, temp_path, disp_path, prt_path)

    def save_pack(self):
        """Yuklu mesh + temp / disp verisini tek bir .sc03 dosyasina kaydeder."""
        fl = [x for x in (self.tf, self.df) if x is not None]
        if not fl or not self.mesh_path:
            MessageBox.Show(u"Nothing to save: load files first.", TITLE, MessageBoxButtons.OK, MessageBoxIcon.Information)
            return
        digits, is_pack = 0, False
        try:
            for ff in fl:
                f = ff.f
                if f.IsPack:
                    is_pack = True
                else:
                    nb = f.NBlocks
                    for k in sorted(set([0, nb // 2, nb - 1])):
                        if 0 <= k < nb:
                            digits = max(digits, int(f.MaxSigDigits(k)))
        except Exception:
            digits = 0
        base = System.IO.Path.GetFileNameWithoutExtension(self.mesh_path)
        folder = System.IO.Path.GetDirectoryName(self.pack_path or self.mesh_path)
        if self.pack_path:
            base = System.IO.Path.GetFileNameWithoutExtension(self.pack_path) + u"_copy"
        dlg = SaveForm(System.IO.Path.Combine(folder, base + u".sc03"), digits, is_pack)
        if dlg.ShowDialog() != DialogResult.OK:
            return
        out, prec = dlg.out_path, dlg.prec
        if self.pack_path and System.IO.Path.GetFullPath(out).lower() == System.IO.Path.GetFullPath(self.pack_path).lower():
            MessageBox.Show(u"Choose a different file name than the package that is currently open.", TITLE, MessageBoxButtons.OK, MessageBoxIcon.Warning)
            return
        t0 = time.time()
        w, st = self._pack_write(out, prec, self.mesh_path, self.prt_path, self.tf, self.df, u"", u"Saving .sc03 ...")
        if st == "cancel":
            MessageBox.Show(u"Saving was cancelled; no file was written.", TITLE, MessageBoxButtons.OK, MessageBoxIcon.Information)
            return
        if st == "error":
            MessageBox.Show(u"Saving failed:\n%s" % w.Error, TITLE, MessageBoxButtons.OK, MessageBoxIcon.Error)
            return
        src_total = 0
        if not is_pack:
            for p_ in (self.mesh_path, self.prt_path, self.temp_path, self.disp_path):
                if p_ and System.IO.File.Exists(p_):
                    src_total += System.IO.FileInfo(p_).Length
        msg = u"Saved: %s\n\nSize: %.2f GB" % (out, w.OutBytes / 1e9) if w.OutBytes >= 1e9 else u"Saved: %s\n\nSize: %.1f MB" % (out, w.OutBytes / 1e6)
        if src_total:
            msg += u"   (source files: %.2f GB, %.1fx smaller)" % (src_total / 1e9, float(src_total) / max(1, w.OutBytes))
        msg += u"\nTime: %d s\n\nCheck (blocks read back from the package vs. the source):\n%s" % (int(time.time() - t0), w.VerifyText)
        MessageBox.Show(msg, TITLE, MessageBoxButtons.OK, MessageBoxIcon.Information)

    def load_files(self, mesh_path, temp_path, disp_path, prt_path=u"", pack=u""):
        pf = ProgressForm(u"Loading ...")
        pf.Show()
        err = None
        tf = df = None
        info3 = None
        nbad, bad_sample = 0, u""
        try:
            pf.update(0.0, u"Reading mesh file ...")
            t_nodes = time.time()
            Cl = native_cloud_type()
            if Cl is None:
                raise RuntimeError(u"C# engine could not be compiled; there is no Python fallback:\n%s" % _NATIVE["err"])
            pf.update(0.1, u"Reading nodes ...")
            cloud = Cl.Load(mesh_path)
            is3, nbad, bad_sample = bool(cloud.Is3D), cloud.BadCount, cloud.BadSample
            if is3:
                model, info3 = cloud_model_native(cloud), {"t": time.time() - t_nodes}
                nodes = model["nodes"]
            else:
                pf.update(0.1, u"Reading mesh ...")
                m2 = _NATIVE["mesh2d"].Load(mesh_path)
                if m2.NE == 0:
                    raise ValueError(u"No elements found in the .mesh file.")
                model = mesh_model_native(m2)
                nodes = model["nodes"]
            if temp_path:
                tf = FieldFile(temp_path, "temp", pf.update, pack or None)
            if disp_path:
                df = FieldFile(disp_path, "disp", pf.update, pack or None)
        except Cancelled:
            err = u""
        except Exception as ex:
            err = u"Dosya okunamadi:\n%s" % (ex,)
        finally:
            pf.Close()
        if err is not None:
            if err:
                MessageBox.Show(err, TITLE, MessageBoxButtons.OK, MessageBoxIcon.Error)
            return False
        for ff, nm in ((tf, u".temp"), (df, u".disp")):
            if ff is not None and not ff.times:
                MessageBox.Show(u"%s dosyasinda TIME bilgisi olan hicbir blok bulunamadi." % nm, TITLE,
                                MessageBoxButtons.OK, MessageBoxIcon.Warning)
                return False
        self.mesh_path, self.temp_path, self.disp_path = mesh_path, temp_path, disp_path
        self.prt_path, self.pack_path = prt_path, (pack or u"")
        self._undo = []
        self.listed_faces = None
        self.dom = None
        self._dom_reset()                              # onceki dosyanin domain paneli kapanir
        self._layout()
        self.nodes = nodes
        self.tf, self.df = tf, df
        tset = set()
        if tf is not None:
            tset.update(tf.times)
        if df is not None:
            tset.update(df.times)
        self.times = sorted(tset)
        self._shown = False
        self.disp_times = []
        self.cur_map = {}
        self.cur_fld = None
        self.cur_time = None
        self._ext_cur = None
        self._set_dim_mode(is3)
        self.view.set_model(model)
        h_ = self.__dict__.get("lblHint")
        if h_ is not None:
            h_.Visible = False
        self._set_probe(False)
        self._set_unsel(False)
        self._set_hide(False)
        self._update_files_label()
        self._updating = True
        self.fields = [{"name": u"(none)", "src": None, "comp": 0}]
        if tf is not None:
            self.fields.append({"name": u"Temp", "src": "temp", "comp": 0})
        if df is not None:
            self.fields.append({"name": u"Disp UX", "src": "disp", "comp": 0 if is3 else 1})        # 2D: eksenler yer degisti
            self.fields.append({"name": u"Disp UY", "src": "disp", "comp": 1 if is3 else 0})
            if is3:
                self.fields.append({"name": u"Disp UZ", "src": "disp", "comp": 2})
            self.fields.append({"name": u"Disp USUM", "src": "disp", "comp": -1})
        self.cbField.Items.Clear()
        for f_ in self.fields:
            self.cbField.Items.Add(f_["name"])
        self.cbField.SelectedIndex = 0
        self.cbTime.Items.Clear()
        self.cbTime.Enabled = False
        self.btnPrev.Enabled = False
        self.btnNext.Enabled = False
        self._updating = False
        self._setup_unit_combo(None)
        self.lblTinfo.Text = u""
        self.lv.Columns[4].Text = u"Value"
        self.selection_changed()
        if is3 and nbad:
            MessageBox.Show(u"%d node kaydi okunamadi (modelde eksik node olabilir). Ornek kayit:\n\n%s" % (nbad, bad_sample), TITLE,
                            MessageBoxButtons.OK, MessageBoxIcon.Warning)
        self._load_domains(mesh_path, prt_path, is3)
        return True

    def _load_domains(self, mesh_path, prt_path, is3):
        """Domain dosyalarini (.prt) okur, mesh'ten eleman -> domain baglantisini kurar (sadece 2D)."""
        self.dom = None
        if not prt_path:
            return
        pf = ProgressForm(u"Reading domains ...")
        pf.Show()
        dm = None
        err = None
        try:
            pf.update(0.0, u"Reading .prt ...")
            prt = parse_prt_domains(prt_path)
            m_ = getattr(self.view, "cloud" if is3 else "mesh", None)
            H = native_dom_type()
            if H is None:
                raise RuntimeError(u"C# domain helper could not be compiled; there is no Python fallback:\n%s" % _NATIVE_DOM["err"])
            if m_ is None:
                raise RuntimeError(u"C# mesh engine is not loaded.")
            pf.update(0.1, u"Reading elements ...")
            if is3 and m_.LoadElements(mesh_path) == 0:
                raise ValueError(u"No element records were found in the 3D .mesh file; domains need the elements.")
            dm = DomainModel(prt)
            dm.native_load(m_, H, mesh_path)
        except Cancelled:
            dm = None
        except Exception as ex:
            dm = None
            err = u"Domain dosyalari okunamadi:\n%s" % (ex,)
        finally:
            pf.Close()
        if err:
            MessageBox.Show(err, TITLE, MessageBoxButtons.OK, MessageBoxIcon.Error)
        if dm is None:
            return
        self._dom_reset()
        self.dom = dm
        self._update_files_label()
        bad = [d for d in dm.cols if d["col"] == dm.col and not d["valid"]]
        if dm.col is None or bad:                     # sadece sorun varsa uyar; basarili okumada bilgi penceresi yok (ozet: alt satirdaki dosya yazisinin ipucunda)
            MessageBox.Show(dm.summary(), TITLE + u" - Domains", MessageBoxButtons.OK, MessageBoxIcon.Warning)

    def domain_clicked(self):
        """Domain paneli: ana pencerenin sagina yapisik panel (acik / kapali). Node secili olmasi gerekmez."""
        if self.dom is None:
            MessageBox.Show(u"Domain dosyasi yuklenmedi: Open ile .mesh dosyasinin yaninda .prt dosyasini da sec.", TITLE,
                            MessageBoxButtons.OK, MessageBoxIcon.Information)
            return
        f = self._domform
        if f is not None and f.dm is not self.dom:
            self._dom_reset()
            f = None
        if f is None:
            f = DomainPanel(self)
            self.Controls.Add(f)
            self._domform = f
        if f.Visible:
            f.hide_panel()
            return
        f.Visible = True
        self._rail_dom_on(True)
        self._layout()
        f._relayout()
        f.BringToFront()
        f.refresh()                               # bos secim olabilir: panel yine acilir, node secilince kendiliginden dolar

    def _rail_dom_on(self, on):
        """Soldaki Domain dugmesi panel acikken renkli (basili) gorunur."""
        try:
            self.rb["domain"].set_on(bool(on))
        except Exception:
            pass

    def _dom_reset(self):
        self._rail_dom_on(False)
        f = self._domform
        self._domform = None
        if f is not None:
            try:
                f.hide_panel()
                self.Controls.Remove(f)
                f.Dispose()
            except Exception:
                pass

    def dom_click(self, el, kind, ctrl):
        f = self._domform
        if f is None or not f.Visible:
            return False
        return f.click_pick(el, kind, ctrl)

    def dom_hover(self, el, kind):
        f = self._domform
        if f is not None and f.Visible:
            f.hover(el, kind)

    # ----- ekranda alan gosterme (Field + Unit + Time) -----
    def _field(self):
        i = self.cbField.SelectedIndex
        if i <= 0 or i >= len(self.fields):
            return None
        return self.fields[i]

    def _src(self, fld):
        return self.tf if fld["src"] == "temp" else self.df

    def _off(self):
        """Temp icin ekran birimi ofseti (dosya degerleri C)."""
        fld = self._field()
        return 273.15 if (fld is not None and fld["src"] == "temp" and self.cbUnit.SelectedIndex == 1) else 0.0

    def _dfac(self):
        """Disp icin ekran birimi carpani (dosya degerleri mm)."""
        fld = self._field()
        return 0.001 if (fld is not None and fld["src"] == "disp" and self.cbUnit.SelectedIndex == 1) else 1.0

    def _setup_unit_combo(self, kind):
        """Unit kutusu secili alana gore: Temp -> C / K, Disp -> mm / m; son secim alan basina hatirlanir."""
        self._updating = True
        self.cbUnit.Items.Clear()
        items = {"temp": [u"C", u"K"], "disp": [u"mm", u"m"]}.get(kind, [u"-"])
        for it in items:
            self.cbUnit.Items.Add(it)
        self.cbUnit.SelectedIndex = self._unit_mem.get(kind, 0) if kind else 0
        self.cbUnit.Enabled = kind is not None
        self._updating = False

    def field_changed(self):
        if self._updating:
            return
        fld = self._field()
        if fld is None:
            self._setup_unit_combo(None)
            self._clear_field()
            return
        self._setup_unit_combo(fld["src"])
        src = self._src(fld)
        keep = self.cur_time
        self.disp_times = list(src.times)
        idx = self.disp_times.index(keep) if keep in self.disp_times else 0
        self._updating = True
        self.cbTime.Items.Clear()
        sh = self.time_shift
        for t in self.disp_times:
            self.cbTime.Items.Add(u"%.6g" % (t + sh))
        self.cbTime.SelectedIndex = idx
        self._updating = False
        self.cbTime.Enabled = True
        self.btnPrev.Enabled = True
        self.btnNext.Enabled = True
        self._apply(fld, self.disp_times[idx])

    def shift_changed(self):
        """Time shift kutusu: gecerli sayi ise time kutusu ve baslik kaydirilmis time'lari gosterir (veri ayni kalir)."""
        try:
            v = float(self.tbTShift.Text.strip().replace(u",", u".") or u"0")
        except Exception:
            return                                   # yazma sirasindaki gecici metin ('-', '3.'): son gecerli deger kalir
        if v != v or abs(v) == float("inf"):
            return
        if v == self.time_shift:
            return
        self.time_shift = v
        if self.disp_times:
            i = self.cbTime.SelectedIndex
            self._updating = True
            try:
                for k, t in enumerate(self.disp_times):
                    self.cbTime.Items[k] = u"%.6g" % (t + v)
                self.cbTime.SelectedIndex = i
            finally:
                self._updating = False
        if self._shown and self.cur_fld is not None and self.cur_map and self.view.model is not None:
            self._push_field()

    def time_changed(self):
        if self._updating or (self.tf is None and self.df is None):
            return
        fld = self._field()
        i = self.cbTime.SelectedIndex
        if fld is None or i < 0 or i >= len(self.disp_times):
            return
        self._apply(fld, self.disp_times[i])

    def step_time(self, d):
        i = self.cbTime.SelectedIndex + d
        if 0 <= i < len(self.disp_times):
            self.cbTime.SelectedIndex = i             # time_changed() gosterir

    def unit_changed(self):
        if self._updating:
            return
        fld = self._field()
        if fld is None:
            return
        self._unit_mem[fld["src"]] = self.cbUnit.SelectedIndex
        if self._shown and self.cur_fld is not None and self.cur_map:
            self._push_field()
            self.refresh_probes()
            self.selection_changed()

    def _clear_field(self):
        self._shown = False
        self.cur_map = {}
        self.cur_fld = None
        self.disp_times = []
        self._updating = True
        self.cbTime.Items.Clear()
        self._updating = False
        self.cbTime.Enabled = False
        self.btnPrev.Enabled = False
        self.btnNext.Enabled = False
        self.lblTinfo.Text = u""
        self.lv.Columns[4].Text = u"Value"
        self.view.clear_field()
        self.refresh_probes()
        self.selection_changed()

    def _load_field(self, fld, t):
        src = self._src(fld)
        if src.is_cached(t):
            return src.scalar(t, fld["comp"])
        pf = ProgressForm(u"Loading %s ..." % fld["name"])
        pf.Show()
        tm = None
        err = None
        try:
            pf.update(0.05, u"Reading %s at time %s ..." % (fld["name"], u"%.6g" % t))
            tm = src.scalar(t, fld["comp"])
            pf.update(1.0, u"Done")
        except Exception as ex:
            err = u"Okunamadi:\n%s" % (ex,)
        finally:
            pf.Close()
        if err is not None:
            MessageBox.Show(err, TITLE, MessageBoxButtons.OK, MessageBoxIcon.Error)
            return None
        return tm

    def _extremes(self, tm):
        """Gorunen (gizlenmemis) node'larin veri min / max degeri ve node'lari: (min, min node, max, max node).
        Gizleme yokken sonuc alan verisi basina onbellekte tutulur (Show all anlik)."""
        v = self.view
        full = v.n_hidden == 0
        if full and self._ext_cur is not None and self._ext_cur[0] is tm:
            return self._ext_cur[1]
        lo = hi = None
        nlo = nhi = None
        if getattr(v, "engine", None) is not None:                    # C# motoru: gizlenmemis node'lar arasinda min / max
            v.ensure_values(tm)
            ei = v.engine.Extremes()
            if ei[0] >= 0 and ei[1] >= 0:
                nt = v.model["nodes"]
                nlo, nhi = nt.id_of(ei[0]), nt.id_of(ei[1])
                lo, hi = tm.get(nlo), tm.get(nhi)
        elif full:
            used = v.model["used"]
            for n_, val in tm.items():
                if n_ not in used:
                    continue
                if lo is None or val < lo:
                    lo, nlo = val, n_
                if hi is None or val > hi:
                    hi, nhi = val, n_
        else:
            get = tm.get
            for n_ in ([] if getattr(v, "engine", None) is not None else v.visible_nodes()):
                val = get(n_)
                if val is None:
                    continue
                if lo is None or val < lo:
                    lo, nlo = val, n_
                if hi is None or val > hi:
                    hi, nhi = val, n_
        ext = (0.0, None, 1.0, None) if lo is None else (lo, nlo, hi, nhi)
        if full:
            self._ext_cur = (tm, ext)
        return ext

    def _push_field(self):
        """Renk skalasi HER ZAMAN otomatik: gorunen node'larin min (mavi) ... max (kirmizi) degeri."""
        fld, tm, t = self.cur_fld, self.cur_map, self.cur_time
        is_t = fld["src"] == "temp"
        off = self._off() if is_t else 0.0
        fac = 1.0 if is_t else self._dfac()
        ext = self._extremes(tm)
        unit = (u"K" if off else u"C") if is_t else (u"m" if fac != 1.0 else u"mm")
        name = (u"Temp [%s]" % unit) if is_t else (u"%s [%s]" % (fld["name"], unit))
        self.lv.Columns[4].Text = name
        self.view.set_field(tm, ext[0], ext[2], off, u"%s      Time = %.6g s" % (name, t + self.time_shift), fac, ext)

    def hidden_changed(self, kind="hide"):
        """Eleman gizlendi / geri getirildi: renk skalasi ve Min / Max kalan node'lara gore yenilenir."""
        if not (self._shown and self.cur_fld is not None and self.cur_map and self.view.model is not None):
            return
        if kind == "hide" and self._ext_cur is not None and self._ext_cur[0] is self.cur_map:
            ext = self._ext_cur[1]
            hid = self.view.hid_nodes
            if ext[1] not in hid and ext[3] not in hid:     # min ve max node'u hala gorunuyor: uclar degismez
                return
        self._push_field()

    def _apply(self, fld, t):
        tm = self._load_field(fld, t)
        if tm is None:
            return
        src = self._src(fld)
        self.cur_time, self.cur_map, self.cur_fld = t, tm, fld
        self._shown = True
        case, rpm = src.info(t)
        self.lblTinfo.Text = u"Case %s | RPM %s" % ("-" if case is None else case, "-" if rpm is None else "%.6g" % rpm)
        self._push_field()
        self.refresh_probes()
        self.selection_changed()

    def _face_active(self):
        f = self._domform
        return f is not None and f.Visible and f.click_kind != 0 and bool(f.cur)

    def _add_count(self):
        n = len(self.view.pend)
        if n == 0 and self._face_active():
            n = self._domform.face_nodes
        return n

    def update_add_button(self):
        try:
            n = self._add_count()
            self.btnAdd.Text = u"Add to list (%d)" % n
            self.btnAdd.Enabled = n > 0
        except Exception:
            pass

    def hide_selected_clicked(self):
        """Hide node: ekranda secili (sari) node'lari gizler (listedekilere dokunmaz). Domain panelinde domain / component secili ise onu gizler."""
        if self._face_active() and not len(self.view.pend):
            self._domform.hide_body(False)
            return
        v = self.view
        if getattr(v, "nat_sel", False):
            idx = v.engine.SelIndices(SEL_PEND)
            if len(idx) == 0:
                MessageBox.Show(u"Once ekranda en az bir node sec.", TITLE, MessageBoxButtons.OK, MessageBoxIcon.Information)
                return
            if len(v.pend):
                self.push_undo()
                v.pend = set()
                self.selection_changed()
            self._hide_nodes_idx(idx)
            return
        keep = set(v.pend)
        if not keep:
            MessageBox.Show(u"Once ekranda en az bir node sec.", TITLE, MessageBoxButtons.OK, MessageBoxIcon.Information)
            return
        if v.pend:
            self.push_undo()
            v.pend = set()
            self.selection_changed()
        if not self.is3d:
            v.hide_nodes(keep)
            return
        nt = v.model["nodes"]
        idx = [i for i in (nt.index(n) for n in keep) if i >= 0]
        v._hide_elems(idx)

    def _hide_nodes_idx(self, idx):
        v = self.view
        if self.is3d:
            v._hide_elems(idx)
        else:
            v.hide_nodes_idx(idx)

    def hide_others_clicked(self):
        if self._face_active() and not len(self.view.pend) and not len(self.view.sel):
            self._domform.hide_body(True)
            return
        v = self.view
        if getattr(v, "nat_sel", False):
            idx = v.sel_indices()
            if len(idx) == 0:
                MessageBox.Show(u"Once ekranda en az bir node sec.", TITLE, MessageBoxButtons.OK, MessageBoxIcon.Information)
                return
            if len(v.pend):
                self.push_undo()
                v.pend = set()                       # secim kullanildi: ekrandaki sari isaretler kalkar
                self.selection_changed()
            n = v.hide_others_idx(idx)
            if n == 0:
                MessageBox.Show(u"Gizlenecek baska eleman yok.", TITLE, MessageBoxButtons.OK, MessageBoxIcon.Information)
            return
        keep = set(v.sel) | set(v.pend)
        if not keep:
            MessageBox.Show(u"Once ekranda en az bir node sec.", TITLE, MessageBoxButtons.OK, MessageBoxIcon.Information)
            return
        if v.pend:
            self.push_undo()
            v.pend = set()                           # secim kullanildi: ekrandaki sari isaretler kalkar
            self.selection_changed()
        n = v.hide_others(keep)
        if n == 0:
            MessageBox.Show(u"Gizlenecek baska eleman yok.", TITLE, MessageBoxButtons.OK, MessageBoxIcon.Information)

    def selection_changed(self, list_changed=True):
        self.view.sel_version = getattr(self.view, "sel_version", 0) + 1       # 3D: cok sayida secim cizime islenir
        if getattr(self, "listed_faces", None) is not None and len(self.view.sel) == 0:
            self._set_list_face(None)                                           # liste bosaldi: listedeki domain yuzleri de gider
        df_ = self._domform
        if df_ is not None and not df_.IsDisposed and df_.Visible and not df_.busy:      # Domain penceresi acikken yeni secim onu gunceller
            df_.schedule()
        MAXLIST = 2000
        v = self.view
        fld = self.cur_fld if self._shown else None
        off = self._off() if (fld is not None and fld["src"] == "temp") else 0.0
        fac = self._dfac() if (fld is not None and fld["src"] == "disp") else 1.0
        tm = self.cur_map
        nsel = len(v.sel)
        if not list_changed and nsel == getattr(self, "_lv_n", -1):
            npend = self._add_count()
            self.btnAdd.Text = u"Add to list (%d)" % npend
            self.btnAdd.Enabled = npend > 0
            v.Invalidate()
            return
        self._lv_n = nsel
        sel = v.sel.smallest(MAXLIST) if hasattr(v.sel, "smallest") else heapq.nsmallest(MAXLIST, v.sel)         # buyuk kumeyi tamamen siralamaz
        items = []
        for nid in sel:
            p3 = self.nodes[nid]
            X, Y = self._xy(p3)
            if fld is None:
                vt = u"-"
            else:
                val = tm.get(nid)
                vt = u"NaN" if val is None else (u"%.3f" % (val + off) if fld["src"] == "temp" else u"%.5g" % (val * fac))
            items.append(ListViewItem(System.Array[str]([u"%d" % nid, u"%.5f" % X, u"%.5f" % Y, (u"%.5f" % p3[2]) if self.is3d else u"", vt])))
        if nsel > MAXLIST:
            items.append(ListViewItem(System.Array[str]([u"...", u"+%d more" % (nsel - MAXLIST), u"", u"", u""])))
        self.lv.BeginUpdate()
        try:
            self.lv.Items.Clear()
            self.lv.Items.AddRange(System.Array[ListViewItem](items))
        finally:
            self.lv.EndUpdate()
        self.lblSel.Text = u"Selected nodes (%d)" % nsel
        npend = self._add_count()
        self.btnAdd.Text = u"Add to list (%d)" % npend
        self.btnAdd.Enabled = npend > 0
        v.Invalidate()

    # ----- secim (sari = gecici, yesil = listede) / geri alma -----
    def add_pending(self):
        v = self.view
        was_face = False
        if not len(v.pend) and self._face_active():
            self._domform.face_to_nodes()          # secili domain / component'in node'lari -> listeye
            was_face = True
        if not v.pend:
            return
        self.push_undo()
        v.sel |= v.pend
        v.pend = set()
        if was_face:
            self._add_list_face()                  # domain / component'in kendisi de listeye girer ('Show listed' onu yesil gosterir)
        self.selection_changed()
        if was_face:
            self._domform.reset_sel()

    def _add_list_face(self):
        if self.is3d:
            return                                # 3D: domain'in node'lari zaten listede ('Show listed' yesil gosterir)
        try:
            f = self._domform
            m, H = f._eng()
            mask = H.ElemMaskV(f.dm.edom, m.NE, f._keep(), 1)
            self._set_list_face(H.OrMask(getattr(self, "listed_faces", None), mask))
        except Exception:
            pass

    def _set_list_face(self, mask):
        self.listed_faces = mask
        v2 = getattr(self, "view2d", None)
        if v2 is not None and hasattr(v2, "set_list_face"):
            v2.set_list_face(mask)

    def toggle_listed(self):
        v = self.view
        v.listed_on = not v.listed_on
        self.btnListed.Text = u"Show listed: %s" % (u"ON" if v.listed_on else u"OFF")
        self.btnListed.BackColor = rgb(mixc(GRP["sel"], C_CARD, 0.8) if v.listed_on else mixc(GRP["file"], C_CARD, 0.35))
        if hasattr(v, "_apply_list"):
            v._apply_list()                       # listedeki domain / component yuzleri de acilir / kapanir
        v.Invalidate()

    def push_undo(self):
        lf = getattr(self, "listed_faces", None)
        if getattr(self.view, "nat_sel", False):                   # hizli gorunum: secim bayraklarinin kopyasi (milisaniye)
            self._undo.append(("selN", self.view.sel_snapshot(), lf))
        else:
            self._undo.append(("sel", (set(self.view.sel), set(self.view.pend)), lf))
        self._trim_undo()

    def _trim_undo(self):
        n = getattr(getattr(self.view, "engine", None), "N", 0)
        cap = 100 if n < 200000 else 15
        while len(self._undo) > cap:
            del self._undo[0]

    def push_undo_data(self, snap):
        """Hizli gorunum: degisiklikten ONCE alinmis secim kopyasini geri alma yigitina koyar."""
        self._undo.append(("selN", snap))
        self._trim_undo()

    def push_hide(self):
        self._undo.append(("hide", None))
        if len(self._undo) > 100:
            del self._undo[0]

    def hides_cleared(self):
        self._undo = [e for e in self._undo if e[0] != "hide"]

    def undo(self):
        while self._undo:
            ent = self._undo.pop()
            kind, data = ent[0], ent[1]
            if kind == "selN":
                if getattr(self.view, "nat_sel", False):
                    self.view.sel_restore(data)
                    if len(ent) > 2:
                        self._set_list_face(ent[2])
                    self.selection_changed()
                    return
                continue
            if kind == "sel":
                self.view.sel, self.view.pend = data
                if len(ent) > 2:
                    self._set_list_face(ent[2])
                self.selection_changed()
                return
            if self.view.hide_stack:
                self.view.undo_hide()
                return

    def _on_key(self, sender, e):
        if e.Control and e.Shift and e.KeyCode == Keys.Z:
            _zl_toggle(self)
            e.Handled = True
            return
        if e.Control and e.KeyCode == Keys.Z:
            self.undo()
            e.Handled = True
            return
        if e.Control and e.KeyCode == Keys.O:
            self.open_clicked()
            e.Handled = True

    def select_all(self):
        """Gorunen tum node'lari gecici (sari) isaretler; listeye almak icin Add to list."""
        self.push_undo()
        v = self.view
        if getattr(v, "nat_sel", False):               # hizli gorunum: motorda (milyonlarca node'da anlik)
            v.sel_select_all()
        elif self.is3d:                                # 3D: gizlenmemis TUM node'lar (aralik / kume islemleriyle hizli)
            nt = v.model["nodes"]
            allids = set(range(nt.first, nt.first + len(nt))) if nt.contig else set(nt.ids)
            if v.n_hidden:
                if getattr(v, "cloud", None) is not None:
                    allids -= set(v.cloud.HiddenIds())
                else:
                    nh = v.nhid
                    allids -= set(nt.id_of(i) for i in range(len(nt)) if nh[i])
            v.pend = allids - v.sel
        else:
            hid = v.hid_nodes
            v.pend = set(n for n in v.dn.keys() if n not in hid) - v.sel
        self.selection_changed()

    def discard_listed(self):
        """Sag listede secilen (mavi) node'lari listeden cikarir."""
        v = self.view
        ids = []
        for it in self.lv.SelectedItems:
            t = it.Text
            if t.isdigit():
                ids.append(int(t))
        if not ids:
            MessageBox.Show(u"Once sag listeden cikarmak istedigin node'lari sec.", TITLE, MessageBoxButtons.OK, MessageBoxIcon.Information)
            return
        self.push_undo()
        if getattr(v, "nat_sel", False):
            v.sel -= ids
        else:
            v.sel = set(v.sel) - set(ids)
        self.selection_changed()

    def clear_sel(self):
        v = self.view
        if v.sel or v.pend:
            self.push_undo()
        v.sel = set()
        v.pend = set()
        self.selection_changed()

    # ----- export -----
    def open_export(self):
        if self.tf is None and self.df is None:
            return
        if self._export is not None:
            self._export.Activate()
            return
        ex = ExportForm(self)
        ex.FormClosed += lambda s_, e_: setattr(self, "_export", None)
        self._export = ex
        ex.Show(self)                                 # modeless: Ansys ve ana pencere kullanilabilir kalir

    def _ask_save(self, title, default):
        d = SaveFileDialog()
        d.Title = title
        d.Filter = u"Text files (*.txt)|*.txt|All files (*.*)|*.*"
        d.FileName = default
        if self._last_dir:
            d.InitialDirectory = self._last_dir
        if d.ShowDialog() == DialogResult.OK:
            self._last_dir = System.IO.Path.GetDirectoryName(d.FileName)
            return d.FileName
        return None

    def _suffixed(self, base, tag):
        """node_values.txt + 'temp' -> node_values_temp.txt"""
        d = System.IO.Path.GetDirectoryName(base)
        n = System.IO.Path.GetFileNameWithoutExtension(base)
        ext = System.IO.Path.GetExtension(base) or u".txt"
        return System.IO.Path.Combine(d, u"%s_%s%s" % (n, tag, ext))

    def _read_times(self, ff, times, sel, comps, title):
        """-> (veri, hata). veri[k] = [her comp icin node listesi] (times sirasinda; dosyada olmayan time -> None'lar).
        Iptalde hata = u"". Ilerleme penceresi run_export'tan (self._pf)."""
        pf = self._pf
        out = []
        err = None
        none = [None] * len(sel)
        try:
            for ti, t in enumerate(times):
                if not pf.update(0.4 * float(ti) / len(times), u"%s: reading time %s   (%d / %d)" % (title, u"%.6g" % t, ti + 1, len(times))):
                    raise Cancelled()
                if t in ff.block_of:
                    out.append(ff.block_nodes(t, sel, comps))
                else:
                    out.append([none for _ in comps])
        except Cancelled:
            err = u""
        except Exception as ex:
            err = u"Okunamadi:\n%s" % (ex,)
        return (out, err)

    def _big_ok(self, nvalues):
        if nvalues > 20000000:
            return MessageBox.Show(u"%d deger yazilacak. Bu cok buyuk, bellek yetmeyebilir. Devam edilsin mi?" % nvalues, TITLE,
                                   MessageBoxButtons.YesNo, MessageBoxIcon.Warning) == DialogResult.Yes
        return True

    def run_export(self, o):
        v = self.view
        nsel = len(v.sel)
        if nsel == 0:
            MessageBox.Show(u"Listede node yok. Once ekranda node sec (sari) ve \"Add to list\" ile listeye ekle.", TITLE, MessageBoxButtons.OK, MessageBoxIcon.Information)
            return False
        times = o["times"]
        if not times:
            MessageBox.Show(u"Sag listeye en az bir time ekle.", TITLE, MessageBoxButtons.OK, MessageBoxIcon.Information)
            return False
        want_t = bool(o["do_temp"]) and self.tf is not None
        want_d = bool(o["do_disp"]) and self.df is not None
        if not (want_t or want_d):
            MessageBox.Show(u"Export icin Temp ve / veya Disp kutusunu isaretle.", TITLE, MessageBoxButtons.OK, MessageBoxIcon.Information)
            return False
        if want_d and not o["comps"]:
            MessageBox.Show(u"Disp icin en az bir sutun sec (UX / UY / UZ / USUM).", TITLE, MessageBoxButtons.OK, MessageBoxIcon.Information)
            return False
        if not self._big_ok(nsel * len(times) * ((1 if want_t else 0) + (len(o["comps"]) if want_d else 0))):
            return False
        base = self._ask_save(u"Save TXT  (\"_temp\" / \"_disp\" is added to the name)", u"node_values.txt")
        if not base:
            return False
        paths = {}
        if want_t:
            paths["temp"] = self._suffixed(base, u"temp")
        if want_d:
            paths["disp"] = self._suffixed(base, u"disp")
        exist = [pth for pth in paths.values() if System.IO.File.Exists(pth)]
        if exist:
            if MessageBox.Show(u"These files already exist:\n\n%s\n\nOverwrite?" % u"\n".join(exist), TITLE,
                               MessageBoxButtons.YesNo, MessageBoxIcon.Question) != DialogResult.Yes:
                return False
        done = []
        pf = ProgressForm(u"Exporting ...")                       # tum export boyunca acik (secim toplama, okuma, satirlar, yazma)
        pf.Show()
        self._pf = pf
        try:
            pf.update(0.0, u"Collecting the %d selected nodes ..." % nsel)
            sel = sorted(v.sel)
            if want_t:
                r = self._export_temp(sel, o, paths["temp"])
                if r:
                    done.append(r)
            if want_d and not pf.cancelled:
                r = self._export_disp(sel, o, paths["disp"])
                if r:
                    done.append(r)
        except Cancelled:
            return False
        finally:
            pf.Close()
            self._pf = None
        if pf.cancelled:
            return False
        if done:
            MessageBox.Show(u"Export completed.\n\n" + u"\n\n".join(done), TITLE, MessageBoxButtons.OK, MessageBoxIcon.Information)
            return True
        return False

    def _export_temp(self, sel, o, path):
        times = o["times"]
        data, err = self._read_times(self.tf, times, sel, [0], u"Temp")
        if err is not None:
            if err:
                MessageBox.Show(err, TITLE, MessageBoxButtons.OK, MessageBoxIcon.Error)
            return None
        off = 273.15 if o["temp_unit"] == u"K" else 0.0
        sep = o["sep"]
        sh = o.get("shift", 0.0)
        head = self._hd0() + [u"T_%.6g" % (t + sh) for t in times]
        out = [sep.join(head)]
        pf, nsel = self._pf, len(sel)
        for j, nid in enumerate(sel):
            if (j & 8191) == 0 and not pf.update(0.4 + 0.4 * j / float(nsel), u"Temp: building rows ...  %d / %d" % (j, nsel)):
                raise Cancelled()
            p3 = self.nodes[nid]
            X, Y = self._xy(p3)
            row = [u"%d" % nid, u"%.10g" % X, u"%.10g" % Y] + ([u"%.10g" % p3[2]] if self.is3d else [])
            for d in data:
                v = d[0][j]
                row.append(u"%.10g" % (v + off) if v is not None else u"NaN")
            out.append(sep.join(row))
        return self._write(path, out, u"Temp", len(sel), len(times))

    def _export_disp(self, sel, o, path):
        times = o["times"]
        comps = o["comps"]
        cm = {u"UX": 0, u"UY": 1, u"UZ": 2} if self.is3d else {u"UX": 1, u"UY": 0, u"UZ": 2}      # 2D: UX = dosyadaki UY, UY = dosyadaki UX
        need = [0, 1, 2] if u"USUM" in comps else sorted(set(cm[nm] for nm in comps))
        data, err = self._read_times(self.df, times, sel, need, u"Disp")
        if err is not None:
            if err:
                MessageBox.Show(err, TITLE, MessageBoxButtons.OK, MessageBoxIcon.Error)
            return None
        f = 0.001 if o["disp_unit"] == u"m" else 1.0            # dosya mm kabul edilir
        sep = o["sep"]
        names = {u"UX": u"DX", u"UY": u"DY", u"UZ": u"DZ", u"USUM": u"DSUM"}
        head = self._hd0()
        sh = o.get("shift", 0.0)
        for t in times:
            tl = t + sh                                         # dosyadaki etiket; degerler orijinal time'dan okunur
            if len(comps) == 1:
                head.append(u"D_%.6g" % tl)
            else:
                head += [u"%s_%.6g" % (names[c], tl) for c in comps]
        out = [sep.join(head)]
        pf, nsel = self._pf, len(sel)
        for j, nid in enumerate(sel):
            if (j & 8191) == 0 and not pf.update(0.4 + 0.4 * j / float(nsel), u"Disp: building rows ...  %d / %d" % (j, nsel)):
                raise Cancelled()
            p3 = self.nodes[nid]
            X, Y = self._xy(p3)
            row = [u"%d" % nid, u"%.10g" % X, u"%.10g" % Y] + ([u"%.10g" % p3[2]] if self.is3d else [])
            for d in data:
                for c in comps:
                    if c in cm:
                        v = d[need.index(cm[c])][j]
                    else:
                        a_, b_, c_ = d[0][j], d[1][j], d[2][j]
                        v = math.sqrt(a_ * a_ + b_ * b_ + c_ * c_) if (a_ is not None and b_ is not None and c_ is not None) else None
                    row.append(u"%.10g" % (v * f) if v is not None else u"NaN")
            out.append(sep.join(row))
        return self._write(path, out, u"Disp", len(sel), len(times))

    def _write(self, path, lines, label, nn, nt):
        """Dosyaya parca parca yazar (ilerleme penceresiyle; iptalde yarim dosya silinir)."""
        pf = self._pf
        n = len(lines)
        try:
            w = System.IO.StreamWriter(path, False, System.Text.UTF8Encoding(False))
            try:
                for k in range(0, n, 5000):
                    w.Write(u"\r\n".join(lines[k:k + 5000]) + u"\r\n")
                    if pf is not None and not pf.update(0.8 + 0.2 * min(k + 5000, n) / float(max(n, 1)),
                                                        u"%s: writing file ...  %d / %d" % (label, min(k + 5000, n), n)):
                        raise Cancelled()
            finally:
                w.Close()
        except Cancelled:
            try:
                System.IO.File.Delete(path)
            except Exception:
                pass
            raise
        except Exception as ex:
            MessageBox.Show(u"Kaydedilemedi:\n%s" % (ex,), TITLE, MessageBoxButtons.OK, MessageBoxIcon.Error)
            return None
        return u"%s  (%d nodes x %d times):\n%s" % (label, nn, nt, path)







































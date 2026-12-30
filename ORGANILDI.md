# Darslar holati

Quyidagilar faqat birinchi marta, yuzaki koʻrilgan. "Mukammal" deb REJA.md dagi 6 bosqichdan oʻtgandagina yoziladi.

- **yuz, topologiya, mimika, ajin**: 53338 53349 53363 53575
- **tana qutidan**: 53577
- **buyumlar: jihoz.py**: 52118 52126 52128 52140 52148 52154 52168 52176 52183 52191 52197 52205 52211 52219 52225 52233 52239 52049 52101
- **yogʻoch uy: uy.py**: 53821 53823 53835 53837 53848 53856 53858 53871 53877 53884 53891 53897
- **oldingi: yuz, tana, yurish**: 51739 51746 51753 51861 51862 51875 51879 51893 51900
- **kiyim: polo koʻylak, shorti, kamar**: 53582
- **uy ichi: xona.py**: 53696 53700 53715 53723 53737 53744 53752 53758
- **tabiat: tabiat.py**: 53370 53379 53384 53458 53565 53605
- **eski mahalla: shahar.py**: 53594

Jami: 61 ta. Navbatda: 182 ta.

## Navbatdagilar
51768 51907 52112 52162 52758 52762 52773 52774 52785 52793 52795 52808 52814 52821 52833 52975 52981 52991 53005 53188 53195 53211 53218 53225 53233 53240 53244 53254 53260 53269 53276 53283 53294 53301 53321 53328 53342 53356 53393 53398 53405 53414 53421 53428 53435 53442 53449 53463 53470 53477 53484 53558 53560 53567 53569 53573 53586 53651 53654 53661 53663 53665 53669 53673 53679 53688 53709 53730 53764 53771 53779 53781 53793 53799 53806 53813 53898 53902 53911 53918 53925 53930 53939 53947 53949 53960 53967 53974 53981 53989 53993 54002 54009 54016 54023 54030 54037 54045 54047 54058 54065 54072 54079 54086 54093 54101 54105 54114 54119 54128 54133 54144 54145 54157 54164 54171 54178 54185 54192 54199 54206 54213 54220 54225 54234 54241 54249 54251 54263 54270 54278 54282 54291 54298 54305 54312 54319 54326 54334 54340 54347 54354 54361 54368 54376 54378 54390 54392 54404 54408 54418 54422 54429 54438 54443 54450 54460 54464 54474 54478 54487 54495 54497 54508 54515 54523 54529 54536 54541 54550 54557 54564 54571 54578 54586 54592 54605 54786 54793 54802 54805 54847

## Mimikani videodan olish (dars 53338, 28.12.2026)
- `namunalar/yuzol.py`: video -> mimika.json (52 yuz koeffitsiyenti, bosh burilishi). `mimik_v.qoy` uni qahramonga kadr kalitlari qilib yozadi.
- Ajin (peshona, koʻz cheti, burun-lab) mimika kuchiga bogʻlangan bump. Naqsh `asl` atributida, teri harakatlanganda sirpanmaydi.

## Haqiqiy mato (dars 53582 + Cloth, 28.12.2026)
- `mato.py`: koʻylak ichkariga 1 sm surilgan nusxasi ustida osiladi, mato 5% kattaroq olinadi, ortiqchasi burma boʻladi. Natija bir marta hisoblanib `burma_*.npy` ga yoziladi, shuning uchun 8 ta mashinada bir xil chiqadi.
- Shim alohida orol: qotiriladi va toʻsiq boʻladi. Yoqa, yelka, tugma chizigʻi va manjet ushlab turiladi.
- Chetlarga qalinlik: Solidify 3,5 mm, keyin Subdivision.

## Tabiat va koʻcha (28.12.2026)
- **Koʻlmak (53665):** `namunalar/kolmak.py`. Uch holat: quruq, nam (rang 2 barobar toʻq, chegarasi keskin), suv (Roughness 0.02, normal tekis). Balandlik shovqinga OVERLAY bilan qoʻshiladi, suv chokka yigʻiladi.
- **Oʻt (53370):** har bargga Translucent (yorugʻlik oʻtadi), rangi sal toʻyinganroq; pastda quruq barglar; Musgrave boʻyicha toʻp-toʻp sepiladi, 3-4 xil nusxa.
- **Katta manzara (53384):** togʻ uch qatlam (oldi, oʻrta, orqa), odam boʻyi bilan masshtab tekshiriladi, mox normalning Z qiymatiga qarab tekis joyda chiqadi.
- **Yorugʻlik (52975):** yorugʻlik 3 manba: HDRI, chiroq, yonuvchi sirt; aks sakrashi rang olib keladi.
- **Bino va koʻcha (53328, 53398):** `kocha.py`: bitta qavat yasalib tepaga takrorlanadi; matoli soyabon, fonar, vitrina yorugʻligi, yengil tuman, nam yoʻl.
- **Uzoq daraxt (54847):** daraxt bir marta chizilib tekislikka rasm va normal xarita boʻlib qoʻyiladi, 2 mln nuqta oʻrniga 4 ta.

## Haqiqiy odam harakati (dars 54793, 28.12.2026)
- `harakat.py`: CMU mocap (BVH) yozuvi bizning skeletga koʻchadi. `harakat(r, 'inson_asos/mocap/05_01.bvh', 1, (x, y), yon=0, tezlik=1.08, bosh_kotar=14)`. Oyoq balandligi har kadrda yerga tekislanadi.
- Sinalgan: 02_01 va 05_01 yurish, 07_12 tez yurish, 14_31 oʻtirib turish, 13_26 qoʻl ishoralari. Baza: github.com/una-dinosauria/cmu-mocap, 2548 yozuv.
- Yozuvning birinchi 3 qatori buzuq boʻlishi mumkin, tashlanadi.
- **Burma xatosi:** serverda toʻr nuqtalari boshqa tartibda chiqadi. Burma nuqta raqamiga emas, joyiga bogʻlanadi (`mato.joyla`).
- **Oʻtirish sahnasi:** `harakat(..., oxirga=True)` oxirgi kadrni divan joyiga qoʻyadi. Stol tizzadan uzoqroq turadi (`mehmonxona(sc, sy=-4)`).
- **Mashina boʻyogʻi (54495):** `namunalar/moshina_boyoq.py`: Voronoi kataklari metall zarra vazifasini oʻtaydi, ustida lok (Coat 1.0), chetda rang toʻqlashadi.
- **Ayol koʻylagi:** `python3 mato.py .035 ayol female_elegantsuit01`. Manjet va tugma chizigʻi qattiqroq ushlanadi, aks holda teri chiqib qoladi.
- **Ikki kishi suhbati:** CMU 18_08 va 19_08 bir vaqtda yozilgan. `harakat(..., umumiy=(x, y, burchak))` oʻzaro joylashuvni saqlaydi. `mimik_v.gapir` lablarni ovozsiz gapirtiradi. Kadrlar yelka osha, kamera bir tomonda (180 daraja qoidasi); plan almashinuvi kalitlari orasida kamida 0,2 kadr boʻladi, aks holda ular qoʻshilib ketadi.
- **Qoʻlda ushlangan kamera (53195):** `namunalar/qol_kamera.py`: kamera kalitlariga ikki qatlam Noise (sekin tebranish va mayda titrash).
- **Gʻildirak (54571):** bitta kegay rasm ustida modellanadi, qolgani markaz atrofida aylantirib takrorlanadi.

## Qayta, toʻliq oʻqilgan darslar (28.12.2026)
- **Shahar jonliligi (53651):** binolar ulangan boʻlsin: simlar, tarnov, konditsioner, elektr qutisi. `kocha.jonli`.
- **Tungi shahar (53560):** yorugʻ derazalar urugʻ (seed) bilan tasodifiy, uzoq binolar sodda, old planda buyum kadrni ramkalaydi.
- **Deraza oynasi (53700):** soya va diffuz nurlar uchun Transparent, IOR 1.01: xona yorugʻ, shovqin kam. Xonaning umumiy kadrida kamera engashmaydi, vertikallar tik turadi.
- **Materiallar (53723):** hech narsa ideal emas: gilam sal bukilgan, shishada bilinar-bilinmas iz. Old plandagi material batafsil, qolgani sodda.
- **Bozor (53393):** World kameraga va yorugʻlikka alohida (Is Camera Ray). Yakunda Fog Glow, Lift/Gamma/Gain.
- **Oʻrmon (53405), ibodatxona (53421):** tuman past zichlikda, orqadan spot nur; sham iliq, atrof sovuq; bosh obyekt eng yorugʻ joy.
- **Topologiya (53349):** halqalar boʻgʻimga tik, tirsak va tizzada zichroq, koʻz va ogʻiz atrofida aylana. Oʻtkir qirra: Crease 1.
- **Kamera (53669, usul bepul):** kamera boshning oʻziga emas, yonidagi nishonga qaraydi; tezlik bir xil boʻlmaydi: tez kirish, toʻxtash, yana tezlanish.
- **Mebel (53709, 53744, 53715):** eshiklar orasida tirqish, qirralarda faska, tekstura tolasi detal boʻylab.

## 28-dekabr: xona va yogʻoch uy darslari (nutqi boshidan oxirigacha oʻqildi)
- **Reja boʻyicha devor (53696, 53737):** aniq oʻlchamda extrude, ichki yuz va takror nuqta qolmasin; deraza osti va usti alohida boʻlak; devor, pol, shift alohida toʻplamda.
- **Xona materiallari (53752, 53758):** boʻyalgan devor bir tekis yaltiramaydi: shovqin -> Roughness, kuchsiz bump (joy.boyoq ga qoʻshildi). Yogʻoch pol: bitta tekstura, Specular uchun keskin, Bump uchun yumshoq alohida rampa. Avval boʻsh xona yoritiladi, keyin material, keyin mebel.
- **Xoda (53821, 53823):** uzunligi 6-12 m, diametri 220-250 mm; ostida oʻyiq, xodalar orasida soya chizigʻi qoladi; har xodaning tolasi va uchi boshqacha; uzunroq xoda choʻzilmaydi, tekstura qayta yotqiziladi.
- **Srub (53835, 53837):** tutash devorlar yarim xoda siljiydi; eng pastki qator yarim xoda; chiqib turgan uchda oʻyma kesim.
- **Ikkinchi qavat, tom (53848, 53856, 53858, 53871):** peshtoq xodalari tom qiyaligi boʻyicha bisect bilan kesiladi (boolean emas); taxta 150x50 mm, qirrasida faska, aks holda uzoqdan taxtalar qoʻshilib ketadi; zina usti sal chiqib turadi, ostida soya; koʻzgudan keyin normallar qayta hisoblanadi.
- **Tunuka tom (53877):** profil + har ~35 sm da kichik zina; balandligi ataylab oshiriladi, uzoqdan bilinsin.
- **Otmostka, romlar (53884, 53891):** poydevor atrofida 1 m, tashqariga qiya, poydevordan ingichka ariqcha bilan ajralgan; teshik derazadan kattaroq, oraliqni qalinligi bor nalichnik yopadi; Boolean dan keyin teshik ichidagi yuzlar oʻchiriladi, soyalash buzilmaydi.
- **Yakun (53897):** HDRI + alohida quyosh (HDRI oʻzi aniq soya bermaydi), Shadow Catcher yer, Medium High Contrast, kaustika oʻchiq, kuchsiz AO.
- **Quyun (53565):** Object koordinata -> LENGTH (Z siz) = silindr, balandlikka bogʻliq radius = voronka, shovqin Z boʻyicha buraladi. Qoʻshildi: pastki chang halqasi, mayda qum donadorligi, rang shovqindan; Cycles da Volume bounces 2-3, qadam kichraysa sifat oshadi. Hajm qutisi yer bilan bir tekislikda turmasin, dogʻ chiqadi.
- **Samolyot modellash (52981):** reference uch tomondan, 0,3 shaffof, tanlanmaydigan; tana 16 qirrali aylana + extrude; qanot asosi va oyna romi Shrinkwrap (Target Normal Project) bilan yopishadi; panel choki: bevel + normal boʻyicha ichkariga ikki marta extrude; bolt va panjara: Array + Curve; sim, quvur: Bezier + bevel depth.
- **Koʻl va togʻ sahnasi (53605):** avval oddiy qutilar bilan kompozitsiya, keyin detal; bir xil narsa (qayiq) oldda katta, uzoqda kichik turadi, chuqurlik shundan; togʻlar uch qatlam. Tuman pardasi AO bilan togʻ yonida soʻnadi (`tabiat.tuman_parda`, sinaldi), Transparent bounces 30. Suv: uch xil kattalikdagi shovqin, W kaliti chiziqli. Barg: ikki qatlam Displace (katta shamol + mayda titrash). Toʻyinganlik past; soya boʻlaklari uchun kamera koʻrmaydigan shovqinli parda; chiroq faqat kerakli narsaga (Light Linking); mist qatlami yakuniy yigʻishda; qush yonidan oʻtganda kamera 10-25 kadr silkinadi.
- **Bosh modellash, Maya (53586, 145 daqiqa, katta qismi reklama):** koʻz va ogʻiz atrofida halqa chiziqlar, faqat toʻrtburchak yuz (uchburchak harakatda buziladi); lab ikkiga toʻliq ajraladi, aks holda ogʻiz ochilmaydi; qovoqning qalinligi bor va ikki burma; qosh usti, yonoq suyagi, iyak boʻrtib tursin; erkakda boʻyin yoʻgʻonroq, kiprik siyrak. MakeHuman toʻrimizda bular bor, yangi kod kerak emas.
- **3DXMentor 123, 129 (52774, 52821), kadrlaridan:** ovozni Video Sequencer orqali qoʻyish, Playback: Sync to Audio; dastur sozlamalari. Yangi usul yoʻq.
- **Eski 9 dars qayta toʻliq oʻqildi (51739, 51746, 51753, 51861, 51862, 51875, 51879, 51893, 51900):** Shape key: faol Subdivision boʻlsa eksport buziladi, shape key larni subdivision siz nusxaga koʻchirish; bir necha shakldan "New Shape from Mix"; shakl driver bilan boshqariladi. Yuz: box modeling, AO + Color Ramp burmalar uchun, Multires asosiy toʻrni saqlaydi. IK: zanjir uzunligi 2, boshqaruvchi suyak bogʻlanmagan, qutb burchagi 90 yoki -90, panja boldir uchiga Copy Location (head_tail 1). NLA: harakatlar orasida Auto Blend. Tabiiylik: predmet Lattice bilan sal notekis; sof qora va sof oq ishlatilmaydi; Subsurface Weight 1, chuqurlik Scale bilan, odamda qizil koʻproq, ovqatda R=G=B ga yaqin.

## 28-dekabr: nutqi matnga aylanmaydigan darslar (faqat kadrlaridan)
- **Yumshoq mebel (52168):** oddiy qobiq, choklar mahkamlanadi, mato ichidan bosim bilan shishadi, qalinlik eng oxirida. Kodda: `kreslo.kreslo(...)`, sinaldi. Choklar kam (2 tik, 3 koʻndalang), shrink -0.035, egilish qattiqligi 1.6, aks holda gʻijim chiqadi.
- **Skaner boshga toʻr koʻchirish (53342):** tayyor toza toʻr va skaner boshida bir xil nuqtalar (koʻz, lab, burun, quloq, ensa) belgilanadi, toʻr shu nuqtalar boʻyicha egilib skanerga yopishadi. Haqiqiy yuzga eng yaqin yoʻl; litsenziyasi ochiq skaner kerak. Hali sinalmagan.
- **Qahramon (53294, 53301):** quloq, lab, burun teshigi alohida ishlanadi; kiyim tana yuzlaridan ajratiladi; kostyum qatlam-qatlam (koʻylak, nimcha, pidjak, galstuk), poyabzal ustki qism + tag.
- **Action Slots (53283, oʻzbekcha):** bitta Action ichida bir necha obyekt va materialning kalitlari alohida slotda turadi.
- **3DXMentor predmetlari (52049, 52101, 52118, 52126, 52128, 52140, 52148, 52154, 52176, 52183, 52191, 52197, 52205, 52211, 52219, 52225, 52233, 52239, 52773, 52785):** lampochka, telefon, stul, savat (Wireframe), toʻp, qadah (rasm ustidan silindr), shaxmat taxtasi, jamoat kreslosi, qoshiq, uy, donat va sepma (vazn boʻyicha zarracha), kubik (Array), sovgʻa qutisi, muz qolipi, pichoq, sham (oqqan mum), muzqaymoq (yulduz + Twist).

## 28-dekabr: shahar, uy, manzara (navbatdagi darslar)
- **Koʻp qavatli bino (53661):** bitta qavat puxta yasaladi, Array bilan ustma-ust; umumiy qismlar roʻyxati (balkon, tashqi zina, quvur, havo teshigi, tom). Takror naqshni yashirish: AO + shovqin -> koʻpaytirish (kir). Har derazada parda boshqacha ochilgan. Kodda: `kocha.mt(kir=, gisht=)`, pardalar; sinaldi.
- **Eski koʻcha (53663, nutqsiz, 36 daqiqa, 32 kadr):** kulrang quti bilan kompozitsiya, foto bor joyda chuqurlik haqiqiy yasaladi, yongʻin zinasi, konditsioner, nam asfalt niqobi, lyuk; oxirida odam va mashina.
- **Hovli uy (54805):** devor 20-25 sm, zina 30x15 sm, tom chiqigʻi 120 sm, panjara 120 sm; deraza romi: inset 10, ichkariga 5, inset 2, ichkariga 2.
- **Fantaziya manzara (53414):** avval qoʻpol shakl va kamera, keyin detal; 512 namuna, Noise Threshold 0,01; oʻt, barg, pechak va tuman pardalari oxirida.
- **Choʻl va togʻ (53463, 53428, kadrlaridan):** qoya qiyaligi boʻyicha ikki material; zulmatda bitta koʻk nur, tuman va simlar chuqurlik beradi. Geometry Nodes shahar (53321): Grid + tasodifiy balandlik.
- **Mashina (54058, 54460):** toʻrt tomondan chizma, tanlanmaydigan; tag qismi qirradan extrude; qalinlik Solidify bilan emas, chetni ichkariga qayirib; gʻildirak qismlari bitta Empty ga bogʻlanadi.

## 28-dekabr: kino yakuni va shahar kechasi
- **Yakuniy ishlov (53254, 53567, 53673):** nur yoyilishi faqat eng yorugʻ joydan, iliq tusda; linza rang xatosi faqat chetda; chet qorayishi; mayda dona. `yakun.sh kirish.mp4 chiqish.mp4 [kuch]`, sinaldi. Dona fayl hajmini oshiradi, shuning uchun 14 Mbit cheklov.
- **Tungi bino (53673):** ikki qavatli yuza: ichkarida yorugʻ deraza rasmi (nur), sal kattaroq tashqi qavat metall, Alpha pasaytirilgan. Haqiqiy shishadan kam shovqin. Neon yozuvlar: bitta rasm rang va alpha ga, toʻlqin naqshi bilan koʻpaytiriladi. Osmonga koʻtarilgan shahar nuri: zichligi 0, faqat Emission gradientli hajm. Kamera 29 mm, pastdan.
- **Yomgʻirli bekat (53567):** shisha chizigʻi Roughness da, tomchi izi pastga siljiydi; nam yer va tomchi sachrashi; lampa ostidagi hajm zichligi 0,03, anizotropiya bilan; "dolly zoom": kamera yaqinlashadi, fokus uzundan 35 mm ga.
- **Raket alangasi, neon halqa yozuv (53679):** Wave + faqat pastki nuqtalar guruhi; Z boʻyicha rang va shaffoflik; bir necha qatlam har xil Fresnel bilan.
- **Anime xona (53573):** jonsiz narsa ham shamolda qimirlaydi (suyakli novda), old planda oʻsimlik, quyosh bitta. Multfilm uslubi, bizning real filmga faqat kompozitsiya tomoni kerak.
- **Chizmadan xonaga (53730, CorelDRAW 44 daq.):** chizma yopiq chiziqlardan (uchlari tutashmasa devor toʻldirilmaydi); mebel oddiy toʻrtburchak bilan joylanadi, keyin 3D; DXF (R13, egri chiziqlar bilan) import, masshtab ×0,1, 2 m kub bilan tekshiriladi. Bizda devor oʻlchamlari kodda beriladi, foydali tomoni: joylashuvni avval yuqoridan tekis rejada tekshirish.
- **Yuz ochiq uzun soch (oʻz tajriba):** `tola.farqli`: yoʻnaltiruvchi tolalar bosh yuzasida sirpanib tushadi, qolganlari ergashadi; yaqin kadrda radius .0019, 42 ming tola (ingichka tola shovqin va dogʻ beradi). `kocha.vitrina`: kitob javoni toʻliq shaderda.
- **Stol (53688, 61 daq., Blender 2.79):** oʻlcham birinchi kundan metrda; stol usti: pastki yuza extrude + kichraytirish (qirrada pogʻona); oyoq konus, ikkisi birga kichraytirilsa Shift+X bilan oʻqni qulflash; koʻrinmaydigan joy yasalmaydi; yogʻoch tolasi har taxtaning uzunasiga, har oyoqda tekstura siljitilgan (takror bilinmasin); Principled + Bump juda past. **Interyer va mebel kadrida vertikal chiziqlar tik tursin:** kamera X burchagi roppa-rosa 90°, balandlik `shift_y` bilan toʻgʻrilanadi.
- **Gʻildirak diski (54541):** faqat 1/10 qism yasaladi: suratga qarab kontur, Mirror (Clipping), Array 5 ta, Object Offset = 72° burilgan aylana, Merge; Subdivision 2, qirralarga Crease 1; obod aylanadan extrude; boltlar Array + Curve.
- **Shina (54487):** protektorning bitta boʻlagi tekislikda suratdan, tutashadigan yon yuzalari oʻchiriladi, Array + aylana Curve; aylana oʻlchami tirqish yopilguncha sozlanadi; yon devor pastga extrude.
- **Mashina oynasi va tomi (54263, 54347, 54429):** oyna alohida qilinmaydi, rom qirrasidan nusxa olinib ajratiladi, Grid Fill, kamida 2-4 boʻlinma bilan yengil qavariq (tekis oyna sunʼiy koʻrinadi) va kuzovdan sal ichkariga; tutashuvda choʻzilgan ustma-ust qirra; Solidify da Even Thickness; normal tashqariga.
- **Belgi va yozuv (54213):** alohida obyekt, chamfer, kuzov qiyaligiga Shear bilan moslanadi (burish emas); nusxasi koʻzguda teskari boʻlmasin.
- **Mashina materiali (54474):** boʻyoq = diffuse + glossy; tirqishlarni AO (masofa kichik) qoraytiradi, panel choklari shundan bilinadi; blik HDRI dan, uni aylantirib tanlanadi; oyna ortida chiroq boʻlsa oynaning soyasi oʻchiriladi.
- **Erkak qiyofasi (oʻz tajriba):** `tola.erkakcha`: chakka chizigʻi yumaloq, chiziqda soch siyrak, yoni .17, tepasi .80 bosh shakliga yotadi, old qismi koʻtarilgan. 12-qosh, jagʻ (`chin-bones-incr`, `head-square` .25), boʻyin kengaytirilmaydi, `brownlight` koʻz. `inson.toqima`: kiyimga zigʻir ip notekisligi, rezina koʻrinishi yoʻqoladi.
- **Titroq (oʻz xato):** mocap yozuvida 2-4 Gs mayda silkinish bor, tik turgan odam bezgak tutgandek koʻrinadi. `silliq=(gavda, qoʻl, oyoq)` soniya: suhbatda (.32,.20,.32), oʻtirishda (.12,.12,.06). Yurishda gavda uchun 2, qoʻl uchun 3 garmonika. Tekshiruv: bosh yoʻnalishi 107 kadrda 10 martadan kam almashsin (edi 29), silkinish 0,5 mm/kadr dan kam. Statik kadrlar varagʻida titroq koʻrinmaydi, har sahna shu raqam bilan oʻlchanadi. Kalit har kadrga (qadam=1), aks holda boshi va oxirida turtki.
- **Haqiqiy video bilan solishtirish (foydalanuvchi yuborgan 17 s lavha):** `namunalar/pozaol.py` gavda nuqtalarini 3D oʻlchaydi. Topilgani: yelka/gavda 64% (bizda 65, toʻgʻri); yurishda tirsak 30-37° (bizda kam, `qol=(19,.55,2.5)`); eng yorugʻ 5% 231 (bizda 140, AgX High Contrast + ekspozitsiya); burmalar tirsak, qoʻltiq, yelkada (`inson.bukilma`). Boshqa odamga oʻtib ketmasin: natija chiziqlari rasmda koʻriladi.
- **Qoʻshimcha faralar (54037):** qavs bitta yasalib, 3D kursor markaz qilinib 120° dan 3 ta nusxa (Shift+R takrorlaydi); aylana qopqogʻi Grid Fill bilan (yulduzcha burma bermaydi), oʻrta nuqtalar kichraytirib tekislanadi.
- **Eshik rezinasi (53947):** eshik chetidagi qirra nusxalanadi, Curve ga aylantiriladi, Bevel Depth qalinlik beradi (Resolution 1 yetarli), kerak boʻlsa Mesh ga qaytariladi. Kodda: `curve.bevel_depth`.
- **Titroq tekshiruvi tayyor videoda:** optik oqim, yuz sohasi: erkak 2,58 dan 0,09 px, ayol 1,14 dan 0,26 px (960x540 da).
- **Kuzovda teshik, qulf (54438):** kerakli joyga aylana qoʻyiladi, toʻrga undan kattaroq kontur kesiladi, LoopTools Circle tekislaydi, keyin ichkariga ikki marta extrude; aylana atrofida zaxira halqa qoldirilsa silliqlash teshikni tortmaydi.
- **Orqa qism va fara osti (54354, 54361):** chizmada koʻrinmaydigan yuza qoʻshni qirralardan davom ettiriladi; Subdivision ochilganda oʻtkir koʻringan joy = ulanmagan nuqta (Merge); qirraga Bevel; zich toʻr keyingi qismga ulanishni qiyinlashtiradi, avval siyrak, keyin zich.
- **Jip kuzovi (54529):** tom, old oyna romi, eshiklar, qanot bitta toʻrdan, qoʻshni qismning qirrasidan nusxa olib davom ettiriladi; oynalar bir xil ichkariga botiriladi; vaqti-vaqti bilan normallar tashqariga oʻgiriladi.
- **Protsedurali megapolis (`megapolis.py`):** `shahar(sid)`: har son boshqa shahar (kvartal, bino turi va balandligi, bogʻ, tuman, fasl, vaqt). Bino = shisha oʻzak + qavat belbogʻlari + ustunlar. 800 bino, 1700 daraxt, 2300 mashina 2 soniyada quriladi. Havo tumani materialda (kamera masofasi), hajmli tuman kerak emas; ufqda osmon tuman rangiga silliq ulanadi. Bir necha shahar 26 km oraliqda, osmon va quyosh CONSTANT kalit bilan almashadi.
- **Mashina boʻyogʻi (54241):** ikki qavat: pastda metall boʻyoq + mayda zarralar (Voronoi, masshtab ~1000, faqat R va G normalga, B=1), ustida Clear Coat, unga «apelsin poʻsti» (Noise bump, masofa deyarli 0). Disk: xuddi shu, zarrasi kam, kumushrang. Fara shishasi: Transparent + Glossy, Layer Weight Facing bilan, Glossy ga ozgina rangli shovqin. Plastik: mayda Noise bump. Karbon: tayyor tekstura. Bulutli HDRI yumshoq soya beradi.
- **Yon oyna (54002):** kubdan, chizmaga qarab; oldi yuzasi Inset + ichkariga extrude; koʻzgu shishasi alohida obyekt; Inset nuqtalari kesishib ketmasin.
- **Old va yon shisha, rezina (53960):** rom qirrasidan nusxa, extrude, oʻrtasidan halqa va Alt+S bilan qavariq; rezina orqa yuzasi oʻchirilsa kuzovga zich yotadi; shisha 3 oraliq halqa bilan yoy qilinadi.
- **Orqa fara (54045):** qanot va bagaj qirralari nusxalanib birlashtiriladi, ortiqcha nuqta Dissolve, toʻrtburchaklar bilan yopiladi; qalinlik Solidify, ichkariga; tor burchakda Extrude Along Normals nuqtalarni kesishtirmaydi.
- **Animatsiya asoslari va bulut (53005):** animatsiyadan oldin: Mirror qoʻllanadi, haqiqiy oʻlcham, har qism markazi aylanish joyida, All Transforms. Kalit modelga emas, boʻsh boshqaruvchiga qoʻyiladi. Doimiy tezlik: chiziqli (Vector) kalit; cheksiz aylanish: F-Curve Generator; takror: Cycles; titrash: Noise; qoʻgʻirchoq uslubi: Stepped. Avval sodda kublardan maket (layout), keyin haqiqiy narsalar. Kamera bir tekis ergashmaydi: 80-kadrda uzoqlashadi, 160-kadrda yaqinlashadi. Bulut: qutida Volume Scatter, zichlik = sferik Gradient, Voronoi 4D F2 bilan Overlay/Linear Light, Color Ramp chegara, koordinata RGB Curves bilan buziladi; Volume bounce 1, step 5-10; W ga kalit bulutni sekin oʻzgartiradi. Motion blur faqat aylanuvchi qismda yoqilgan.
- **Yoʻl generatori (53813, izohli tarjima):** bitta egri chiziq boʻylab yoʻl sirti, toʻsiq, ustun va tosh; ustunlar oraligʻi, yoʻl eni alohida son; tosh va chiroq kolleksiyadan olinadi, almashtirsa hammasi almashadi; barglar hajm ichida shovqin bilan uchadi.
- **Arxitektura maslahatlari (53806, izohli tarjima):** avval kamera, keyin faqat kadrda koʻrinadigan joyga detal; bir necha piksel boʻladigan narsaga detal sarflanmaydi; xato joy uchun butun kadr emas, Render Region; tashqi sahna tartibi: katta shakl, atrof (daraxt, mashina), osmon, material; kunduzgi yorugʻlik osonroq.
- **Sahnadan chizma (53771):** Orthographic kamera, Clip Start bilan shift olib tashlanadi, Film Transparent, Freestyle (Crease oʻchiq), har kolleksiyaga alohida Line Set, rang va qalinlik; As Render Pass.
- **Tez kiberpank shahar (53654):** 100 m tekislik, Geometry Nodes: Subdivide + Subdivision, Set Position offset = Brick va Voronoi F2; qizigʻi: oyna chiziqlari Color Ramp Constant sariq-koʻk nur. Bitta tekislik butun shahar, yaqin bino uchun nusxasi. Pol: metall, Checker + Voronoi roughness, nam aks. Tuman: Principled Volume zichligi Noise 4D, W ga #frame/2000 (kichik qiymat tez koʻrinadi). Uzoq tuman oʻrniga shaffof rasm-tekislik arzonroq. Har mashina va robotga oʻz chirogʻi bogʻlanadi. Yakunda glare, linza buzilishi 0,02, kamera qimirlashi 0,3. Kadr namunasi 512, noise 0,01.
- **Modulli bino (54802):** oyna paneli, burchak ustuni, karniz, birinchi qavat, kirish alohida modul; Snap Vertex bilan ulanadi, nusxalar Alt+D (bitta mesh). Ravoq: Spin 180. Karniz: ichkariga egri Bevel. Parda alohida sahnada AO va normalga pishirilib oyna ortiga rasm qilib qoʻyiladi. Devor: rang x AO, roughness Color Ramp.
- **Ferrari kuzovi (53898, xitoycha):** 4 koʻrinishli chizma bir oʻlchamga keltiriladi, avval faqat burilish joylariga nuqta; kuzovda oldda va orqada 4 tadan qirra chizigʻi; tom alohida; Inset B ochiq chetga tegmaydi; disk 36 gradusdan 10 ta Alt+D nusxa.
- **Blender interfeysi (53799):** asosiy tugmalar, oʻq qulfi, Snap Vertex, Local/Global; kodda ishlatiladigan yangi usul yoʻq.
- **Photoshop asoslari (53779):** niqob (oʻchirish emas, yashirish), qatlam, ekran uchun 72, bosma uchun 300; JPEG qatlamni yoʻqotadi. Blender usuli yoʻq.
- **McLaren kapoti (53902, inglizcha):** chizma markazga, shaffofligi 0,5; Lattice panjara nuqtalarni teng oraliqda qoʻyish uchun chizgʻich; avval chet chizigʻi, ikki tomonda nuqta soni teng, keyin Grid Fill; tartib Mirror, Bevel (Weight, 0,01, 2 segment, Shape 1), Subdivision; oʻtkir qirra Mean Bevel Weight bilan; havo teshigi alohida obyekt, qalinlik Solidify 0,005 (Offset -0,8), u Bevel va Subdivision orasida turadi.
- **Lancia kapoti (53918, ruscha):** bitta nuqtadan boshlab chiziq, 5 boʻlak, har biri chizmaga suriladi; Active Element markazida Scale oxirgi nuqtani joyida qoldiradi; teshik kesilgan kapot silliqligini yoʻqotmasligi uchun teshiksiz nusxaga Shrinkwrap; keyin Solidify (Even Thickness, Only Rim); oʻtkirlik Mean Crease 1; panjara: teshik chetidan nusxa, Inset, 4 kesim, Bevel, ortiqcha yuzalar oʻchiriladi.
- **Lancia qanoti (53925, ruscha):** kapot chetidan nusxa bilan boshlanadi (tirqish bir tekis chiqadi); gʻildirak ravogʻiga avval koʻproq nuqta (Ctrl Shift B), LoopTools Space bilan teng oraliq, keyin tashqariga chiqariladi; doʻnglik chiqsa oʻsha qirraga Bevel; tekshirish yaltiroq MatCap bilan.
- **Sinaldi:** svetofor.py (ustun, qoʻl, soyabonli 3 chiroq; keng koʻchaga yashil, kesishganiga qizil), megapolis.py ichidan chaqiriladi.
- **Lancia bagaji (53974, ruscha):** tom chetidan nusxa bilan boshlanadi; chizma toʻsilgan koʻrinishda yon koʻrinishga ishoniladi; egilishga 3 kesim; orqa oyna rezinasi shu teshik chetidan; raqam joyi Inset (B) va ichkariga extrude; oʻtkir chet Ctrl R yoki Crease.
- **Lancia spoyleri (53967, ruscha):** alohida obyekt: ingichka tekislik, 2-3 kesim, Solidify, Subdivision, chetlariga ushlovchi halqa; tayanchi spoyler yuzasidan nusxa; boltlar 10 qirrali silindr.
- **Lancia eshiklari (53949, ruscha):** qanot chetidan nusxa va extrude, tirqish oʻz-oʻzidan tekis; ortiqcha nuqta avval olib tashlanadi; tutqich joyi pichoq bilan kesiladi, Inset va ichkariga extrude; orqa eshikda ravoq uchun qoʻshimcha halqa; nuqtani qirra boʻylab surish (GG, Alt) shaklni buzmaydi.
- **Lancia tomi va orqa qanoti (53939, ruscha):** kapot va qanot qirralari birlashtirilib (Ctrl J, Merge by Distance) ustun chiziladi; tom 5 x 5 kesim, balandlik Active Element atrofida Scale; ravoqqa nuqta Ctrl Shift B va LoopTools Space.
- **Sinaldi:** piyoda.py (haqiqiy odam modelidan 24 holatli yengil yuruvchi, 5 kishi, har biri ~21 ming uchburchak), vitrina chuqurligi (parallaks), mayda barg, turgan mashina chirogʻi oʻchiq. Xato saboq: pishirishdan oldin mimk() bilan yuz holati qoʻyilmasa ogʻiz ochilib qoladi.
- **Lancia orqa bamperi (53981, ruscha):** kuzov chetidan nusxa, E Z va S Z 0 bilan tekislanadi; burchak qiyaligi Active Element atrofida Scale; asta yoʻqoladigan oʻtkir chiziq Mean Crease 1 dan 0 gacha; bir tomonlama teshik uchun Mirror avval qoʻllanadi; dumaloqlanib ketgan teshik burchagiga yaqin halqalar.
- **Shina (53989, ruscha):** protektor rasmdan: bitta zigzag boʻlak, yuqoriga extrude va Individual Origins Scale; tartib Mirror (Clipping), Array (Merge), Subdivision, Curve (aylana); Curve dan oldin Ctrl A Rotation va Scale; 52 nusxada aylana yopildi; oxirida Merge by Distance, yon devor E S bilan disk ichiga kiradi.
- **Disk (53993, ruscha):** aylana nuqtasi = kegay soni x 3 (18 x 3 = 54); bitta kegay yasalib qolgani Alt D va Shift R bilan (bogʻliq nusxa, bittasi oʻzgarsa hammasi oʻzgaradi), oxirida Join va Merge; markaz F emas, avval Inset; bolt teshigi 2 x 2 katakka LoopTools Circle, bolt shu teshik nusxasidan 6 qirrali.
- **Burilish chirogʻi va toʻr (54009, ruscha):** shisha bamper teshigidan nusxa, Extrude Along Normals, chuqurlik ichida lampa; toʻr: bitta olti burchak katak, Array x va z, Merge, keyin Shrinkwrap bilan bamper shakliga yotqiziladi, extrude bilan qalinlik.
- **Lancia old bamperi (53930, ruscha):** qanot chetidan nusxa, oʻrtagacha 5 nuqta, LoopTools Space; burchakka Ctrl Shift B; pastga extrude, Alt S bilan qavariq; chuqurlik yoʻqolib boradigan joyda nuqtalar asta tekislanadi; teshik chetiga nuqta bevel va LoopTools emas, qirrani surish yetadi.
- **Lancia panjarasi (54016, ruscha):** kapot chetidan nusxa, Inset, ichini ochish, ichkariga extrude; bitta tik panja va 5 gorizontal boʻlak birlashtirilib Array bilan 23 marta; Array dan oldin All Transforms.
- **Lancia faralari (54023, ruscha):** 10 nuqtali aylana andoza boʻlib, pichoq bilan teshik chiziladi, LoopTools Circle; shisha Grid Fill (yulduzcha chiqmaydi); ichki idish alohida, markazi ikki marta Inset.
- **Lancia qoʻshimcha chiroq ramkasi (54030, ruscha):** Mirror, Subdivision, burchak Ctrl B; teshiklar Boolean Difference bilan, keyin keraksiz nuqta va ichki yuza tozalanadi; choʻzilgan dogʻ teshik yoniga ushlovchi halqa bilan ketadi.
- **Sinaldi:** mimik_v.gap (inglizcha matndan lab shakli: m, b, p da lab yopiladi, urgʻuli soʻzda qosh koʻtariladi, koʻz yumish kalitiga tegilmaydi); sahna6 da qoʻllandi.

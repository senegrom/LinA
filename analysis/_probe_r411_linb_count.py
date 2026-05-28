KN = ["ko-no-so","a-mi-ni-so","pa-i-to","ku-do-ni-ja","ru-ki-to","tu-ri-so",
"su-ki-ri-ta","se-to-i-ja","da-wo","ra-to","e-ko-so","ku-ta-to","do-ti-ja",
"di-ka-ta","a-pa-ta-wa","ku-pa-ri-so","pu-na-so","ka-ta-no","ra-su-to",
"po-ti-ni-ja","di-we","a-ta-na","e-nu-wa-ri-jo","pa-ja-wo-ne","di-ka-ta-jo",
"e-re-u-ti-ja","pi-pi-tu-na","qe-ra-si-ja","pa-de","a-sa-sa-ra","pa-si-te-o-i",
"ka-ra-wi-po-ro","i-je-re-ja","a-no-qo-ta","we-da-ne-u","ku-ta-ro","ra-wi-ja-jo",
"ma-di-ru","pa-pa-ro","u-ta-jo","a-ka-ma-wo","ke-sa-do-ro","e-ke-da-mo",
"wi-da-ma-ro","ka-na-ko","ka-pa","sa-sa-ma","ku-mi-no","ko-ri-a-da-na",
"ma-ra-tu-wo","se-ri-no","ku-pa-ro","mi-ta","ki-ta-no","e-ra-wo","ku-ru-so",
"wa-na-ka","qa-si-re-u","ko-re-te"]
PY = ["pu-ro","ti-mi-to-a-ko","ti-mi-to","pi-sa","e-ko-me-no","e-ra-te-i",
"a-ke-re-wa","u-pa-ra-ki-ri-ja","ma-ro-pi","ro-u-so","ka-ra-do-ro","po-ra-pi",
"e-re-e","a-pu2-we","ri-jo","za-ma-e-wi-ja","o-ru-ma-to","po-se-da-o","di-we",
"e-ra","a-re","di-wo-nu-so","di-ri-mi-jo","ma-na-sa","pe-re-swa","ma-te-re-te-i-ja",
"po-si-da-e-ja","i-pe-me-de-ja","a-pi-qo-ro","i-je-re-u","e-u-ke-to","te-o-jo",
"e-ke-ra-wo","a-ke-ro","au-ke-i-ja-te-we","ka-e-sa-me-no","ke-ra-u-jo",
"ku-ru-me-no","o-ku-ka","ne-da-wa-ta","a-ko-so-ta","ki-e-u","a-ti-ja-wo",
"ku-pa-ro","wo-no","me-ri","ka-ko","ka-si-te-ro","ti-ri-po","to-pe-za",
"pa-ka-na","re-u-ka","ra-wa-ke-ta","wa-na-ka","e-qe-ta","te-re-ta","ko-re-te",
"po-ro-ko-re-te","da-mo-ko-ro"]
print("KN", len(KN), "PY", len(PY), "sum", len(KN)+len(PY))
# the script in r411 has KN with 'ku-pa-ro' appearing in COMMOD; check duplicate within KN
print("KN has dup?", len(KN) != len(set(KN)), [x for x in set(KN) if KN.count(x)>1])

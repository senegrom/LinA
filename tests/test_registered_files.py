"""The design, the script and the result of the registered rounds R751, R753, R761, R767, R770, R772, R773, R774, R775,
R781 and R787 are the ones that were stored: the first two in the commits 86db499, 0110dfa, 3689db6, d247173, b456aa4,
d69caaf, d15b1d5, 4422dee, eef4964, b15b81b and eeff18b, before the runs, the results after them.
(The tests of R744, R745 and R748 hold their own files.) A round may not change what it was registered with, and its
result is not made again on a later corpus."""
import difflib
import hashlib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HELD = {
    "docs/R751_WORDS_IN_BOTH_SCRIPTS_REGISTRATION.md":
        "0dc48160e9bc65001782d46c31bab544eab7611dd8370520f7bbc7f6046618d9",
    "analysis/r751_words_in_both_scripts.py":
        "fc945d04ef48fb068ddb610eae347661e8e2748b45ebd53088f99a42d7963d95",
    "reports/r751/words_in_both_scripts.json":
        "587ccf4c4f304c47b46b848474f58be07ea55a1053a5d2d5d0b1104e8e94d525",
    "analysis/r751_words_in_both_scripts_results.txt":
        "47faf802f5e227becb3d2848b061df2ae90626ee8cd89a6e3b396dfe0ea3980e",
    "docs/R753_TOTALS_WITHOUT_THE_WORD_REGISTRATION.md":
        "aedfe7f8b1dca207375354bf5574a72e8d5f276a9246653c25f44b4aa8e6a0c4",
    "analysis/r753_totals_without_the_word.py":
        "714066834ff2751bd998ded0ffdfadc10cad0635a1469dec457cd17959fce590",
    "reports/r753/totals_without_the_word.json":
        "c81953e34b6ab4987e118927d014a9ee2c59951acdc305c07224b9b05b4de5fe",
    "analysis/r753_totals_without_the_word_results.txt":
        "3182dd352c234ceba30fbee98a1625e393db24b570ea41a05abd70c591aee99e",
    "docs/R761_WORDS_AND_TOWNS_REGISTRATION.md":
        "7991cec8dc3ace8bfecc0ef888c105ef5e26c5d864bab149a938fa4fe4cae30f",
    "analysis/r761_words_and_towns.py":
        "ae27677c010e310765955def3ab60205d40a927425b4f1dd498c8c7580e76550",
    "analysis/r761_linear_b_lists.py":
        "922b976e06e49e37031d606f33358a9dcb9de6f860883ec1f22eea839c7521e1",
    "reports/r761/towns_of_crete.tsv":
        "2175d06b30434c6ea45f64adffc6abe666a304d95273e0c8107135d16c1206c9",
    "reports/r761/linear_b_lists.tsv":
        "f3f81aeb17ba809b6040106c310927145c4b4c86e679c996f0ea991773f0a9d5",
    "reports/r761/known_cases.json":
        "93241bb0c06cb44b187352f2ce93f0bf45f901e1e346d995317bbd3576f18646",
    "reports/r761/words_and_towns.json":
        "2b8c69982f0a52e6c22a2094c0cd94bd21f73b76abc1a4566940e450a90e5f03",
    "analysis/r761_words_and_towns_results.txt":
        "382ee69cd5451f8b434ae64c3acadb8ffc715aaac110c4dc816b58124f29b98b",
    "docs/R767_TWO_CONSONANTS_REGISTRATION.md":
        "f31c2b7d18eaecf6465e5b38155f267c91bd7ff68d2f9482b9c74041a4223113",
    "analysis/r767_two_consonants.py":
        "bdf135d0fd9b302832b9313041e5fe564e3bbd051a7c0e623749d57fcbef0758",
    "reports/r767/known_cases.json":
        "64e7ae92eb60dad874a20bdf068c39c69207e178b02184f2acde3841a7a0ac73",
    "reports/r767/known_cases.txt":
        "ee8ee712b370f2078f887870f568f29a364690bac874bac520876ee150fdc3b9",
    "reports/r767/living_languages.tsv":
        "0320f42c9f6cf3b7f1f1ee88720b4cceaac718701066e04714665ddaf1a40597",
    "reports/r767/two_consonants.json":
        "7ee9dffa476f906a147c92daa6d1116db5a24671a863f4d00dda04fa7b256392",
    "analysis/r767_two_consonants_results.txt":
        "dedf93f7cbc9a6a54eb65c140d69e498bde310d433da08c314764681c1a6489a",
    "docs/R770_BEGINNINGS_AND_ENDS_REGISTRATION.md":
        "539e2dd3f3420e0f48efea86bbacea08584f3065981dca7b2bfc4b17d0e11f6f",
    "analysis/r770_beginnings_and_ends.py":
        "e9764a313842f3028703c13ba9b95db51f470456b68edb13c39b4881fe9a85a0",
    "reports/r770/known_cases.json":
        "a88fd09dbbd71a405b5bc91fa9fba99ee0e69a43c2f2bf91b2f1ab24bee8a9a7",
    "reports/r770/known_cases.txt":
        "209742ebfca2f95f7d806cfc3b8b57d1055cf2f948f040dd98faee9df2202dcb",
    "reports/r770/beginnings_and_ends.json":
        "bd336246f835b642357b20c278c058384c78251198ddfe7b6e0c96dd1d7e0f6e",
    "analysis/r770_beginnings_and_ends_results.txt":
        "4174e27eb05a8fa10f78efd21258ddaa1caf50aba22617f81db0c53759f17158",
    "docs/R772_SCRIBES_AND_GOODS_REGISTRATION.md":
        "7c117d3965575e169f696a7c3045fd7f9e810c1143da52f6462d998aec701da1",
    "analysis/r772_scribes_and_goods.py":
        "8b73c89e719642b4244c5035c710ff0cdf3542dff5abfde153ed7c500e7eb59a",
    "reports/r772/hands.tsv":
        "e09baf54c64af60818cdda28be4f5bd77447eaf2203e045a53cdf00ef772a115",
    "reports/r772/known_cases.json":
        "6f21c7c0dcbbb1c13564cc41ee7ecdc5a3933cb48b83fdaeb466302eec85b616",
    "reports/r772/scribes_and_goods.json":
        "c6ee246fbbabe7b86b6c196238574ec974ffec2af7020a2da8b9383fd9b85930",
    "analysis/r772_scribes_and_goods_results.txt":
        "306d647096a5f251051a420ce3aa1b2b3fe8e300ffd1983f8acbcecf6018c945",
    "docs/R773_ROUND_WHOLES_REGISTRATION.md":
        "d31df6dae0aee2be8d97ebb5dae80a891aad0c020f999cd183dda850381b5803",
    "analysis/r773_round_wholes.py":
        "0ba4796f6b22015b347f062b1870268e6871cfefb6088be2fbc709f7a32096c9",
    "reports/r773/known_cases.json":
        "ff0110b55c0f9dc86fed7f50d547c7ae4249c154101870f1c027087a8be64faa",
    "reports/r773/round_wholes.json":
        "d0f9bab9edba6f3c411874f54c9c72186ef80b668176d8ac2b2385c03c1fe2db",
    "analysis/r773_round_wholes_results.txt":
        "957a3fe83ade1c92f67937f025abaa571cf5cf7c3e829981ffcc1f3aae1594f4",
    "docs/R774_PHAISTOS_DISK_REGISTRATION.md":
        "ecf9c411e0864bc1a99aab21d2f79db848a24fe129fcecef1ada5d997025b3bb",
    "analysis/r774_phaistos_disk.py":
        "c62fd7bd9b10d6da1d859facd64debd959e5f5a0046a47d565848399ad0de259",
    "reports/r774/disk.tsv":
        "ccc1473efd17612197562addf800a3c1cb8554543101b3c5989bcefc4a824e42",
    "reports/r774/languages.tsv":
        "e58e705509baecbedfa63383eb4777f81f0a6635a3d28b255ffac0690a6a0529",
    "reports/r774/known_cases.json":
        "f337c9dd446caf514de79b8f80cd92d8040667797f69790c4f125e8b05eb7138",
    "reports/r774/phaistos_disk.json":
        "75b3467d1d942d863ca2603da1a9ea707272e14bb8df75bf666d18867857f809",
    "analysis/r774_phaistos_disk_results.txt":
        "872cd0e375214121e38368335ad713c7f922f7c83cedfda4d708cade7ff62c85",
    "docs/R775_SOUNDS_INSIDE_REGISTRATION.md":
        "6731d73ad76ab2c5ab42e40093b75d145ac57413ddb704a505c832422c0820ed",
    "analysis/r775_sounds_inside.py":
        "5810b42428bd2124ba7d89199bd639d37c48eb6a4cd113a937b54a41053700a5",
    "reports/r775/languages.tsv":
        "7579a77b9d4d84e0cf83e429ac2468b7ba463522ae49555e7b7109010b9f5576",
    "reports/r775/known_cases.json":
        "be77109cc3ef643d55a4acf0fffd2878876d1859acdb11c06792fe5e8b427111",
    "reports/r775/test_as_registered.txt":
        "62ddbda5aa6ce7cfa85c021fe74fdbfc87be9a284cf5c8910b877eba06a18753",
    "reports/r775/sounds_inside.json":
        "1a915a2feb6acc3de62adfea0478b683b7947c4a8192008ff77d25adb8cdf995",
    "analysis/r775_sounds_inside_results.txt":
        "1e706adfefdf5cffa014c9a516c142261f9b479641c95bf749728e097f29e57c",
    "docs/R781_E_AND_I_O_AND_U_REGISTRATION.md":
        "d89a219b417b93d3be26c425aefa631d704e0f78a282d9e1d8548818b13090a8",
    "analysis/r781_e_and_i_o_and_u.py":
        "f57013b27506ad74881cf67fbb5adefdd0d0270d6f206e731294bcfd3fabb6de",
    "reports/r781/known_cases.json":
        "e49a87c8e1c817802ca6c7b8fe96c4c6dfc73f31350651c4c36e4c1b5c52aaa1",
    "reports/r781/e_and_i_o_and_u.json":
        "bd48233c85a4bb9a551fed6a73102eec1a1084615d9cd9cd1949eb6d3b943636",
    "analysis/r781_e_and_i_o_and_u_results.txt":
        "d43a41cf9431179430f0466e1cd55746bc31d1ff4b1bea6d661a057ef9bd46b1",
    "docs/R787_ENTRY_AND_LINE_REGISTRATION.md":
        "458c3f438407b1fda590b32912b3d1795a3710332f97d1a9c8e111ad8f78c73c",
    "analysis/r787_entry_and_line.py":
        "e41bc226b8f6e509e80e8bcb0c3a7b21c80e92f1f8c69dee517e3b4d412dda18",
    "tests/test_r787_entry_and_line.py":
        "60ae011c39b1c82f71de18150d3fa61fe6b0c24f5ba1b0e7ed74009a9cf1f055",
    "reports/r787/known_cases.json":
        "c280bd379f055c794d93841ad71b7d5bef188d2d5dd2888ebc4e1586b6b77808",
    "reports/r787/line_ends_to_check.tsv":
        "534420598fbfde7dd35490ef8e4e4ace8ed5c2cbc26e1cf61e845629f79e9913",
    "reports/r787/line_ends_checked.tsv":
        "3c03bffd65e1b5b37bba16e3475eff0f269c9cea2f71cd40cbbc4e96a129a9ff",
    "reports/r787/entry_and_line.json":
        "7ba26da7a585347f50b0d50e0701b547f6d2734a379fbd3ab069e64e04ee9e98",
    "analysis/r787_entry_and_line_results.txt":
        "1700eae2b4e5ed57d400fcc6b152ad80e73ed004cb95a50bfbdb91bacf2f59ed",
}


class RegisteredFiles(unittest.TestCase):
    def test_they_are_the_stored_ones(self):
        """The hash is that of the text with line ends LF, so that a checkout with other line ends passes."""
        for rel, want in HELD.items():
            with self.subTest(file=rel):
                text = (ROOT / rel).read_bytes().replace(b"\r\n", b"\n")
                self.assertEqual(hashlib.sha256(text).hexdigest(), want)

    def test_what_was_changed_in_the_test_of_r775(self):
        """It expected a run in 2026, and the run came on 1 January 2027: two lines differ from the registered file"""
        was, now = ((ROOT / f).read_text(encoding="utf-8").split("\n") for f in (
            "reports/r775/test_as_registered.txt", "tests/test_r775_sounds_inside.py"))
        gone = [x[1:].strip() for x in difflib.unified_diff(was, now, n=0, lineterm="") if x[0] == "-" and x[:3] != "---"]
        self.assertEqual(gone, ['self.assertTrue(text.startswith(NOT_RUN.split("\\n")[0] + "\\n\\nCounted from 2026-"))',
                                "self.assertEqual({f: m.sha(ROOT / f) for f in fixed}, {f: pins[f] for f in fixed})"])
        self.assertEqual(len(now) - len(was), 3)                                   # two lines of comment and one of code


if __name__ == "__main__":
    unittest.main()

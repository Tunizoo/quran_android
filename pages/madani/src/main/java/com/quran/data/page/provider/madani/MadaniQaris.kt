package com.quran.data.page.provider.madani

import com.quran.data.model.audio.Qari
import com.quran.labs.androidquran.common.audio.R

/**
 * The reciters of the app.
 *
 * The open source tree only ships three of them: the list of the published app is not in it. This
 * one was put together from public sources, and every entry was checked against the servers:
 *
 * - ids 0 to 33, their paths, urls and timing databases are those of the reciters table of
 *   quran-ios 1.4.1 (Quran/readers.plist), the last public copy of the official list. Two ids are
 *   swapped: Basfar keeps 2, which he has in the open source provider (a saved choice of reciter
 *   stays right), and As-Sudais takes 6.
 * - the others have a name in common/audio (readers.xml). Their urls are the ones the audio update
 *   service of the app names (/data/audio_updates.php) or directories of quranicaudio.com and its
 *   mirrors; their timing databases were found by name under databases/audio.
 *
 * For every gapless reciter the recording was compared with the timings (suras 1, 108, 112, 114):
 * the last ayah has to start a few seconds before the recording ends, and the end marker of the
 * database, when it has one, has to fall on the end of the recording. Where a reciter has several
 * recordings on the server (Husary broadcast, Ayyoub, Basfar, Al-Hudhaify, Al-Muaiqly, Taniji,
 * Husary muallim), this is what told which one the timings belong to.
 *
 * Left out, for want of a timing database: the gapless Muhammad Jibreel (his gapped recitation is
 * here) and Maher Al Muaiqly (Haramain).
 *
 * A gapped reciter with a gapless alternative is only listed once some of its files are on the
 * device (QariDownloadInfoManager).
 */
internal object MadaniQaris {
  private const val QURANIC_AUDIO = "https://download.quranicaudio.com/quran/"
  private const val MIRRORS = "https://mirrors.quranicaudio.com/"
  private const val EVERY_AYAH = MIRRORS + "everyayah/"

  /** One file per sura, with the timings of its ayat in the database [db]. */
  private fun gapless(id: Int, name: Int, url: String, path: String, db: String = path) =
    Qari(id, name, url = url, path = path, hasGaplessAlternative = false, db = db)

  /** One file per ayah, in [directory] of everyayah.com. */
  private fun gapped(id: Int, name: Int, directory: String, path: String, hasGaplessAlternative: Boolean) = Qari(
    id, name, url = "$EVERY_AYAH$directory/", path = path, hasGaplessAlternative = hasGaplessAlternative, db = null
  )

  val all: List<Qari> = listOf(
    gapless(
      0, R.string.qari_minshawi_murattal_gapless,
      QURANIC_AUDIO + "muhammad_siddeeq_al-minshaawee/",
      "minshawi_murattal"
    ),
    gapless(1, R.string.qari_husary_gapless, QURANIC_AUDIO + "mahmood_khaleel_al-husaree/", "husary"),
    gapped(2, R.string.qari_basfar, "Abdullah_Basfar_192kbps", "2", hasGaplessAlternative = true),
    gapless(3, R.string.qari_qatami_gapless, QURANIC_AUDIO + "nasser_bin_ali_alqatami/", "qatami"),
    gapped(4, R.string.qari_abdulbaset, "Abdul_Basit_Murattal_192kbps", "0", hasGaplessAlternative = true),
    gapped(5, R.string.qari_abdulbaset_mujawwad, "Abdul_Basit_Mujawwad_128kbps", "1", hasGaplessAlternative = true),
    gapless(
      6, R.string.qari_sudais_gapless,
      QURANIC_AUDIO + "abdurrahmaan_as-sudays/",
      "sudais", db = "sudais_murattal"
    ),
    gapped(7, R.string.qari_suadis, "Abdurrahmaan_As-Sudais_192kbps", "3", hasGaplessAlternative = true),
    gapped(8, R.string.qari_shatri, "Abu_Bakr_Ash-Shaatree_128kbps", "4", hasGaplessAlternative = true),
    gapped(9, R.string.qari_afasy, "Alafasy_128kbps", "5", hasGaplessAlternative = true),
    gapped(10, R.string.qari_saad_al_ghamdi, "Ghamadi_40kbps", "18", hasGaplessAlternative = true),
    gapped(11, R.string.qari_walk, "Ibrahim_Walk_192kbps_TEST", "19", hasGaplessAlternative = true),
    gapped(12, R.string.qari_hani_rifai, "Hani_Rifai_192kbps", "6", hasGaplessAlternative = true),
    gapped(13, R.string.qari_husary_mujawwad, "Husary_128kbps_Mujawwad", "8", hasGaplessAlternative = true),
    gapped(14, R.string.qari_hudhayfi, "Hudhaify_128kbps", "9", hasGaplessAlternative = true),
    gapped(15, R.string.qari_muaiqly, "Maher_AlMuaiqly_64kbps", "11", hasGaplessAlternative = true),
    gapped(16, R.string.qari_minshawi_mujawwad, "Minshawy_Mujawwad_192kbps", "13", hasGaplessAlternative = true),
    gapped(17, R.string.qari_tablawy, "Mohammad_al_Tablaway_128kbps", "14", hasGaplessAlternative = true),
    gapped(18, R.string.qari_ayyoub, "Muhammad_Ayyoub_128kbps", "15", hasGaplessAlternative = true),
    gapped(19, R.string.qari_jibreel, "Muhammad_Jibreel_128kbps", "16", hasGaplessAlternative = false),
    gapped(20, R.string.qari_shuraym, "Saood_ash-Shuraym_128kbps", "17", hasGaplessAlternative = true),
    gapped(21, R.string.qari_dussary, "Yasser_Ad-Dussary_128kbps", "ydussary", hasGaplessAlternative = true),
    gapless(
      22, R.string.qari_abdulbaset_gapless,
      QURANIC_AUDIO + "abdul_basit_murattal/",
      "abdulbaset_murattal", db = "abdul_basit_murattal"
    ),
    gapless(
      23, R.string.qari_abdulbaset_mujawwad_gapless,
      QURANIC_AUDIO + "abdulbaset_mujawwad/",
      "abdulbaset_mujawwad", db = "abdul_basit_mujawwad"
    ),
    gapless(24, R.string.qari_aziz_alili_gapless, QURANIC_AUDIO + "aziz_alili/", "aziz_alili"),
    gapless(25, R.string.qari_salah_budair_gapless, QURANIC_AUDIO + "salahbudair/", "salah_budair"),
    gapless(26, R.string.qari_shuraym_gapless, QURANIC_AUDIO + "sa3ood_al-shuraym/", "shuraym"),
    gapless(27, R.string.qari_yasser_dussary_gapless, QURANIC_AUDIO + "yasser_ad-dussary/", "yasser_dussary"),
    gapless(28, R.string.qari_mohammad_altablawi_gapless, QURANIC_AUDIO + "mohammad_altablawi/", "mohammad_altablawi"),
    gapless(29, R.string.qari_sahl_yaseen_gapless, QURANIC_AUDIO + "sahl_yaaseen/", "sahl_yaseen"),
    gapless(30, R.string.qari_shatri_gapless, QURANIC_AUDIO + "abu_bakr_ash-shaatree/", "shatri"),
    gapless(31, R.string.qari_ahmad_nauina_gapless, QURANIC_AUDIO + "ahmad_nauina/", "ahmad_nauina"),
    gapless(32, R.string.qari_akram_al_alaqmi, QURANIC_AUDIO + "akram_al_alaqmi/", "akram_al_alaqmi"),
    gapless(
      33, R.string.qari_ali_hajjaj_alsouasi_gapless,
      QURANIC_AUDIO + "ali_hajjaj_alsouasi/",
      "ali_hajjaj_alsouasi"
    ),
    gapless(34, R.string.qari_minshawi_mujawwad_gapless, QURANIC_AUDIO + "minshawi_mujawwad/", "minshawi_mujawwad"),
    gapless(
      35, R.string.qari_saad_al_ghamidi_gapless,
      QURANIC_AUDIO + "sa3d_al-ghaamidi/complete/",
      "saad_al_ghamidi", db = "sa3d_alghamidi"
    ),
    gapless(36, R.string.qari_bandar_baleela_gapless, QURANIC_AUDIO + "bandar_baleela/complete/", "bandar_baleela"),
    gapless(37, R.string.qari_mahmoud_ali_albana_gapless, QURANIC_AUDIO + "mahmood_ali_albana/", "mahmoud_ali_albana"),
    gapless(
      38, R.string.qari_abdulrahman_alshahat_gapless,
      QURANIC_AUDIO + "abdulrahman_al_shahat/",
      "abdulrahman_alshahat"
    ),
    gapless(39, R.string.qari_abdurrashid_sufi_gapless, QURANIC_AUDIO + "abdurrashid_sufi/", "abdurrashid_sufi"),
    gapless(40, R.string.qari_mostafa_ismaeel_gapless, QURANIC_AUDIO + "mostafa_ismaeel/", "mostafa_ismaeel"),
    gapless(
      41, R.string.qari_husary_iza3a_gapless,
      QURANIC_AUDIO + "mahmood_khaleel_al-husaree_iza3a/128kbps/",
      "husary_iza3a"
    ),
    gapless(
      42, R.string.qari_abdulaziz_zahrani_gapless,
      QURANIC_AUDIO + "abdulaziz_bin_saleh_alzahrani/",
      "abdulaziz_zahrani"
    ),
    gapped(
      43, R.string.qari_ayman_suwaid_gapped, "Ayman_Sowaid_64kbps", "ayman_suwaid_gapped",
      hasGaplessAlternative = true
    ),
    gapless(
      44, R.string.qari_afasy_gapless,
      QURANIC_AUDIO + "mishaari_raashid_al_3afaasee/",
      "afasy", db = "mishari_alafasy"
    ),
    gapless(45, R.string.qari_hani_rifai_gapless, QURANIC_AUDIO + "rifai/", "hani_rifai"),
    gapless(46, R.string.qari_ayyoub_gapless, QURANIC_AUDIO + "muhammad_ayyoob/", "ayyoub", db = "muhammad_ayyoub"),
    gapless(47, R.string.qari_mishari_walk_gapless, QURANIC_AUDIO + "mishaari_w_ibrahim_walk_si/", "mishari_walk"),
    gapless(
      48, R.string.qari_basfar_gapless,
      QURANIC_AUDIO + "abdullaah_basfar/archive/",
      "basfar", db = "abdullah_basfar"
    ),
    gapless(49, R.string.qari_walk_gapless, QURANIC_AUDIO + "ibrahim_walk/", "walk", db = "ibrahim_walk"),
    gapless(
      50, R.string.qari_afasy_cali_gapless,
      QURANIC_AUDIO + "mishaari_california/",
      "afasy_cali", db = "mishari_alafasy_cali"
    ),
    gapless(
      51, R.string.qari_ajamy_gapless,
      QURANIC_AUDIO + "ahmed_ibn_3ali_al-3ajamy/",
      "ajamy", db = "ahmed_al3ajamy"
    ),
    gapless(52, R.string.qari_ali_jaber_gapless, QURANIC_AUDIO + "ali_jaber/", "ali_jaber"),
    gapless(
      53, R.string.qari_juhany_gapless,
      QURANIC_AUDIO + "abdullaah_3awwaad_al-juhaynee/",
      "juhany", db = "abdullah_juhany"
    ),
    gapless(
      54, R.string.qari_abdulmuhsin_qasim_gapless,
      QURANIC_AUDIO + "abdul_muhsin_alqasim/",
      "abdulmuhsin_qasim", db = "abdul_muhsin_alqasim"
    ),
    gapless(55, R.string.qari_fares_abbad_gapless, QURANIC_AUDIO + "fares/reencode/", "fares_abbad"),
    gapless(56, R.string.qari_khalifa_taniji_gapless, MIRRORS + "mp3quran/khalifah_taniji/", "khalifa_taniji"),
    gapless(57, R.string.qari_abdullah_matroud_gapless, QURANIC_AUDIO + "abdullah_matroud/", "abdullah_matroud"),
    gapless(58, R.string.qari_salah_bukhatir_gapless, QURANIC_AUDIO + "salaah_bukhaatir/", "salah_bukhatir"),
    gapless(
      59, R.string.qari_hudhayfi_gapless,
      MIRRORS + "qurancomplex/ali_hudhayfi/",
      "hudhayfi", db = "ali_hudhayfi"
    ),
    gapless(
      60, R.string.qari_khaled_muhanna_gapless,
      MIRRORS + "qurancomplex/khaled_almuhanna/",
      "khaled_muhanna", db = "khaled_almuhanna"
    ),
    gapless(61, R.string.qari_husary_mujawwad_gapless, QURANIC_AUDIO + "generated/husary_mujawwad/", "husary_mujawwad"),
    gapless(62, R.string.qari_husary_muallim_gapless, QURANIC_AUDIO + "generated/husary_muallim/", "husary_muallim"),
    gapless(63, R.string.qari_ibrahim_alakhdar_gapless, QURANIC_AUDIO + "ibrahim_al_akhdar/", "ibrahim_alakhdar"),
    gapless(
      64, R.string.qari_muaiqly_gapless,
      MIRRORS + "tvquran/maher_al_mu3aiqly/",
      "muaiqly", db = "maher_al_muaiqly"
    ),
    gapless(
      65, R.string.qari_yasser_salama_hadr_gapless,
      MIRRORS + "ayahapp/yasser_salama_hadr/",
      "yasser_salama_hadr"
    ),
    gapless(
      66, R.string.qari_khalid_qahtani_gapless,
      QURANIC_AUDIO + "khaalid_al-qahtaanee/",
      "khalid_qahtani", db = "khalid_alqahtani"
    ),
    gapless(67, R.string.qari_mokhtasar_asmari_gapless, MIRRORS + "ayahapp/mokhtasar_asmari/", "mokhtasar_asmari"),
    gapless(
      68, R.string.qari_aloosi_gapless,
      MIRRORS + "mp3quran/abdulrahman_aloosi/",
      "aloosi", db = "abdulrahman_aloosi"
    ),
    gapless(
      69, R.string.qari_alzain_ahmad_gapless,
      MIRRORS + "ourquraan/alzain_mohammad_ahmad/",
      "alzain_ahmad", db = "alzain_mohammad_ahmad"
    ),
    gapless(
      70, R.string.qari_muhammad_rashad_shereef_gapless,
      MIRRORS + "mp3quran/muhammad_rashad_alshereef/",
      "muhammad_rashad_shereef"
    ),
    gapless(71, R.string.qari_wadee3_alyamani_gapless, QURANIC_AUDIO + "wadee_hammadi_al-yamani/", "wadee3_alyamani"),
    gapless(72, R.string.qari_ayman_suwaid_gapless, MIRRORS + "tvquran/ayman_suwaid/", "ayman_suwaid"),
    gapless(73, R.string.qari_hady_toure_gapless, MIRRORS + "tvquran/hady_toure/", "hady_toure"),
    gapless(74, R.string.qari_khalid_jalil_gapless, MIRRORS + "tvquran/khalid_jalil/", "khalid_jalil"),
    gapless(75, R.string.qari_nabil_rifa3i_gapless, QURANIC_AUDIO + "nabil_rifa3i/reencode/", "nabil_rifa3i"),
    gapless(76, R.string.qari_noreen_siddiq_gapless, QURANIC_AUDIO + "noreen_siddiq/reencode/", "noreen_siddiq"),
    gapless(
      77, R.string.qari_tawfeeq_as_sawaigh_gapless,
      QURANIC_AUDIO + "tawfeeq_bin_saeed-as-sawaaigh/",
      "tawfeeq_as_sawaigh"
    ),
    gapless(78, R.string.qari_alijon_qari_gapless, QURANIC_AUDIO + "alijon_qari/mp3/", "alijon_qari"),
    gapless(79, R.string.qari_badr_al_turki_gapless, QURANIC_AUDIO + "badr_al_turki/mp3/", "badr_al_turki"),
    gapless(80, R.string.qari_idrees_abkar_gapless, QURANIC_AUDIO + "idrees_abkar/mp3/", "idrees_abkar"),
    gapless(
      81, R.string.qari_luhaidan_gapless,
      MIRRORS + "qurancentral/muhammad_al_luhaidan/mp3/",
      "luhaidan", db = "muhammad_al_luhaidan"
    ),
    gapless(82, R.string.qari_raad_al_kurdi_gapless, QURANIC_AUDIO + "raad_mohammad_al_kurdi/mp3/", "raad_al_kurdi"),
    gapless(
      83, R.string.qari_ahmed_al_nufais_gapless,
      MIRRORS + "ayahapp/ahmed_nufais/mp3/",
      "ahmed_al_nufais", db = "ahmed_nufais"
    ),
    gapless(
      84, R.string.qari_abdulhadi_kanakeri_gapless,
      MIRRORS + "mp3quran/abdulhadi_kanakeri/mp3/",
      "abdulhadi_kanakeri"
    ),
    gapless(
      85, R.string.qari_peshawa_qadir_al_qurdi_gapless,
      QURANIC_AUDIO + "peshawa_qadir_al-kurdi/mp3/",
      "peshawa_qadir_al_qurdi", db = "peshawa_qadir_al-kurdi"
    ),
    gapless(86, R.string.qari_farman_shawani_gapless, QURANIC_AUDIO + "farman_shawani/mp3/", "farman_shawani"),
  )
}

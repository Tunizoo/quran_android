# Reciters

The open source tree of the app only ships three reciters; the list of the published app is not in
it (the `quran_readers_*` arrays were never committed, at any tag). The list of this fork is in
`pages/madani/.../MadaniQaris.kt` (87 reciters: 68 gapless, 19 gapped) and was put together from
public sources:

- ids 0 to 33 with their paths, urls and timing databases: the reciters table of quran-ios 1.4.1
  (`Quran/readers.plist`), the last public copy of the official list;
- the other reciters that have a name in `common/audio/src/main/res/values/readers.xml`: the urls
  named by the audio update service of the app (`/data/audio_updates.php?revision=0`), or
  directories of quranicaudio.com (`/api/qaris`) and its mirrors; the timing databases were found
  by name under `<base url>/databases/audio/`.

Two names of `readers.xml` are not in the list, because no timing database was found for them:
the gapless Muhammad Jibreel and Maher Al Muaiqly (Haramain).

## Checking the list

```
python -X utf8 tools/audio/check_reciters.py [--work <dir>] [--suras 108 112]
```

reads `MadaniQaris.kt` and, for every reciter, checks that the audio is on the server; for a
gapless reciter also that the timing database is there and belongs to that recording: the last
ayah of a sura has to start a few seconds before the recording ends, and the end of the timings
must not be after it. This is what told the recordings of one reciter apart (the server has two or
three of Husary broadcast, Ayyoub, Basfar, Al-Hudhaify, Al-Muaiqly, Taniji and Husary muallim, and
the timings only fit one of them).

Result on 2026-12-08: 85 ok, 2 to listen to, both expected: Minshawy Mujawwad repeats ayat after
the end of sura 112, and Al-Asmari adds a commentary after the last ayah.

## Adding a reciter

Add a `gapless(...)` or `gapped(...)` line with a new id (never reuse or change one: the chosen
reciter is saved by id) and a new path (the directory of the downloads on the device), and a
`qari_*` name in `readers.xml` if it has none. Then run the check.

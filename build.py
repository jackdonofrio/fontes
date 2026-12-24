#!/usr/bin/env python3
"""Build the fontes site: texts/<author>/<work>.txt -> <author>/<work>.html, plus index.html.

Text format: first line the title; paragraphs separated by blank lines;
a paragraph '§ ...' is a marginal note of the source; '‖x‖' marks where locus x begins;
'⟨x⟩' is a reference added by the editor (a verse), not in the source.
"""
import html
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).parent

LE_CLERC_IX = ("https://archive.org/details/9.Des.ErasmiOperaOmniaTIXGent",
               "Internet Archive, Ghent University Library copy")
LE_CLERC_X = ("https://archive.org/details/10.Des.ErasmiOperaOmniaTXBibliothequeCantonaleEtUniversitaireDeLausanne",
              "Internet Archive, Bibliothèque cantonale et universitaire de Lausanne copy")
LE_CLERC_VI = ("https://archive.org/details/6.Des.ErasmiOperaOmniaTVIBibliothequeCantonaleEtUniversitaireDeLausanne656P",
               "Internet Archive, Bibliothèque cantonale et universitaire de Lausanne copy")
LE_CLERC_VII = ("https://archive.org/details/7.Des.ErasmiOperaOmniaTVIIBibliothequeCantonaleEtUniversitaireDeLausanne620P",
                "Internet Archive, Bibliothèque cantonale et universitaire de Lausanne copy")
LE_CLERC_V = ("https://archive.org/details/5.Des.ErasmiOperaOmniaTVNewYorkPublicLibrary",
              "Internet Archive, New York Public Library copy")
NI_1516 = ("https://www.digitale-sammlungen.de/en/view/bsb11396183",
           "Staatsbibliothek Bamberg, digitised by the Bayerische Staatsbibliothek, "
           "urn:nbn:de:bvb:12-bsb11396183-5 (No Copyright – Non-Commercial Use Only)")
NI_FORM = ("Abbreviations expanded; spelling, punctuation and capitals as printed; "
           "long s and ligatures normalised. The 1516 setting has no paragraph breaks.")

WORKS = [
    dict(author="erasmus", name="paraclesis", title="Paraclesis",
         source="Desiderii Erasmi Roterodami <i>Opera omnia</i>, ed. Jean Le Clerc, vol. V "
                "(Leiden: Pieter van der Aa, 1704), cols. 137–144.",
         scan=LE_CLERC_V,
         form="Le Clerc prints the revised text (1519 and after), not that of 1516. Spelling as "
              "printed; long s, ligatures and accents normalised. Notes in the margin are Le Clerc’s. "
              "Numbers are Le Clerc’s columns."),
    dict(author="erasmus", name="theologia", title="Ratio verae theologiae",
         source="Desiderii Erasmi Roterodami <i>Opera omnia</i>, ed. Jean Le Clerc, vol. V "
                "(Leiden: Pieter van der Aa, 1704), cols. 73–138.",
         scan=LE_CLERC_V,
         form="Spelling and capitals as printed; long s, ligatures, accents and italic normalised. "
              "Notes in the margin are Le Clerc’s; his scripture references in the margin are left out. "
              "Numbers are Le Clerc’s columns."),
    dict(author="erasmus", name="capita", title="Capita argumentorum contra morosos quosdam ac indoctos",
         source="Desiderii Erasmi Roterodami <i>Opera omnia</i>, ed. Jean Le Clerc, vol. VI "
                "(Leiden: Pieter van der Aa, 1705), front matter.",
         scan=LE_CLERC_VI,
         form="Spelling and capitals as printed; long s, ligatures and accents normalised. "
              "The leaves are unnumbered: numbers are the pages of the scan linked here."),
    dict(author="erasmus", name="methodus", title="Methodus",
         source="<i>Novum instrumentum omne</i> (Basel: Johann Froben, 1516), sigs. bbb1r–bbb5v.",
         scan=NI_1516, form=NI_FORM),
    dict(author="erasmus", name="apologia", title="Apologia",
         source="<i>Novum instrumentum omne</i> (Basel: Johann Froben, 1516), sigs. bbb5v–bbb8v.",
         scan=NI_1516,
         form=NI_FORM + " Signatures in brackets are not printed on the leaf."),
    dict(author="erasmus", name="principio", title="Apologia de ‘In principio erat sermo’",
         source="Desiderii Erasmi Roterodami <i>Opera omnia</i>, ed. Jean Le Clerc, vol. IX "
                "(Leiden: Pieter van der Aa, 1706), cols. 111–122.",
         scan=LE_CLERC_IX,
         form="Spelling and capitals as printed; long s, ligatures and accents normalised. "
              "Numbers are Le Clerc’s columns."),
    dict(author="erasmus", name="latomus", title="Apologia in dialogum Jacobi Latomi",
         source="Desiderii Erasmi Roterodami <i>Opera omnia</i>, ed. Jean Le Clerc, vol. IX "
                "(Leiden: Pieter van der Aa, 1706), cols. 79–106.",
         scan=LE_CLERC_IX,
         form="Erasmus’s answer (1519) to Latomus’s dialogue on the three languages and the study of theology. "
              "Every column read whole on the scan, then checked word by word against an OCR. Spelling and capitals "
              "as printed; et for &, ae and oe for æ and œ (in the italic, where æ can hardly be told from a, as the "
              "grammar wants), long s and accents normalised; italic dropped; Greek as printed, ligatures resolved. "
              "Erasmus’s paragraph numbers as printed. Numbers in the margin are Le Clerc’s columns."),
    dict(author="erasmus", name="sutor", title="Apologia adversus debacchationes Petri Sutoris",
         source="Desiderii Erasmi Roterodami <i>Opera omnia</i>, ed. Jean Le Clerc, vol. IX "
                "(Leiden: Pieter van der Aa, 1706), cols. 737–812.",
         scan=LE_CLERC_IX,
         form="With the dedication to Jean de Selve (one measure across cols. 737–738) and the Appendix answering "
              "Sutor’s Antapologia; the Appendix on Clichtove printed after it is left out. Every column read whole "
              "on the scan, then checked word by word against an OCR. Spelling and capitals as printed; et for &, ae "
              "and oe for æ and œ (in the italic, as the grammar wants), long s and accents normalised; italic and "
              "quotation marks dropped; Greek as printed, ligatures resolved. The Ghent scan is damaged at the head "
              "of cols. 804 and 806: the lost words there are supplied from Froben’s editions (Basel, 1525: "
              "Bayerische Staatsbibliothek, bsb10179170, for col. 804; Basel, 1526: Université de Liège, DONum "
              "2268.1/13303, for col. 806), in Le Clerc’s spelling. Numbers are Le Clerc’s columns."),
    dict(author="erasmus", name="titelmans", title="Responsio ad collationes cuiusdam iuvenis gerontodidascali",
         source="Desiderii Erasmi Roterodami <i>Opera omnia</i>, ed. Jean Le Clerc, vol. IX "
                "(Leiden: Pieter van der Aa, 1706), cols. 965–1016.",
         scan=LE_CLERC_IX,
         form="Erasmus’s answer to Frans Titelmans’s Collationes quinque super epistolam ad Romanos (1529), "
              "with his preface to the reader. Every column read whole on the scan, then checked word by word against "
              "an OCR. Spelling and capitals as printed; et for &, ae and oe for æ and œ (in the italic, where æ can "
              "hardly be told from a, as the grammar wants), long s and accents normalised; italic dropped; Greek as "
              "printed, ligatures resolved. The lemmas Erasmus answers, set apart in italic, are headings here. In col. "
              "967 the preface ends half-way down and the Responsio begins below its title: the lower half of col. 967 "
              "stands with col. 968. Numbers are Le Clerc’s columns."),
    dict(author="erasmus", name="matthaeum-carolus", title="Paraphrasis in Matthaeum: dedication to Charles V",
         source="Desiderii Erasmi Roterodami <i>Opera omnia</i>, ed. Jean Le Clerc, vol. VII "
                "(Leiden: Pieter van der Aa, 1706), front matter.",
         scan=LE_CLERC_VII,
         form="The letter of 13 January 1522 (Allen, Ep. 1255). Read whole on the scan, then checked against an OCR. "
              "Spelling and capitals as printed; et for &, ae for æ, long s and accents normalised; italic dropped. "
              "Le Clerc’s footnotes of variants are left out. The leaves are unnumbered: numbers are the pages of "
              "the scan linked here."),
    dict(author="erasmus", name="matthaeum-lector", title="Paraphrasis in Matthaeum: Pio lectori",
         source="Desiderii Erasmi Roterodami <i>Opera omnia</i>, ed. Jean Le Clerc, vol. VII "
                "(Leiden: Pieter van der Aa, 1706), front matter.",
         scan=LE_CLERC_VII,
         form="Read whole on the scan, then checked against an OCR. Spelling and capitals as printed; et for &, ae "
              "and oe for æ and œ (in the italic, where æ can hardly be told from a, as the grammar wants), long s "
              "and accents normalised; italic dropped. Le Clerc’s footnotes of variants are left out. The leaves are "
              "unnumbered: numbers are the pages of the scan linked here."),
    dict(author="erasmus", name="matthaeum", title="Paraphrasis in Matthaeum",
         source="Desiderii Erasmi Roterodami <i>Opera omnia</i>, ed. Jean Le Clerc, vol. VII "
                "(Leiden: Pieter van der Aa, 1706), cols. 1–146.",
         scan=LE_CLERC_VII,
         form="The whole Paraphrase (first printed 1522). Every column read on the scan, then checked against an OCR. "
              "Spelling and capitals as printed, a few broken letters restored; et for &, ae and oe for æ and œ (in the "
              "italic, where æ can hardly be told from a, as the grammar wants), long s and accents normalised. Italic "
              "is kept for quoted words. The small numbers are the verses, as Le Clerc sets them (4:3 and 17:7 are not "
              "marked in his text). The Vulgate in his margins, his couplets under the chapter headings and his "
              "footnotes of variants are left out. The other numbers are his columns."),
    dict(author="erasmus", name="hyperaspistes1", title="Hyperaspistes diatribae adversus Servum arbitrium Martini Lutheri, liber I",
         source="Desiderii Erasmi Roterodami <i>Opera omnia</i>, ed. Jean Le Clerc, vol. X "
                "(Leiden: Pieter van der Aa, 1706), cols. 1249–1336.",
         scan=LE_CLERC_X,
         form="The first book (1526) of Erasmus’s answer to Luther’s De servo arbitrio, with his preface to the reader. "
              "The preface to the second book stands at the end, where Le Clerc prints it. Every column read on the "
              "scan, then checked word by word against an OCR. Spelling and capitals as printed; et for &, ae and oe "
              "for æ and œ (in the italic, where æ can hardly be told from a, as the grammar wants), long s and "
              "accents normalised; Greek as printed, ligatures resolved. Italic is kept for quoted words, mostly "
              "Luther’s, and dropped on names standing alone; a passage marked with commas at the head of each line is "
              "set in quotation marks. The numbers in the margin, mostly the chapters of Luther’s book, are as "
              "printed, with their gaps and repetitions. The scan is heavily inked: imitaris (col. 1258) and felicibus (col. 1274) are "
              "uncertain. In col. 1300 Ad Rom. II. is printed for Rom. 1. Numbers are Le Clerc’s columns."),
    dict(author="erasmus", name="arbitrio", title="De libero arbitrio διατριβὴ sive collatio",
         source="Desiderii Erasmi Roterodami <i>Opera omnia</i>, ed. Jean Le Clerc, vol. IX "
                "(Leiden: Pieter van der Aa, 1706), cols. 1215–1248.",
         scan=LE_CLERC_IX,
         form="Every column read whole on the scan, then checked word by word against an OCR. Spelling as printed; "
              "et for &, ae and oe for æ and œ, long s and accents normalised; italic dropped; Greek as printed. "
              "The scripture references in the margin are Le Clerc’s, kept as printed where they are wrong "
              "(col. 1228 Joan. V. for John 1:12; col. 1231 Rom. VI. for Rom. 9:16; col. 1239 Joan. XIII. and "
              "Matth. XV. for John 15:15 and Matt. 25:34). In col. 1220 the numeral of Esaiae XLV. is broken, and "
              "in col. 1229 the scan cuts the margin (1 Corinth. XIII., 1 Tim. IV.): these are read as far as "
              "they stand. Numbers are Le Clerc’s columns."),
]
LE_CLERC_VI_NT = "Desiderii Erasmi Roterodami <i>Opera omnia</i>, ed. Jean Le Clerc, vol. VI (Leiden: Pieter van der Aa, 1705), "
ANNOT_FORM = ("Le Clerc’s italic kept; the lemmas are set in bold, which Le Clerc does not print. Spelling as printed; "
              "long s, ligatures and accents normalised. Initials whited out in the Lausanne scan are read from a second "
              "copy (Internet Archive, bub_gb_m-H70E1ssHAC). Numbers are chapter and verse, by the Vulgate; each note keeps "
              "Le Clerc’s number.")
CORRECTED = {
    "romanos": "Le Clerc’s misprints corrected: 1:4 retragabor → refragabor, as Froben 1527; 1:4 Spititu → Spiritu and "
               "rusurrectio → resurrectio, as Froben 1535; and, as Froben 1535: 9:20 Tu qui es → Tu quis es; 13:14 numerorum "
               "colorum → numerum colorum; 14:14 δι’ αὐτοῦ → αὑτοῦ, where Erasmus says alpha adspirato, and in Chrysostom’s gloss; "
               "15:8 in illis quoddam → in illis jus quoddam; 15:14 Homer’s καὶ αὐτοὶ ὀτρύνεις → αὐτὸν; 15:27 αὐτῶν → αὑτῶν "
               "(alpha adspirato); 15:29 duntaxat, Noster → duntaxat. Noster; 16:2 vertit poterat → verti poterat. Letters broken "
               "in the type are read from the sense.",
    "corinthios1": "Le Clerc’s misprints corrected: 7:5 confessionem → concessionem, as Froben 1535; 7:39 ejusdem videm "
                   "potestatis → videtur, as Froben 1527; 15:22 (Rufinus) posquam → postquam, as Froben 1535; 16:15 pimitias → "
                   "primitias. Le Clerc’s own footnote on 15:44 (Legendum verior) is left out: Froben 1527 prints suspectior. "
                   "The initial of 1:1 (Vocatus), whited out in the scan, is supplied from the sense.",
    "ephesios": "Le Clerc’s misprint corrected: 5:4 Nunquam lateris → laeteris, as Froben 1535.",
    "galatas": "Le Clerc’s misprints corrected: 1 nulllum → nullum (p. 470); the note number 19 → 10 (Nihil contulerunt); "
               "6:1 farcite → sarcite, as Froben 1535.",
    "philippenses": "Le Clerc’s misprint corrected: 1:23 mutanique → mutantque, as Froben 1535. 3:8 omnia, under a blot "
                    "in the scan, is read from the sense.",
    "colossenses": "Le Clerc’s misprint corrected: 4:16 hebemus → habemus.",
    "thessalonicenses1": "Le Clerc’s misprint corrected: 5:3 the note number of Et securitas, printed “:”, → 3. "
                         "Letters broken in the type are read from the sense.",
    "thessalonicenses2": "Le Clerc’s misprint corrected: 1:6 pronatur → ponatur, as Froben 1535.",
    "timotheum1": "Le Clerc’s misprint corrected: 3:2 Glericos → Clericos, as Froben 1527.",
    "timotheum2": "Le Clerc’s misprints corrected: 1:7 potentia → potentiae, as Froben 1527; 3:2 logunt → legunt, as Froben 1535 and 1527; 4:21 a full stop supplied after Constantiensi, as Froben 1527.",
    "titum": "Le Clerc’s misprint corrected: 1:14 ἀνέκγλητον → ἀνέγκλητον. The ink-blotted lines of 3:9–16 are read "
             "from the sense and from Froben 1535. The initials of 1:1 (Apostolus), 2:1 (Sobrios) and 3:1 (Dicto), "
             "printed as woodcuts that the scan shows faint or white, are read from a fuller render and the sense.",
    "apocalypsin": "Le Clerc’s misprint corrected: 9:2 the Hebrew root אָבַר → אָבַד. The chapter initials, woodcuts, "
                   "are read from renders of the scan.",
    "hebraeos": "The initials of the Argumentum (Nulla) and of 1:1 note 1 (Multifariam), whited out in the scan, are "
                "supplied from the sense. Le Clerc’s own footnote on 13:5 is left out.",
    "iacobi": "Le Clerc’s misprints corrected: 1:17 danatio → donatio (Froben 1535); 3:11 dura → durae (1535 dure); "
              "4:5 Quid → Qui (Froben 1527); 5:11 πολύσπλαγχος → πολύσπλαγχνος.",
}
for name, title, cols in [
        ("romanos", "Annotationes in Epistolam ad Romanos", "547–656"),
        ("corinthios1", "Annotationes in Epistolam ad Corinthios I", "657–748"),
        ("galatas", "Annotationes in Epistolam ad Galatas", "799–828"),
        ("ephesios", "Annotationes in Epistolam ad Ephesios", "829–860"),
        ("philippenses", "Annotationes in Epistolam ad Philippenses", "861–880"),
        ("colossenses", "Annotationes in Epistolam ad Colossenses", "881–898"),
        ("thessalonicenses1", "Annotationes in Epistolam ad Thessalonicenses I", "899–912"),
        ("thessalonicenses2", "Annotationes in Epistolam ad Thessalonicenses II", "913–922"),
        ("timotheum1", "Annotationes in Epistolam ad Timotheum I", "923–948"),
        ("timotheum2", "Annotationes in Epistolam ad Timotheum II", "949–962"),
        ("titum", "Annotationes in Epistolam ad Titum", "963–974"),
        ("hebraeos", "Annotationes in Epistolam ad Hebraeos", "981–1024"),
        ("iacobi", "Annotationes in Epistolam Jacobi", "1025–1038"),
        ("petri1", "Annotationes in Epistolam Petri I", "1039–1057"),
        ("petri2", "Annotationes in Epistolam Petri II", "1057–1068"),
        ("ioannis1", "Annotationes in Epistolam Joannis I", "1069–1083"),
        ("ioannis2", "Annotationes in Epistolam Joannis II", "1083–1085"),
        ("ioannis3", "Annotationes in Epistolam Joannis III", "1085–1087"),
        ("iudae", "Annotationes in Epistolam Judae", "1087–1092"),
        ("apocalypsin", "Annotationes in Apocalypsim Joannis", "1093–1126")]:
    WORKS.append(dict(author="erasmus", name="annot-" + name, title=title,
                      group="Annotationes in Novum Testamentum",
                      source=LE_CLERC_VI_NT + f"cols. {cols}.", scan=LE_CLERC_VI,
                      form=ANNOT_FORM + (" " + CORRECTED[name] if name in CORRECTED else "")))

MAYR_SCANS = [("https://www.digitale-sammlungen.de/en/view/bsb11297152",
               "1615: Bayerische Staatsbibliothek, bsb11297152 (No Copyright – Non-Commercial Use Only)"),
              ("https://books.google.com/books?id=YgrzzhQA_EMC",
               "1829: Google Books, KU Leuven copy")]
for i, roman in []:   # Mayr's Greek is off the site for now; was enumerate(["I", "II", "III", "IV"], 1)
    WORKS.append(dict(author="kempis", name=f"graece{i}", lang="grc",
                      title=f"De imitatione Christi {roman}, Graece",
                      source="Thomas à Kempis, <i>De imitatione Christi</i>, Georg Mayr’s Greek translation "
                             "(Augsburg, 1615), collated in full with the Paris edition (Delalain, 1829).",
                      scan=MAYR_SCANS,
                      form="The text of 1615; where 1615 is faulty or unidiomatic, the reading of 1829 is taken. "
                           "Where both are faulty, the printed form is kept. "
                           "Accents and breathings as printed; ligatures resolved. Numbers are book, chapter and section."))

OCR_ASD = ("Read from the scan by OCR, aligned word by word with the Amsterdam edition (ASD), which served only to find "
           "the OCR’s misreadings; every difference from it was settled on the scan, and Le Clerc’s readings and "
           "spelling stand. ")
WORKS += [
    dict(author="erasmus", name="enchiridion", title="Enchiridion militis Christiani",
         source="Desiderii Erasmi Roterodami <i>Opera omnia</i>, ed. Jean Le Clerc, vol. V "
                "(Leiden: Pieter van der Aa, 1704), cols. 1–66.",
         scan=LE_CLERC_V,
         form="Every column read whole on the scan, then checked against two OCRs. Spelling as printed; et for &, "
              "ae and oe for æ and œ, long s normalised; italic dropped. Le Clerc’s index of chapters is left out. "
              "Notes and scripture references in the margin are Le Clerc’s. "
              "Numbers are Le Clerc’s columns."),
]
LE_CLERC_I = ("https://archive.org/details/1.DesideriiErasmiRoterodamiOperaOmniaVolumen1",
              "Internet Archive")
WORKS += [
    dict(author="erasmus", name="gallus", title="Somnium sive Gallus", parallel="lucian/gallus",
         parallel_label="Lucian’s Greek",
         source="Desiderii Erasmi Roterodami <i>Opera omnia</i>, ed. Jean Le Clerc, vol. I "
                "(Leiden: Pieter van der Aa, 1703), cols. 243–256: Erasmus’s Latin translation of Lucian, "
                "with his dedication to Christopher Urswick.",
         scan=LE_CLERC_I,
         form=OCR_ASD.replace("Le Clerc’s readings", "Le Clerc’s readings (he follows a later printing than the "
              "ASD’s 1506)") + "The dedication was read whole on the scan. Each speech set as its own paragraph with "
              "the speaker in bold, the names made uniform (MICYL., GAL., SIMON.); the verses quoted set as lines. Long s, ligatures and accents "
              "normalised. The numbers are the sections of Harmon’s Greek, so the two can be read together; "
              "only the dedication keeps Le Clerc’s column (243)."),
    dict(author="lucian", name="gallus", title="Ὄνειρος ἢ Ἀλεκτρυών", lang="grc", parallel="erasmus/gallus",
         parallel_label="Erasmus’s Latin",
         source="Lucian, ed. A. M. Harmon, vol. II, Loeb Classical Library (London: Heinemann; New York: "
                "Macmillan, 1915), via the Perseus Digital Library’s text (tlg0062.tlg019), "
                "<a href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>.",
         scan=[("https://scaife.perseus.org/reader/urn:cts:greekLit:tlg0062.tlg019.perseus-grc1/",
                "Perseus (Scaife viewer)"),
               ("https://archive.org/details/in.ernet.dli.2015.103652", "Harmon’s volume: Internet Archive")],
         form="Harmon’s Greek; his notes and the English are left out. A paragraph a speech, the speaker in bold; "
              "Perseus’s punctuation kept. Numbers are Harmon’s sections."),
]

# Erasmus's Latin of eighteen of Lucian's short dialogues (Le Clerc I, cols. 311-321), Jacobitz's Greek beside
DIALOGI = [  # name, Latin title, cols., Greek title, Perseus work, dialogue, Lucian's title, Jacobitz pp.
    ("cnemon", "Cnemonis ac Damippi", "311", "Κνήμων καὶ Δάμνιππος", "tlg066", 8, "Dialogi mortuorum 8", "146–147"),
    ("zenophantes", "Zenophantae et Callidemidae", "312–313", "Ζηνόφαντος καὶ Καλλιδημίδης", "tlg066", 7, "Dialogi mortuorum 7", "145–146"),
    ("tantalus", "Menippi et Tantali", "313", "Μένιππος καὶ Τάνταλος", "tlg066", 17, "Dialogi mortuorum 17", "168–169"),
    ("menippus-mercurius", "Menippi ac Mercurii", "313", "Μένιππος καὶ Ἑρμῆς", "tlg066", 18, "Dialogi mortuorum 18", "169–170"),
    ("trophonius", "Menippi, Amphilochi, Trophonii disceptatio", "313–314", "Μένιππος, Ἀμφίλοχος καὶ Τροφώνιος", "tlg066", 3, "Dialogi mortuorum 3", "139–140"),
    ("charon", "Charontis ac Menippi", "314", "Χάρων, Ἑρμῆς, καὶ Μένιππος", "tlg066", 22, "Dialogi mortuorum 22", "176–177"),
    ("crates", "Cratetis ac Diogenis", "314–315", "Κράτης καὶ Διογένης", "tlg066", 11, "Dialogi mortuorum 11", "154–156"),
    ("nireus", "Nirei ac Thersitae", "315", "Νιρεὺς καὶ Θερσίτης καὶ Μένιππος", "tlg066", 25, "Dialogi mortuorum 25", "180–181"),
    ("mausolus", "Diogenis ac Mausoli", "315–316", "Διογένης καὶ Μαύσωλος", "tlg066", 24, "Dialogi mortuorum 24", "179–180"),
    ("simylus", "Simyli ac Polystrati", "316–317", "Σιμύλος καὶ Πολύστρατος", "tlg066", 9, "Dialogi mortuorum 9", "147–149"),
    ("venus-cupido", "Veneris et Cupidinis (I)", "317", "Ἀφροδίτης καὶ Ἔρωτος (19)", "tlg068", 19, "Dialogi deorum 19", "98–100"),
    ("mars-mercurius", "Martis ac Mercurii", "317–318", "Ἄρεος καὶ Ἑρμοῦ", "tlg068", 21, "Dialogi deorum 21", "108–109"),
    ("maia", "Mercurii et Majae", "318", "Ἑρμοῦ καὶ Μαίας", "tlg068", 24, "Dialogi deorum 24", "112–113"),
    ("venus-cupido-rhea", "Veneris et Cupidinis (II)", "318–319", "Ἀφροδίτης καὶ Ἔρωτος (12)", "tlg068", 12, "Dialogi deorum 12", "90–91"),
    ("doris-galatea", "Doridis et Galateae", "319–320", "Δωρίδος καὶ Γαλατείας", "tlg067", 1, "Dialogi marini 1", "116–118"),
    ("alexander", "Diogenis et Alexandri", "320–321", "Διογένης καὶ Ἀλέξανδρος", "tlg066", 13, "Dialogi mortuorum 13", "160–162"),
    ("chiron", "Menippi et Chironis", "321", "Μένιππος καὶ Χείρων", "tlg066", 26, "Dialogi mortuorum 26", "181–182"),
    ("cerberus", "Menippi et Cerberi", "321", "Μένιππος καὶ Κέρβερος", "tlg066", 21, "Dialogi mortuorum 21", "175–176"),
]
LE_CLERC_I_SRC = "Desiderii Erasmi Roterodami <i>Opera omnia</i>, ed. Jean Le Clerc, vol. I (Leiden: Pieter van der Aa, 1703), "
DIALOGI_FORM = ("Every column read whole on the scan, then checked against the Internet Archive’s OCR of the same scan. "
                "Spelling as printed (j, ô, Danaë, omneis kept); et for &, ae and oe for æ and œ, long s normalised; "
                "italic dropped. Each speech set as its own paragraph with the speaker in bold, as Le Clerc abbreviates "
                "the name; the verses quoted set as lines. ")
DIALOGI_FIXED = {"nireus": "Le Clerc’s misprint quiden corrected to quidem (col. 315). ",
                 "doris-galatea": "videmini (col. 319), where the type has failed in the scan, read from what is left of it. ",
                 "alexander": "desinas (col. 320), faint in the scan, read from what is left of it. "}
WORKS += [
    dict(author="erasmus", name="dialogi-buslidianus", title="Epistola ad Hieronymum Buslidianum",
         group="Luciani dialogi",
         source=LE_CLERC_I_SRC + "col. 311: Erasmus’s letter (Bologna, 1506) dedicating his Latin of eighteen of "
                "Lucian’s dialogues to Hieronymus Busleyden.",
         scan=LE_CLERC_I,
         form="Read whole on the scan, then checked against the Internet Archive’s OCR of the same scan. Spelling as "
              "printed; et for &, ae and oe for æ and œ, long s normalised. The number is Le Clerc’s column."),
]
for _n, _la, _cols, _gr, _w, _d, _ref, _pp in DIALOGI:
    WORKS += [
        dict(author="erasmus", name=f"dialogi-{_n}", title=_la, group="Luciani dialogi",
             parallel=f"lucian/dialogi-{_n}", parallel_label="Lucian’s Greek",
             source=LE_CLERC_I_SRC + f"cols. {_cols}: Erasmus’s Latin of Lucian, <i>{_ref}</i>.",
             scan=LE_CLERC_I,
             form=DIALOGI_FORM + DIALOGI_FIXED.get(_n, "") + "The numbers are the sections of Jacobitz’s Greek, so the "
                  "two can be read together."),
        dict(author="lucian", name=f"dialogi-{_n}", title=_gr, lang="grc", group="Dialogi mortuorum, deorum, marini",
             parallel=f"erasmus/dialogi-{_n}", parallel_label="Erasmus’s Latin",
             source=f"<i>Luciani Samosatensis opera</i>, ed. Karl Jacobitz, vol. I (Leipzig: Teubner, 1909), pp. {_pp}: "
                    f"<i>{_ref}</i>; via the Perseus Digital Library’s text ({_w}), "
                    "<a href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>.",
             scan=[(f"https://scaife.perseus.org/reader/urn:cts:greekLit:tlg0062.{_w}.perseus-grc2:{_d}/",
                    "Perseus (Scaife viewer)"),
                   ("https://archive.org/details/operaexrecogniti01luciuoft", "Jacobitz’s volume: Internet Archive")],
             form="Perseus’s transcription of Jacobitz as it stands, not yet read against his page. A paragraph a speech, "
                  "the speaker in bold; Perseus’s punctuation kept. Numbers are the sections."),
    ]

LE_CLERC_I_FORM = ("Read whole on the scan, then checked against the Internet Archive’s OCR of the same scan. Spelling as "
                   "printed; et for &, ae and oe for æ and œ, long s normalised; italic dropped; the verses quoted set as lines. ")
HARMON_I = [("https://archive.org/details/lucianha01luciuoft", "Harmon’s volume: Internet Archive")]
WORKS += [
    dict(author="erasmus", name="hercules", title="Hercules Gallicus", parallel="lucian/hercules",
         parallel_label="Lucian’s Greek",
         source=LE_CLERC_I_SRC + "cols. 321–323: Erasmus’s Latin of Lucian’s <i>Heracles</i>, titled by him "
                "<i>Praefatio, seu Hercules Gallicus</i>.",
         scan=LE_CLERC_I,
         form=LE_CLERC_I_FORM + "Le Clerc’s misprint pharctram corrected to pharetram (col. 323); metam read as me tam "
              "(col. 322). The numbers are the sections of Harmon’s Greek, so the two can be read together."),
    dict(author="erasmus", name="eunuchus", title="Eunuchus sive Pamphilus", parallel="lucian/eunuchus",
         parallel_label="Lucian’s Greek",
         source=LE_CLERC_I_SRC + "cols. 323–325: Erasmus’s Latin of Lucian’s <i>Eunuchus</i>.",
         scan=LE_CLERC_I,
         form=LE_CLERC_I_FORM + "Each speech set as its own paragraph with the speaker in bold, as Le Clerc abbreviates "
              "the name; the first speech has none in Le Clerc. Le Clerc’s misprint referrebat corrected to referebat "
              "(col. 324). The numbers are the sections of Jacobitz’s Greek, so the two can be read together."),
    dict(author="lucian", name="hercules", title="Ἡρακλῆς", lang="grc", parallel="erasmus/hercules",
         parallel_label="Erasmus’s Latin",
         source="Lucian, ed. A. M. Harmon, vol. I, Loeb Classical Library (London: Heinemann; New York: Macmillan, "
                "1913), pp. 62–70, via the Perseus Digital Library’s text (tlg0062.tlg004), "
                "<a href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>.",
         scan=[("https://scaife.perseus.org/reader/urn:cts:greekLit:tlg0062.tlg004.perseus-grc2/",
                "Perseus (Scaife viewer)")] + HARMON_I,
         form="Harmon’s Greek; his notes and the English are left out. Perseus’s typing read through on Harmon’s page, "
              "and his capitals restored at the opening and at his paragraphs. The quoted verse set as a line. "
              "Numbers are Harmon’s sections."),
    dict(author="lucian", name="eunuchus", title="Εὐνοῦχος", lang="grc", parallel="erasmus/eunuchus",
         parallel_label="Erasmus’s Latin",
         source="<i>Luciani Samosatensis opera</i>, ed. Karl Jacobitz, vol. II (Leipzig: Teubner, 1887), pp. 182–187.",
         scan=("https://archive.org/details/operaadoptimoru00jacogoog",
               "Internet Archive, New York Public Library copy"),
         form="Read word for word on Jacobitz’s page, with the Perseus Digital Library’s transcription of Harmon’s "
              "Loeb text (tlg0062.tlg047) as the base: every word and stop where the two differ set as Jacobitz "
              "prints it, and checked against the Internet Archive’s OCR of his page. A paragraph a speech, the speaker "
              "in bold; Jacobitz’s section numbers."),
    dict(author="lucian", name="musca", title="Μυίας ἐγκώμιον", lang="grc",
         source="Lucian, ed. A. M. Harmon, vol. I, Loeb Classical Library (London: Heinemann; New York: Macmillan, "
                "1913), pp. 82–94, via the Perseus Digital Library’s text (tlg0062.tlg006), "
                "<a href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>.",
         scan=[("https://scaife.perseus.org/reader/urn:cts:greekLit:tlg0062.tlg006.perseus-grc2/",
                "Perseus (Scaife viewer)")] + HARMON_I,
         form="Harmon’s Greek; his notes and the English are left out. Perseus’s typing read through on Harmon’s page, "
              "and his capitals restored at the opening and at his paragraphs. One misprint of Harmon’s corrected: "
              "σμικροτάτον → σμικρότατον (§1, as Jacobitz). The quoted verses set as lines. Numbers are Harmon’s sections."),
]
LE_CLERC_I_GOOGLE = ("https://archive.org/details/bub_gb_bmW2I7wppo4C",
                     "a second copy of vol. I: Internet Archive (Google Books)")
WORKS += [
    dict(author="erasmus", name="ciceronianus", title="Ciceronianus, sive de optimo dicendi genere",
         source=LE_CLERC_I_SRC + "cols. 973–1026, with the letter to Johann von Vlatten on the unnumbered leaf before them.",
         scan=[LE_CLERC_I, LE_CLERC_I_GOOGLE],
         form="Every column read whole on the scan, then checked word by word against the Internet Archive’s OCR. "
              "Seven leaves of the first copy are folded in the scan (cols. 981–986, 993–994, 997–998, 1005–1006, "
              "1021–1022, 1025–1026): their tops and feet are read in the second copy, which is low in resolution, "
              "and cols. 1025–1026 wholly so; there the accents of some Greek (col. 1005, ψυχῆς νοσούσης ἐστὶν ἰατρὸς "
              "λόγος; col. 1026, τὸν λόγον) could not be confirmed. Blotched lines of the first copy are read in the "
              "second. Spelling as printed (j kept; pluchrius col. 982, Ab haec formula col. 1001, Maerulam cols. "
              "1009–1010, dissimulsis col. 1020 kept); et for &, ae and oe for æ and œ, long s and accents normalised; "
              "italic dropped; Greek as printed. Le Clerc’s notes kept as notes. Speakers in bold, as Le Clerc "
              "abbreviates them; where he prints a speaker twice or leaves one out (cols. 974, 1006, 1007, 1023), as "
              "printed. The verses quoted set as lines. Numbers are Le Clerc’s columns."),
    dict(author="erasmus", name="civilitate", title="De civilitate morum puerilium",
         source=LE_CLERC_I_SRC + "cols. 1033–1044.",
         scan=[LE_CLERC_I, LE_CLERC_I_GOOGLE],
         form="Every column read on the scan, then checked word by word against OCRs of both copies. Three leaves of "
              "the first copy are folded in the scan: cols. 1033–1034, 1037–1038 and 1041–1042 are read in the second, "
              "which is low in resolution. Spelling as printed (j kept; cos for eos col. 1035, capus and inclegans col. 1039, "
              "cricumactis col. 1040 kept); et for &, ae and oe for æ and œ, long s and accents normalised; italic dropped; "
              "Greek as printed. Le Clerc’s margin notes kept as notes. Numbers are Le Clerc’s columns."),
    dict(author="erasmus", name="elegantiae", title="Epitome in Elegantias Laurentii Vallae",
         source=LE_CLERC_I_SRC + "cols. 1069–1126, with the letter to the reader on the unnumbered leaf before them.",
         scan=[LE_CLERC_I, LE_CLERC_I_GOOGLE],
         form="Every column read on the scan, then checked word by word against OCRs of both copies; the margin references "
              "gone over again by themselves. Two leaves of the first copy are folded in the scan: cols. 1077–1078 and "
              "1097–1098 are read in the second, which is low in resolution. Le Clerc prints the column numbers 1105 and "
              "1106 twice; the second pair is 1105b and 1106b here. Spelling and italic as printed; et for &, ae and oe for æ "
              "and œ, long s and accents normalised. In the italic æ, œ and a are hard to tell apart, and are settled "
              "by the grammar. The margin references are to the books and chapters of Valla’s Elegantiae (In "
              "Rauden.: his notes on Antonio da Rho), as printed; some numerals are blotted, and uncertain at Censor "
              "and Certum est (col. 1078), Histrio (col. 1093), Liberi (col. 1098), Offendo (col. 1105), Provocare (col. 1109) and "
              "Turba (col. 1122). Le Clerc’s footnotes are set as notes at their word; the double strokes in the margin are "
              "left out. Numbers are Le Clerc’s columns."),
]

COLLOQUIA = [["Salutandi Formulae","Courtesy in Saluting"],["Percontandi Forma in Primo Congressu","A Form of Asking Questions at the First Meeting"],["Domestica Confabulatio","Family Discourse"],["Mandandi et Pollicendi Formulae","Of Commanding and Promising"],["Votum Temere Susceptum","Of Rash Vows"],["De Sacerdotiis Captandis","Of Benefice-hunters"],["Militaria","Of a Soldier's Life"],["Herilia","The Commands of a Master"],["Monitoria Paedagogica","The School-master's Admonitions"],["Lusus Pueriles","Of Various Plays"],["Confabulatio Pia","The Child's Piety"],["Venatio","The Art of Hunting"],["Euntes in Ludum Literarium","Scholastic Studies"],["Convivium Profanum","The Profane Feast"],["Convivium Religiosum","The Religious Treat"],["Apotheosis Capnionis. de Incomparabili Heroe Ioanne Reuchlino in Divorum Numerum Relato","The Apotheosis of Capnio"],["Proci et Puellae","A Lover and Maiden"],["Virgo ΜΙΣΟΓΑΜΟΣ","The Virgin Averse to Matrimony"],["Virgo Poenitens","The Penitent Virgin"],["Uxor ΜΕΜΨΙΓΑΜΟΣ, sive Coniugium","The Uneasy Wife"],["Militis et Carthusiani","The Soldier and Carthusian"],["Pseudochei et Philetymi","Philetymus and Pseudocheus"],["Naufragium","The Shipwreck"],["Diversoria","Diversoria"],["Adolescentis et Scorti","The Young Man and Harlot"],["Convivium Poeticum","The Poetical Feast"],["Inquisitio de Fide","An Enquiry concerning Faith"],["ΓΕΡΟΝΤΟΛΟΓΙΑ sive ΟΧΗΜΑ","The Old Mens Dialogue"],["Franciscani","The Franciscans, or Rich Beggars"],["Abbatis et Eruditae","The Abbot and Learned Woman"],["Epithalamium Petri Aegidii","The Epithalamium of Petrus Ægidius"],["Exorcismus, sive Spectrum","The Exorcism or Apparition"],["Alcumistica","The Alchymist"],["Hippoplanus","The Horse-cheat"],["ΠΤΩΧΟΛΟΓΙΑ","The Beggars Dialogue"],["Convivium Fabulosum","The Fabulous Feast"],["Puerpera","The Lying-in Woman"],["Peregrinatio Religionis Ergo","The Religious Pilgrimage"],["Ichthyophagia","Ichthyophagia"],["Funus","The Funeral"],["Echo","The Echo"],["ΠΟΛΥΔΑΙΤΙΑ, Dispar Convivium","The Unequal Feast"],["De Rebus ac Vocabulis","Of Things and Words"],["Charon","Charon"],["Synodus Grammaticorum","The Assembly of Grammarians"],["ΑΓΑΜΟΣ ΓΑΜΟΣ, sive Coniugium Impar","The Unequal Marriage"],["Impostura","The Imposture"],["Cyclops, sive Evangeliophorus","Cyclops, or the Gospel-carrier"],["ΑΠΡΟΣΔΙΟΝΥΣΑ, sive Absurda","The Impertinents, or Cross-purposes"],["ΙΠΠΕΥΣ ΑΝΙΠΠΟΣ. Sive Ementita Nobilitas","The False Knight"],["ΑΣΤΡΑΓΑΛΙΣΜΟΣ, sive Talorum Lusus","The Play of Cockall"],["Senatulus, sive ΓΥΝΑΙΚΟΣΥΝΕΔΡΙΟΝ","The Assembly or Parliament of Women"],["Diluculum","Diluculum, or the Early Rising"],["ΝΗΦΑΛΙΟΝ ΣΥΜΠΟΣΙΟΝ","The Sober Feast"],["Ars Notoria","The Notable Art"],["Concio, sive Merdardus","The Sermon, or Merdardus"],["Philodoxus","The Lover of Glory"],["Opulentia Sordida","Opulentia Sordida, or the Wealthy Miser"],["Exequiae Seraphicae","The Seraphick Funeral"],["Amicitia","Amicitia, or Friendship"],["Problema","Problema, the Problems"],["Epicureus","The Epicurean"],["Conflictus Thaliae et Barbariei","The Conflict between Thalia and Barbarism"],["De Utilitate Colloquiorum","Concerning the Profitableness of Colloquies"]]
HOLTZE = [("https://la.wikisource.org/wiki/Colloquia_familiaria", "Wikisource, Colloquia familiaria (the transcription)"),
          ("https://commons.wikimedia.org/wiki/File:Erasmi_Colloquia_Familiaria_Et_Encomium_Moriae.djvu",
           "Wikimedia Commons (the scan of 1892)")]
for i, (la, en) in enumerate(COLLOQUIA, 1):
    WORKS.append(dict(author="erasmus", name=f"colloquia{i}", title=la, group="Colloquia familiaria",
                      source="<i>Erasmi Colloquia familiaria et Encomium Moriae</i> (Leipzig: Holtze, 1892), "
                             "as transcribed and proofread on Latin Wikisource, "
                             "<a href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>.",
                      scan=HOLTZE,
                      form="Wikisource’s text, its templates removed and its slips corrected against the scan. "
                           "The edition’s footnotes are left out."))

CAJETAN_FORM = ("The text of 1639, read line by line against the Venice edition of 1531 (Luca Antonio Giunta), "
                "printed in Cajetan’s lifetime, and corrected from it where 1639 drops or garbles words. "
                "The lemma (small capitals in 1639) is set in bold; 1639’s italic kept. ae for æ, et for &, u and v as now, "
                "accents dropped. The Complutensian editors’ notes in the margin are left out. Numbers are chapter and verse.")
WORKS.append(dict(author="cajetan", name="iacobi", title="In Epistolam Iacobi commentarii",
                  source="Thomas de Vio Cajetan, <i>Opera omnia quotquot in sacrae scripturae expositionem reperiuntur</i>, "
                         "vol. V (Lyon, 1639), pp. 362–370; corrected from <i>Epistolae Pauli et aliorum apostolorum … "
                         "iuxta sensum literalem enarratae</i> (Venice, 1531), fols. 172v–176.",
                  scan=[("https://archive.org/details/bub_gb_4K58QlDliSYC", "1639: Internet Archive (Google Books)"),
                        ("https://archive.org/details/bub_gb_ZrwXD9gJOVEC", "1531: Internet Archive (Google Books)")],
                  form=CAJETAN_FORM))
for i, roman in zip(range(5, 9), ["V", "VI", "VII", "VIII"]):
    WORKS.append(dict(author="maldonatus", name=f"matthaeum{i}", title=f"Commentarii in Matthaeum {roman}",
                      source="Juan Maldonado, <i>Commentarii in quatuor evangelistas</i>, ed. Franz Sausen, vol. I "
                             "(Mainz, 1840), on Matthew 5–8, pp. 129–265.",
                      scan=("https://archive.org/details/commentarii_in_quatuor_evangelistas_i-v_1668-joannis_maldonati",
                            "Internet Archive (Google Books copy; vol. I of 1840)"),
                      form="Google’s OCR of the scan, every doubtful line read on the scan and corrected; the Greek and "
                           "Hebrew restored by reading (one Hebrew word, p. 180, uncertain). Not collated "
                           "line by line. The Vulgate text printed before each chapter, Sausen’s margin summaries and "
                           "footnotes are left out. The lemma is set in italic. Numbers are chapter and verse."))
VALLA_1505 = ("https://www.digitale-sammlungen.de/en/view/bsb11203737",
              "Staats- und Stadtbibliothek Augsburg, digitised by the Bayerische Staatsbibliothek, "
              "urn:nbn:de:bvb:12-bsb11203737-7 (No Copyright – Non-Commercial Use Only)")
WORKS.append(dict(author="valla", name="annot-marcum", title="Adnotationes in Marcum",
                  source="<i>Laurentii Vallensis … in Latinam Novi testamenti interpretationem ex collatione Graecorum "
                         "exemplarium Adnotationes apprime utiles</i>, ed. Erasmus (Paris: Josse Bade for Jean Petit, 1505), "
                         "fols. XIIr–XVr.",
                  scan=VALLA_1505,
                  form="Abbreviations expanded, save one left as printed (drām, fol. XIIIIr); spelling, punctuation and "
                       "capitals as printed, u and v as printed; long s and ligatures normalised, & as et, æ and ę as ae. "
                       "The Greek has its letters as printed, slips and all; its accents and breathings normalised. "
                       "Four misprints corrected: didere (dicere), congrere (conquirere), fragmentotum (fragmentorum), "
                       "sensum (censum). The 1505 setting runs on without paragraph breaks and sets its lemmas in the same type as the notes; "
                       "here each note begins a paragraph, with the chapter and verse of its lemma in grey (Clementine "
                       "Vulgate numbering), both added. Raised numbers are the leaves."))
WORKS.append(dict(author="valla", name="annot-ioannis1", title="Adnotationes in primam Ioannis",
                  source="<i>Laurentii Vallensis … in Latinam Novi testamenti interpretationem ex collatione Graecorum "
                         "exemplarium Adnotationes apprime utiles</i>, ed. Erasmus (Paris: Josse Bade for Jean Petit, 1505), "
                         "fol. XLIIIv.",
                  scan=VALLA_1505,
                  form="Abbreviations expanded; spelling, punctuation and capitals as printed, u and v as printed; long s "
                       "and ligatures normalised, & as et, æ as ae. The Greek has its letters as printed, slips and all; "
                       "its accents and breathings normalised. One misprint corrected: andistis (audistis). The 1505 "
                       "setting runs on without paragraph breaks and sets its lemmas in the same type as the notes; here "
                       "each note begins a paragraph, with the chapter and verse of its lemma in grey (Clementine Vulgate "
                       "numbering), both added. The raised number is the leaf."))
LE_CLERC_III = ("https://archive.org/details/3.1Des.ErasmiOperaOmniaTIII.1NewYorkPub.Libr.637p",
                "Internet Archive, New York Public Library copy")
WORKS += [
    dict(author="erasmus", name="volz", title="Epistola ad Paulum Volzium",
         source="Desiderii Erasmi Roterodami <i>Opera omnia</i>, ed. Jean Le Clerc, vol. III.1 "
                "(Leiden: Pieter van der Aa, 1703), Ep. CCCXXIX, cols. 337–347: the letter of 14 August 1518 "
                "that Erasmus set before the <i>Enchiridion</i> (Allen, Ep. 858).",
         scan=LE_CLERC_III,
         form="Every column read whole on the scan, then checked word by word against an OCR and against Allen’s "
              "text (Opus epistolarum III, 1913), which served only to find misreadings: Allen prints the "
              "1518 text, Le Clerc the revised one, and Le Clerc’s readings stand. Spelling as printed; long s and "
              "ligatures normalised; Greek as printed. Col. 344 homuncionibus, where the type is broken. "
              "Numbers are Le Clerc’s columns."),
]
ALLEN_FORM = ("Read line by line on the scan, then checked against an OCR. Allen’s introduction, apparatus and notes "
              "are left out; his text and spelling (u and v as he prints them) kept. Numbers are Allen’s line "
              "numbers, every fifth line.")
WORKS += [
    dict(author="erasmus", name="ep152", title="Epistola ad Iacobum Tutorem (praefatio in Ciceronis De officiis)",
         source="<i>Opus epistolarum Des. Erasmi Roterodami</i>, ed. P. S. Allen, vol. I (Oxford: Clarendon Press, "
                "1906), Ep. 152, pp. 356–357 (Paris, 1501): the preface to Erasmus’s edition of Cicero’s "
                "<i>De officiis</i>.",
         scan=("https://archive.org/details/opusepistolarumd01eras", "Internet Archive, University of Toronto copy"),
         form=ALLEN_FORM),
    dict(author="erasmus", name="ep182", title="Epistola ad Christophorum Fischerum",
         source="<i>Opus epistolarum Des. Erasmi Roterodami</i>, ed. P. S. Allen, vol. I (Oxford: Clarendon Press, "
                "1906), Ep. 182, pp. 407–412: the preface to Lorenzo Valla’s <i>Adnotationes</i> on the New "
                "Testament (Paris, 1505).",
         scan=("https://archive.org/details/opusepistolarumd01eras", "Internet Archive, University of Toronto copy"),
         form=ALLEN_FORM),
    dict(author="erasmus", name="ep337", title="Epistola ad Martinum Dorpium",
         source="<i>Opus epistolarum Des. Erasmi Roterodami</i>, ed. P. S. Allen, vol. II (Oxford: Clarendon Press, "
                "1910), Ep. 337, pp. 90–114 (Antwerp, 1515).",
         scan=("https://archive.org/details/erasmiepistolae02allenuoft", "Internet Archive, University of Toronto copy"),
         form=ALLEN_FORM + " Line 874: de rebus, where the print has lost the r."),
    dict(author="erasmus", name="ep1390", title="Epistola ad Ioannem Vlattenum (praefatio in Tusculanas Quaestiones)",
         source="<i>Opus epistolarum Des. Erasmi Roterodami</i>, ed. P. S. Allen, vol. V (Oxford: Clarendon Press, "
                "1924), Ep. 1390, pp. 337–341 (Basel, 1523): the preface to Froben’s edition of Cicero’s "
                "<i>Tusculanae Quaestiones</i>.",
         scan=("https://archive.org/details/opusepistolarumd05erasuoft", "Internet Archive, University of Toronto copy"),
         form=ALLEN_FORM + " Allen’s ornatiss⟨ime⟩ and reip⟨ublicae⟩ are given in full."),
]
LE_CLERC_III_2 = ("https://archive.org/details/3.2Des.ErasmiOperaOmniaTIII.2NewYorkPub.Libr.626p",
                  "Internet Archive, New York Public Library copy")
LB_PREFACE_FORM = ("Every column read whole on the scan, then checked word by word against an OCR and against Allen’s "
                   "text ({allen}), which served only to find misreadings; Le Clerc’s readings stand unless "
                   "noted. Spelling as printed; long s and ligatures normalised, & as et, accents dropped; Greek as "
                   "printed. Numbers are Le Clerc’s columns.")
WORKS += [
    dict(author="erasmus", name="ep2091", title="Epistola ad Petrum Tomicium (praefatio in Senecam)",
         source="Desiderii Erasmi Roterodami <i>Opera omnia</i>, ed. Jean Le Clerc, vol. III.2 "
                "(Leiden: Pieter van der Aa, 1703), Ep. MX, cols. 1143–1153: the preface to the second Froben "
                "edition of Seneca (Basel, January 1529), to Piotr Tomicki, Bishop of Cracow (Allen, Ep. 2091).",
         scan=LE_CLERC_III_2,
         form=LB_PREFACE_FORM.format(allen="Opus epistolarum VIII, 1934")
              + " Corrected from Allen where Le Clerc has slipped: col. 1150 plurimae … durae, frigidae et ineptae "
                "(plurima … dura, frigida et inepta, against the sententiae they describe); col. 1152 An unum sint "
                "universae (universa)."),
    dict(author="erasmus", name="ep2432", title="Epistola ad Ioannem Morum (praefatio in Aristotelem Graecum)",
         source="Desiderii Erasmi Roterodami <i>Opera omnia</i>, ed. Jean Le Clerc, vol. III.2 "
                "(Leiden: Pieter van der Aa, 1703), Ep. MCLIX, cols. 1353–1358: the preface to Bebel’s Greek "
                "Aristotle edited by Simon Grynaeus (Basel, 1531), to Thomas More’s son John (Allen, Ep. 2432).",
         scan=LE_CLERC_III_2,
         form=LB_PREFACE_FORM.format(allen="Opus epistolarum IX, 1938")
              + " The catalogue of Aristotle’s books keeps Le Clerc’s lines and paragraphs."),
]
WORKS += [
    dict(author="athanasius", name="incarnatione", title="De incarnatione Verbi", lang="grc",
         parallel="athanasius/incarnatione-latine", parallel_label="the Latin version",
         source="<i>St. Athanasius on the Incarnation</i>, ed. Archibald Robertson, 2nd ed. (London: D. Nutt, 1893), via the "
                "First Thousand Years of Greek project’s transcription (tlg2035.tlg002), "
                "<a href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>.",
         scan=[("https://archive.org/details/onincarnationgre00atha", "Robertson 1893: Internet Archive"),
               ("https://github.com/OpenGreekAndLatin/First1KGreek", "First1KGreek (the transcription)")],
         form="Chapters 1–10 read word for word on Robertson’s page and corrected (97 slips, and his quotation "
              "marks restored); chapters 11–57 are the transcription as it stands, corrected OCR not yet proofed here. "
              "Robertson’s notes are left out. Numbers are chapter and section."),
    dict(author="athanasius", name="incarnatione-latine", title="De incarnatione Verbi, versio Latina",
         parallel="athanasius/incarnatione", parallel_label="the Greek", merge=True,
         latin_label="The Latin version",
         source="<i>Patrologia Graeca</i>, ed. J.-P. Migne, vol. XXV (Paris, 1857), cols. 95–198: the Latin version "
                "printed beside the Greek (Montfaucon’s Benedictine edition).",
         scan=("https://archive.org/details/patrologiae_cursus_completus_gr_vol_025", "Internet Archive"),
         form="Every page read against the scan; doubtful readings checked in the Padua printing of the same Latin "
              "(1777). Spelling as printed, æ and œ kept; spaces before punctuation normalised. Migne’s notes are "
              "left out. Numbers are chapters."),
]

CUSA_1565 = ("http://diglib.hab.de/drucke/413-theol-2f/start.htm?image=00437",
             "Herzog August Bibliothek Wolfenbüttel, 413 Theol. 2°, Wolfenbütteler Digitale Bibliothek")
WORKS.append(dict(author="cusanus", name="deo-abscondito", title="De Deo abscondito",
                  source="<i>D. Nicolai de Cusa, Cardinalis, utriusque iuris doctoris, in omnique philosophia incomparabilis viri Opera</i> (Basel: Henricpetri, 1565), vol. I, pp. 337–339.",
                  scan=CUSA_1565,
                  form="Read line by line on the scan, then checked against an OCR. Abbreviations expanded; spelling, "
                       "punctuation and capitals as printed, u and v as printed; long s and ligatures normalised, & as et, "
                       "æ and ę as ae; accents dropped. The Greek word (θεωρέω) as printed. One misprint corrected: "
                       "quain (quam), p. 339, the m broken. The print runs the speeches on; here each is a paragraph, the "
                       "speakers in bold and their names made uniform (GENT., CHRIST.; the print also has CHRISTIAN. and "
                       "CHRISTIANVS.). Numbers are the pages."))

GIULIANI_1878 = ("https://archive.org/details/operelatine00giulgoog",
                 "Internet Archive, Google-digitised copy")
WORKS.append(dict(author="dante", name="vulgari-eloquentia", title="De vulgari eloquentia",
                  source="<i>Le opere latine di Dante Allighieri</i>, ed. Giambattista Giuliani, vol. I "
                         "(Florence: Successori Le Monnier, 1878), pp. 19–78.",
                  scan=[GIULIANI_1878,
                        ("https://la.wikisource.org/wiki/De_Vulgari_Eloquentia",
                         "Transcription: Latin Wikisource, proofread on the same scan")],
                  form="The Wikisource transcription, compared word by word with a fresh OCR of the scan; every "
                       "difference that was not plainly the OCR’s own was read on the page. Wikisource’s slips corrected to the print: quaerebamus, "
                       "illustrem, omnia, procul, est, tanto, Aeneidorum, incongrua, syllabarum, plures, soffrire, effectus, "
                       "hominum, quasdam, Tullium, Cascoli. The print’s own instruendm (p. 66) is kept. Spelling, punctuation "
                       "and Giuliani’s italic as printed; æ and œ as ae and oe. Giuliani’s line numbers are left out. "
                       "Numbers are the pages."))

VALENTINELLI_1868 = ("https://archive.org/details/bibliothecamanu00valegoog",
                     "Internet Archive, Google-digitised copy")
WORKS.append(dict(author="bessarion", name="ad-maurum", title="Epistola ad Christophorum Maurum ducem et senatum Venetiarum",
                  source="Giuseppe Valentinelli, <i>Bibliotheca manuscripta ad S. Marci Venetiarum</i>, vol. I "
                         "(Venice, 1868), pp. 16–19.",
                  scan=VALENTINELLI_1868,
                  form="Read on the scan, then checked against an OCR. Spelling, punctuation and capitals as printed; the quotation "
                       "marks at each line are left out. One misprint corrected: honorificentisssime (honorificentissime), p. 18. "
                       "The square brackets are Valentinelli’s. Numbers are the pages."))

FRACASSETTI = ("Francisci Petrarcae <i>Epistolae de rebus familiaribus et variae</i>, ed. Giuseppe Fracassetti, vol. {} "
               "(Florence: Le Monnier, {}), {}.")
FRACASSETTI_FORM = ("Read on the scan, then checked word by word against OCRs. Spelling, punctuation, capitals and italic as "
                    "printed; æ and œ as ae and oe. The summary under each heading is Fracassetti’s. Numbers are the pages. ")
WORKS += [
    dict(author="petrarch", name="ventosus", title="De ascensu Montis Ventosi (Familiares IV.1)",
         source=FRACASSETTI.format("I", "1859", "pp. 193–202"),
         scan=("https://archive.org/details/epistolaederebu00fracgoog", "Internet Archive, Google-digitised copy"),
         form=FRACASSETTI_FORM + "One misprint corrected: ad mai (ad ima), p. 200. The title is not in the print."),
    dict(author="petrarch", name="veteres", title="Epistolae ad veteres illustres (Familiares XXIV.3–8, 11)",
         source=FRACASSETTI.format("III", "1863", "pp. 262–282, 290–292"),
         scan=("https://archive.org/details/bub_gb_X7IsSlSBx94C", "Internet Archive (Google Books)"),
         form=FRACASSETTI_FORM + "Fracassetti’s two footnotes on Quintilian are set as notes; the dots in the letter to Seneca "
              "(p. 272) are his. Misprints corrected: incostantem (inconstantem), p. 262; ornatus que (ornatusque), p. 278; "
              "Æeneas, Æeternum (Aeneas, Aeternum), pp. 291–292. The short headings are added. The letters to Pollio, "
              "Horace and Homer (XXIV.9, 10, 12) are not included."),
    dict(author="petrarch", name="vallisclausa", title="Epistolae Vallisclausanae (Familiares XI.4, 12; XII.8, 17; XIII.8; XV.3; XVI.1; XVII.5)",
         source=FRACASSETTI.format("II", "1862", "pp. 113, 136–139, 187–189, 205–207, 248–252, 313–317, 362–364, 440–444"),
         scan=("https://archive.org/details/bub_gb_v0w3DBpzmtgC", "Internet Archive (Google Books)"),
         form=FRACASSETTI_FORM + "Fracassetti’s footnotes on Forensem (p. 189) and on the gap in the letter about the dog (p. 206) are set "
              "as notes; the dots there are his. Misprints corrected: euim (enim), p. 205; perfidiam que (perfidiamque), p. 363; "
              "instrumeuta (instrumenta), p. 444. The title and the short headings are added. A selection: other letters written at "
              "Vaucluse are not included."),
]

LEERS_1649 = ("https://archive.org/details/bub_gb_tbdNfZtahoMC",
              "Internet Archive, Google-digitised copy (National Library of Naples)")
WORKS.append(dict(author="petrarch", name="secretum", title="Secretum, sive De contemptu mundi",
                  source="<i>Francisci Petrarchae V. C. De remediis utriusque fortunae libri duo. Ejusdem De contemptu mundi "
                         "colloquiorum liber, quem Secretum suum inscripsit</i> (Rotterdam: Arnold Leers, 1649), pp. 712–824.",
                  scan=LEERS_1649,
                  form="Read page by page on the scan, then checked against two OCRs and the Latin Wikisource text (another "
                       "edition), differences looked up on the page; the wording of 1649 is kept where they differ. Spelling, punctuation and "
                       "capitals as printed; long s normalised, æ and œ as ae and oe, & as et; accents dropped, abbreviations expanded. The "
                       "speakers are uniformly Aug. and Fr. Misprints corrected: flagrantio (flagrantia) 729, rebat (rebar) 732, "
                       "praetermolestias (praeter molestias) 735, haec (hanc) 740, circumsallentia (circumvallantia) 741, scirer (sciret) 744, precor Diis "
                       "(praecordiis) 750, quater (quatere) 764, aures (aureis) 776, captu (captum) 785, thuricromis "
                       "(thuricremis) 800, soler (solor) 804, verum (rerum) 805, propera (propero) and comitemur "
                       "(comitetur) 824; p. 793, before Ego quoque Terentianis, the print leaves out the speaker. Numbers are the pages."))

WORKS.append(dict(author="petrarch", name="ignorantia", title="De sui ipsius et multorum ignorantia",
                  source="<i>Francisci Petrarchae V. C. De suiipsius et multorum ignorantia liber</i> (per Isaiam le Preux, 1609), "
                         "pp. 3–5 and 7–108.",
                  scan=("https://archive.org/details/bub_gb_fEJAXznEjjUC", "Internet Archive"),
                  form="Read page by page on the scan, then checked against an OCR and against Capelli’s edition from the autograph "
                       "(Paris, 1906), differences looked up on the page; the wording of 1609 is kept where they differ. Pages 36 and 84 are "
                       "missing from the scan and are supplied from Petrarch’s <i>Opera</i> (Basel: Henricpetri, 1581; Getty Research "
                       "Institute, on the Internet Archive, gri_33125008502904), with u and v as 1609 uses them. Spelling, punctuation and "
                       "capitals as printed, u and v as printed; long s normalised, æ, ę and œ as ae and oe, & as et; accents dropped, "
                       "abbreviations expanded. Misprints corrected: crecere (crescere) 4, ita (ira) 8, acie (aciem) 9, sis (scis) 22, dedicerim (dedidicerim) 30, irredirura (irreditura) 30, illeteratus (illiteratus) 33, obtabant (optabant) 38, Hierononymum (Hieronymum) 39, fallis (falsis) 39, ingenium (ignium) 50, nosce (nosse) 16, nosce (nosse) 17, nosce (nosse) 27, cadi (cadit) 69, ducem (dulcem) 71, inter (iter) 74, Quoique (Quotque) 77, integritatr (integritati) 79, amicitiorem (amiciorem) 82, innumemeros (innumeros) 85, latus (lectus) 85, contre (contra) 89, Christieni (Christiani) 90, delinet (desinet) 97, rege (grege) 98, augustijs (angustijs) 99. Numbers are the pages; "
                       "the print numbers 63 and 64 twice, the second pair given here as 63b and 64b."))
WORKS.append(dict(author="valla", name="arbitrio", title="De libero arbitrio",
                  source="<i>Laurentius Valla De libero arbitrio</i> (Basel: Andreas Cratander, 1526), pp. 3–32.",
                  scan=("https://www.digitale-sammlungen.de/en/view/bsb11274022",
                        "Bayerische Staatsbibliothek, urn:nbn:de:bvb:12-bsb11274022-9"),
                  form="Read page by page on the scan, then checked against an OCR and the French Wikisource text, differences looked up "
                       "on the page; the wording of 1526 is kept where they differ. Spelling, punctuation and capitals as printed, u and v as "
                       "printed; long s normalised, æ and ę as ae, & as et; accents dropped, abbreviations expanded. The printer’s "
                       "summaries in the margin are left out. The speakers are Antonius (AN.) and Laurentius (LAV.). Misprints corrected: "
                       "re (te) 9, uihil (nihil) 16, uatura (natura) 19, poposti (poposcisti) 19. Numbers are the pages."))
WORKS.append(dict(author="erasmus", name="taedium", title="De taedio, pavore, tristitia Jesu",
                  source="Desiderii Erasmi Roterodami <i>Opera omnia</i>, ed. Jean Le Clerc, vol. V "
                         "(Leiden: Pieter van der Aa, 1704), cols. 1263–1294.",
                  scan=LE_CLERC_V,
                  form="Erasmus’s dispute with John Colet on Christ’s dread of death, with Colet’s answer. Every column read on the scan, then "
                       "checked word by word against an OCR. Spelling and capitals as printed; et for &, ae and oe for æ and œ, long s and "
                       "accents normalised; Greek as printed, ligatures resolved. Misprints corrected: nodis (nobis) 1265, elegantur (eleganter) 1269. Numbers are Le Clerc’s columns."))
WORKS.append(dict(author="petrarch", name="otium", title="De otio religioso",
                  source="<i>Francisci Petrarchae … Opera quae extant omnia</i> (Basel: Henricpetri, 1581), pp. 293–323.",
                  scan=("https://archive.org/details/gri_33125008502904", "Internet Archive, Getty Research Institute copy"),
                  form="The Basel text, which is much shorter than that of the manuscripts and modern editions, and often corrupt; it is given as it "
                       "stands. Read page by page on the scan, then checked against an OCR and the Latin Wikisource text (a modern edition), "
                       "differences looked up on the page. Spelling, punctuation and capitals as printed, u and v as printed; long s normalised, "
                       "æ, ę and œ as ae and oe, & as et; accents dropped, abbreviations expanded. Asterisks (p. 302) are the print’s. Only "
                       "slips of the type are corrected: ij (si) 296, nubae (nube) 300, numeris (muneris) 300, ei (eo) 302, CRHISTI (CHRISTI) 306, potisimum (potissimum) 306, diuina (diuini) 307, Platonern (Platonem) 310, Actianum (Accianum) 312, hum litati (humilitati) 313, uelocisime (uelocissime) 316, Phaedrone (Phaedone) 316, praecepsn, ulla (praeceps, nulla) 317, nubae (nube) 318, sattigas (sagittas) 319, beneplacium (beneplacitum) 319, Deios (Delos) 319, apellauit (appellauit) 320, Imolas (Immolas) 320, aqud (apud) 321. Numbers are the pages."))

ORDER = (["annot-" + n for n in "romanos corinthios1 galatas ephesios philippenses colossenses thessalonicenses1 thessalonicenses2 timotheum1 timotheum2 titum hebraeos iacobi petri1 petri2 ioannis1 ioannis2 ioannis3 iudae apocalypsin".split()]
         + ["dialogi-buslidianus"] + [f"dialogi-{d[0]}" for d in DIALOGI] + [f"colloquia{i}" for i in range(1, 65)])
WORKS.sort(key=lambda w: ORDER.index(w["name"]) if w["name"] in ORDER else len(ORDER))   # the order inside a group
AUTHORS = {"lucian": ("Lucian", 125), "athanasius": ("Athanasius", 296), "dante": ("Dante", 1265), "petrarch": ("Petrarch", 1304),    # year of birth, some
           "cusanus": ("Nicholas of Cusa", 1401), "bessarion": ("Bessarion", 1403), "valla": ("Valla", 1407),   # approximate
           "erasmus": ("Erasmus", 1466), "cajetan": ("Cajetan", 1469), "maldonatus": ("Maldonatus", 1533)}
AUTHORS = {a: name for a, (name, born) in sorted(AUTHORS.items(), key=lambda x: x[1][1])}   # the index's order
ANCIENT = ["athanasius", "lucian"]              # on the index, in a closed section at the foot
INFERRED = {"bbb6r", "bbb6v", "bbb7r", "bbb7v", "bbb8r", "bbb8v"}

PAGE = """<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="stylesheet" href="{up}style.css">
</head>
<body>
<nav><a href="{up}index.html">fontes</a></nav>
{body}
</body>
</html>
"""


SEEN = set()                                    # ids used on the page being built


def locus(m):
    x = m.group(1)
    shown = f"[{x}]" if x in INFERRED else x
    ident = "" if x in SEEN else f' id="{html.escape(x)}"'
    SEEN.add(x)
    return f'<span class="locus"{ident}>{html.escape(shown)}</span>'


def inline(s):
    s = html.escape(s)
    s = re.sub(r"&lt;(/?[ib])&gt;", r"<\1>", s)      # Le Clerc's italic, and the lemmas' bold
    s = re.sub(r"§\{([^}]*)\}\s*", r'<span class="note">\1</span>', s)
    s = re.sub(r"⟨([^⟩]+)⟩\s*", r'<span class="ref">\1</span> ', s)
    return re.sub(r"‖([^‖]+)‖\s*", locus, s)


def render(text):
    """Blocks as the texts have them: '= ' title, '> ' heading, '| ' verse line, else a
    paragraph; §{...} a margin note, ‖x‖ a locus."""
    SEEN.clear()
    return render_blocks([b.strip() for b in text.split("\n\n") if b.strip()][1:])   # drop the title line


def render_blocks(blocks):
    blocks = [re.sub(r"^(‖[^‖\s]+‖ ?)([=#>|] )", r"\2\1", b) for b in blocks]   # as parallel() leaves them
    out, verse = [], []
    for b in blocks + [""]:
        if b.startswith("| "):
            verse.append(inline(b[2:]))
            continue
        if verse:
            out.append('<p class="verse">' + "<br>\n".join(verse) + "</p>")
            verse = []
        if not b:
            continue
        if b.startswith("# "):
            out.append(f"<h2>{inline(b[2:])}</h2>")
        elif b.startswith("= "):
            out.append(f"<h1>{inline(b[2:])}</h1>")
        elif b.startswith("> "):
            out.append(f'<p class="head">{inline(b[2:])}</p>')
        else:
            out.append(f"<p>{inline(b)}</p>")
    return "\n".join(out)


def parallel(left, right, merge=False):
    """Two texts side by side, a row for each locus they share (a section that begins inside a
    paragraph splits it). Each text is cut where its loci begin."""
    def segments(text):
        body = "\n\n".join(b.strip() for b in text.split("\n\n") if b.strip()).split("\n\n", 1)[1]
        body = re.sub(r"(?m)^= ", "> ", body)        # titles as headings: the page has its own
        body = re.sub(r"(?m)^([#>|] )(‖[^‖\s]+‖ ?)", r"\2\1", body)   # the locus first, to cut there
        cuts = [(m.start(), m.group(1)) for m in re.finditer(r"‖([^‖\s]+)‖", body)]
        segs, prev, key = {}, 0, "front"
        for pos, k in cuts + [(len(body), None)]:
            if body[prev:pos].strip():
                segs.setdefault(key, []).append(body[prev:pos])
            prev, key = pos, k
        return {k: "".join(v) for k, v in segs.items()}
    a, b = segments(left[1]), segments(right[1])
    for x, y in ((a, b), (b, a)):                    # a lone heading before the first locus goes in
        if "front" in x and "front" not in y:        # the other text's first row
            first = next(iter(y))
            if first not in x:
                x[first] = x.pop("front")
    keys = list(dict.fromkeys(list(a) + list(b)))
    if merge:                                        # a locus only one text has stays in the row above
        for segs, other in ((a, b), (b, a)):
            last = None
            for k in list(segs):
                if k in other or last is None:
                    last = k
                else:
                    segs[last] += segs.pop(k)
        keys = [k for k in keys if k in a or k in b]
    rows = []
    SEEN.clear()
    for k in keys:
        cells = []
        for (lang, _), segs in ((left, a), (right, b)):
            blocks = [x.strip() for x in segs.get(k, "").split("\n\n") if x.strip()]
            cells.append(f'<div lang="{lang}">' + render_blocks(blocks) + "</div>")
            SEEN.discard(k)
        SEEN.add(k)
        rows.append('<div class="row">' + "".join(cells) + "</div>")
    return "\n".join(rows)


def source_block(w):
    scans = w["scan"] if isinstance(w["scan"], list) else [w["scan"]]
    links = "; ".join(f'<a href="{url}">{html.escape(label)}</a>' for url, label in scans)
    return (f'<section class="sources">\n<p><b>Source.</b> {w["source"]}</p>\n'
            f'<p><b>{"Scans" if len(scans) > 1 else "Scan"}.</b> {links}.</p>\n'
            f'<p><b>Form.</b> {html.escape(w["form"])}</p>\n</section>')


def alphabetical(title):
    """Sort key: letters and spaces only, no accents or case."""
    t = unicodedata.normalize("NFD", title).casefold()
    return " ".join("".join(c for c in t if c.isalnum() or c.isspace()).split())


def main():
    for w in WORKS:
        text = (ROOT / "texts" / w["author"] / f'{w["name"]}.txt').read_text()
        body = render(text)
        if not body.startswith("<h1>"):
            body = f"<h1>{w['title']}</h1>\n" + body
        h1, rest = body.split("\n", 1)              # the sources stand under the title
        side = ""
        if "parallel" in w:
            other = next(o for o in WORKS if f'{o["author"]}/{o["name"]}' == w["parallel"])
            pair = (w, other) if w.get("lang", "la") == "la" else (other, w)
            href = f'../{pair[0]["author"]}/{pair[0]["name"]}-{pair[1]["author"]}.html'
            side = f'<p class="side"><a href="{href}">Side by side with {w["parallel_label"]}</a></p>\n'
        body = f'<main>\n{h1}\n{source_block(w)}\n{side}{rest}\n</main>'
        dest = ROOT / w["author"] / f'{w["name"]}.html'
        dest.parent.mkdir(exist_ok=True)
        dest.write_text(PAGE.format(lang=w.get("lang", "la"), up="../", body=body,
                                    title=f'{AUTHORS[w["author"]]}, {w["title"]}'))
    for w in WORKS:                                  # the side-by-side pages, Latin first
        if "parallel" not in w or w.get("lang", "la") != "la":
            continue
        other = next(o for o in WORKS if f'{o["author"]}/{o["name"]}' == w["parallel"])
        texts = [(x.get("lang", "la"), (ROOT / "texts" / x["author"] / f'{x["name"]}.txt').read_text())
                 for x in (w, other)]
        title = f'{AUTHORS[w["author"]]}, {w["title"]} · {AUTHORS[other["author"]]}'
        body = (f'<main class="wide">\n<h1>{w["title"]}</h1>\n'
                f'<section class="sources">\n<p>{w.get("latin_label", AUTHORS[w["author"]] + "’s Latin")} (<a href="{w["name"]}.html">its page and sources</a>) '
                f'beside {w["parallel_label"]} (<a href="../{other["author"]}/{other["name"]}.html">its page and sources</a>).</p>\n'
                f'</section>\n{parallel(*texts, merge=w.get("merge", False))}\n</main>')
        (ROOT / w["author"] / f'{w["name"]}-{other["author"]}.html').write_text(
            PAGE.format(lang="la", up="../", body=body, title=title))
    items, ancient = [], []
    for a, name in AUTHORS.items():
        lis, groups = [], {}
        for w in WORKS:
            if w["author"] != a or w.get("index") is False:
                continue
            if "group" in w:
                if w["group"] not in groups:
                    groups[w["group"]] = []
                    lis.append(("group", w["group"], w["group"]))
                side = ""
                groups[w["group"]].append(f'<li><a href="{a}/{w["name"]}.html"><i>{w["title"]}</i></a>{side}</li>')
                continue
            lis.append(("li", f'<li><a href="{a}/{w["name"]}.html"><i>{w["title"]}</i></a>'
                              f'<span class="src"> — {w["source"]}</span></li>', w["title"]))
        lis.sort(key=lambda x: alphabetical(x[2]))
        html_lis = "\n".join(x if k == "li" else
                             f'<li><details><summary><i>{x}</i> <span class="count">{len(groups[x])}</span></summary>\n'
                             f'<ol>\n' + "\n".join(groups[x]) + "\n</ol></details></li>"
                             for k, x, _ in lis)
        if lis:
            (ancient if a in ANCIENT else items).append(f"<h2>{name}</h2>\n<ul>\n{html_lis}\n</ul>")
    if ancient:
        items.append('<details class="era"><summary>Ancient</summary>\n' + "\n".join(ancient) + "\n</details>")
    body = "<main>\n<h1>fontes</h1>\n" + "\n".join(items) + "\n</main>"
    (ROOT / "index.html").write_text(PAGE.format(lang="en", up="", body=body, title="fontes")
                                     .replace('<nav><a href="index.html">fontes</a></nav>\n', ""))


if __name__ == "__main__":
    main()

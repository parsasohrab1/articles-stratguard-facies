"""Build the StratGuard manuscript pack from the measured result files."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.shared import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "results" / "figures"
OUT = Path(__file__).resolve().parent
AUTHOR = "Mohammad Parsa Sohrabi"
AFFIL = "Petro Pala Toos, Tehran, Iran"
EMAIL = "oil.ms.sohrabi@gmail.com"
TITLE = (
    "A Nominal 90 Percent Conformal Coverage Does Not Protect the Worst Well "
    "or the Thin Lithologies: SEG 2016 and FORCE 2020"
)


def doc():
    document = Document()
    style = document.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(12)
    return document


def add(document, text):
    document.add_paragraph(text)


def heading(document, text, level=1):
    document.add_heading(text, level=level)


def save(document, name):
    path = OUT / name
    document.save(path)
    return path


def manuscript():
    d = doc()
    add(d, TITLE)
    add(d, AUTHOR)
    add(d, AFFIL)
    add(d, f"Corresponding author: {EMAIL}")
    add(d, "Prepared for Petroleum Geoscience as a research paper.")
    add(d, "Two protocols are kept separate. Leave-one-well-out scores for accuracy, decoding, referral, and context features are results/loo.json and results/context_features.json. Per-facies and per-well coverage from the histogram-boosting run are results/per_class_*.json, results/per_well_*.csv, and results/ncal_FORCE2020.json.")

    heading(d, "Abstract")
    add(
        d,
        "Well-log facies models are often summarized by one accuracy and, more recently, by one "
        "conformal coverage. Neither number is the decision. On the SEG 2016 Hugoton and Panoma "
        "wells, leave-one-well-out split-conformal sets at alpha 0.10 have mean coverage 0.897 "
        "and a worst well at 0.747. Point accuracy is 0.524. Accuracy on the neighboring facies "
        "label is 0.909, so many absolute errors are one class away. A Viterbi decode constrained "
        "by the sets does not improve on the argmax label (0.517). Depth-context features raise "
        "argmax accuracy to 0.556 and the worst well to 0.820, and the decoder then falls further "
        "behind the argmax (0.530 against 0.556). Pooled by facies, nonmarine sandstone is covered "
        "on only 0.539 of its depths, dolomite on 0.697, and phylloid-algal bafflestone on 0.705, "
        "against a nominal 0.90. On FORCE 2020, 81 wells after length filtering, mean well coverage "
        "is 0.884, the worst well (16/8-1) is 0.583, and 39 of 81 wells sit below 0.90. Shale is "
        "covered at 0.992. Limestone is covered at 0.561 and dolomite at 0.019. Raising the "
        "calibration set from two wells to ten wells lifts mean coverage from 0.865 to 0.965 and "
        "lifts the median set from 1.89 to 5.51 classes. The extra coverage is a wider set, not a "
        "tighter guarantee for the well being drilled.",
    )
    heading(d, "Keywords")
    add(d, "well logs; facies; lithology; conformal prediction; FORCE 2020; SEG 2016; well generalization")

    heading(d, "1. Introduction")
    add(
        d,
        "A facies or lithology label supports correlation, perforation, and the decision to treat "
        "a depth as reservoir or not. The label is uncertain, and the uncertainty is not the same "
        "at every depth or in every well. Split-conformal prediction offers a set of labels and a "
        "coverage target. If the calibration depths and the test depths are exchangeable, the true "
        "label falls in the set with probability at least 1 − alpha. Wells are not exchangeable "
        "draws from one bag of depths. A new well can sit in a different part of the field, with "
        "a different mix of thin beds. The scientific question is whether a nominal 90 percent "
        "coverage, estimated on other wells, describes the worst well and the lithologies that "
        "are rare but consequential.",
    )
    add(
        d,
        "An earlier manuscript was declined by Energy Geoscience for insufficient scientific level. "
        "It leaned on a single coverage and a single accuracy. This paper puts the distribution "
        "in front of the mean: coverage by well, coverage by facies and lithology, the effect of "
        "adding calibration wells, and a direct comparison of set-constrained decoding against "
        "the plain argmax once the logs already contain depth context. The decoding step does not "
        "earn its place. The coverage step does, but only as a warning about where the nominal "
        "level fails.",
    )

    heading(d, "2. Data")
    heading(d, "2.1 SEG 2016", 2)
    add(
        d,
        "The SEG 2016 facies set is the public Hugoton and Panoma well-log file used in the "
        "Hall classification benchmark. Nine facies are used: nonmarine sandstone (SS), nonmarine "
        "coarse siltstone (CSiS), nonmarine fine siltstone (FSiS), marine siltstone and shale "
        "(SiSh), mudstone (MS), wackestone (WS), dolomite (D), packstone–grainstone (PS), and "
        "phylloid-algal bafflestone (BS). The logs in the baseline model are gamma ray, the "
        "logarithm of deep resistivity, the neutron–density separation, the average porosity, "
        "the photoelectric factor, a nonmarine–marine indicator, and relative position. The "
        "per-well file used for the class chart has ten well names, including the short Recruit F9 "
        "well. Leave-one-well-out always holds the test well out of training.",
    )
    heading(d, "2.2 FORCE 2020", 2)
    add(
        d,
        "The FORCE 2020 lithology training file is the public North Sea competition set. "
        "Logs are gamma ray, bulk density, neutron porosity, the logarithm of deep resistivity, "
        "compressional slowness, photoelectric factor, and caliper. Every tenth depth sample is "
        "kept, because lithology changes slowly relative to the logging rate, and a well is "
        "dropped when fewer than 400 rows remain. The file contains 98 wells and 81 wells after "
        "that filter (112,333 rows). Lithology codes follow the competition legend: sandstone "
        "30000, shale 65000, sandstone/shale 65030, limestone 70000, chalk 70032, dolomite 74000, "
        "marl 80000, anhydrite 86000, halite 88000, coal 90000, basement 93000, and tuff 99000. "
        "Basement has support 11 in the pooled test counts and is reported, not interpreted as a "
        "rate that could guide a completion.",
    )

    heading(d, "3. Methods")
    add(
        d,
        "The set is a split-conformal set with the least-ambiguous-class score, one minus the "
        "predicted probability of the true class. Alpha is 0.10, so the nominal coverage is 0.90. "
        "Calibration wells are held out as whole wells. Two random calibration wells are the "
        "default. The FORCE calibration check refits nothing new for the larger sets: one model "
        "is fit per test well, ten wells are drawn for calibration, and the threshold is then "
        "taken from the first two, the first five, and all ten of that same draw. The classifier "
        "in the per-class and calibration-size runs is histogram gradient boosting. The accuracy, "
        "decoder, referral, and context comparison uses the leave-one-well-out protocol stored "
        "in loo.json and context_features.json, with three seeds.",
    )
    add(
        d,
        "Decoding is a Viterbi pass whose class-to-class transitions are the transitions observed "
        "in training, restricted to the conformal set at each depth. It is not a hand-written "
        "stratigraphic grammar. Referral by set size marks depths whose set is larger than two "
        "classes. The cost-aware comparison uses an illustrative cost that is higher, by a factor "
        "of three, when a sandstone or coarse-siltstone depth is confused with a non-reservoir "
        "class. The cost threshold is chosen so that the referral rate matches the size policy "
        "on the test well itself. That makes the cost comparison a matched-rate illustration. "
        "It is not a cutoff that can be taken to a new well without seeing that well's scores. "
        "Context features add, inside each well, a rolling mean and standard deviation at two "
        "windows and the first difference of each log. The stored feature counts are 7 and 42.",
    )

    heading(d, "4. Results")
    heading(d, "4.1 Mean coverage hides the worst well", 2)
    add(
        d,
        "On the SEG leave-one-well-out summary the mean coverage is 0.897, close to the nominal "
        "0.90, and the mean set size is 2.78 of nine facies. The worst well in that summary is "
        "covered at 0.747. The histogram-boosting well file, averaged across its seeds, has mean "
        "coverage 0.905, median 0.916, and a worst well of Cross H Cattle at 0.743. Three of the "
        "ten wells are below 0.90 and one is below 0.85. The best well in that file is Alexander D "
        "at 0.961. A mean of 0.90 is compatible with a well that misses the target by fifteen "
        "points.",
    )
    add(
        d,
        "FORCE is the larger test of the same statement. Mean well coverage is 0.884 and the "
        "median is 0.901, so a reader who stopped at the median would report success. The 10th "
        "percentile is 0.795. The worst well, 16/8-1, is covered at 0.583. Thirty-nine of 81 wells "
        "are below 0.90 and 19 are below 0.85. The best well, 35/3-7 S, is covered at 0.988. "
        "Figure 3 plots coverage against the well quantile for both data sets. The FORCE curve "
        "falls away from 0.90 well before the last well.",
    )
    heading(d, "4.2 Thin and reservoir-relevant classes", 2)
    add(
        d,
        "Pooled SEG coverage by true facies, from the histogram-boosting run, is SS 0.539 "
        "(support 804), dolomite 0.697 (423), bafflestone 0.705 (555), mudstone 0.819 (888), "
        "marine silt and shale 0.863 (813), wackestone 0.961 (1,746), coarse siltstone 0.964 "
        "(2,820), packstone–grainstone 0.972 (2,058), and fine siltstone 0.980 (2,340). "
        "The two most abundant nonmarine siltstones and the packstone are near or above the "
        "nominal level. Nonmarine sandstone, which is the reservoir facies a completion decision "
        "cares about in this benchmark, is the least covered class. Dolomite and bafflestone, "
        "both thinner, are next. Figure 1 orders the classes by coverage.",
    )
    add(
        d,
        "FORCE repeats the pattern at field scale. Shale coverage is 0.992 on 69,605 depths. "
        "Sandstone is 0.863 on 15,909. Sandstone/shale is 0.797 on 14,437. Limestone is 0.561 "
        "on 5,201. Below that, the carbonates and evaporites miss the nominal level by a wide "
        "margin: marl 0.381 (3,175), halite 0.376 (819), coal 0.418 (376), chalk 0.290 (1,020), "
        "tuff 0.194 (1,514), anhydrite 0.057 (105), and dolomite 0.019 (161). Basement coverage "
        "is 0 on 11 depths and is not a rate. Shale is the only class at or above 0.90. A "
        "lithology model whose average is carried by shale does not certify limestone or "
        "dolomite. Figure 2 shows the lithology bars.",
    )
    heading(d, "4.3 Decoding and context", 2)
    add(
        d,
        "With the seven raw logs, argmax accuracy is 0.524 and decoded accuracy is 0.517. "
        "Neighboring-facies accuracy after decoding is 0.909. The set-constrained sequence "
        "model does not fix the label, and most of the remaining errors are adjacent in the "
        "facies list. Depth context raises argmax accuracy to 0.556, mean coverage from 0.897 "
        "to 0.903, and worst-well coverage from 0.747 to 0.820. Decoded accuracy rises only to "
        "0.530 and is then clearly below the argmax. The windows already smooth the logs in "
        "depth, so a second smoothing through a transition matrix has nothing useful left to "
        "do and slightly hurts. Referral by set size falls from 0.505 to 0.438. Figure 4 "
        "compares the two feature sets.",
    )
    heading(d, "4.4 Buying coverage with more calibration wells", 2)
    add(
        d,
        "On FORCE, two calibration wells give mean coverage 0.865, worst-well coverage 0.308, "
        "47 wells below 0.90, and a median set size of 1.89, from about 2,750 calibration depths. "
        "Five wells do not repair this: mean coverage 0.862, worst well 0.256, the same 47 wells "
        "below 0.90, median set size 1.91, from about 7,450 depths. Ten wells lift the mean to "
        "0.965 and leave 12 wells below 0.90, but the median set size rises to 5.51 and 22 wells "
        "have a set larger than six classes. The worst well is still only 0.638. The procedure "
        "meets the average target by offering half of the lithology legend at each depth. That "
        "is not a pick the wellsite can act on without a further rule. Figure 5 shows the three "
        "calibration sizes.",
    )
    heading(d, "4.5 An illustrative cost, not a field policy", 2)
    add(
        d,
        "On the SEG leave-one-well-out summary, mean confusion cost on all depths is 0.762. "
        "At a matched referral rate, the size policy keeps depths at accuracy 0.589 and mean "
        "cost 0.848. The cost policy keeps depths at accuracy 0.549 and mean cost 0.581. "
        "The cost policy therefore spends accuracy to avoid the confusions that were marked "
        "expensive. Because the threshold was set from the test well's own scores, the "
        "comparison does not estimate the cost that would be achieved on a well whose scores "
        "have not been seen. Figure 6 shows the three costs. The result is a sensitivity check "
        "on one cost matrix (reservoir classes SS and CSiS, boundary factor 3), not a calibrated "
        "petrophysical loss.",
    )
    for name, caption in (
        ("fig01_seg_facies.png", "Figure 1. SEG 2016 pooled coverage by facies. The dashed line is the nominal 0.90."),
        ("fig02_force_lithology.png", "Figure 2. FORCE 2020 pooled coverage by lithology."),
        ("fig03_well_quantiles.png", "Figure 3. Well coverage against the well quantile. The mean is not the well in the tail."),
        ("fig04_context.png", "Figure 4. SEG baseline logs against depth-context features. Decoding stays below the argmax once context is added."),
        ("fig05_calibration_cost.png", "Figure 5. FORCE coverage and median set size, scaled by 12 classes, as the number of calibration wells grows."),
        ("fig06_cost.png", "Figure 6. Mean confusion cost on all SEG depths and on the depths kept by the two referral rules."),
    ):
        d.add_picture(str(FIG / name), width=Inches(6.2))
        add(d, caption)

    heading(d, "5. Discussion")
    add(
        d,
        "The scientific content of a conformal facies model is the list of wells and lithologies "
        "that miss the nominal coverage, not the average that meets it. On these two public sets "
        "the average is close to 0.90 and the tail is not. Nonmarine sandstone on SEG and the "
        "carbonate and evaporite classes on FORCE are exactly the labels for which a false sense "
        "of coverage would be expensive. Shale, fine siltstone, and packstone carry the mean. "
        "A paper that reported only 0.90 would have described the shale and siltstone result and "
        "omitted the rest.",
    )
    add(
        d,
        "Adding calibration wells is not free coverage. From two wells to five wells, FORCE "
        "coverage does not improve. From five to ten, coverage improves because the accepted "
        "set grows to about half the legend. A wellsite display of a six-class set is a refusal "
        "to pick, which can be the honest output, and it should be counted as a referral rather "
        "than as a success of the same kind as a singleton that contains the truth.",
    )
    add(
        d,
        "The decoder result changes what is worth claiming. Sequence constraints are already "
        "present in the patent literature on well-log class probabilities. On this benchmark "
        "they do not raise accuracy, and they reduce it once depth context is in the features. "
        "The part that still does work is the set, used as a well-level and class-level audit, "
        "and the explicit statement that a cost-aware referral has to be locked before the test "
        "well is seen. Neighboring-facies accuracy of 0.909 is a reminder that absolute accuracy "
        "of 0.52 overstates the geological distance of a typical error, and it does not rescue "
        "the sandstone coverage of 0.54. An error into a neighbor can still cross a reservoir "
        "boundary.",
    )
    add(
        d,
        "The study uses public labeled wells, one nominal alpha, and two classifiers kept in "
        "separate result files. It does not include a new well drilled after the model was "
        "frozen, and it does not use core photographs or a stratigrapher's rejection log. "
        "The cost matrix is an assumption. Thin classes with support below a few hundred depths "
        "have noisy coverage; dolomite at 0.019 on 161 FORCE depths is a failure, and basement "
        "at 0 on 11 depths is only a count. Relative position and the marine indicator in the "
        "SEG logs are themselves interpretations, so part of the SEG skill is not from the "
        "wireline curves alone.",
    )

    heading(d, "6. Conclusions")
    add(
        d,
        "A 90 percent conformal coverage estimated on other wells does not describe Cross H Cattle, "
        "does not describe FORCE well 16/8-1, and does not describe nonmarine sandstone, limestone, "
        "or dolomite. Ten calibration wells buy a higher average by widening the set. Depth context "
        "helps the point label and the worst SEG well; a transition decoder does not, once that "
        "context is present. The useful product of the method is the well-level and class-level "
        "coverage audit, not a single certified accuracy.",
    )
    heading(d, "Data and code")
    add(
        d,
        "SEG 2016 facies vectors are in the repository. FORCE 2020 training wells are the public "
        "competition file and are not redistributed here. research/scientific_layer.py reads the "
        "stored result files and writes results/scientific_layer.json and Figures 1–6. "
        "It does not refit the classifiers.",
    )
    heading(d, "Declarations")
    add(d, f"Author: {AUTHOR}, {AFFIL}, {EMAIL}. Sole author.")
    add(d, "Funding: none. Competing interests: none. The author is willing to review papers in this subject.")
    add(d, "An earlier manuscript (ENGEOS-D-26-00436) was declined by Energy Geoscience for insufficient scientific level. This version reports the well tail, the lithology tail, the calibration-size cost, and the decoder comparison that were missing.")
    return save(d, "StratGuard-PetroleumGeoscience-REALDATA-manuscript.docx")


def side_files():
    abstract = doc()
    add(abstract, "Abstract")
    add(
        abstract,
        "Nominal conformal coverage of 0.90 is the wrong summary for a well-log lithology model. "
        "On SEG 2016, leave-one-well-out coverage averages 0.897 and the worst well is 0.747. "
        "Nonmarine sandstone is covered at 0.539, dolomite at 0.697, and bafflestone at 0.705. "
        "Point accuracy is 0.524; neighboring-facies accuracy is 0.909. A set-constrained decoder "
        "does not beat the argmax (0.517), and with depth-context features it falls behind "
        "(0.530 against 0.556) while the worst well rises to 0.820. On 81 FORCE 2020 wells, "
        "mean coverage is 0.884, 39 wells are below 0.90, and well 16/8-1 is at 0.583. Shale is "
        "at 0.992, limestone at 0.561, and dolomite at 0.019. Moving from two to ten calibration "
        "wells raises mean coverage from 0.865 to 0.965 by expanding the median set from 1.89 to "
        "5.51 classes. The extra coverage is a wider set.",
    )
    save(abstract, "StratGuard-abstract.docx")

    highlights = doc()
    add(highlights, "Highlights")
    for line in (
        "Mean conformal coverage near 0.90 hides the worst well on both SEG 2016 and FORCE 2020.",
        "SEG nonmarine sandstone coverage is 0.539; FORCE dolomite coverage is 0.019.",
        "Thirty-nine of 81 FORCE wells fall below the nominal 0.90.",
        "Ten calibration wells raise average coverage by widening the median set to 5.51 classes.",
        "Depth context helps; a transition decoder does not, once that context is present.",
        "Neighboring-facies accuracy of 0.909 does not repair the sandstone miss.",
    ):
        add(highlights, line)
    save(highlights, "StratGuard-highlights.docx")

    keywords = doc()
    add(keywords, "Keywords")
    add(keywords, "well logs; facies; lithology; conformal prediction; FORCE 2020; SEG 2016; well generalization")
    save(keywords, "StratGuard-keywords.docx")

    cover = doc()
    add(cover, "Cover letter")
    add(cover, "6 December 2026")
    add(cover, "Editor, Petroleum Geoscience")
    add(cover, AUTHOR)
    add(cover, AFFIL)
    add(cover, EMAIL)
    add(cover, f"Manuscript: {TITLE}")
    add(
        cover,
        "Please consider this research paper. It asks whether a nominal 90 percent conformal "
        "coverage, fit on other wells, is a statement about the well and the lithology in front "
        "of the interpreter. On the SEG 2016 facies wells and the FORCE 2020 lithology wells it "
        "is not. The worst wells, nonmarine sandstone, limestone, and dolomite miss the nominal "
        "level by a wide margin, while shale and the abundant siltstones carry the average. "
        "Adding calibration wells buys coverage by enlarging the set. A sequence decoder does "
        "not improve the label once depth context is already in the features. An earlier version "
        "was declined by Energy Geoscience (ENGEOS-D-26-00436) for insufficient scientific level. "
        "This manuscript is organized around the well tail and the lithology tail rather than "
        "around a single coverage number. The cost-aware referral is reported as an illustration "
        "with the threshold fit on the test well, not as a deployable policy.",
    )
    add(cover, "I am willing to review papers in petroleum geoscience and petrophysics. There are no competing interests and no funding to declare.")
    add(cover, AUTHOR)
    save(cover, "StratGuard-cover-letter.docx")

    declaration = doc()
    add(declaration, "Declaration")
    add(declaration, f"The manuscript has one author, {AUTHOR}, {AFFIL}.")
    add(declaration, "Funding: none. Competing interests: none.")
    add(declaration, "The wells are public benchmark files. No human or animal subjects are involved.")
    save(declaration, "StratGuard-declaration.docx")


if __name__ == "__main__":
    print(manuscript())
    side_files()

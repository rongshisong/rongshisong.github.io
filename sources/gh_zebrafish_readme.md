# Zebrafish VMR and AEBR Analysis

Welcome to the online repository for the **Zebrafish Visual Motor Response (VMR) and Acoustically Evoked Behavior Response (AEBR) Analysis Pipeline**. This repository provides an R-based workflow for recoding raw activity data and analyzing behavioral responses of zebrafish larvae recorded with **ZebraLab** (ViewPoint Life Sciences). The VMR assay evaluates visual function through light-induced changes in locomotor activity, whereas the AEBR assay provides a vision-independent control for general motor function and startle behavior. The current repository includes the VMR analysis script; the AEBR protocol and analysis approach are documented below.

The pipeline is under ongoing development and may be updated to accommodate different research projects and publications. Its development is informed by the pioneering work of researchers in the VMR and AEBR fields. Please see the References section at the end of this document for further details.

## VMR Analysis

The VMR assay measures visual function by quantifying changes in the locomotor activity of zebrafish larvae in response to light onset and light offset. In the published protocol used with this pipeline (Scott et al., 2022; see Publications Using This Pipeline), larvae at 5 days post-fertilization (dpf) are tested individually in a 96-well plate using the ZebraLab system, which is isolated from outside vibration and light. Each larva is dark-adapted for 40 minutes and then exposed to three consecutive trials of light onset and light offset periods, each lasting 30 minutes. Light changes are abrupt and are not fading, and motor activity is recorded under infrared illumination with a camera. The functional tests are performed between 10 a.m. and 3 p.m.

### Analysis Workflow

The repository's [VMR Analysis_stats_v2.5.r](VMR%20Analysis_stats_v2.5.r) script performs the core VMR analysis:

1. **Raw data recoding.** The script reads ZebraLab CSV files with `time`, `animal`, and `activ` columns, removes records with `activ == 1`, counts the remaining records in each 1-second interval for wells 0–95, and writes the recoded activity to `<input>_vmr.fraction.csv`.
2. **Grouping and interval assignment.** A grouping file with `animal` and `Groups` columns assigns wells to experimental groups, and a bin-assignment file maps recording time to `StimulusGroup`, `LightGroup`, `TimeGroup` (repeat cycle), and `TimeSecond`. The script merges these assignments with the recoded activity.
3. **Activity summarization.** Mean activity and standard deviation are calculated by time and group, and combined across repeat cycles by time, group, and light condition (`Light-On` or `Light-Off`).
4. **Statistical testing.** For each predefined light-condition interval spanning the four repeat cycles, the script runs a one-way ANOVA and a Kruskal–Wallis test across the configured groups, followed by Tukey's HSD pairwise comparisons. The results are exported to `<ExpID>_ANOVA-KWrank.xlsx` and `<ExpID>_TukeyHSD.xlsx` in the experiment folder.

### Running the Script

1. Install the R packages `xlsx` and `ggplot2`, which the script loads.
2. In the folder for the experiment, provide the raw ZebraLab CSV file(s), the grouping CSV file(s), and the bin-assignment CSV file, using the input columns described above.
3. At the top of the script, set the working directory with `setwd(...)` and update `ExpID`, `binAssignment.file`, `vmr.files.combination`, `grouping_files`, and `Groups`. List raw files and grouping files in corresponding order.
4. Run the script in R. Recoded plate-level data are written to the experiment folder for each input file, and the statistical tables are written as Excel files in the same folder.

### Analysis Automation

The full VMR analysis chain has been automated as a workflow operated through a graphical interface, maintained separately from this repository. The automated workflow covers raw data recoding, grouping and light-interval mapping, activity summarization, statistical testing, plotting, report output, and multi-experiment merging. The automation has been implemented and currently remains under testing and validation. The implementation is not included in this repository; the R script in this repository provides the core recoding, grouping and interval mapping, activity summarization, and statistical-testing steps described above.

## AEBR Analysis

The AEBR assay is used alongside the VMR assay to distinguish visual dysfunction from general motor or developmental deficits. In the combined VMR/AEBR protocol, zebrafish larvae at 5 days post-fertilization (dpf) are tested individually in a 96-well plate using the ZebraLab system. For AEBR testing, larvae are adapted for 10 minutes under normal light illumination and then presented with three consecutive vibrational stimuli (200 Hz for 500 ms) at 5-minute intervals. Motor activity is recorded with the same ZebraLab imaging system used for VMR and is summarized from the raw activity data using the same activity-summarization framework. Mean activity at the onset of acoustic stimulation is compared between experimental groups and controls using Tukey's honestly significant difference (HSD) test. This provides a vision-independent measure of acoustically evoked startle behavior and general locomotor function.

## Publications Using This Pipeline

The following publications have utilized this pipeline for their research, demonstrating its application and utility in the field:

1. **ATXN2 loss of function results in glaucoma-related features supporting a role for Ataxin-2 in primary open-angle glaucoma (POAG) pathogenesis.** Shi Song Rong; Anna Larson; Janey L. Wiggs; NEIGHBORHOOD Consortium. *Vision Research*. 2025 Jan;226:108508. DOI: [10.1016/j.visres.2024.108508](https://doi.org/10.1016/j.visres.2024.108508). PMID: 39488861.
2. **A hidden structural variation in a known IRD gene: a cautionary tale of two new disease candidate genes.** Scott HA, Larson A, Rong SS, Mehrotra S, Butcher R, Chao KR, Wiggs JL, Place EM, Pierce EA, Bujakowska KM. *Cold Spring Harbor Molecular Case Studies*. 2022 Mar 24;8(2):a006131. DOI: [10.1101/mcs.a006131](https://doi.org/10.1101/mcs.a006131). PMID: 34728537.
3. **A zebrafish model system for studying the ANGPT/TIE2 pathway and glaucoma.** Shi Song Rong; Anna Larson; Janey L Wiggs. *Investigative Ophthalmology & Visual Science*. June 2022, Vol.63, 1130.
4. **Rare ATXN2 Variants in Cases with Primary Open Angle Glaucoma Cause Visual Impairment in Zebrafish.** Shi Song Rong; Anna Larson; John Simmons Borchert; Janey L Wiggs. *Investigative Ophthalmology & Visual Science*. July 2019, Vol.60, 2833.
5. **Functional annotation of glaucoma-associated ATXN2 variants using zebrafish.** Shi Song Rong; Louis R. Pasquale; Anna Larson; Kinga Maria Bujakowska; Janey L Wiggs. *Investigative Ophthalmology & Visual Science*. July 2018, Vol.59, 5157.

## References

To further explore the background and methodology behind the VMR and AEBR assays, please consult the following key references:

1. Emran, F., Rihel, J. & Dowling, J. E. **A behavioral assay to measure responsiveness of zebrafish to changes in light intensities.** *Journal of Visualized Experiments*, (20), 923. [DOI: 10.3791/923](https://doi.org/10.3791/923) (2008).
2. Liu, Y. et al. **Statistical Analysis of Zebrafish Locomotor Response.** *PLoS ONE* **10**, e0139521. [DOI: 10.1371/journal.pone.0139521](https://doi.org/10.1371/journal.pone.0139521) (2015).
3. Zeddies, D. G. & Fay, R. R. **Development of the acoustically evoked behavioral response in zebrafish to pure tones.** *Journal of Experimental Biology* **208**, 1363-1372. [DOI: 10.1242/jeb.01534](https://doi.org/10.1242/jeb.01534) (2005).
4. Faria, M., Prats, E., Novoa-Luna, K. A., Bedrossiantz, J., Gómez-Canela, C., Gómez-Oliván, L. M. & Raldúa, D. **Development of a vibrational startle response assay for screening environmental pollutants and drugs impairing predator avoidance.** *Science of the Total Environment* **650**, 87-96. [DOI: 10.1016/j.scitotenv.2018.08.421](https://doi.org/10.1016/j.scitotenv.2018.08.421) (2019).

## Contact

For further information or inquiries, please contact:

**Shi Song Rong**  
Massachusetts Eye and Ear  
Harvard Medical School  
Mass General Brigham  
Boston, MA, USA

Email: [shisong_rong@meei.harvard.edu](mailto:shisong_rong@meei.harvard.edu)

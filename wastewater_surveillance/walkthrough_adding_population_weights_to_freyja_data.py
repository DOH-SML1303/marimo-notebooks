import marimo

__generated_with = "0.23.16"
app = marimo.App(
    width="medium",
    app_title="",
    layout_file="layouts/walkthrough_adding_population_weights_to_freyja_data.slides.json",
    html_head_file="",
)


@app.cell(hide_code=True)
def _():
    import marimo as mo
    import pandas as pd
    import numpy as np
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from datetime import datetime, timedelta
    import seaborn as sns
    import geopandas as gpd

    return Line2D, gpd, mo, pd, plt, sns


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Walkthrough of Adding Population Weights to SARS-CoV-2 Wastewater Variant Proportions
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## About This Notebook

    This notebook documents the step-by-step process of computing **population-weighted variant proportions** for SARS-CoV-2 wastewater surveillance in Washington State.

    It was developed to:

    - **Standardize** the method for weighting Freyja outputs by population served
    - **Ensure reproducibility** and transparency of analytic decisions
    - **Support public health interpretation** of wastewater variant trends
    - **Serve as an educational resource** for epidemiologists, analysts, and data scientists

    The notebook includes:

    - Description of the biological and sampling context
    - Justification for each analytical transformation
    - Use of an example dataset for validation
    - Python implementation with validation steps
    - Visual outputs for time trends and geographic comparisons

    **Authored by:** Steph Lunn, MPH, MS
    Molecular Epidemiology Program
    Washington State Department of Health
    Spring – Summer 2025 <br>
    stephanie.lunn@doh.wa.gov

    >**Note on Structure**
    >
    > This notebook is not designed to be strictly linear. It follows the natural flow of a real investigative process — with iterations, validations, and reflections built in.
    >
    > The goal is to transparently document how population-weighted variant proportions were developed and validated, including the challenges and decisions made along the way.
    >
    > **Process Overview:** <br>
    >
    >🧩 **Problem** → 🛠️ **Build Method** → ✅ **Test Method** → 🔍 **Reflect** → 📊 **Visualize** → 📘 **Wrap Up**
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Table of Contents

    - [About This Notebook](#about-this-notebook)
    - [Introduction and Background](#introduction-and-background)
    - [Method](#method)
    - [Analytic Goal](#analytical-goal)
    - [Challenges, Lessons Learned, and Validation](#challenges-lessons-learned-and-validation)
    - [Visualizing Population-Weighted Results](#visualizing-population-weighted-results)
    - [Conclusion and Implications](#conclusion-and-implications)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Introduction and Background:

    ### Why Wastewater Sequencing Surveillance?

    Wastewater-based epidemiology (WBE) is a powerful public health tool that allows us to monitor the spread of pathogens like SARS-CoV-2 at a **population scale**. Unlike clinical testing, which relies on individual testing and reporting, wastewater surveillance captures pooled viral signals shed into the sewage system by entire communities.

    This approach enables:

    - **Passive surveillance** — no action required from individuals
    - **Early detection** of emerging variants before widespread clinical identification
    - **Unbiased monitoring** — including asymptomatic or under-tested populations
    - **Community-level tracking** of variant dynamics, even when clinical testing declines

    ---

    ### How It Differs from Clinical Whole Genome Sequencing (WGS)

    While both methods rely on sequencing viral genomes, the **sample source and data resolution differ:**

    | Feature                      | Clinical WGS                    | Wastewater Sequencing           |
    |-----------------------------|----------------------------------|---------------------------------|
    | Sample type                 | Individual nasal/oral swab       | Sewage from community systems   |
    | Resolution                  | Single-person level              | Aggregated population signal    |
    | Use case                    | Patient-level diagnostics        | Community-level surveillance    |
    | Bias                        | Skewed by test access/behavior   | More representative             |

    In clinical WGS, each sequence comes from a single person. In wastewater, each sample reflects viral RNA from **thousands of individuals**, mixed and degraded to varying degrees — which means we don’t get individual consensus genomes. Instead, we rely on **deconvolution algorithms**, a mathematical technique to "unblur" signals in a mixed sample, to estimate **variant proportions** from mixed reads.

    ---

    ### What Wastewater Sequencing Can Tell Us

    From a public health and genomics standpoint, wastewater sequencing offers:

    - **Quantitative data on circulating variants** — even rare or emerging ones
    - **Temporal trends** in variant prevalence (e.g., how fast new lineages take over)
    - **Geographic comparisons** of variant distribution between regions or counties
    - **Sentinel alerts** for novel or concerning mutations before clinical confirmation

    Because the data is aggregated and semi-quantitative, wastewater sequencing doesn’t allow for case-level phylogenetic trees. However, it’s extremely useful for **tracking variant emergence, dominance, and fade-out** across broad populations.

    ---

    ### Wastewater Surveillance for SARS-CoV-2 in Washington State

    In Washington State, the Department of Health has implemented an ongoing wastewater surveillance program to monitor SARS-CoV-2 variant dynamics. Samples are collected from wastewater treatment plants across the state and sequenced at the Washington State Public Health Laboratory (WA PHL).

    Freyja — a specialized tool for estimating variant proportions from metagenomic data — is used to infer the **relative abundance of SARS-CoV-2 lineages** from mixed sequencing reads. The lineage calls are then **mapped to CDC-style disaggregated variant names**, allowing us to compare findings against national trends and Nowcast estimates.

    ### Purpose

    This notebook focuses on computing **population-weighted variant prevalence** from those Freyja outputs — ensuring that the estimates reflect **how many people** each sample site actually represents.

    ---

    ## Method:

    ### Dataset Overview

    To calculate statewide SARS-CoV-2 variant prevalence from wastewater samples, I worked with a cleaned dataset composed of three merged sources:

    - `ww_master.csv` – raw Freyja outputs and metadata
    - `ww_lineage_classifications.csv` – maps detailed lineages to parent variants (CDC disaggregated names)
    - `sample_site-counties.csv` – sample site metadata, including population size

    After merging, I created a `Week` variable from sample dates and added `variant` names and `population` values. The dataset was not analysis-ready at first — these joins and transformations were necessary for applying any kind of epidemiologically meaningful aggregation.

    ---

    ## Analytical Goal

    The Wastewater team wanted **statewide variant proportions weighted by the population** served at each site. Without population weighting, a small site in a rural county could carry the same weight as a dense urban metro. To ensure representativeness, I needed to apply a formula that factored in population size:

    ---

    Here's the processed dataset that is ready for analysis:
    """)
    return


@app.cell(hide_code=True)
def _(pd):
    # files
    master = "data/ww_master.csv"
    classifications = "data/ww_lineage_classifications.csv"
    sites = "data/sample_site-counties.csv"

    # read in the files
    master_line_list = pd.read_csv(master, low_memory=False)
    lineage_classifications = pd.read_csv(classifications)
    sample_sites = pd.read_csv(sites)

    # Working with dates
    # set to datetime
    master_line_list['Sample_Collection_Date'] = pd.to_datetime(master_line_list['Sample_Collection_Date'])

    # grab recent data since 2024
    data = master_line_list.loc[(master_line_list['Sample_Collection_Date'].dt.year >= 2024) & (master_line_list['Sample_Collection_Date'].dt.year <= 2025)]

    data['Week'] = data['Sample_Collection_Date'].dt.strftime('%Y-W%U')

    # add lineages
    # Merge with lineage classifications to add parent lineage and hex code
    new_df = data.merge(lineage_classifications[['wastewater_variant_name', 'lineage_extracted', 'hex_code']], 
                      how='left', left_on='Variant_name', right_on='lineage_extracted'
                     ).rename(columns={'wastewater_variant_name': 'variant'})  # Rename for clarity

    # add sample sites
    previously_used_df = new_df.merge(
        sample_sites[['Sample_Site', 'county', 'latitude', 'longitude', 'population']],
        how='left', on='Sample_Site'
        )

    #df['population'] = df['population'].round()

    #df.head(10)
    return


@app.cell
def _(pd):
    df = pd.read_csv('250617_ww_data.csv')
    df.head(10)
    return (df,)


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    There is a formula that allows us to add population-weights to the variant proportions, so this is what I would need to use on the dataset.

    ###  Weighted Average of a Lineage

    **Mathematical Notation**

    ## Lᵢ = (Σⁿˢⱼ₌₁ [Pᵢⱼ × Nⱼ]) / (Σⁿˢⱼ₌₁ Nⱼ)

    Where:
    - Lᵢ = Weighted average of lineage *i*
    - Pᵢⱼ = Proportion of lineage *i* at site *j*
    - Nⱼ = Population served by site *j*
    - Σⁿˢⱼ₌₁ = Summation from site *j = 1* to *Nₛ* (total number of sites)

    ---

    **Text formula version:**

    Weighted average of a lineage =
    (sum of [proportion of the lineage at site *j* × population of site *j*]) ÷ (sum of populations across all sites)

    ___

    **Plain-language version:**

    The weighted average of a lineage is calculated by summing the product of the lineage’s proportion at each site and that site’s population, then dividing by the total population across all sites.

    ---

    Now that I had the formula it was really helpful because I had an idea of what to do. However, given the dataset, I couldn't directly apply the formula. There were a lot considerations that I had to account for, essentially the assumptions of the data set. I created an example dataset in likeness of the structure of the real dataset, but as I progressed with this analysis I learned that there were other things that I had to account for.

    Some of the initial considerations that I had:

    **1. Weekly Aggregation**

    - Needed to calculate variant proportions separately for each week

    - I wanted to get the weekly proportions of SARS-CoV-2 in the wastewater

    **2. Statewide Aggregation**

    - Needed to aggregate the data to get state level proportions

    -  The raw data includes proportions from different sites in different counties in Washington state, but I wanted to calculate the proportion of variants in the wastewater by week for at the state level.

    **3. Non-uniform Sampling**

    - Some sites were sampled multiple times per week, others not at all

    - For example take four sites A, B, C, D for a given week: Site A may have been sampled three times in a week, but site B may have only been sampled once. On the otherhand, sites C and D may not have been sampled that week. The following week could be different, where sites A and B may have been sampled twice whereas sites C and D may have only been sampled once.

    **4. Heteroskedastic Lineage Presence**

    - Lineages appear/disappear inconsistently across sites and time



    **5. Real dataset reflects only variants that have been detected in a sample**

    - Variants inconsistently appear in samples across time; if a variant was not detected in a sample it will not be present in the raw dataset.

    - For example, Variant *i* may have been sampled once in a week at a site that was sampled three times this week. The following week that variant may not be present in any of the sequenced samples.

    **6. Population Data Integration**

    - Required merging population and metadata from other files to support the formula

    - The data is not an "ready-for-analysis" format when I get it. There's multiples sources of input for the final data, and then that data will also have to be manipulated and transformed for analysis.

    - Additionally, since there were many variants for a given week, we had to aggregate lineages with parent lineages, specifically using the lineages that have been disaggregated by the CDC's variant proportion tracker.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    To put things into put things into perspective, these considerations are essentially the **biological realities** of the data that, if not accounted for in the analysis, could potentially lead to incorrect, invalid, and misleading results.

    ### Creating an Example Dataset

    To validate my approach before applying it to the full dataset, I created a small, hand-crafted example dataset that mirrors the structure and behavior of the real data.

    The real dataset is large, complex, and shaped by many biological and sampling-specific factors. Because of that, one of my initial concerns was this:
    **How would I know if the results from my Python function were actually correct?**

    Rather than starting directly with the full dataset, I wanted to work through the logic manually first — by designing a simplified example that I could compute by hand. This example dataset serves two key purposes:

    1. **As a reference or answer key** – I manually calculated the expected outputs (e.g., average proportions, weighted sums) and used them to verify the results of the function.
    2. **As a visual and conceptual guide** – Working with the data in a spreadsheet helped me visualize each step of the calculation and understand what the code would need to do.

    ---

    ### Structure and Features of the Example Dataset

    The dataset includes the following variables:

    - `Lab_ID` – unique identifier for each sample
    - `Sample_Site` – the site from which the sample was collected
    - `Variant` – the SARS-CoV-2 lineage identified
    - `Proportion` – the proportion of the variant within that sample
    - `Population` – population served by the sample site
    - `Week` – ISO week label
    - `County` – geographic region of the sample site

    I limited the dataset to **two weeks** of data to keep it manageable for manual validation, but I intentionally designed it to reflect the data characteristics found in the real dataset. These include:

    - Four sample sites, three of which were sampled in the first week. In the second week, all four sites were sampled — three of them twice, and one only once.

    - Five SARS-CoV-2 variants in total. For example:

    &nbsp; &nbsp; &nbsp;  - **BA.1** is present in the first week but **absent in the second**

    &nbsp; &nbsp; &nbsp;  - **BA.3** appears for the first time in the second week

    - One variant is detected **only once** at a site that was sampled twice in the same week — and does not appear at any other site that week

    - Three counties are represented:

    &nbsp; &nbsp; &nbsp;   - One of the counties has **two sample sites** and a **larger total population**, adding weight to its influence in the population-weighted calculation

    - Variants that appear **inconsistently across replicates**, or are **absent entirely** from some sites for a given week


    ---


    By ensuring my Python function could reproduce the expected results on this smaller dataset, I could be less skeptical and more convinced that the logic and implementation were correct, and that the same method would hold up when scaled to the full dataset with all its variability and complexity.

    Example Dataset:
    """)
    return


@app.cell(hide_code=True)
def _(pd):
    example = pd.read_csv("mep/example_dataset.csv")
    example
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### What About Sites That Were Sampled Multiple Times Per Week?

    One of the first challenges I had to solve was how to deal with sites that were **sampled more than once per week**.

    If I applied the population-weighted formula directly to each individual sample’s variant proportion, it would incorrectly count the **site population multiple times** — once for each replicate — inflating its influence in the weekly average.

    To avoid this, the correct approach is to calculate the **average proportion of a variant at each site for a given week**, and then apply the population weight **once** to that average.

    ---

    Checking to see which sites have been sampled multiple times a week:
    """)
    return


@app.cell(hide_code=True)
def _(df):
    # Count unique lab_ids for each site-date pair
    lab_id_counts = df.groupby(['Sample_Site', 'Week'])['Lab_ID'].nunique().reset_index(name='num_lab_ids')

    # Filter to only rows where there were multiple lab_ids (i.e., multiple samples)
    multiple_samples = lab_id_counts[lab_id_counts['num_lab_ids'] > 1]

    # Display the result
    multiple_samples
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Working with the Example Dataset

    #### The Same Logic as Weighted Final Grades

    This process reminded me of how I calculate final grades in my Cell Biology course, where each category of assignments contributes a different percentage to the final grade:

    ###  Grade Breakdown – Cell Biology

    | Assignment Type                               | Weight (%) |
    |-----------------------------------------------|------------|
    | Exams                                          | 45%        |
    | Lecture assignments                           | 9%         |
    | Video presentation                            | 3%         |
    | Participation points                          | 8%         |
    | Pre-lab assignments                           | 11%        |
    | Lab exercises, assignments, and quizzes       | 22%        |
    | Lab responsibility points                     | 2%         |
    | **Total**                                     | **100%**   |

    In this system, exams are worth **45%** of the final grade. So if a student scores perfectly on all their exams, their exam average contributes **45 points out of 100** to their final score.

    But here's the key: I **average** the exam scores first — I don’t apply the 45% weight to each individual exam score.

    ---

    ###  Example: Calculating a Student’s Weighted Exam Grade

    Suppose a student has five exams, and I drop the lowest score (a common practice):

    | Exam          | Points Earned | Total Points | Percentage |
    |---------------|---------------|---------------|------------|
    | Exam 1*       | 82            | 110           | 74.5%      |
    | Exam 2        | 96            | 105           | 91.4%      |
    | Exam 3        | 100           | 113           | 88.5%      |
    | Exam 4        | 91            | 94            | 96.8%      |
    | Final Exam    | 103           | 115           | 89.6%      |

    > *Exam 1 dropped*

    **Step 1: Average the remaining percentages**

    91.4 + 88.5 + 96.8 + 89.6 = **366.3**
    366.3 ÷ 4 = **91.575**

    **Step 2: Apply the 45% weight**

    91.575 × 0.45 = **41.2**

    So the weighted contribution of exams to this student’s final grade is **41.2 out of 100**.

    ---

    ###  Applying the Same Logic to Wastewater Data

    This is exactly how I approached the variant data:

    - Each **sample** at a site during a given week is like an individual exam
    - The **average variant proportion** per site-week is like the average exam score
    - The **site population** is the weight applied after averaging

    Just like I don’t apply the exam weight to each individual test score, I don’t apply population weight to each individual sample.
    I first compute the **average** variant proportion per site-week, and **then** apply the population weighting.

    This grading analogy helped solidify what the function needed to do in Python:
    **Group by site and week → average across replicates → apply population weights**.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Calculating the Statewide Weighted Average Proportion of a Variant

    To estimate statewide variant proportions using the population-weighted formula, I first needed to calculate the **average proportion of each variant at each site per week**.

    This involved grouping variant proportions **by site and by week**, and dividing the total by the number of times that site was sampled in that week.

    ---

    ### Why This Matters

    As discussed in Considerations 3 through 5:
    - Some sites are sampled multiple times per week
    - Some variants appear inconsistently across samples
    - Some variant-site-week combinations are entirely absent in the raw data

    If these aren’t accounted for, we risk **biasing the averages** — either by overrepresenting heavily sampled sites or ignoring the absence of variants.

    ---

    ### Example: Raw Data from Week 2022-01

    Here’s a simplified slice of the example dataset:

    | Lab_ID | Site | Variant | Proportion | Pop | Week     | County   |
    |--------|------|---------|------------|-----|----------|----------|
    | 101    | A    | BA.1    | 0.2        | 300 | 2022-01  | ruby     |
    | 101    | A    | BA.2    | 0.3        | 300 | 2022-01  | ruby     |
    | 101    | A    | BA.4    | 0.2        | 300 | 2022-01  | ruby     |
    | 101    | A    | BA.5    | 0.3        | 300 | 2022-01  | ruby     |
    | 104    | A    | BA.1    | 0.4        | 300 | 2022-01  | ruby     |
    | 104    | A    | BA.2    | 0.3        | 300 | 2022-01  | ruby     |
    | 104    | A    | BA.4    | 0.3        | 300 | 2022-01  | ruby     |
    <!-- BA.5 missing in Lab_ID 104 -->

    In this example, Site A was sampled **twice** during Week 2022-01. The first sample (Lab_ID 101) included BA.5 at a proportion of 0.3, while the second sample (Lab_ID 104) did not detect BA.5 at all.

    ---

    ### What Happens if We Ignore the Missing Variant?

    If we average only the detected values, we get:

    &nbsp;&nbsp;&nbsp;&nbsp;BA.5 average = 0.3 / 1 = 0.3

    But this is incorrect. BA.5 wasn’t detected in the second sample, so we must treat it as a **zero**:

    &nbsp;&nbsp;&nbsp;&nbsp;BA.5 average = (0.3 + 0.0) / 2 = 0.15
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### How to Handle This Programmatically : Cartesian Product

    To ensure all variants are counted, even when not detected in every sample, we would need to create a Cartesian Product.

    A **cartesian product** is a mathematical operation that returns **all possible combinations** of elements from two or more sets.

    In the context of this dataset, the cartesian product refers to creating **every possible combination of:**

    - Sampling Site

    - Week

    - Variant

    This ensures that even if a variant is **not detected** at a particular site in a given week, it will still be represented in the dataset with a proportion of **0**, rather than being excluded entirely.

    I created a **cartesian product** of:

    - All unique `Lab_ID`s in the dataset
    - All weeks in the dataset
    - All known variants observed across the dataset

    This guarantees that **every sample-variant pair exists** in the data. If a variant wasn’t observed in a sample, its proportion is set to **0.0**.

    ---

    ### Why This Step Is Essential

    This ensures that:
    - Variant averages per site-week reflect **true absence**, not **missing data**
    - Sites aren’t overrepresented due to sampling frequency
    - Downstream weighted calculations remain accurate

    Once this step is complete, I have the **correct average variant proportions per site per week** — ready to be scaled by site population in the next phase.


    #### Example: Site A, Week 2022-01 (Before Cartesian Product)

    | Lab_ID | Site | Variant | Proportion | Week     |
    |--------|------|---------|------------|----------|
    | 101    | A    | BA.1    | 0.2        | 2022-01  |
    | 101    | A    | BA.2    | 0.3        | 2022-01  |
    | 101    | A    | BA.4    | 0.2        | 2022-01  |
    | 101    | A    | BA.5    | 0.3        | 2022-01  |
    | 104    | A    | BA.1    | 0.4        | 2022-01  |
    | 104    | A    | BA.2    | 0.3        | 2022-01  |
    | 104    | A    | BA.4    | 0.3        | 2022-01  |
    <!-- BA.5 missing in sample 104 -->

    ---

    ####  After Cartesian Product Fill

    | Site | Week     | Variant | Proportion |
    |------|----------|---------|------------|
    | A    | 2022-01  | BA.1    | 0.2        |
    | A    | 2022-01  | BA.2    | 0.3        |
    | A    | 2022-01  | BA.4    | 0.2        |
    | A    | 2022-01  | BA.5    | 0.3        |
    | A    | 2022-01  | BA.1    | 0.4        |
    | A    | 2022-01  | BA.2    | 0.3        |
    | A    | 2022-01  | BA.4    | 0.3        |
    | A    | 2022-01  | BA.5    | 0.0        ← *explicitly added*

    ---
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### Proceeding with the Process

    When I went to write the Python function, I made sure to include a line of code that creates a **cartesian product**. This step was important to make sure that every variant was represented at every site and week, even if it wasn’t detected — so that those missing values could be filled with `0.0`.

    Once that was in place, I could move forward with calculating the **average proportion of each variant at each site for each week**.

    This average is calculated by summing the proportions of a variant across all samples from a site in a week, and dividing by the number of times that site was sampled — **including zeros for variants that weren’t detected**.

    ---

    ### Average Variant Proportions at Site A by Week

    | Site | Week     | Variant | Average Proportion | Population |
    |------|----------|---------|---------------------|------------|
    | A    | 2022-01  | BA.1    | 0.30                | 300        |
    | A    | 2022-01  | BA.2    | 0.30                | 300        |
    | A    | 2022-01  | BA.3    | 0.00                | 300        |
    | A    | 2022-01  | BA.4    | 0.25                | 300        |
    | A    | 2022-01  | BA.5    | 0.15                | 300        |
    | A    | 2022-02  | BA.1    | 0.00                | 300        |
    | A    | 2022-02  | BA.2    | 0.30                | 300        |
    | A    | 2022-02  | BA.3    | 0.25                | 300        |
    | A    | 2022-02  | BA.4    | 0.45                | 300        |
    | A    | 2022-02  | BA.5    | 0.00                | 300        |

    ---

    ### Sanity Check: Do the Proportions Sum to 1?

    One of the things I checked manually — and later verified in code — was that **the average proportions should always sum to 1 for each site and week**.

    Here’s that same table with totals included to verify:

    | Site | Week     | Variant | Average Proportion | Population |
    |------|----------|---------|---------------------|------------|
    | A    | 2022-01  | BA.1    | 0.30                | 300        |
    | A    | 2022-01  | BA.2    | 0.30                | 300        |
    | A    | 2022-01  | BA.3    | 0.00                | 300        |
    | A    | 2022-01  | BA.4    | 0.25                | 300        |
    | A    | 2022-01  | BA.5    | 0.15                | 300        |
    | **A**| **2022-01**  | **Total** | **1.00**              |            |
    | A    | 2022-02  | BA.1    | 0.00                | 300        |
    | A    | 2022-02  | BA.2    | 0.30                | 300        |
    | A    | 2022-02  | BA.3    | 0.25                | 300        |
    | A    | 2022-02  | BA.4    | 0.45                | 300        |
    | A    | 2022-02  | BA.5    | 0.00                | 300        |
    | **A**| **2022-02**  | **Total** | **1.00**              |            |

    Making sure the proportions summed to 1 at this step was an important check to confirm that both the cartesian product and averaging steps were working correctly.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### Applying Site Population Weights

    After calculating the **average proportion of each variant** at each site for each week, the next step was to apply **site population weights**.

    This means multiplying the average proportion by the site’s population — which gives us the **weighted sum** for each variant at that site-week.

    This step corresponds to the numerator of the population-weighted formula:

    **Weighted average = (Σ [average proportion × site population]) / (Σ site population)**

    ---

    ### Example: Weighted Sums at Site A

    Here’s what this looks like using the example dataset:

    | Site | Week     | Variant | Average Proportion | Population | Weighted Sum |
    |------|----------|---------|---------------------|------------|---------------|
    | A    | 2022-01  | BA.1    | 0.30                | 300        | 90.0          |
    | A    | 2022-01  | BA.2    | 0.30                | 300        | 90.0          |
    | A    | 2022-01  | BA.3    | 0.00                | 300        | 0.0           |
    | A    | 2022-01  | BA.4    | 0.25                | 300        | 75.0          |
    | A    | 2022-01  | BA.5    | 0.15                | 300        | 45.0          |
    | **A**| **2022-01** | **Total** | **1.00**           |            | **300.0**     |
    | A    | 2022-02  | BA.1    | 0.00                | 300        | 0.0           |
    | A    | 2022-02  | BA.2    | 0.30                | 300        | 90.0          |
    | A    | 2022-02  | BA.3    | 0.25                | 300        | 75.0          |
    | A    | 2022-02  | BA.4    | 0.45                | 300        | 135.0         |
    | A    | 2022-02  | BA.5    | 0.00                | 300        | 0.0           |
    | **A**| **2022-02** | **Total** | **1.00**           |            | **300.0**     |

    ---

    ### Sanity Check: Do Weighted Sums Match the Population?

    For each site and week, the **sum of the weighted sums should equal the site’s population**.

    This is a key validation step I included in both my manual calculations and my Python function. If this check fails, it means something went wrong — such as proportions not summing to 1 or population values being duplicated or misapplied.

    ---

    ### Why This Matters

    This kind of check is easy to overlook — but it’s critical. In the real dataset, small issues like:

    - Missing variant combinations
    - Uneven replicate counts
    - Population mismatches

    can cause **big problems** in the final outputs.

    By building this check into the example dataset — which serves as my answer key — I could less skeptical and more convinced that my code was doing exactly what I expected before applying it to the full dataset.

    ---
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### The weighted average of a lineage for a week at a sample site

    After calculating the weighted sum of each variant it was time to calculate the weighted average proportion of a variant at a sample site. I would aggregate the weighted sum of of a variant across **all* sites and divide it by the total population that was sampled that week.

    ####  Site-Level and Total Weighted Averages by Variant – Week 2022-01

    | Week     | Variant | A_avg_proportions | A_weighted_sums | B_avg_proportions | B_weighted_sums | C_avg_proportions | C_weighted_sums | Weight Total | Total Pop | Weighted Avg |
    |----------|---------|-------------------|------------------|-------------------|------------------|-------------------|------------------|---------------|------------|----------------|
    | 2022-01  | BA.1    | 0.30              | 90               | 0.30              | 120              | 0.425             | 212.5            | 422.5         | 1200       | 0.3521         |
    | 2022-01  | BA.2    | 0.30              | 90               | 0.20              | 80               | 0.325             | 162.5            | 332.5         | 1200       | 0.2771         |
    | 2022-01  | BA.3    | 0.00              | 0                | 0.00              | 0                | 0.000             | 0.0              | 0.0           | 1200       | 0.0000         |
    | 2022-01  | BA.4    | 0.25              | 75               | 0.50              | 200              | 0.250             | 125.0            | 400.0         | 1200       | 0.3333         |
    | 2022-01  | BA.5    | 0.15              | 45               | 0.00              | 0                | 0.000             | 0.0              | 45.0          | 1200       | 0.0375         |
    |          | **Sum** | **1.00**          | **300**          | **1.00**          | **400**          | **1.000**         | **500.0**        | **1200**      |            | **1.0000**     |

    After calculating the weighted average proportion of a variant for a week across all sites, I would have to do another sanity check and verify that the sum of the weighted proportion equals to 1, like so in the table above.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    It took a lot of troubleshooting as well as trial and error but the python function that I developed looks like this (see below). One of the things that I want to point out is that I've added `print()` statements after every code command. This was to check what the code was doing at each step. Normally, when troubleshooting you'll want to use `print()` statements to debug your code and see what it's doing. The `print()` statements can be removed in the final version of the script.

    ```
    def calculate_weighted_variant_prevalence_test(df: pd.DataFrame) -> pd.DataFrame:
        "\""
        Calculate population-weighted variant prevalence per week using raw summed proportions
        divided by replicate count per site-week to get average proportions.
        "\""
        # Step 1: Unique sample metadata
        samples = df[['Lab_ID', 'Sample_Site', 'Week', 'population']].drop_duplicates()
        print(samples)

        all_variants = df['variant'].unique()
        print(add_variant)

        # Step 2: Full Lab_ID × variant grid
        full = samples.assign(key=1).merge(
            pd.DataFrame({'variant': all_variants, 'key': 1}), on='key'
        ).drop(columns='key')
        print(full)

        # Step 3: Merge in raw proportions
        df_key = df[['Lab_ID', 'variant', 'Variant_proportion']]
        full = full.merge(df_key, on=['Lab_ID', 'variant'], how='left')
        print(full)

        # Step 4: Fill missing variant proportions with 0
        full['Variant_proportion'] = full['Variant_proportion'].fillna(0)
        print(full)

        #  Step 5: Sum Variant_proportions per Sample_Site × Week × Variant
        summed_variant = (
            full.groupby(['Sample_Site', 'Week', 'variant'], as_index=False)
            .agg(sum_proportion=('Variant_proportion', 'sum'))
        )
        print(summed_variant)

        #  Step 6: Count unique Lab_IDs per Sample_Site × Week
        sample_counts = (
            full[['Sample_Site', 'Week', 'Lab_ID']].drop_duplicates()
            .groupby(['Sample_Site', 'Week'], as_index=False)
            .agg(n_samples=('Lab_ID', 'count'))
        )
        print(sample_counts)

        # Step 7: Merge in replicate counts
        summed_variant = summed_variant.merge(sample_counts, on=['Sample_Site', 'Week'], how='left')

        # Step 8: Compute avg_proportion = sum / n_samples
        summed_variant['avg_proportion'] = summed_variant['sum_proportion'] / summed_variant['n_samples']
        print(summed_variant)

        # Step 9: Merge in population for weighting
        pop_lookup = samples[['Sample_Site', 'Week', 'population']].drop_duplicates()
        summed_variant = summed_variant.merge(pop_lookup, on=['Sample_Site', 'Week'], how='left')


        # Step 10: Compute weighted sum = avg_proportion × population
        summed_variant['weighted_sum'] = summed_variant['avg_proportion'] * summed_variant['population']
        print(summed_variant)

        # Step 11: Aggregate weighted sums per Week × Variant
        weekly_variant_weights = (
            summed_variant.groupby(['Week', 'variant'], as_index=False)['weighted_sum'].sum()
        )
        print(weekly_variant_weights)

        # Step 12: Compute total population per week (each site counted once per week)
        total_population = (
            samples[['Week', 'Sample_Site', 'population']]
            .drop_duplicates(subset=['Week', 'Sample_Site'])  # ensures one row per site per week
            .groupby('Week', as_index=False)['population']
            .sum()
            .rename(columns={'population': 'total_population'})
        )

        print(total_population)

        # Step 13: Merge + calculate weighted average
        result = weekly_variant_weights.merge(total_population, on='Week', how='left')
        result['weighted_avg'] = result['weighted_sum'] / result['total_population']
        result['weighted_avg'] = result['weighted_avg'].round(4)
        print(result)

        return result.sort_values(['Week', 'variant']).reset_index(drop=True)[['Week', 'variant', 'weighted_sum', 'total_population', 'weighted_avg']]

    ```
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Challenges, Lessons Learned, and Validation
    ### Issues encountered along the way

    While developing the Python function to compute population-weighted variant proportions, I ran into several key challenges that required debugging and iterative refinement:

    1. Computing Total Population per Week

    Initially, I had trouble calculating the correct total population for each week. I realized that I needed to count each **site only once per week**, even if it had been sampled multiple times. Failing to do this would inflate the denominator in the weighted average calculation and bias the results downward. This led to a key correction where I used `.drop_duplicates()` on `Sample_Site` and `Week` before aggregating.

    2. Missing Variants and Cartesian Products

    Some variants were not detected in every sample, which meant they were **missing entirely** from certain site-week combinations. To account for this, I needed to generate a **cartesian product** of all `Lab_ID × variant` pairs to ensure that undetected variants were explicitly represented with a value of 0 — not just silently dropped from the calculation.

    3. Replicate Averaging

    Many sites were sampled **multiple times per week**, so I had to be careful to **average** the variant proportions across those replicates before applying population weights. Initially, I mistakenly summed the proportions instead of averaging them, which overrepresented heavily sampled sites.

    4. Verifying Proportions Summed to 1

    Throughout development, I had to continually validate that:

    - Average proportions per site-week summed to **~1.0**

    - Weighted sums across all sites summed to the **total population**

    - Weighted averages per week summed to **~1.0** for all variants

    These were critical sanity checks to confirm the logic was working as intended.

    5. Using an Example Dataset as a Truth Set

    To catch logic bugs, I manually calculated variant averages and weighted values using a using my example dataset. I am really glad I decided to use an example dataset to test things out as this acted as a reference ("answer key") to validate that the function was producing correct results — especially when debugging rounding behavior and edge cases involving absent variants. Doing this was especially crucial because I didn't have an answer key for the real dataset, so I had to be skeptical of whether the numbers I was calculating were actually correct.

    ---

    These challenges, while frustrating at times, ultimately helped me ensure that the method I developed is both accurate and scalable for application to real wastewater surveillance data.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Applying the function to the dataset

    The next step was to apply the function to the dataset.
    """)
    return


@app.cell(hide_code=True)
def _(df, pd):
    def calculate_weighted_variant_prevalence_test(df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate population-weighted variant prevalence per week using raw summed proportions 
        divided by replicate count per site-week to get average proportions.
        """
        # Step 0: round population to whole number
        df['population'] = df['population'].round()

        # Step 1: Unique sample metadata
        samples = df[['Lab_ID', 'Sample_Site', 'Week', 'population']].drop_duplicates()
        #print(samples)

        all_variants = df['variant'].unique()

        # Step 2: Full Lab_ID × variant grid
        full = samples.assign(key=1).merge(
            pd.DataFrame({'variant': all_variants, 'key': 1}), on='key'
        ).drop(columns='key')

        # Step 3: Merge in raw proportions
        df_key = df[['Lab_ID', 'variant', 'Variant_proportion']]
        full = full.merge(df_key, on=['Lab_ID', 'variant'], how='left')

        # Step 4: Fill missing variant proportions with 0
        full['Variant_proportion'] = full['Variant_proportion'].fillna(0)

        #  Step 5: Sum Variant_proportions per Sample_Site × Week × Variant
        summed_variant = (
            full.groupby(['Sample_Site', 'Week', 'variant'], as_index=False)
            .agg(sum_proportion=('Variant_proportion', 'sum'))
        )
        #print(summed_variant)

        #  Step 6: Count unique Lab_IDs per Sample_Site × Week
        sample_counts = (
            full[['Sample_Site', 'Week', 'Lab_ID']].drop_duplicates()
            .groupby(['Sample_Site', 'Week'], as_index=False)
            .agg(n_samples=('Lab_ID', 'count'))
        )
        #print(sample_counts)
        # Step 7: Merge in replicate counts
        summed_variant = summed_variant.merge(sample_counts, on=['Sample_Site', 'Week'], how='left')

        # Step 8: Compute avg_proportion = sum / n_samples
        summed_variant['avg_proportion'] = summed_variant['sum_proportion'] / summed_variant['n_samples']
        #print(summed_variant.head(20))

        # Step 9: Merge in population for weighting
        pop_lookup = samples[['Sample_Site', 'Week', 'population']].drop_duplicates()
        summed_variant = summed_variant.merge(pop_lookup, on=['Sample_Site', 'Week'], how='left')


        # Step 10: Compute weighted sum = avg_proportion × population
        summed_variant['weighted_sum'] = summed_variant['avg_proportion'] * summed_variant['population']
        #print(summed_variant)

        # Step 11: Aggregate weighted sums per Week × Variant
        weekly_variant_weights = (
            summed_variant.groupby(['Week', 'variant'], as_index=False)['weighted_sum'].sum()
        )
        #print(weekly_variant_weights)

        # Step 12: Compute total population per week (each site counted once per week)
        total_population = (
            samples[['Week', 'Sample_Site', 'population']]
            .drop_duplicates(subset=['Week', 'Sample_Site'])  #  ensures one row per site per week
            .groupby('Week', as_index=False)['population']
            .sum()
            .rename(columns={'population': 'total_population'})
        )

        #print(total_population)
        # Step 13: Merge + calculate weighted average
        result = weekly_variant_weights.merge(total_population, on='Week', how='left')
        result['weighted_avg'] = result['weighted_sum'] / result['total_population']
        result['weighted_avg'] = result['weighted_avg'].round(4)

        # Step 14a: Enrich with hex_code
        hex_lookup = df[['variant', 'hex_code']].drop_duplicates()
        result = result.merge(hex_lookup, on='variant', how='left')

        return result.sort_values(['Week', 'variant']).reset_index(drop=True)[['Week', 'variant', 'weighted_avg', 'total_population']]
        print(result)

    weighted_proportions_test = calculate_weighted_variant_prevalence_test(df)
    weighted_proportions_test.head(10)
    return (weighted_proportions_test,)


@app.cell
def _(mo):
    mo.md(r"""
    Then doing a last check that the proportions for each week summed to 1.
    """)
    return


@app.cell
def _(weighted_proportions_test):
    check_sums = weighted_proportions_test.groupby('Week')['weighted_avg'].sum()
    check_sums.head(10)
    return (check_sums,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Is My Code Correct?

    After building the population-weighted variant prevalence function, I needed to make sure that the code was behaving exactly as I intended. Was it **correctly applying the formula**, or was there a logical error somewhere?

    The next step was to test whether the **state-level weighted average proportions** were reasonable by drilling down to the **county level**.

    ---

    ### Manual Validation at the County Level

    Going back to my example dataset, I manually computed the **weighted average proportions for each county**.

    Some counties had only one sampling site, while others had multiple. This was an intentional design choice to reflect a biological and structural reality in the real data.

    Here are a few examples of the manually computed values:

    ---

    #### County-Level Proportions – Week 2022-01 (Example Dataset)

    ##### Ruby County

    | Variant | Avg Prop | Weighted Sum | Total Pop | Weighted Avg |
    |---------|----------|---------------|------------|----------------|
    | BA.1    | 0.30     | 90            | 300        | 0.30           |
    | BA.2    | 0.30     | 90            | 300        | 0.30           |
    | BA.3    | 0.00     | 0             | 300        | 0.00           |
    | BA.4    | 0.25     | 75            | 300        | 0.25           |
    | BA.5    | 0.15     | 45            | 300        | 0.15           |

    ##### Sapphire County

    | Variant | B Avg Prop | B Wtd Sum | C Avg Prop | C Wtd Sum | Weight Total | Total Pop | Weighted Avg |
    |---------|-------------|------------|-------------|------------|----------------|-------------|----------------|
    | BA.1    | 0.30        | 120        | 0.425       | 212.5      | 332.5          | 900         | 0.3694         |
    | BA.2    | 0.20        | 80         | 0.325       | 162.5      | 242.5          | 900         | 0.2694         |
    | BA.3    | 0.00        | 0          | 0.000       | 0.0        | 0.0            | 900         | 0.0000         |
    | BA.4    | 0.50        | 200        | 0.250       | 125.0      | 325.0          | 900         | 0.3611         |
    | BA.5    | 0.00        | 0          | 0.000       | 0.0        | 0.0            | 900         | 0.0000         |

    ---

    ### Writing a Function to Automate County-Level Weights

    I wrote a function to programmatically reproduce this logic. The function:

    1. Creates a cartesian product of all sample IDs × all variants
    2. Merges in variant proportions, filling missing values with 0
    3. Averages proportions across replicates per site-week
    4. Applies population weights
    5. Aggregates weighted sums by county, week, and variant
    6. Divides weighted sums by total county population to get weighted averages

    ---
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Real Dataset: Sum of County Weighted Sums vs Statewide

    After generating a table of the weighted_sums by county I then compared the sum of the county weighted sum to the statewide weighted sum.

    ### Rounded Weighted Sums – Week 2025-W00

    | Week     | Variant     | Weighted Sum (County) | Weighted Sum (State) | Weighted Avg | State Pop |
    |----------|-------------|------------------------|------------------------|----------------|------------|
    | 2025-W00 | JN.1        | 6718.3942              | 6697.4206              | 0.0046         | 1455961    |
    | 2025-W00 | JN.1.11.1   | 0                      | 0                      | 0              | 1455961    |
    | 2025-W00 | JN.1.13     | 0                      | 0                      | 0              | 1455961    |
    | 2025-W00 | JN.1.13.1   | 0                      | 0                      | 0              | 1455961    |
    | 2025-W00 | JN.1.16     | 208129.3589            | 208056.8269            | 0.1429         | 1455961    |
    | 2025-W00 | JN.1.16.1   | 907.2129               | 873.5766               | 0.0006         | 1455961    |
    | 2025-W00 | JN.1.18     | 356.0019               | 291.1922               | 0.0002         | 1455961    |
    | 2025-W00 | JN.1.18.6   | 0                      | 0                      | 0              | 1455961    |
    | 2025-W00 | JN.1.32     | 0                      | 0                      | 0              | 1455961    |

    **A Snippet of the results**

    This led me to wonder if *rounding* was an issue and that the **scale of the numbers** might be a factor in the discrepancy.

    ---

    ### Debugging the Discrepancy

    To investigate, I returned to the example dataset and made two key changes:

    1. **Increased the precision of variant proportions**
       - From 2 decimal places to 8 decimal places
    2. **Scaled up the population values**
       - From ~300 to 300,000 or more to match the real dataset

    Here’s what the updated data looked like:

    ---

    ### Updated Example Dataset with Scaled Populations

    | Lab_ID | Sample_Site | Variant | Variant Prop | Population | Week     | County   |
    |--------|--------------|---------|----------------|-------------|----------|----------|
    | 101    | A            | BA.1    | 0.40607368      | 300000      | 2022-01  | ruby     |
    | 101    | A            | BA.2    | 0.47260516      | 300000      | 2022-01  | ruby     |
    | 101    | A            | BA.4    | 0.01614664      | 300000      | 2022-01  | ruby     |
    | 101    | A            | BA.5    | 0.10517451      | 300000      | 2022-01  | ruby     |
    | ...    | ...          | ...     | ...             | ...         | ...      | ...      |
    | 113    | D            | BA.4    | 0.46804562      | 450000      | 2022-02  | emerald  |
    | 113    | D            | BA.5    | 0.11914898      | 450000      | 2022-02  | emerald  |

    ---

    ### Effect of Scaling

    With increased precision, I found **no significant change** in the results — proportions still summed correctly.

    But once I scaled up the population values, I noticed that **some variants began to dominate the totals**, particularly in high-population counties.

    ---
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Statewide Weighted Proportions with Scaled Populations

    | Week     | Variant | Emerald Sum | Ruby Sum | Sapphire Sum | County Total | State Total | State Pop | Weighted Avg |
    |----------|---------|--------------|----------|----------------|----------------|-------------|-------------|----------------|
    | 2022-01  | BA.1    | 0            | 72528.369 | 233536.826     | 306065.195     | 306120      | 1200000     | 0.2551         |
    | 2022-01  | BA.2    | 0            | 89698.839 | 386879.428     | 476578.267     | 476520      | 1200000     | 0.3971         |
    | 2022-01  | BA.3    | 0            | 0         | 0              | 0              | 0           | 1200000     | 0              |
    | 2022-01  | BA.4    | 0            | 121996.614| 279583.746     | 401580.360     | 401640      | 1200000     | 0.3347         |
    | 2022-01  | BA.5    | 0            | 15776.177 | 0              | 15776.177      | 15720       | 1200000     | 0.0131         |

    ---

    ### What I Learned

    Scaling the population values to match the real dataset **revealed an important behavior**:

    > When population values are very large, even small shifts in variant proportions can cause noticeable differences in the final weighted averages — especially if a few sites have a disproportionate share of the population.

    This phenomenon is real and expected: **the larger the scaling factor**, the more influence any one site has. This also reinforced the importance of performing all my checks at both the site and county level — and validating the outputs at every stage.

    However, this discrepancy tends to be caused by **rounding** at any point in the process. One of the last things that I do is round the weighted average proportion to four places in both the function that computes the statewide weighted average proportions and the county weighted average proportions.

    Looking at my code, I round to 4 significant figures in Step 13

    ```
        # Step 13: Merge + calculate weighted average
        result = weekly_variant_weights.merge(total_population, on='Week', how='left')
        result['weighted_avg'] = result['weighted_sum'] / result['total_population']
        result['weighted_avg'] = result['weighted_avg'].round(4) # <------- source of discrepancy
        print(result)

    ```

    So I removed the rounding altogether, redid the steps to generate an output to compare the sum of the county weighted sums with the state sum and they finally matched!

    ### Validation Example – Week 2025-W00 (Unrounded)

    | Week     | Variant     | County Weighted Sum | State Weighted Sum |
    |----------|-------------|----------------------|---------------------|
    | 2025-W00 | JN.1        | 6718.39418756        | 6718.39418756       |
    | 2025-W00 | JN.1.11.1   | 0                    | 0                   |
    | 2025-W00 | JN.1.13     | 0                    | 0                   |
    | 2025-W00 | JN.1.13.1   | 0                    | 0                   |
    | 2025-W00 | JN.1.16     | 208129.35894871      | 208129.35894871     |
    | 2025-W00 | JN.1.16.1   | 907.21287511         | 907.21287511        |
    | 2025-W00 | JN.1.18     | 356.0018858          | 356.0018858         |
    | 2025-W00 | JN.1.18.6   | 0                    | 0                   |
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ### Removing Rounding and Applying Updated Function to Real Dataset
    """)
    return


@app.cell(hide_code=True)
def _(df, pd):
    def calculate_weighted_variant_prevalence(df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate population-weighted variant prevalence per week using raw summed proportions 
        divided by replicate count per site-week to get average proportions.
        """
        # Step 0: round population to whole number
        df['population'] = df['population'].round()

        # Step 1: Unique sample metadata
        samples = df[['Lab_ID', 'Sample_Site', 'Week', 'population']].drop_duplicates()
        #print(samples)

        all_variants = df['variant'].unique()

        # Step 2: Full Lab_ID × variant grid
        full = samples.assign(key=1).merge(
            pd.DataFrame({'variant': all_variants, 'key': 1}), on='key'
        ).drop(columns='key')

        # Step 3: Merge in raw proportions
        df_key = df[['Lab_ID', 'variant', 'Variant_proportion']]
        full = full.merge(df_key, on=['Lab_ID', 'variant'], how='left')

        # Step 4: Fill missing variant proportions with 0
        full['Variant_proportion'] = full['Variant_proportion'].fillna(0)

        #  Step 5: Sum Variant_proportions per Sample_Site × Week × Variant
        summed_variant = (
            full.groupby(['Sample_Site', 'Week', 'variant'], as_index=False)
            .agg(sum_proportion=('Variant_proportion', 'sum'))
        )
        #print(summed_variant)

        #  Step 6: Count unique Lab_IDs per Sample_Site × Week
        sample_counts = (
            full[['Sample_Site', 'Week', 'Lab_ID']].drop_duplicates()
            .groupby(['Sample_Site', 'Week'], as_index=False)
            .agg(n_samples=('Lab_ID', 'count'))
        )
        #print(sample_counts)
        # Step 7: Merge in replicate counts
        summed_variant = summed_variant.merge(sample_counts, on=['Sample_Site', 'Week'], how='left')

        # Step 8: Compute avg_proportion = sum / n_samples
        summed_variant['avg_proportion'] = summed_variant['sum_proportion'] / summed_variant['n_samples']
        print(summed_variant.head(20))

        # Step 9: Merge in population for weighting
        pop_lookup = samples[['Sample_Site', 'Week', 'population']].drop_duplicates()
        summed_variant = summed_variant.merge(pop_lookup, on=['Sample_Site', 'Week'], how='left')


        # Step 10: Compute weighted sum = avg_proportion × population
        summed_variant['weighted_sum'] = summed_variant['avg_proportion'] * summed_variant['population']
        #print(summed_variant)

        # Step 11: Aggregate weighted sums per Week × Variant
        weekly_variant_weights = (
            summed_variant.groupby(['Week', 'variant'], as_index=False)['weighted_sum'].sum()
        )
        #print(weekly_variant_weights)

        # Step 12: Compute total population per week (each site counted once per week)
        total_population = (
            samples[['Week', 'Sample_Site', 'population']]
            .drop_duplicates(subset=['Week', 'Sample_Site'])  #  ensures one row per site per week
            .groupby('Week', as_index=False)['population']
            .sum()
            .rename(columns={'population': 'total_population'})
        )

        #print(total_population)
        # Step 13: Merge + calculate weighted average
        result = weekly_variant_weights.merge(total_population, on='Week', how='left')
        result['weighted_avg'] = result['weighted_sum'] / result['total_population']

        return result.sort_values(['Week', 'variant']).reset_index(drop=True)[['Week', 'variant', 'weighted_avg', 'total_population']]

    weighted_proportions = calculate_weighted_variant_prevalence(df)
    weighted_proportions.head(10)
    return (weighted_proportions,)


@app.cell
def _(mo):
    mo.md(r"""
    Then doing a last check that the proportions for each week summed to 1.
    """)
    return


@app.cell
def _(check_sums, mo, weighted_proportions):
    check_sums_updated = weighted_proportions.groupby('Week')['weighted_avg'].sum()

    mo.vstack([mo.md("### Rounded Weighted Average Totals by Week:"), check_sums, mo.md("### Unrounded Weighted Average Totals by Week"), check_sums_updated.head(10), mo.md("You can see that by removing the rounding the weighted average totals very each week is much closer to 1, and doesn't go over 1, like 1.0002 for week 2024-W08 in the Rounded Weighted Average above")])
    return


@app.cell
def _(weighted_proportions):
    check_data = weighted_proportions[weighted_proportions['Week'] == '2024-W30']
    check_data
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Visualizing Population-Weighted Results

    With the corrected weighted averages in hand, I generated several visualizations to explore patterns in variant trends across time, geography, and prevalence. These plots help translate the numeric outputs into meaningful public health insights.
    """)
    return


@app.cell(hide_code=True)
def _(df, mo, plt, weighted_proportions):
    def pivot_to_table(weighted_proportions):
        """
        Pivot the weighted proportions into a wide format table:
        Rows = Week, Columns = Variants
        """
        pivot_table = weighted_proportions.pivot_table(
            index='Week',
            columns='variant',
            values='weighted_avg',
            fill_value=0
        )
        return pivot_table


    def plot_figure(pivot_table, df):
        """
        Plot a stacked bar chart of variant proportions by week using Freyja hex codes.

        Parameters:
        - pivot_table: result from pivot_to_table
        - df: original Freyja + lineage-merged DataFrame with 'variant' and 'hex_code'
        """
        # Build color mapping from df
        variant_colors = (
            df[['variant', 'hex_code']]
            .drop_duplicates()
            .set_index('variant')['hex_code']
            .to_dict()
        )

        # Ensure color order matches the pivot_table column order
        colors = [variant_colors.get(v, "#999999") for v in pivot_table.columns]

        # Plot
        fig, ax = plt.subplots(figsize=(12, 8))
        pivot_table.plot(
            kind='bar',
            stacked=True,
            ax=ax,
            width=0.8,
            color=colors
        )
        ax.set_xlabel('Week of Sample Collection Date')
        ax.set_ylabel('Variant Population-Weighted Proportion')
        ax.set_title('Weekly Population-Weighted SARS-CoV-2 Variant Proportions')
        ax.set_xticks(range(len(pivot_table.index)))
        ax.set_xticklabels(pivot_table.index, rotation=90, fontsize=8)
        ax.legend(
            title='Variant',
            bbox_to_anchor=(0.5, -0.2),
            loc='upper center',
            ncol=min(10, len(pivot_table.columns)),
            fontsize=8
        )
        plt.tight_layout(pad=2.0)
        plt.savefig('results/proportions_plot.jpeg')
        return fig


    pivot_table = pivot_to_table(weighted_proportions)
    proportions = plot_figure(pivot_table, df)

    mo.vstack([mo.md("""
    ### Weekly Population-Weighted SC2 Variant Proportions in the Wastewater 

    This stacked barplot show SARS-CoV-2 variant proportions weighted by population served of the sampling site, and aggregated by week. Since we only have reliable population data for sites sampled in 2024 to onward, this plot shows data from the beginning of 2024 to 2025. We have updated data to work with, so one of the next steps would be to build this function into the visualization pipeline so that we can automate generating the results.

    """), mo.image('https://raw.githubusercontent.com/DOH-SML1303/marimo-notebooks/refs/heads/main/figures/proportions_plot.jpeg', width=800)])
    return


@app.cell(hide_code=True)
def _(df, mo, pd, plt):
    def plot_variant_presence_by_week(df, start_date='2024-01-01', end_date='2025-07-31'):
        """
        Plot weekly SARS-CoV-2 variant detection timeline using presence/absence,
        colored by hex code.

        Parameters:
        - df: DataFrame with columns ['Sample_Collection_Date', 'variant', 'hex_code']
        - start_date: Start date for the timeline (default '2024-01-01')
        - end_date: End date for the timeline (default '2025-05-31')
        """
        # Step 1: Extract week and filter time range
        df['Sample_Collection_Date'] = pd.to_datetime(df['Sample_Collection_Date'], errors='coerce')
        df = df[df['Sample_Collection_Date'].between(start_date, end_date)]
        df['Week'] = df['Sample_Collection_Date'].dt.strftime('%Y-W%U')

        # Step 2: Build week list
        weeks = pd.date_range(start=start_date, end=end_date, freq='W-MON')
        week_labels = [d.strftime('%Y-W%U') for d in weeks]

        # Step 3: Create variant-to-color map
        variant_colors = (
            df[['variant', 'hex_code']].drop_duplicates()
            .set_index('variant')['hex_code'].to_dict()
        )

        # Step 4: Build presence matrix
        presence = (
            df.groupby(['variant', 'Week'])
            .size()
            .unstack(fill_value=0)
            .reindex(columns=week_labels, fill_value=0)
        )
        presence = (presence > 0).astype(int)

        # Step 5: Plot presence as color-coded squares
        fig, ax = plt.subplots(figsize=(16, 18))
        variants = presence.index.tolist()
        weeks_ordered = presence.columns.tolist()

        for row_idx, variant in enumerate(variants):
            for col_idx, week in enumerate(weeks_ordered):
                if presence.loc[variant, week] == 1:
                    color = variant_colors.get(variant, "#555555")
                    ax.scatter(col_idx, row_idx, color=color, s=100, marker='s')

        # Step 6: Format plot
        ax.set_xticks(range(len(weeks_ordered)))
        ax.set_xticklabels(weeks_ordered, rotation=90, fontsize=9)
        ax.set_xlim(-0.5, len(weeks_ordered) - 0.5)  # Add this line
        ax.set_yticks(range(len(variants)))
        ax.set_yticklabels(variants, fontsize=9)  # Reduce font size
        ax.set_ylim(-0.5, len(variants) - 0.5)
        ax.set_xlabel("Week")
        ax.set_ylabel("Variant")
        ax.set_title("Weekly Detection of SARS-CoV-2 Variants in Wastewater (Colored by Hex Code)")
        ax.grid(False)
        plt.tight_layout()
        plt.savefig('results/timeline_updated.jpeg')
        #plt.show()
        return fig


    timeline_updated = plot_variant_presence_by_week(df, start_date='2024-01-01', end_date='2025-05-31')
    timeline_updated.savefig("timeline.jpeg")

    mo.vstack([mo.md("""
    ### Timeline of Weekly Detection of SARS-CoV-2 Variants in the Wastewater

    This timeline shows the presence and absence of a variant during a given week, colored by CDC-designated hexcodes, from beginning of 2024 to the latest data that we have. A colored block indicates that the variant or a sublineage of that variant was detected that week in the wastewater; the absence of a colored block indicates that a variant or a sublineage of that variant was not detected in a given week.
    """), mo.image('https://raw.githubusercontent.com/DOH-SML1303/marimo-notebooks/refs/heads/main/figures/timeline_updated.jpeg', width=900)])
    return


@app.cell(hide_code=True)
def _(df, mo, pd, plt, weighted_proportions, weighted_proportions_test):
    def get_top_variants(weighted_proportions, num_weeks=8, top_n=3):
        df = weighted_proportions_test.copy()
        df['Week_dt'] = pd.to_datetime(df['Week'] + '-1', format='%Y-W%U-%w')

        recent_weeks_df = (
            df[['Week', 'Week_dt']]
            .drop_duplicates()
            .sort_values('Week_dt')
            .tail(num_weeks)
        )

        recent_weeks = recent_weeks_df['Week'].tolist()
        recent_data = df[df['Week'].isin(recent_weeks)]

        top_variants = (
            recent_data.groupby('variant')['weighted_avg']
            .mean()
            .sort_values(ascending=False)
            .head(top_n)
            .index
            .tolist()
        )

        return top_variants, recent_weeks


    def create_line_graph(weighted_proportions_test, top_variants, recent_weeks, df):
        # Filter to top variants and recent weeks only
        filtered = weighted_proportions[
            (weighted_proportions['variant'].isin(top_variants)) &
            (weighted_proportions['Week'].isin(recent_weeks))
        ]

        pivoted = filtered.pivot(index='Week', columns='variant', values='weighted_avg').fillna(0)
        pivoted.index = pd.to_datetime(pivoted.index + '-1', format='%Y-W%U-%w')

        variant_colors = df[['variant', 'hex_code']].drop_duplicates().set_index('variant')['hex_code'].to_dict()

        fig, ax = plt.subplots(figsize=(12, 8))
        for variant in top_variants:
            ax.plot(pivoted.index, pivoted[variant], label=variant, color=variant_colors.get(variant, 'black'))
            ax.text(
                pivoted.index[-1],
                pivoted[variant].iloc[-1],
                variant,
                fontsize=8,
                ha='left',
                va='center'
            )

        ax.set_title('Top 3 SARS-CoV-2 Variants in Wastewater (Past 8 Weeks)')
        ax.set_ylabel('Proportion')
        ax.set_xlabel('Week')
        ax.tick_params(axis='x', rotation=45)
        ax.legend(title='Variant', bbox_to_anchor=(1.05, 1), loc='upper left')
        plt.tight_layout()
        plt.savefig('results/line_graph.jpeg')
        return fig


    top_variants, recent_weeks = get_top_variants(weighted_proportions, num_weeks=8, top_n=3)
    line_graph = create_line_graph(weighted_proportions, top_variants, recent_weeks, df)
    mo.vstack([mo.md("""
    ### Top 3 SARS-CoV-2 Variants in the Wastewater (Past 8 Weeks)

    This line graph shows the variant proportions for the top three SC2 variants in the wastewater for the past eight weeks. The variants are colored by the CDC-designated hexcodes. The thing about this line graph is that it can change each time we run the report because it is contingent upon the most prevalent variant in the wastewater for the most recent weeks of the data. 
    """), mo.image('https://raw.githubusercontent.com/DOH-SML1303/marimo-notebooks/refs/heads/main/figures/line_graph.jpeg', width=800)])
    return


@app.cell(hide_code=True)
def _(df, mo, pd, plt, sns, weighted_proportions):
    def create_filtered_heatmap(weighted_proportions, df, min_percent=10, num_weeks=8):
        # Copy and compute datetime version of week
        wpt = weighted_proportions.copy()
        wpt['Week_dt'] = pd.to_datetime(wpt['Week'] + '-1', format='%Y-W%U-%w')

        # Get last N weeks chronologically
        recent_weeks_df = (
            wpt[['Week', 'Week_dt']]
            .drop_duplicates()
            .sort_values('Week_dt')
            .tail(num_weeks)
        )
        recent_weeks = recent_weeks_df['Week'].tolist()
        recent_week_dates = recent_weeks_df.set_index('Week')['Week_dt'].to_dict()

        # Filter to recent weeks
        recent_data = wpt[wpt['Week'].isin(recent_weeks)]

        # Pivot table
        pivot = recent_data.pivot(index='variant', columns='Week', values='weighted_avg').fillna(0) * 100

        # Filter variants by 10% threshold
        filtered = pivot[pivot.max(axis=1) >= min_percent]

        # Rename columns to datetime-style week labels
        filtered.columns = [recent_week_dates[w].strftime('%Y-%m-%d') for w in filtered.columns]

        # Reorder columns
        filtered = filtered[sorted(filtered.columns)]

        # Plot
        plt.figure(figsize=(12, 8))
        sns.heatmap(
            filtered,
            annot=True,
            fmt=".2g",
            cmap="Blues",
            cbar_kws={'label': 'Proportion (%)'}
        )
        plt.title('Variants ≥10% in Any Week (Past 8 Weeks)')
        plt.xlabel('Sample Collection Week')
        plt.ylabel('Variant')
        plt.savefig('results/heatmap.jpeg')
        plt.tight_layout()

        return plt.gcf()


    heatmap = create_filtered_heatmap(weighted_proportions, df, min_percent=10, num_weeks=8)
    mo.vstack([mo.md("""
    ### Heatmap of SC2 Variants with =>10% Proportions in the WasteWater for the Past 8 Weeks

    This heatmap helps to show the proportion of a variant in the wastewater for the past eight weeks. The data has been filtered to include variants that exceed a proportion of 10% for any given week. Filtering out variants that appeared at a lower-proportion helps reduce some of the noise in the visualization. Please note, however, that some variants may have a proportion of 0.0 for a given week. 
    """), mo.image('https://raw.githubusercontent.com/DOH-SML1303/marimo-notebooks/refs/heads/main/figures/heatmap.jpeg', width=800)])
    return


@app.cell(hide_code=True)
def _(Line2D, df, gpd, mo, pd, plt, weighted_proportions):
    def plot_dominant_variant_maps_interactive(weighted_proportions, df, shapefile_path='data/WA_County_Boundaries.shp', weeks_back=12):
        """
        Generates weekly maps of the dominant SARS-CoV-2 variant in each WA county using weighted proportions.
        Skips weeks that have no usable data.
        """
        # Step 1: Load and normalize shapefile
        wa_shape = gpd.read_file(shapefile_path)
        wa_shape = wa_shape.rename(columns={"JURISDIC_3": "county"})
        wa_shape['county'] = wa_shape['county'].str.title()

        # Step 2: Merge proportions with county + hex info
        county_map = df[['Week', 'variant', 'county', 'hex_code']].drop_duplicates()
        proportions = weighted_proportions.merge(county_map, on=['Week', 'variant'], how='left')

        # Convert Week string to datetime for filtering and sorting
        proportions['Week_dt'] = pd.to_datetime(proportions['Week'] + '-1', format='%Y-W%U-%w')
        proportions = proportions[proportions['Week_dt'].notna()]

        # Step 3: Get the most recent `weeks_back` weeks with data
        recent_weeks_df = (
            proportions[['Week', 'Week_dt']]
            .drop_duplicates()
            .sort_values('Week_dt')
            .tail(weeks_back)
        )
        weeks_to_plot = []
        week_to_date = {}

        for _, row in recent_weeks_df.iterrows():
            week = row['Week']
            dt = row['Week_dt']
            if not proportions[proportions['Week'] == week].empty:
                weeks_to_plot.append(week)
                week_to_date[week] = dt

        if not weeks_to_plot:
            print("No usable weekly data available.")
            return

        # Step 4: Set up plots
        n = len(weeks_to_plot)
        rows = (n + 3) // 4
        cols = 4
        #fig, axes = plt.subplots(rows, cols, figsize=(cols * 6, rows * 6))
        #axes = axes.flatten()

        from matplotlib.gridspec import GridSpec

        fig = plt.figure(figsize=(cols * 6, rows * 6 + 2))  # +2 adds space for legend
        gs = GridSpec(rows + 1, cols, height_ratios=[1]*rows + [0.2])  # last row is for legend
        axes = [fig.add_subplot(gs[i, j]) for i in range(rows) for j in range(cols)]

        # creating a list for the variants to be included in the legend
        plotted_variants = []

        for i, week in enumerate(weeks_to_plot):
            ax = axes[i]
            print(f"Processing week: {week}")

            week_data = proportions[proportions['Week'] == week]
            if week_data.empty:
                print(f"  [SKIPPED] No data found for week {week}")
                continue

            # Group by county to get dominant variant
            county_aggregates = week_data.groupby(['county', 'variant']).agg({
                'weighted_avg': 'sum',
                'hex_code': 'first'
            }).reset_index()
            county_aggregates['normalized'] = county_aggregates.groupby('county')['weighted_avg'].transform(lambda x: x / x.sum())
            dominant = county_aggregates.loc[county_aggregates.groupby('county')['normalized'].idxmax()]

            # Merge with map
            map_df = wa_shape.merge(dominant[['county', 'variant', 'hex_code']], on='county', how='left')
            map_df['hex_code'] = map_df['hex_code'].fillna('#FFFFFF').astype(str)
            map_df['hex_code'] = map_df['hex_code'].where(map_df['hex_code'].str.startswith('#'), '#FFFFFF')

            #print(f"🧪 Plotting week: {week}")
            #print("Unique colors to be plotted:", map_df['hex_code'].unique())

            # Ensure column is string and fill anything invalid
            map_df['hex_code'] = map_df['hex_code'].astype(str).where(map_df['hex_code'].notna(), '#FFFFFF')
            map_df['hex_code'] = map_df['hex_code'].where(map_df['hex_code'].str.startswith('#'), '#FFFFFF')

            # appending variants to be included in legend in a list
            plotted_variants.append(map_df[['variant', 'hex_code']].dropna().drop_duplicates())

            # Final validation: only allow valid hex codes (#RGB or #RRGGBB)
            bad_rows = map_df[~map_df['hex_code'].str.match(r'^#(?:[0-9a-fA-F]{3}){1,2}$')]
            if not bad_rows.empty:
                print("❌ Found invalid hex codes:")
                print(bad_rows[['county', 'variant', 'hex_code']])
                raise ValueError("Stopping: invalid RGBA values still present before plotting.")

            # Plot
            map_df.plot(ax=ax, color=map_df['hex_code'], edgecolor='black')

            #print(f"  Colors used for plotting: {map_df['hex_code'].unique()}")

            map_df.plot(ax=ax, color=map_df['hex_code'], edgecolor='black')
            title_date = pd.to_datetime(week_to_date[week])
            ax.set_title(f"Dominant Variant by County, Week of {title_date.strftime('%b %d, %Y')}", fontsize=16)
            ax.axis('off')

        if plotted_variants:
            legend_variants = pd.concat(plotted_variants).drop_duplicates().sort_values(by='variant')
        else:
            legend_variants = pd.DataFrame(columns=['variant', 'hex_code'])

        # Remove unused axes
        for ax in axes[len(weeks_to_plot):]:
            fig.delaxes(ax)

        # Only keep variants with valid hex codes
        legend_elements = [
            Line2D([0], [0], marker='o', color='w', label=variant, markersize=10, markerfacecolor=hex_code)
            for variant, hex_code in zip(legend_variants['variant'], legend_variants['hex_code'])
            if isinstance(hex_code, str) and hex_code.startswith('#')
        ]

        # Add fallback legend for no-data areas
        legend_elements.append(
            Line2D([0], [0], marker='o', color='w', label='No Data', markersize=10, markerfacecolor='#FFFFFF')
            )

        legend_ax = fig.add_subplot(gs[-1, :])  # bottom row across all columns
        legend_ax.axis('off')  # hide the background

        legend = legend_ax.legend(
            handles=legend_elements,
            title="Variants",
            title_fontsize=18,
            loc='center',
            ncol=6,
            fontsize=14,
            markerscale=2,
            frameon=False
        )

        plt.tight_layout()
        plt.savefig('results/dominant_variants_map_weighted.jpeg', bbox_inches='tight')
        return fig


    maps = plot_dominant_variant_maps_interactive(weighted_proportions, df, shapefile_path='data/WA_County_Boundaries.shp', weeks_back=12)
    mo.vstack([mo.md('Weekly Dominant Variant by County'), mo.image('https://raw.githubusercontent.com/DOH-SML1303/marimo-notebooks/refs/heads/main/figures/dominant_variants_map_weighted.jpeg', width=1000)])
    return


@app.cell(hide_code=True)
def _(df, mo):
    def plot_unweighted_dominant_variant_maps(df, shapefile_path='data/WA_County_Boundaries.shp', weeks_back=12):
        """
        Generates weekly maps of the dominant SARS-CoV-2 variant in each WA county using unweighted proportions.
        Skips weeks that have no usable data.
        """
        import geopandas as gpd
        import matplotlib.pyplot as plt
        from datetime import timedelta
        from matplotlib.lines import Line2D
        from matplotlib.gridspec import GridSpec
        import pandas as pd

        # Step 1: Load and normalize shapefile
        wa_shape = gpd.read_file(shapefile_path)
        wa_shape = wa_shape.rename(columns={"JURISDIC_3": "county"})
        wa_shape['county'] = wa_shape['county'].str.title()

        # Step 2: Normalize county names and ensure week format
        df['Sample_Collection_Date'] = pd.to_datetime(df['Sample_Collection_Date'], errors='coerce')
        df['county'] = df['county'].str.title()
        df = df[df['Sample_Collection_Date'].notna()]
        df['Week'] = df['Sample_Collection_Date'].dt.strftime('%Y-W%U')

        # Step 3: Get the most recent weeks with data
        df['Week_dt'] = pd.to_datetime(df['Week'] + '-1', format='%Y-W%U-%w')
        recent_weeks_df = (
            df[['Week', 'Week_dt']]
            .drop_duplicates()
            .sort_values('Week_dt')
            .tail(weeks_back)
        )
        weeks_to_plot = []
        week_to_date = {}

        for _, row in recent_weeks_df.iterrows():
            week = row['Week']
            dt = row['Week_dt']
            if not df[df['Week'] == week].empty:
                weeks_to_plot.append(week)
                week_to_date[week] = dt

        if not weeks_to_plot:
            print("No usable weekly data available.")
            return

        # Step 4: Set up plot grid
        n = len(weeks_to_plot)
        cols = 4
        rows = (n + cols - 1) // cols
        fig = plt.figure(figsize=(cols * 6, rows * 6 + 2))
        gs = GridSpec(rows + 1, cols, height_ratios=[1]*rows + [0.2])
        axes = [fig.add_subplot(gs[i, j]) for i in range(rows) for j in range(cols)]

        plotted_variants = []

        for i, week in enumerate(weeks_to_plot):
            ax = axes[i]
            week_data = df[df['Week'] == week]
            if week_data.empty:
                continue

            # Aggregate by county and variant (unweighted sum of proportions)
            county_aggregates = week_data.groupby(['county', 'variant']).agg({
                'Variant_proportion': 'sum',
                'hex_code': 'first'
            }).reset_index()

            county_aggregates['normalized'] = county_aggregates.groupby('county')['Variant_proportion'].transform(lambda x: x / x.sum())
            dominant = county_aggregates.loc[county_aggregates.groupby('county')['normalized'].idxmax()]

            # Merge with map
            map_df = wa_shape.merge(dominant[['county', 'variant', 'hex_code']], on='county', how='left')
            map_df['hex_code'] = map_df['hex_code'].fillna('#FFFFFF')
            map_df['hex_code'] = map_df['hex_code'].astype(str)
            map_df['hex_code'] = map_df['hex_code'].where(map_df['hex_code'].str.startswith('#'), '#FFFFFF')

            plotted_variants.append(map_df[['variant', 'hex_code']].dropna().drop_duplicates())

            map_df.plot(ax=ax, color=map_df['hex_code'], edgecolor='black')
            title_date = week_to_date[week]
            ax.set_title(f"Dominant Variant (Unweighted)\nWeek of {title_date.strftime('%b %d, %Y')}", fontsize=14)
            ax.axis('off')

        for ax in axes[len(weeks_to_plot):]:
            fig.delaxes(ax)

        if plotted_variants:
            legend_variants = pd.concat(plotted_variants).drop_duplicates().sort_values(by='variant')
        else:
            legend_variants = pd.DataFrame(columns=['variant', 'hex_code'])

        legend_elements = [
            Line2D([0], [0], marker='o', color='w', label=variant, markersize=10, markerfacecolor=hex_code)
            for variant, hex_code in zip(legend_variants['variant'], legend_variants['hex_code'])
            if isinstance(hex_code, str) and hex_code.startswith('#')
        ]
        legend_elements.append(Line2D([0], [0], marker='o', color='w', label='No Data', markersize=10, markerfacecolor='#FFFFFF'))

        legend_ax = fig.add_subplot(gs[-1, :])
        legend_ax.axis('off')
        legend_ax.legend(
            handles=legend_elements,
            title="Variants",
            title_fontsize=18,
            loc='center',
            ncol=6,
            fontsize=14,
            markerscale=2,
            frameon=False
        )

        plt.tight_layout()
        plt.savefig("results/dominant_variants_map_unweighted.jpeg", bbox_inches="tight")
        plt.close()

        print("Unweighted dominant variant map saved to: results/dominant_variants_map_unweighted.jpeg")
    plot_unweighted_dominant_variant_maps(df)

    mo.vstack([mo.md("""## Impact of Population Weights

    When comparing the stacked bar plots of variant proportions, the difference between population-weighted and unweighted estimates is not immediately obvious. However, the effect of population weighting becomes much more pronounced when looking at the **county-level maps of dominant variants** over time.

    In the **population-weighted maps**, the dominant variant patterns are far more **consistent** week to week. Typically, no more than two or three variants appear as dominant in any given week, and the same variant often holds across multiple counties and successive weeks. The dominant variant aligns well with other statewide indicators — including the stacked proportions plot, the top variant line graph, and the weekly heatmap — suggesting that the **population-weighted data reflect true underlying trends**.

    In contrast, the **unweighted maps** are much noisier. Many maps show five or more dominant variants per week, and the dominant variant shifts unpredictably across both space and time. Without weighting, small sites can disproportionately influence weekly outcomes, obscuring the true statewide signal. As a result, the unweighted view introduces volatility and **masks the underlying structure** in the data.

    """), mo.md("### Unweighted Dominant Variant Map"), mo.image("https://raw.githubusercontent.com/DOH-SML1303/marimo-notebooks/refs/heads/main/figures/dominant_variants_map_unweighted.jpeg", width=1000)])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Conclusion and Implications

    Applying population weights to variant proportions markedly improved the interpretability and stability of SARS-CoV-2 wastewater trends. In particular, the maps of dominant variants became more coherent week-to-week, and the weighted outputs aligned more closely with state-level WGS and Nowcast estimates.

    This approach not only strengthens the analytical rigor of our wastewater surveillance system but also provides a scalable framework for analyzing future pathogens where sample representativeness varies.

    Next steps include integrating this method into automated reporting pipelines and continuing validation across additional pathogen targets.
    """)
    return


if __name__ == "__main__":
    app.run()

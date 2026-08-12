import marimo

__generated_with = "0.23.14"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Debugging an mRNA translation function

    By Steph M Lunn, MPH, MS

    ## I. Introduction

    ### 1. Purpose

    This notebook is a static learning resource that demonstrates a structured approach to debugging a Python function using an mRNA translation example. It is designed to be read as a guided walkthrough, so you do not need to run or modify the code to follow the debugging process.

    The example connects programming behavior with biological expectations. The function accepts an mRNA sequence and returns an amino acid sequence, allowing us to compare what the program produces with what the biology tells us the result should be.

    > This notebook assumes the audience has a basic understanding of molecular biology and python programming principles.

    ### 2. Learning objectives

    By the end of this notebook, you should be able to:

    1. Distinguish between a program's expected behavior and its actual behavior.
    2. Use `print()` statements as checkpoints to inspect intermediate values during execution.
    3. Identify the first incorrect intermediate result and use it to isolate the smallest failing step.
    4. Connect a computational error to the biological expectation that the code is intended to represent.
    5. Verify a correction using known-input, known-output tests and additional validation cases.


    ### 3. Biological context: transcription and translation

    The flow of genetic information commonly described by the **central dogma of molecular biology** connects the two biological processes used in this notebook:

    ```text
    DNA  --transcription-->  mRNA  --translation-->  protein
    ```

    **Transcription** uses a DNA template to produce an RNA transcript. The RNA strand is complementary and antiparallel to the DNA template strand, and RNA contains uracil (`U`) in place of thymine (`T`).

    **Translation** occurs downstream of transcription. During translation, the nucleotide sequence of mRNA is read in three-nucleotide codons to produce an amino-acid sequence.

    The worked example in this notebook focuses on **mRNA translation**. A later practice exercise moves one step upstream and asks you to debug a **DNA transcription** function.

    ### 4. Debugging process

    We will use the following process:

    1. Define the expected behavior.
    2. Run the function and observe the actual behavior.
    3. Trace the intermediate steps.
    4. Isolate the smallest failing step.
    5. Test a possible explanation.
    6. Correct the function.
    7. Verify that the correction works.

    ## II. Worked example: debugging mRNA translation

    ### 1. The problem

    We want to translate a protein-coding region of an mRNA sequence into an amino acid sequence.

    However, receiving a result from a function does not mean the result is correct. The function may run without producing a Python error while still interpreting the biological sequence incorrectly.

    To determine whether the output is correct, we need:

    * an mRNA sequence
    * a known starting location
    * a defined reading frame
    * a genetic code
    * rules for ambiguous nucleotides
    * a manually calculated expected result

    ### 2. Our example sequence

    We will use the following mRNA sequence:

    `CCAUGGCUUAAG`

    The protein-coding region begins at nucleotide position 3.

    Positions are written using **1-based biological coordinates**, meaning the first nucleotide is position 1.

    ```text
    Position:  1 2 3 4 5 6 7 8 9 10 11 12
    Sequence:  C C A U G G C U U A  A  G
                   └AUG┘
    ```

    Beginning at position 3, the sequence is divided into these codons:

    ```text
    AUG | GCU | UAA
    ```

    Using the standard genetic code:

    ```text
    AUG → M
    GCU → A
    UAA → STOP
    ```

    The expected protein sequence is:

    `MA`

    The stop codon ends translation but does not add an amino acid to the protein.

    This manually calculated result will serve as our answer key.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 3. Designing the function

    Before writing the Python function, we need to define what the function is supposed to do.

    #### Pseudocode

    ```text
    Receive an mRNA sequence and a starting position.

    Remove whitespace and convert the sequence to uppercase.

    Confirm that the sequence contains valid RNA symbols.

    Use the supplied starting position to select the coding region.

    Begin reading the sequence at that location.

    Confirm that the coding sequence begins with the expected start codon.

    Read the sequence in groups of three nucleotides.

    For each complete codon:
        Determine the corresponding amino acid.

        If the codon represents a stop signal:
            Stop translation.

        Otherwise:
            Add the amino acid to the protein sequence.

    Return the protein sequence.
    ```

    #### Biological premises

    These are the biological principles that determine how the sequence should be interpreted:

    * mRNA is translated in groups of three nucleotides called codons.
    * Codons must be read in the correct reading frame.
    * The meaning of a codon depends on the genetic code being used.
    * Codons can encode an amino acid or a termination signal.
    * Stop codons do not encode amino acids.
    * Translation must occur in a defined sequence orientation.
    * A protein-coding region does not necessarily begin at the first nucleotide of the provided sequence.

    #### Sequence-data realities

    Real sequence data may contain:

    * nucleotides before the coding region
    * partial coding sequences
    * sequencing errors or low-quality positions
    * lowercase letters
    * whitespace
    * ambiguous nucleotide symbols
    * incomplete codons at the end of the sequence
    * characters that are not valid nucleotide symbols

    The letters used to represent ambiguous RNA nucleotide observations are called **IUPAC nucleotide ambiguity codes**.

    Examples include:

    * `R` means `A` or `G`, which are purines.
    * `Y` means `C` or `U`, which are pyrimidines.
    * `N` means any nucleotide.
    * `W` means `A` or `U`.
    * `S` means `C` or `G`.

    Some ambiguous codons can still be translated.

    For example, `GCN` could represent:

    ```text
    GCA, GCC, GCG, or GCU
    ```

    All four codons encode alanine, so `GCN` can be translated as `A`.

    Other ambiguous codons do not identify one amino acid. For example, `AAN` could encode either asparagine or lysine. Our function will represent an unresolved amino acid as `X`.

    #### Implementation decisions for this exercise

    For this controlled example, the function will:

    * interpret the starting position as a 1-based biological coordinate
    * translate the forward sequence provided by the user
    * use the standard genetic code
    * expect the coding region to begin with `AUG`
    * stop at the first in-frame stop codon
    * exclude the stop symbol from the returned protein
    * accept valid IUPAC RNA nucleotide ambiguity codes
    * return an amino acid when every possible codon has the same meaning
    * return `X` when an ambiguous codon has multiple possible meanings
    * raise an error for invalid sequence characters
    * ignore an incomplete codon at the end of the sequence

    Requiring `AUG` is a simplifying rule for this exercise. Start-codon usage can differ between organisms, genetic codes, and sequence contexts.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 4. Create the example data and answer key

    Before testing the translation function, we will define a small example whose correct result can be calculated by hand.

    The sequence, starting position, expected codons, and expected protein form a **known-input, known-output test**. This gives us an independent answer key that we can use to judge the function's result. Comparing the reference information in our answer key can reveal if the function is working as expected.

    Run the next cell and confirm that the example information matches the sequence described above. You do not need to modify the code in this step.

    A known-input, known-output test works like a small answer key:

    ```text
    Known input:     sequence = CCAUGGCUUAAG, start position = 3
    Known output:    protein = MA
    Program output:  compare this with MA
    ```

    If the program returns something other than `MA`, we know that at least one step between the input and output is incorrect.
    """)
    return


@app.cell
def _():
    # This is the mRNA sequence we will give to the function.
    example_sequence = "CCAUGGCUUAAG"

    # The coding region begins at biological position 3.
    # Biological coordinates count the first nucleotide as position 1.
    example_start_position = 3

    # These values were calculated by hand before running the function.
    # They form the answer key used to validate the program's output.
    expected_start_codon = "AUG"
    expected_codons = ["AUG", "GCU", "UAA"]
    expected_protein = "MA"

    # Print the answer-key values so they are visible in the notebook.
    print(f"mRNA sequence:      {example_sequence}")
    print(f"Start position:     {example_start_position} (1-based)")
    print(f"Expected codons:    {' | '.join(expected_codons)}")
    print(f"Expected protein:   {expected_protein}")
    return example_sequence, example_start_position, expected_protein


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 5. Provide the translation rules

    The translation function needs a way to determine what each codon means. The next cell provides the supporting translation rules used throughout the exercise.

    It contains:

    * the complete standard genetic code
    * the valid IUPAC RNA nucleotide ambiguity codes
    * a helper function that translates one codon at a time

    This is **provided infrastructure**. You do not need to modify or fully understand every line to find the deliberate bug in the main translation function. The important point is that `translate_iupac_codon()` receives a three-nucleotide codon and returns an amino acid symbol, `*` for a stop codon, or `X` when an ambiguous codon has more than one possible meaning.

    For example:

    ```text
    translate_iupac_codon("AUG") → "M"
    translate_iupac_codon("UAA") → "*"
    translate_iupac_codon("GCN") → "A"
    translate_iupac_codon("AAN") → "X"
    ```

    The first two codons are unambiguous. `GCN` still resolves to alanine because all four possible codons encode alanine. `AAN` returns `X` because its possible codons do not all encode the same amino acid.
    """)
    return


@app.cell
def _():
    # product() creates every possible combination represented by an
    # ambiguous codon. For example, GCN expands to GCA, GCC, GCG, and GCU.
    from itertools import product


    # This dictionary is a lookup table. Each three-base mRNA codon is a key,
    # and its amino acid symbol is the corresponding value.
    # The value "*" represents a stop signal rather than an amino acid.
    STANDARD_GENETIC_CODE = {
        # U
        "UUU": "F", "UUC": "F", "UUA": "L", "UUG": "L",
        "UCU": "S", "UCC": "S", "UCA": "S", "UCG": "S",
        "UAU": "Y", "UAC": "Y", "UAA": "*", "UAG": "*",
        "UGU": "C", "UGC": "C", "UGA": "*", "UGG": "W",

        # C
        "CUU": "L", "CUC": "L", "CUA": "L", "CUG": "L",
        "CCU": "P", "CCC": "P", "CCA": "P", "CCG": "P",
        "CAU": "H", "CAC": "H", "CAA": "Q", "CAG": "Q",
        "CGU": "R", "CGC": "R", "CGA": "R", "CGG": "R",

        # A
        "AUU": "I", "AUC": "I", "AUA": "I", "AUG": "M",
        "ACU": "T", "ACC": "T", "ACA": "T", "ACG": "T",
        "AAU": "N", "AAC": "N", "AAA": "K", "AAG": "K",
        "AGU": "S", "AGC": "S", "AGA": "R", "AGG": "R",

        # G
        "GUU": "V", "GUC": "V", "GUA": "V", "GUG": "V",
        "GCU": "A", "GCC": "A", "GCA": "A", "GCG": "A",
        "GAU": "D", "GAC": "D", "GAA": "E", "GAG": "E",
        "GGU": "G", "GGC": "G", "GGA": "G", "GGG": "G",
    }


    # This dictionary lists every valid IUPAC RNA symbol and the bases
    # that symbol could represent. Unambiguous bases map only to themselves.
    IUPAC_RNA = {
        "A": "A",
        "C": "C",
        "G": "G",
        "U": "U",
        "R": "AG",
        "Y": "CU",
        "S": "GC",
        "W": "AU",
        "K": "GU",
        "M": "AC",
        "B": "CGU",
        "D": "AGU",
        "H": "ACU",
        "V": "ACG",
        "N": "ACGU",
    }


    def translate_iupac_codon(codon: str) -> str:
        """Translate one codon, including valid IUPAC ambiguity codes."""

        # Look up the possible bases represented at each codon position,
        # then create every concrete three-base codon they could form.
        # Example: GCN becomes GCA, GCC, GCG, and GCU.
        possible_codons = (
            "".join(bases)
            for bases in product(*(IUPAC_RNA[base] for base in codon))
        )

        # Translate every possible concrete codon and keep only the unique
        # amino acid meanings. A set automatically removes duplicates.
        possible_amino_acids = {
            STANDARD_GENETIC_CODE[possible_codon]
            for possible_codon in possible_codons
        }

        # When every possible codon has the same meaning, translation is
        # still unambiguous, so return that single amino acid or stop signal.
        if len(possible_amino_acids) == 1:
            return possible_amino_acids.pop()

        # More than one possible meaning cannot be resolved from the data.
        return "X"

    return IUPAC_RNA, translate_iupac_codon


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 6. Implement the initial translation function

    We will now define the function that translates the mRNA sequence.

    The function will normalize the input, check for invalid symbols, select the coding region, divide it into codons, translate each codon, and stop when it reaches an in-frame stop codon.

    This initial function contains a deliberate error. Do not change it yet. First, read through the steps and then run it using the answer-key sequence. A function can execute without raising a Python error and still return the wrong biological result.

    At this point, we do **not** yet know which step is wrong. The possible failure points include:

    ```text
    input cleanup → symbol validation → starting location → codon slicing
                  → codon lookup → stop handling → returned protein
    ```

    Debugging means narrowing this chain until we find the **first** value that differs from what our answer key predicts.
    """)
    return


@app.cell
def _(IUPAC_RNA, translate_iupac_codon):
    def translate_mrna(sequence: str, start_position: int) -> str:
        """Translate mRNA beginning at a supplied 1-based position."""

        # Normalize the input so lowercase letters and spaces do not change
        # how the sequence is interpreted.
        # Example: "cc aug" becomes "CCAUG".
        normalized_sequence = "".join(sequence.split()).upper()

        # Compare the symbols in the sequence with the valid IUPAC symbols.
        # Any remaining symbols, such as Z, are invalid input.
        invalid_symbols = sorted(
            set(normalized_sequence) - set(IUPAC_RNA)
        )

        # Stop early rather than translating a sequence containing symbols
        # whose biological meaning has not been defined.
        if invalid_symbols:
            raise ValueError(
                f"Invalid sequence symbols: {invalid_symbols}"
            )

        # Confirm that the requested biological position exists within the
        # normalized sequence before attempting to slice it.
        if not 1 <= start_position <= len(normalized_sequence):
            raise ValueError(
                "The starting position must fall within the sequence."
            )

        # Select the part of the sequence that the function will translate.
        # This is a critical checkpoint: if this substring begins at the
        # wrong nucleotide, every codon that follows will also be wrong.
        coding_sequence = normalized_sequence[start_position:]

        # Store amino acid symbols here as the protein is built one codon at
        # a time. A list is convenient because we can append each result.
        protein = []

        # Move through the selected sequence three bases at a time.
        # len(coding_sequence) - 2 prevents an incomplete final codon from
        # entering the loop.
        for offset in range(0, len(coding_sequence) - 2, 3):
            # Slice three bases beginning at the current offset.
            codon = coding_sequence[offset : offset + 3]

            # Use the provided helper function to translate this codon.
            amino_acid = translate_iupac_codon(codon)

            # A stop codon ends translation and is not added to the protein.
            if amino_acid == "*":
                break

            # Add the translated amino acid to the growing protein sequence.
            protein.append(amino_acid)

        # Join symbols such as ["M", "A"] into the string "MA".
        return "".join(protein)

    return (translate_mrna,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 7. Run the function and validate its result

    Next, we will call `translate_mrna()` with the example sequence and starting position.

    The code stores the returned value in `actual_protein` and compares it with the manually calculated `expected_protein`. The final Boolean comparison answers a specific validation question: **Did the function return the result we expected?**

    Run the cell and inspect all three printed values.

    This comparison does not explain the bug yet. It only establishes that a bug exists:

    ```text
    expected == actual  →  True means this test passed
    expected =/= actual  →  False means we need to investigate
    ```
    """)
    return


@app.cell
def _(
    example_sequence,
    example_start_position,
    expected_protein,
    translate_mrna,
):
    # Run the initial function using the known input.
    actual_protein = translate_mrna(
        sequence=example_sequence,
        start_position=example_start_position,
    )

    # Compare the hand-calculated answer with the function's result.
    # The Boolean expression evaluates to either True or False.
    print(f"Expected protein: {expected_protein}")
    print(f"Actual protein:   {actual_protein}")
    print(f"Results match:    {actual_protein == expected_protein}")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### Initial output
    ```
    Expected protein: MA
    Actual protein:   WLK
    Results match:    False
    ```
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 8. What does it mean to debug a function?

    Debugging is the process of finding out why a program’s actual behavior does not match its expected behavior.

    We already know two important things:

    * **Expected result:** `MA`
    * **Actual result:** `WLK`

    Our next task is not to rewrite the entire function. Instead, we will inspect the values created during execution and identify the first point where the function’s behavior differs from our answer key.

    For this exercise, we will use `print()` statements as checkpoints.

    A checkpoint lets us inspect a value while the function is running:

    ```python
    print(variable_name)
    ```

    For example, if a sequence should begin with `AUG`, we can inspect the selected sequence directly:

    ```python
    print(coding_sequence)
    ```

    If the output begins with `UGG` instead, we have learned that the mismatch occurred **before** amino-acid lookup.

    We will check:

    1. where the function begins reading the sequence
    2. which part of the sequence it selects
    3. which codons it creates
    4. which amino acids it assigns

    By comparing these intermediate values with our manually calculated answer key, we can isolate the incorrect step.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## III. Debugging the mRNA translation function

    The function ran successfully and returned `WLK`.

    However, our manually calculated answer key says the protein should be `MA`.

    This tells us that the function is syntactically valid but biologically incorrect for this example.

    ### 1. Trace

    Inspect the intermediate values produced by the function.

    Record:

    * the starting position supplied to the function
    * the index used to slice the sequence
    * the resulting coding sequence
    * each codon extracted
    * the amino acid assigned to each codon

    At this stage, we are gathering evidence. We are not assuming which line is responsible.

    ### 2. Find the first mismatch

    Compare the traced values with the answer key and identify the earliest point where they differ.

    Questions to consider:

    * Is the original input sequence correct?
    * Does the selected coding sequence begin with `AUG`?
    * Does the first extracted codon match the first expected codon?
    * Do the codons become incorrect before or after amino-acid lookup?

    ### 3. Explain the mismatch

    Once the first incorrect value is identified, examine the line that created it. At that point, introduce any Python concept needed to explain why the line behaved differently from the biological expectation.

    ### 4. Fix the smallest failing step

    Change only the line responsible for the first incorrect intermediate value. Avoid rewriting parts of the function that the trace showed were working correctly.

    ### 5. Verify

    After correcting the function:

    * rerun the original example
    * compare the result with the answer key
    * test lowercase input
    * test an ambiguous codon with one possible amino acid
    * test an ambiguous codon with multiple possible amino acids
    * test an invalid sequence symbol

    The goal is not to change code randomly. The goal is to use evidence to locate, explain, correct, and verify the smallest failing step.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 6. Trace the function with print statements

    We know the final output is wrong, but the output alone does not tell us where the problem begins. We will therefore inspect the values created inside the translation process.

    The next cell defines a small tracing function. It uses `print()` statements to display:

    * the original sequence
    * the biological starting position supplied by the user
    * the index used for slicing
    * the sequence selected for translation
    * each codon and its translated amino acid

    These checkpoints let us compare what the program is doing with what our pseudocode and answer key say it should do. Focus first on the selected coding sequence and its first codon.

    The strategy is to move from broad to specific:

    ```text
    Is the final protein wrong?
        ↓
    Are the translated codons wrong?
        ↓
    Is the selected coding sequence wrong?
        ↓
    Which line created the selected sequence?
    ```
    """)
    return


@app.cell
def _(example_sequence, example_start_position, translate_iupac_codon):
    def trace_translation(sequence: str, start_position: int) -> None:
        """Display the intermediate steps used by the initial function."""

        # Reproduce the same normalization performed by the initial function.
        # A trace is useful only when it follows the same path as the code
        # whose behavior we are investigating.
        normalized_sequence = "".join(sequence.split()).upper()

        # Reproduce the starting-location logic exactly as it appears in the
        # initial function. We are observing this value, not correcting it yet.
        start_index = start_position

        # This substring is the sequence the function actually translates.
        # Our answer key predicts that it should begin with AUG.
        coding_sequence = normalized_sequence[start_index:]

        # These print statements are debugging checkpoints. Each one exposes
        # a value that is usually hidden while the function runs.
        print(f"Original sequence:                 {normalized_sequence}")
        print(f"Requested biological position:     {start_position}")
        print(f"Index used to slice the sequence:   {start_index}")
        print(f"Sequence selected for translation:  {coding_sequence}")
        print()

        # Trace the codon loop one iteration at a time. The offset tells us
        # where each codon begins within the selected coding sequence.
        for offset in range(0, len(coding_sequence) - 2, 3):
            codon = coding_sequence[offset : offset + 3]
            amino_acid = translate_iupac_codon(codon)

            # Compare these codons with the answer key: AUG, GCU, UAA.
            print(
                f"Offset {offset}: "
                f"codon={codon}, amino acid={amino_acid}"
            )


    # Run the trace with the same input that failed validation.
    trace_translation(
        sequence=example_sequence,
        start_position=example_start_position,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### Output

    ```
    Original sequence:                 CCAUGGCUUAAG
    Requested biological position:     3
    Index used to slice the sequence:   3
    Sequence selected for translation:  UGGCUUAAG

    Offset 0: codon=UGG, amino acid=W
    Offset 3: codon=CUU, amino acid=L
    Offset 6: codon=AAG, amino acid=K

    ```
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 7. Interpret the trace

    Begin with the values we already know from the answer key:

    ```text
    Expected coding sequence:  AUGGCUUAAG
    Expected first codon:      AUG
    ```

    The trace shows something different:

    ```text
    Sequence selected for translation:  UGGCUUAAG
    Actual first codon:                 UGG
    ```

    The selected coding sequence is therefore the **first incorrect intermediate value**. The codon lookup has not failed yet because the function was already given the wrong three bases.

    Now that we have isolated the failure to sequence selection, we need one Python concept to explain it.

    #### Python foundation: string indexes and slices

    Python stores an mRNA sequence as a string. Each character in a string has an index, and Python begins counting those indexes at `0`.

    ```text
    Sequence:             C C A U G G C U U A A G
    Biological position:  1 2 3 4 5 6 7 8 9 ...
    Python index:         0 1 2 3 4 5 6 7 8 ...
    ```

    A slice written as:

    ```python
    sequence[start_index:]
    ```

    means: begin at `start_index` and keep every character through the end of the string.

    In our example:

    ```text
    normalized_sequence[2:] → AUGGCUUAAG
    normalized_sequence[3:] → UGGCUUAAG
    ```

    The coding region begins at biological position `3`, but that nucleotide is located at Python index `2`.

    ```text
    Biological position 3 → Python index 2
    ```

    The trace reported that the function used index `3`, producing `UGGCUUAAG`. We can now connect that evidence to the line that selected the sequence:

    ```python
    coding_sequence = normalized_sequence[start_position:]
    ```

    When `start_position` is `3`, this line begins at Python index `3`, one nucleotide later than intended.

    We have now isolated and explained the bug:

    > The function uses a 1-based biological position directly as a 0-based Python string index.

    The required conversion is:

    ```python
    start_index = start_position - 1
    ```

    Notice the order of the reasoning:

    1. The final protein was incorrect.
    2. The trace showed that the selected coding sequence was incorrect.
    3. The first codon was already wrong before translation.
    4. We examined the line that created the selected sequence.
    5. Python indexing explained why that line began one nucleotide too late.

    This is what it means to **isolate** a bug: identify the earliest incorrect value, locate the line that created it, and then use the relevant programming concept to explain the behavior.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 8. Correct the starting-position logic

    The trace showed that biological position 3 was used directly as Python index 3. Because Python indexing begins at 0, this caused the function to begin one nucleotide too late.

    The corrected function converts the 1-based biological coordinate to a 0-based Python index using:

    ```python
    start_index = start_position - 1
    ```

    The rest of the translation process remains the same, although the corrected version also checks that at least one complete codon remains and that the selected region begins with the expected start codon. This is an example of changing the smallest failing step and then adding safeguards around the assumption that failed.
    """)
    return


@app.cell
def _(IUPAC_RNA, translate_iupac_codon):
    def translate_mrna_corrected(
        sequence: str,
        start_position: int,
        expected_start_codon: str = "AUG",
    ) -> str:
        """Translate mRNA beginning at a supplied 1-based position."""

        # Apply the same input normalization used in the initial function.
        normalized_sequence = "".join(sequence.split()).upper()

        # Identify any sequence characters not defined by the IUPAC table.
        invalid_symbols = sorted(
            set(normalized_sequence) - set(IUPAC_RNA)
        )

        # Reject invalid symbols before attempting biological interpretation.
        if invalid_symbols:
            raise ValueError(
                f"Invalid sequence symbols: {invalid_symbols}"
            )

        # Confirm that the biological starting position is within the sequence.
        if not 1 <= start_position <= len(normalized_sequence):
            raise ValueError(
                "The starting position must fall within the sequence."
            )

        # This is the corrected step. Subtracting 1 converts a biological
        # position into the corresponding Python index.
        # Example: biological position 3 becomes Python index 2.
        start_index = start_position - 1

        # Slice the sequence beginning at the corrected Python index.
        coding_sequence = normalized_sequence[start_index:]

        # A complete codon requires three nucleotides. Fewer than three bases
        # means there is nothing complete to translate at this location.
        if len(coding_sequence) < 3:
            raise ValueError(
                "Fewer than three nucleotides remain at the starting position."
            )

        # Inspect the first three bases selected for translation.
        observed_start_codon = coding_sequence[:3]

        # For this controlled exercise, the coding region is expected to begin
        # with AUG. Failing here gives a clearer explanation than translating
        # from an unexpected location and returning a misleading protein.
        if observed_start_codon != expected_start_codon:
            raise ValueError(
                "The coding sequence does not begin with the expected "
                f"start codon. Expected {expected_start_codon}, "
                f"observed {observed_start_codon}."
            )

        # Build the corrected protein one amino acid at a time.
        protein = []

        # Read complete codons in the corrected reading frame.
        for offset in range(0, len(coding_sequence) - 2, 3):
            codon = coding_sequence[offset : offset + 3]
            amino_acid = translate_iupac_codon(codon)

            # Stop translation without adding the stop symbol to the protein.
            if amino_acid == "*":
                break

            protein.append(amino_acid)

        # Convert the list of amino acid symbols into the final protein string.
        return "".join(protein)

    return (translate_mrna_corrected,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 9. Verify the correction with the original example

    After changing the indexing logic, we must rerun the same known-input, known-output example.

    Using the same input is important because it tests whether the specific failure we observed has been corrected. The code again compares the returned protein with the hand-calculated answer key.

    A successful rerun should produce:

    ```text
    Expected protein:  MA
    Corrected result:  MA
    Results match:     True
    ```

    This verifies the original fix, but it does not yet prove that every input is handled correctly.
    """)
    return


@app.cell
def _(
    example_sequence,
    example_start_position,
    expected_protein,
    translate_mrna_corrected,
):
    # Rerun the exact input that exposed the original failure.
    corrected_protein = translate_mrna_corrected(
        sequence=example_sequence,
        start_position=example_start_position,
    )

    # The original test passes only if the corrected result equals the
    # independent answer key calculated at the beginning of the notebook.
    print(f"Expected protein:  {expected_protein}")
    print(f"Corrected result:  {corrected_protein}")
    print(f"Results match:     {corrected_protein == expected_protein}")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 10. Test additional biological and sequence-data cases

    Passing one example shows that the original bug was fixed, but it does not show that the function handles other expected inputs correctly.

    The next cell stores several test cases as dictionaries. Each test contains a name, an input sequence, a starting position, and the expected protein. A loop runs the corrected function on every case and compares the observed result with the expected result.

    The `assert` statement causes the cell to fail if any comparison is false. This turns our biological expectations into executable checks rather than relying only on visual inspection.

    Each case asks a different question:

    | Test case | Question being tested |
    |---|---|
    | Known answer key | Did the original correction work? |
    | Lowercase and whitespace | Does normalization work? |
    | Resolvable ambiguity | Can an ambiguous codon still produce one answer? |
    | Unresolved ambiguity | Is uncertainty represented as `X`? |
    | Incomplete final codon | Is a partial codon safely ignored? |
    """)
    return


@app.cell
def _(translate_mrna_corrected):
    # Each dictionary contains one complete known-input, known-output test.
    # Keeping the expected result beside the input makes the test readable.
    test_cases = [
        {
            "name": "Known answer key",
            "sequence": "CCAUGGCUUAAG",
            "start_position": 3,
            "expected": "MA",
        },
        {
            "name": "Lowercase and whitespace",
            "sequence": "cc aug gcu uaa g",
            "start_position": 3,
            "expected": "MA",
        },
        {
            "name": "Resolvable ambiguity",
            "sequence": "NNNAUGGCNUAA",
            "start_position": 4,
            "expected": "MA",
        },
        {
            "name": "Unresolved ambiguity",
            "sequence": "CCAUGAANUAA",
            "start_position": 3,
            "expected": "MX",
        },
        {
            "name": "Incomplete final codon",
            "sequence": "CCAUGGCUA",
            "start_position": 3,
            "expected": "MA",
        },
    ]


    # Run the same validation steps for every test case.
    for test in test_cases:
        # observed is the protein returned by the corrected function.
        observed = translate_mrna_corrected(
            sequence=test["sequence"],
            start_position=test["start_position"],
        )

        # The test passes only when observed and expected are identical.
        passed = observed == test["expected"]

        # Print enough information to understand a success or failure.
        print(
            f"{test['name']}: "
            f"expected={test['expected']}, "
            f"observed={observed}, "
            f"passed={passed}"
        )

        # Stop the cell immediately if this biological expectation is not met.
        assert passed

    print("\nAll known-input, known-output tests passed.")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 11. Confirm that invalid input fails clearly

    Validation also includes checking how the function behaves when the input should not be accepted. The next sequence contains `Z`, which is not a valid IUPAC RNA nucleotide symbol.

    The `try` block calls the function. The `except` block catches the expected `ValueError` and prints its message. This verifies that malformed input fails at the correct point and gives the user a useful explanation instead of producing a misleading protein sequence.

    In plain language:

    ```text
    try:     run code that should reject the input
    except:  confirm that the expected error occurred
    ```

    This is a **failure test**. Passing the test means the function failed clearly and for the correct reason.
    """)
    return


@app.cell
def _(translate_mrna_corrected):
    try:
        # Z is not a valid IUPAC RNA nucleotide symbol, so this call should not
        # return a protein sequence.
        translate_mrna_corrected(
            sequence="CCAUGZCUUAA",
            start_position=3,
        )
    except ValueError as error:
        # Reaching this block confirms that the function rejected the input
        # with the type of error we expected.
        print(f"Validation correctly failed: {error}")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## IV. Discussion questions

    1. If the returned protein did not match the expected result, what information would you want to inspect first?

    2. The function ran without raising an error but returned the wrong protein. What are some possible places where the problem could have occurred?

    3. What was the first intermediate value that differed from the expected result, and how did that help identify which part of the function to investigate?

    4. Once the corrected function returned the expected protein, was that enough to conclude that the function worked correctly? What additional tests were important, and why?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## V. Practice exercise: debugging a DNA transcription function

    The worked example above demonstrated how to debug an mRNA translation function. This practice exercise moves one step **upstream** in the natural flow of genetic information:

    ```text
    DNA  --transcription-->  mRNA  --translation-->  protein
    ```

    Your goal is to apply the same debugging process to a function that is intended to transcribe a DNA **template strand** into mRNA.

    This exercise is designed to take approximately **30 minutes**. The biological assumptions, answer key, pseudocode, buggy implementation, and observed output are provided so that you can focus on applying the debugging process.

    ### 1. Biological premises for this exercise

    For this controlled example:

    * the input is the DNA **template strand**
    * the DNA template is supplied in the conventional `5′ → 3′` direction
    * RNA polymerase reads the template strand in the `3′ → 5′` direction
    * the mRNA transcript is synthesized and represented in the `5′ → 3′` direction
    * DNA and RNA strands are complementary and antiparallel
    * DNA `A` pairs with RNA `U`
    * DNA `T` pairs with RNA `A`
    * DNA `C` pairs with RNA `G`
    * DNA `G` pairs with RNA `C`

    ### 2. Known-input, known-output answer key

    We will use a DNA template that corresponds to the mRNA sequence from the worked translation example.

    ```text
    DNA template supplied to the function:
    5′ - TTAAGCCAT - 3′

    The same template shown in the direction RNA polymerase reads it:
    3′ - TACCG AATT - 5′

    Expected mRNA transcript:
    5′ - AUGGCUUAA - 3′
    ```

    Written without spaces or direction labels:

    ```text
    Known input:   TTAAGCCAT
    Known output:  AUGGCUUAA
    ```

    The expected mRNA sequence is our independent answer key.

    ### 3. Intended pseudocode

    ```text
    Receive a DNA template sequence written 5′ → 3′.

    Remove whitespace and convert the sequence to uppercase.

    Confirm that the sequence contains valid DNA bases.

    Account for the antiparallel orientation of DNA and RNA.

    Read the template in the 3′ → 5′ direction.

    For each DNA base:
        A → U
        T → A
        C → G
        G → C

    Return the mRNA transcript in the 5′ → 3′ direction.
    ```

    ### 4. The debugging problem

    The following implementation runs without raising a Python error and returns a string containing valid RNA bases.

    However, the result does **not** match the biological answer key.

    Your task is to use the same debugging approach demonstrated in the mRNA translation example to determine where the function first diverges from the expected biological behavior.
    """)
    return


@app.cell
def _():
    def transcribe_template_dna(template_dna: str) -> str:
        """Transcribe a DNA template strand supplied in 5′ → 3′ orientation."""

        # Normalize the input so formatting does not affect interpretation.
        normalized_dna = "".join(template_dna.split()).upper()

        # This practice exercise uses only unambiguous DNA bases.
        invalid_bases = sorted(set(normalized_dna) - set("ACGT"))
        if invalid_bases:
            raise ValueError(f"Invalid DNA bases: {invalid_bases}")

        # Define complementary base pairing from a DNA template to RNA.
        dna_to_rna = {
            "A": "U",
            "T": "A",
            "C": "G",
            "G": "C",
        }

        # Deliberate bug:
        # The bases are complemented in the same left-to-right order in which
        # the 5′ → 3′ template was supplied. Complementarity is handled, but
        # the antiparallel strand orientation is not.
        mrna = "".join(dna_to_rna[base] for base in normalized_dna)

        return mrna

    practice_template_dna = "TTAAGCCAT"
    expected_mrna = "AUGGCUUAA"
    actual_mrna = transcribe_template_dna(practice_template_dna)

    print(f"DNA template (5′ → 3′):  {practice_template_dna}")
    print(f"Expected mRNA (5′ → 3′): {expected_mrna}")
    print(f"Actual mRNA:              {actual_mrna}")
    print(f"Results match:            {actual_mrna == expected_mrna}")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 5. Observed output

    ```text
    DNA template (5′ → 3′):  TTAAGCCAT
    Expected mRNA (5′ → 3′): AUGGCUUAA
    Actual mRNA:              AAUUCGGUA
    Results match:            False
    ```

    The function returns only valid RNA bases. That means checking the alphabet alone would not reveal the problem. The error becomes visible when the program output is compared with the biological answer key.

    ### 6. Your debugging task

    Apply the evidence-based process used in the translation example.

    1. **Define expected versus actual behavior.**
       Record the expected mRNA and the mRNA returned by the function.

    2. **Identify useful checkpoints.**
       Decide which intermediate values you would inspect with `print()` statements. Consider the normalized DNA, the order in which bases are processed, and the RNA sequence as it is constructed.

    3. **Find the first mismatch.**
       Compare the program's intermediate values with the biological premises and answer key. Identify the earliest point where the program's behavior no longer matches what transcription requires.

    4. **Explain the mismatch.**
       Describe both the programming behavior and the biological principle that make the output incorrect.

    5. **Fix the smallest failing step.**
       Identify the smallest change needed so that the function returns the expected mRNA in the `5′ → 3′` direction.

    6. **Verify the correction.**
       Rerun the known-input, known-output example and confirm that the returned mRNA matches `AUGGCUUAA`.

    7. **Extend the test set.**
       Propose at least two additional DNA-template sequences with manually determined expected mRNA transcripts. Include at least one case that would help detect a strand-orientation mistake.

    ### 7. Questions to guide your reasoning

    * Is the input sequence itself correct?
    * In which direction is the supplied DNA template written?
    * In which direction must RNA polymerase read the template?
    * Is complementarity alone sufficient, or does strand orientation also matter?
    * At what step should the DNA template's orientation be accounted for?
    * Why can the function return a valid-looking RNA sequence and still be biologically incorrect?

    The goal is not simply to produce the expected string. The goal is to use biological expectations and intermediate program values to explain **why** the implementation fails and how you know the correction is appropriate.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## VI. Summary

    In this exercise, the mRNA translation function ran without producing a Python error, but its output did not match the manually calculated answer key. The problem was therefore not whether the code could run, but whether it produced the biologically expected result.

    ### 1. Key learning points

    * **Expected and actual behavior are different kinds of evidence.** A function can execute successfully and still produce an incorrect scientific result.
    * **Start with an independent expectation.** A known-input, known-output example gives you an answer key against which the program can be evaluated.
    * **Inspect intermediate values instead of changing code at random.** `print()` checkpoints can reveal where the program first diverges from the expected behavior.
    * **Find the first mismatch.** In this example, the selected coding sequence was already incorrect before codon translation occurred, which narrowed the problem to sequence selection rather than the genetic-code lookup.
    * **Use domain knowledge to interpret computational behavior.** Biological coordinates were 1-based, while Python string indexes were 0-based. Connecting those two systems explained the off-by-one error.
    * **Fix the smallest failing step and then verify it.** After correcting the coordinate conversion, the original example was rerun and additional test cases were used to check other expected behaviors.

    The error was not in the genetic code or amino-acid lookup. The function used a 1-based biological position directly as a 0-based Python index, selected the wrong starting nucleotide, shifted the reading frame, and changed the downstream codons.

    The central debugging lesson is:

    > Do not begin by changing code randomly. First determine what the program should produce, inspect what it actually does, and locate the earliest step where the two begin to differ.

    ### 2. Mini glossary

    **Actual behavior**
    What the program actually does or returns when it runs.

    **Expected behavior**
    What the program should do or return based on the intended logic, requirements, or domain knowledge.

    **Checkpoint**
    A deliberately placed inspection point, such as a `print()` statement, used to reveal an intermediate value while code is running.

    **Debugging**
    The process of identifying why actual program behavior differs from expected behavior and locating the source of that difference.

    **Intermediate value**
    A value created during execution before the final result is returned, such as a selected sequence, codon, index, or translated amino acid.

    **Known-input, known-output test**
    A test in which both the input and correct expected result are established independently before evaluating the program's output.

    **Reading frame**
    The grouping of an mRNA sequence into consecutive three-nucleotide codons for translation. Changing the starting nucleotide changes how downstream codons are grouped.

    **Validation**
    The process of checking whether code behaves as intended across expected inputs, edge cases, and invalid inputs.
    """)
    return


if __name__ == "__main__":
    app.run()

## Slide 1. The question

**Do Voting Reminders Affect Whether Both Voters in a Household Turn Out?**

Start with the estimate. Assigning the Neighbors letter instead of the Self letter raised the probability that both household voters voted by **3.99 percentage points**. The project studies the outcome for the household as a whole. The original paper reports turnout for individual voters.

## Slide 2. The two letters

The Self letter listed recent turnout records for the household. The Neighbors letter also listed records for nearby households. Both letters described a follow-up mailing. Assignment was random within geographic blocks. The outcome comes from voting records for the August 2006 Michigan primary. [Study and examples of the letters](https://doi.org/10.1017/S000305540808009X)

## Slide 3. The household dataset

Each row represents a household with two study voters and one of the two assigned letters. Add the two turnout records to find whether neither, one, or both voted. We obtained 23,765 eligible households. The main comparison uses 19,813 households in the 6,912 blocks where the eligible sample includes both letters. [Sample counts](../data/sample_flow.json), [Data dictionary](../data/README.md)

## Slide 4. The regression and the test

$$Y_h = \alpha_{b(h)} + \tau D_h + \varepsilon_h$$

Explain that the household outcome is binary. With $D_h=1$ for Neighbors and $D_h=0$ for Self, $100\hat\tau$ is the estimated change in probability in percentage points. The block intercepts make the comparison within each randomization block. Test $H_0: \tau=0$ with a two-sided $t$ test that uses HC3 standard errors.

The variance of a binary outcome depends on its probability, so the errors are heteroskedastic. White's HC3 estimate allows this and also corrects for leverage, which is high because blocks contain only 2 to 4 households. The coefficient stays at 3.99 pp. The standard error rises from 0.63 pp under the classical formula to 0.79 pp with HC3. The intervals assume uncorrelated errors across households. [Inference results](../results/inference.json)

## Slide 5. The result and the checks

Show the [turnout chart](../results/turnout_by_letter.png). In the main sample, both voters turned out in **25.6%** of Self households and **29.7%** of Neighbors households. These are raw shares. The main estimate adjusts the comparison for blocks and gives a **95% interval of +2.45 to +5.53 pp**.

The estimate is +3.89 pp after adding 2004 turnout and +4.02 pp in the unadjusted model with all eligible households. A logit on all eligible households gives +4.02 pp without controls and +3.95 pp with 2004 turnout. All estimates are close in size. [Sensitivity figure](../results/effect_estimates.png), [Estimates](../results/estimates.csv)

## Slide 6. What the estimate means

We estimate the effect of assigning one complete letter in place of the other to households in this study. The experiment covers one Michigan primary. If neighbors discussed the letters, the result could depend on how many households received each letter.

## Questions to practice

| Question | Short answer |
|---|---|
| Why is this a cross-section? | Each household supplies one outcome from the same election. The 2004 turnout field is a pre-mailing characteristic. |
| Why use OLS with a binary outcome? | The coefficient gives a probability difference in simple units. The regression models the mean of a 0-or-1 outcome and uses a covariance estimate that allows unequal variance. |
| Can this regression forecast a household's turnout? | Some fitted values fall outside $[0, 1]$. We use the regression to estimate the difference between letters across households. |
| Where does the causal argument come from? | Assignment was random within blocks. The two-voter restriction uses household size recorded before assignment. The usual direct-effect interpretation also assumes no spillovers across households. |
| Why exclude some blocks from the main model? | With only one eligible letter in a block, its letter indicator is constant. That block cannot identify a within-block contrast. |
| Why HC3? | A binary outcome has variance $p(1-p)$, so the errors are heteroskedastic. HC3 is White's robust estimate with a leverage correction. Blocks of 2 to 4 households give high leverage, and the basic HC0 formula would understate the standard error. The OLS coefficient stays the same. |
| Does the balance check prove randomization? | The study design establishes random assignment. The balance check shows the observed difference in one pre-mailing outcome and the uncertainty around it. |
| Why are the raw gap and the coefficient different? | The raw gap compares all members of each group. The coefficient compares households within the same block, by the Frisch-Waugh-Lovell theorem. |
| Why also a logit, and why does it match the raw gap? | The logit keeps predicted probabilities between 0 and 1 and is estimated by maximum likelihood. We report the average change in probability from Self to Neighbors with a delta-method interval. With the letter as its only predictor, the logit reproduces the two group shares, so its effect equals the raw gap and the unadjusted OLS estimate. It has no block intercepts, so it agrees with the main model in size rather than exactly. |

# Do Voting Reminders Affect Whether Both Voters in a Household Turn Out?

**Assigning the Neighbors letter in place of the Self letter increased the probability that both household voters turned out by 3.99 percentage points.** The 95% confidence interval was 2.45 to 5.53 percentage points. The analysis covers 19,813 two-voter households in the August 2006 Michigan primary experiment.

![Turnout by letter. Both voters turned out in 25.6% of Self households and 29.7% of Neighbors households in the main sample.](results/turnout_by_letter.png)

## The comparison

Gerber, Green, and Larimer assigned households to mailings at random within geographic blocks. The **Self** letter listed the household's recent turnout records. The **Neighbors** letter listed those records and turnout records for nearby households. Each letter told recipients to expect an update after the primary. The study measured turnout from public voting records. [Published study](https://doi.org/10.1017/S000305540808009X)

The outcome is 1 when both study voters in a household voted in the August 2006 primary and 0 otherwise. One row represents one household at one election. We use August 2004 primary turnout to check balance before the mailings and to see whether adding it to the model changes the estimate. [Replication archive](https://doi.org/10.60600/YU/CGMWNW), [Data dictionary](data/README.md)

| Sample step | Count |
|---|---:|
| Voters in the source file | 344,084 |
| Households in the source file | 180,002 |
| Households with two study voters | 107,043 |
| Two-voter households assigned Self or Neighbors | 23,765 |
| Eligible households in blocks with both letters | 19,813 |

The main regression compares households within the 6,912 blocks where the eligible sample contains both letters. Blocks with one eligible letter provide no within-block comparison. The unadjusted sensitivity model uses all 23,765 eligible households. The build reproduces the published individual turnout rates in all five original groups before it makes the household dataset. [Sample counts](data/sample_flow.json), [Source turnout rates](data/source_turnout.csv)

## Model and inference

The main model is a linear probability model estimated by ordinary least squares.

$$Y_h = \alpha_{b(h)} + \tau D_h + \varepsilon_h$$

Here $Y_h$ is the household outcome, $D_h$ is 1 for Neighbors and 0 for Self, and $\alpha_{b(h)}$ is a separate intercept for each randomization block. The test is two-sided, with $H_0: \tau = 0$. Multiplying $\hat\tau$ by 100 gives the effect in percentage points.

The notebook subtracts each variable's block mean. By the Frisch-Waugh-Lovell theorem this gives the same OLS estimate as including block indicators.

Random assignment gives us comparable groups within blocks. Every block in the main sample contains both letters, so the model can estimate their difference separately from the block intercepts. The classical Gauss-Markov efficiency result assumes equal error variances and uncorrelated errors. We keep the OLS estimate and use White's heteroskedasticity-robust HC3 standard errors, which allow unequal variances. HC3 corrects each squared residual for leverage, which is high because blocks contain only 2 to 4 households. The intervals assume that the errors of different households are uncorrelated, including households in the same block. Linear models use a $t$ test with $n-k$ degrees of freedom, where $k$ counts the block intercepts and the regressors.

| Model | Households | Effect, pp | 95% CI, pp | Test |
|---|---:|---:|---:|---|
| Block fixed effects | 19,813 | +3.99 | +2.45 to +5.53 | $t$, HC3 |
| Block fixed effects and 2004 turnout | 19,813 | +3.89 | +2.37 to +5.42 | $t$, HC3 |
| Unadjusted OLS, all eligible households | 23,765 | +4.02 | +2.88 to +5.16 | $t$, HC3 |
| Logit, all eligible households | 23,765 | +4.02 | +2.88 to +5.16 | $z$, delta method |
| Logit and 2004 turnout, all eligible households | 23,765 | +3.95 | +2.83 to +5.08 | $z$, delta method |

- **Unequal variance.** A binary outcome has conditional variance $p(1-p)$, which can vary with the probability of the outcome. The residual variance from a regression with only the letter indicator is 0.191 for Self and 0.209 for Neighbors. The HC3 standard error is 0.79 pp. The classical standard error is 0.63 pp. With HC3, the $t$ statistic is 5.07 and the two-sided $p$ value is $4.04\times10^{-7}$.
- **Pre-mailing balance.** Applying the same block model to the share who voted in August 2004 gives a difference of +0.61 pp, with a 95% CI from $-0.79$ to +2.01 pp. This is a check on one measured characteristic. Random assignment provides the basis for the causal comparison.
- **Logit check.** A logit model estimated by maximum likelihood gives the average change in the predicted probability when the letter switches from Self to Neighbors. It uses all 23,765 eligible households without block intercepts, because blocks of 2 to 4 households are too small to estimate a separate intercept for each one. The effect is +4.02 pp without controls and +3.95 pp with 2004 turnout. The logit compares a different sample from the main model, so the estimates agree in size rather than exactly. The simple logit equals the unadjusted OLS estimate, as expected, because both reproduce the two observed group shares.

The estimate measures the effect of **assigning the Neighbors letter instead of the Self letter** to these study households. It covers the letter as a whole, including its description of the follow-up mailing. If recipients affected turnout in nearby households, the estimate depends on the mix of letters in this experiment. The study covers one primary and voters with a prior voting record. The linear model estimates the average difference. It gives fitted values outside the $[0, 1]$ range for 4,585 households, which limits its use for forecasting turnout in a specific household. The logit keeps predicted probabilities inside this range. [Study design and sample](https://doi.org/10.1017/S000305540808009X)

[Model estimates](results/estimates.csv), [Turnout by letter](results/turnout_by_letter.csv), [Inference results](results/inference.json), [Sensitivity figure](results/effect_estimates.png)

## Run the project

The whole analysis lives in [household_turnout.ipynb](household_turnout.ipynb). Install [uv](https://docs.astral.sh/uv/), open a terminal in the repository folder, and run all cells

To rebuild the household CSV from Yale, delete `data/households.csv` and run all cells again. The build cell stores the download in `data/raw/`. To use a copy you already have, place it at `data/raw/social_pressure.tab`.

## Prepare for the defense

The [six-minute defense outline](docs/defense.md) includes speaking points, charts, and questions to practice.

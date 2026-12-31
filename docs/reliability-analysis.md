# **VoltEdge – Warranty & Reliability Analysis Report** 

# **1. Objective** 

The objective of this analysis is to evaluate the warranty-period reliability of VoltEdge electrical products using historical-style synthetic failure data. 

The analysis focuses on: 

- Measuring observed product and product-family failure proportions. 

- Understanding when failures occur after installation. 

- Estimating product survival probability using Kaplan–Meier analysis. 

- Evaluating failure behaviour using Weibull, Exponential and Log-normal distributions. 

- Comparing parametric model estimates against non-parametric Kaplan–Meier estimates. 

- Identifying the limitations of the available observation period. 

The analysis uses Python, Pandas, NumPy, Matplotlib and the Lifelines library. 

**Important:** VoltEdge uses synthetic data. The results demonstrate an analytical workflow and should not be interpreted as evidence of actual field reliability or confirmed engineering root causes. 

# **2. Dataset Overview** 

The analysis uses two primary datasets: 

# **Dataset Purpose** 

unit_registry.csv Contains the product and installation details of each unit. 

failure_events.csv<sup>Contains failure records, failure dates, failure modes and exposure</sup> information. 

# **Dataset summary** 

|**Metric**|**Count**|
|---|---|
|Total registered units|41,390|
|Recorded failures|1,230|
|Units without recorded failures|40,160|
|Observed failure proportion|2.97%|



Units without recorded failures 97.03% 

The dataset includes six product models across two product families: 

- MCB: 24-month warranty. 

- MCCB: 36-month warranty. 

The overall data cutoff is 31 December 2026. 

The survival analysis uses installation date as the starting point because the objective is to evaluate how long a product operates after installation before a recorded failure or the end of its observation period. 

# **3. Data Preparation and Validation** 

Before conducting reliability analysis, the datasets were checked for missing values, duplicate unit records and date inconsistencies. 

# **Validation results** 

|**Validation check**|**Result**|
|---|---|
|Missing date values|0|
|Duplicate unit IDs in unit registry|0|
|Duplicate unit IDs in failure events|0|
|Installation before shipment|0|
|Failure before installation|0|
|Failures after warranty expiry|0|
|Failure-age mismatches|0|
|Exposure mismatches using cutoff logic|0|
|Installation-date mismatches across datasets|0|
|Warranty-date mismatches across datasets|0|



All authoritative validation checks passed. 

# **Exposure validation clarification** 

The initial normalized-date diagnostic reported 761 mismatches. This occurred because the diagnostic removed time components from timestamps before calculating exposure. 

The authoritative validation used the original timestamps and the observation cutoff logic. It returned zero mismatches across all 1,230 failure records. 

Therefore, the normalized-date diagnostic was not treated as a failed data-quality check. 

# **Survival dataset construction** 

A survival dataset was created with one record per registered unit. 

Two important variables were generated: 

**Duration:** Number of days from installation to the end of the unit's observation period. 

# **Event observed:** 

- 1 – A failure was recorded within the observation period. 

- 0 – No failure was recorded before observation ended. 

For failed units, duration represents the time from installation to failure. 

For units without a recorded failure, duration represents the time from installation to the earlier of warranty expiry or the overall data cutoff. 

These non-failed units are treated as **right-censored observations** . 

Right censoring does not mean that a product will never fail. It means that the product had no recorded failure during the period for which it was observed. 

# **Survival dataset validation** 

|**Metric**|**Result**|
|---|---|
|Total records|41,390|
|Observed failures|1,230|
|Right-censored records|40,160|
|Mean duration|636.97 days|
|Median duration|700 days|
|Minimum duration|1 day|
|Maximum duration|1,094 days|



The survival dataset passed its validation checks. 

# **4. Product-Level Reliability Analysis** 

The first analysis measures the observed failure proportion for each product. 

Failure proportion is calculated as: 

[ \text{Failure Proportion} = \frac{\text{Failed Units}}{\text{Total Units}}\times100 ] 

# **Product-level results** 

# **Product Units Failures Failure proportion** 

VE-MCCB-250 3,408 160 4.69% VE-MCCB-100 3,456 128 3.70% VE-MCCB-400 3,459 120 3.47% VE-MCB-032 10,432 294 2.82% VE-MCB-063 10,065 269 2.67% VE-MCB-016 10,570 259 2.45% 

# **Product-family results** 

# **Family Total units Failures Failure proportion** 

MCB 31,067 822 2.65% MCCB 10,323 408 3.95% 

# **Interpretation** 

VE-MCCB-250 has the highest observed failure proportion at 4.69%, while VE-MCB-016 has the lowest at 2.45%. 

At family level, MCCB has a higher observed failure proportion than MCB. 

However, this is a descriptive comparison rather than an exposure-adjusted reliability comparison. The two families have different warranty periods, and their observed durations are not identical. 

For that reason, survival analysis is used to account for differences in observation time and right censoring. 

# **5. Failure Age Analysis** 

Failure age represents the number of days between product installation and its recorded failure. 

The analysis examines the distribution of failure ages among units that experienced a failure. 

# **Failure age summary** 

|**Product**|**Failures**|**Mean ag**|**e Median a**|**ge Minim**|**um Maximum**|
|---|---|---|---|---|---|
|VE-MCCB-100|128|361.09|312|3|1,032|
|VE-MCB-063|269|322.28|318|3|712|
|VE-MCB-016|259|328.10|321|1|711|
|VE-MCB-032|294|326.41|330.5|2|721|
|VE-MCCB-250|160|395.74|370|4|1,067|
|VE-MCCB-400|120|422.70|445|1|1,055|



# **Interpretation** 

The median failure age varies across products. 

VE-MCCB-100 has a median failure age of 312 days, whereas VE-MCCB-400 has a median of 445 days. 

The MCCB products also show a wider range of failure ages, with some failures occurring beyond 1,000 days. 

This analysis describes the timing of failures among failed units only. It does not estimate the expected lifetime of all registered products because it excludes the information from units that have not failed. 

The Kaplan–Meier method addresses this limitation by incorporating both failed and rightcensored units. 

# **6. Kaplan–Meier Survival Analysis** 

# **6.1 Why Kaplan–Meier was used** 

A conventional failure proportion does not account for how long each product has been observed. 

For example, one unit may have been observed for 300 days without failure, while another may have been observed for 900 days without failure. 

Treating both units as simply non-failed would ignore this difference in observation time. 

The Kaplan–Meier estimator accounts for right-censored observations and estimates the probability that a product remains free from recorded failure beyond a particular time. 

Its mathematical expression is: 

[ S(t)=\prod_{t_i\leq t}\left(1-\frac{d_i}{n_i}\right) ] 

Where: 

- (S(t)) = Estimated survival probability at time (t). 

- (d_i) = Number of observed failures at time (t_i). 

- (n_i) = Number of units at risk immediately before time (t_i). 

The estimator updates survival probability whenever a failure occurs. Censored units leave the risk set but are not counted as failures. 

# **6.2 Overall Kaplan–Meier results** 

# **Time since installation Estimated survival** 

|90 days|99.5772%|
|---|---|
|180 days|99.1834%|
|365 days|98.3774%|
|540 days|97.4953%|
|720 days|96.7161%|



# **Interpretation** 

The estimated probability of remaining free from recorded failure decreases over time. 

At day 720, the estimated survival probability is approximately 96.72%. 

The corresponding estimated probability of experiencing a failure by that point is approximately 3.28%. 

This is a cumulative probability over the observed period. It does not mean that 3.28% of products fail every day or that the daily hazard is 3.28%. 

# **6.3 Median survival time** 

The Kaplan–Meier median survival time is reported as inf. 

This does not mean that the products have infinite lifetimes. 

The median survival time is the point at which estimated survival reaches 50%. Since the estimated survival probability remains above 50% throughout the observed period, the median was not reached. 

Therefore, the dataset does not provide an observed median failure time. 

# **6.4 Product-family comparison** 

# **Family Day Survival Estimated failure probability** 

MCB 90 99.64% 0.36% MCB 180 99.26% 0.74% MCB 365 98.49% 1.51% MCB 540 97.65% 2.35% MCB 720 96.95% 3.05% MCCB 90 99.38% 0.62% MCCB 180 98.95% 1.05% MCCB 365 98.04% 1.96% MCCB 540 97.04% 2.96% MCCB 720 96.01% 3.99% 

# **Interpretation** 

MCB shows a higher estimated survival probability than MCCB at all reported milestones. At day 720, the difference is approximately 0.94 percentage points. 

This is a descriptive difference within the synthetic dataset. It does not establish that MCB products are inherently more reliable than MCCB products. 

The day-720 comparison is particularly useful because both product families can be compared over the same 720-day period. 

# **7. Common 720-Day Observation Horizon** 

The original survival dataset contains different warranty periods: 

- MCB: 24 months. 

- MCCB: 36 months. 

Comparing the complete warranty periods directly would give the two families different maximum observation windows. 

To make the parametric model comparison consistent, a common observation horizon of 720 days was created. 

Any observation extending beyond day 720 was administratively censored at day 720. Failures occurring after day 720 were not counted as observed failures within this common horizon. 

# **Common-horizon dataset** 

# **Family Total units Failures within 720 days Censored units** 

|MCB|31,067|821|30,246|
|---|---|---|---|
|MCCB|10,323|355|9,968|
|**Total**|**41,390**|**1,176**|**40,214**|



The common-horizon dataset contains 54 fewer observed failures than the full dataset: 

- 53 MCCB failures occurred after day 720. 

- 1 MCB failure occurred after day 720. 

These failures remain part of the full warranty-period analysis but are treated as censored for the common 720-day comparison. 

This distinction is important: the common-horizon dataset is used for a fairer comparison of the two families over the same time window, not to replace the original survival dataset. 

# **8. Weibull Reliability Analysis** 

# **8.1 Why Weibull was used** 

The Kaplan–Meier estimator provides a non-parametric estimate of survival probability. Weibull analysis introduces a parametric distribution that can describe different hazard patterns through its shape parameter. 

The Weibull survival function is: 

[ S(t)=e^{-(t/\eta)^\beta} ] 

# Where: 

- (S(t)) = Survival probability. 

- (t) = Time since installation. 

- (\eta) = Scale parameter. 

- (\beta) = Shape parameter. 

The shape parameter is particularly important because it describes how the estimated hazard changes over time. 

# **8.2 Understanding the Weibull shape parameter** 

# **Shape parameter Hazard behaviour Interpretation** 

- (\beta < 1) Decreasing hazard Failure risk tends to decrease over time. (\beta = 1) Constant hazard Failure risk remains constant over time. (\beta > 1) Increasing hazard Failure risk tends to increase over time. 

These are statistical descriptions of the fitted hazard pattern. They do not independently identify the physical cause of product failures. 

# **8.3 Weibull model results** 

|**Parameter**|**MCB**|**MCCB**|
|---|---|---|
|Shape ((\beta))|1.0329|0.9401|
|Scale ((\eta)), days|20,734.32|22,165.52|
|Estimated median survival, days|14,540.49|15,009.54|
|Shape 95% CI – lower|0.9637|0.8442|
|Shape 95% CI – upper|1.1020|1.0360|
|Shape parameter p-value|0.3518|0.2211|



# **8.4 Interpretation of the shape parameter** 

For MCB, the estimated shape parameter is 1.0329. 

This is slightly above 1, suggesting a marginally increasing fitted hazard. 

For MCCB, the estimated shape parameter is 0.9401. 

This is slightly below 1, suggesting a marginally decreasing fitted hazard. 

However, both 95% confidence intervals include 1, and both p-values are greater than 0.05. 

Therefore, the analysis does not provide sufficient statistical evidence that either family's Weibull shape parameter differs from 1. 

The results are consistent with an approximately constant-hazard model over the analysed data, although they do not prove that the true hazard is constant. 

# **8.5 Understanding the large Weibull scale parameter** 

The fitted scale parameters are approximately 20,734 days for MCB and 22,166 days for MCCB. 

These values are much larger than the 720-day common observation horizon. 

The scale parameter is a fitted distribution parameter, not the observed average lifetime or warranty duration. 

The model estimates a long-term distribution using the limited failure information available. Because only 2.97% of the full dataset has recorded failures, with substantial right censoring, the long-term tail is weakly supported by the observations. 

The estimated median survival times of approximately 14,500–15,000 days should therefore not be presented as realistic product-life estimates. 

For this project, interpretation should remain focused on the observed 720-day horizon. 

# **9. Kaplan–Meier vs Weibull Validation** 

The Weibull model was compared against the Kaplan–Meier estimates at the same milestone days. 

This helps assess whether the fitted parametric distribution follows the non-parametric survival pattern within the observation period. 

# **Comparison results** 

# **Family Day KM survival Weibull survival Difference** 

|MCB|90|99.6427%|99.6376%|0.0051 pp|
|---|---|---|---|---|
|MCB|180|99.2597%|99.2600%|0.0003 pp|
|MCB|365|98.4889%|98.4703%|0.0186 pp|
|MCB|540|97.6467%|97.7163%|0.0696 pp|
|MCB|720|96.9524%|96.9383%|0.0141 pp|
|MCCB|90|99.3800%|99.4370%|0.0570 pp|
|MCCB|180|98.9538%|98.9226%|0.0312 pp|
|MCCB|365|98.0419%|97.9164%|0.1255 pp|



MCCB 540 97.0398% 97.0029% 0.0370 pp MCCB 720 96.0110% 96.0905% 0.0795 pp 

# **Interpretation** 

The Weibull estimates are close to the Kaplan–Meier estimates across the selected milestones. 

The maximum absolute difference is: 

- MCB: 0.0696 percentage points. 

- MCCB: 0.1255 percentage points. 

This indicates that the fitted Weibull curves reproduce the observed survival pattern reasonably closely at these selected points. 

However, close agreement within 720 days does not validate predictions far beyond the observation horizon. 

The comparison supports using Weibull as a reasonable in-horizon parametric representation, but it does not establish the accuracy of long-term lifetime extrapolation. 

# **10. Exponential and Log-normal Distribution Comparison** 

After fitting Weibull models, Exponential and Log-normal distributions were also evaluated. 

The purpose was to compare alternative assumptions about the underlying failure-time distribution. 

# **10.1 Exponential distribution** 

The Exponential model assumes a constant hazard over time. 

Its survival function is: 

[ S(t)=e^{-t/\theta} ] 

Where (\theta) is the scale parameter, representing the mean lifetime under the Exponential model. 

In Lifelines, this parameter is reported as lambda_. 

The corresponding hazard is: 

[ 

# h(t)=\frac{1}{\theta} 

# ] 

Unlike Weibull, the Exponential distribution does not estimate a separate shape parameter. It assumes constant hazard. 

This makes it a useful comparison because Weibull becomes an Exponential distribution when its shape parameter equals 1. 

# **10.2 Log-normal distribution** 

The Log-normal model assumes that the natural logarithm of failure time follows a normal distribution. 

[ 

# \ln(T)\sim N(\mu,\sigma^2) 

# ] 

Where: 

- (\mu) = Mean of log-transformed failure time. 

- (\sigma) = Standard deviation of log-transformed failure time. 

The Log-normal distribution can represent positively skewed failure times and a nonconstant hazard pattern. 

Unlike the Exponential model, it does not assume a constant hazard. 

# **10.3 Model comparison using AIC** 

Akaike Information Criterion (AIC) was used to compare the fitted distributions. 

AIC balances model fit against model complexity. A lower AIC indicates a better relative trade-off among the models fitted to the same dataset. 

[ 

AIC=2k-2\ln(L) 

] 

Where: 

- (k) = Number of estimated model parameters. 

- (L) = Maximum likelihood. 

# **AIC comparison results** 

# **AIC rank Delta AIC Family Distribution AIC** 

|MCB|Exponential|18,153.16 1|0.00|
|---|---|---|---|
|MCB|Weibull|18,154.28 2|1.11|
|MCB|Log-normal|18,165.43 3|12.26|
|MCCB|Exponential|7,665.33 1|0.00|
|MCCB|Weibull|7,665.90 2|0.56|
|MCCB|Log-normal|7,677.83 3|12.49|



# **Interpretation** 

For both product families, the Exponential distribution has the lowest AIC. 

However, the difference between Exponential and Weibull is small: 

- MCB: Delta AIC = 1.11. 

- MCCB: Delta AIC = 0.56. 

A difference below 2 generally indicates that the models have similar relative support in the fitted dataset. 

Therefore, Exponential and Weibull provide similarly supported descriptions of the observed data. 

The Log-normal model has a substantially higher AIC for both families, with Delta AIC values greater than 10. 

This indicates considerably weaker relative support for the Log-normal model compared with the other two distributions. 

# **Model selection conclusion** 

The Exponential distribution is the preferred model based on AIC, with Weibull remaining a close alternative. 

This result is consistent with the Weibull shape confidence intervals including 1. 

The findings support an approximately constant-hazard description over the analysed observation window, but they do not prove that the underlying physical failure process has a constant hazard. 

AIC values should only be compared among models fitted to the same family dataset. MCB and MCCB AIC values should not be compared directly. 

# **11. Parametric Model Parameters** 

The fitted Exponential and Log-normal models also provide additional parameter estimates. 

# **Exponential model** 

# **Family Scale parameter (lambda_)** 

MCB 23,255.62 days 

MCCB 17,915.61 days 

For the Exponential model, the scale parameter is the reciprocal of the constant hazard rate. These estimates are model parameters and should not be interpreted as observed average product lifetimes. 

# **Log-normal model** 

**Family Mu (mu_) Sigma (sigma_)** 

MCB 11.4626 2.5975 

MCCB 11.5473 2.8051 

The Log-normal parameters describe the fitted distribution of log-transformed failure times. 

Because the Log-normal model performed substantially worse under AIC, these estimates are not used as the primary reliability model for this project. 

The parameter p-values shown in the Lifelines summaries are tests against the software's parameter-specific reference values. They should not be interpreted as evidence that one distribution is superior to another. AIC is the comparison criterion used here. 

# **12. Key Findings** 

The analysis produced the following findings: 

1. **Overall observed failure proportion:** 2.97% of registered units had a recorded failure during their respective observation periods. 

2. **Product-level variation:** VE-MCCB-250 had the highest observed failure proportion at 4.69%, while VE-MCB-016 had the lowest at 2.45%. 

3. **Family-level variation:** MCCB had a higher observed failure proportion than MCB, although their different warranty periods and exposure windows must be considered. 

4. **Failure timing:** Median failure ages varied across products, ranging from 312 to 445 days. 

5. **Kaplan–Meier estimates:** Overall estimated survival at day 720 was 96.7162%. 

6. **Family comparison:** MCB had higher estimated survival than MCCB at the selected milestones within the common 720-day period. 

7. **Weibull analysis:** Both fitted shape parameters were close to 1, and their confidence intervals included 1. 

8. **Model validation:** Weibull survival estimates were close to Kaplan–Meier estimates at the selected milestones. 

9. **Distribution comparison:** Exponential achieved the lowest AIC for both families, while Weibull had a similar AIC. Log-normal had substantially weaker relative support. 

10. **Long-term estimates:** The large fitted scale and median survival values are extrapolations and should not be treated as validated product-life estimates. 

# **13. Limitations** 

The following limitations must be considered when interpreting the results: 

- The dataset is synthetic and does not represent actual field-return or manufacturer warranty records. 

- The analysis is limited to the available observation period and warranty windows. 

- Right censoring means that the eventual failure times of non-failed units are unknown. 

- MCB and MCCB have different warranty periods, so family comparisons should use a common observation horizon. 

- The low observed failure proportion and high censoring level limit the information available for estimating long-term distribution tails. 

- Parametric model agreement within 720 days does not guarantee accurate extrapolation beyond 720 days. 

- The analysis identifies statistical patterns but does not establish physical failure causes. 

- The analysis does not yet include an investigation of failure modes, batch effects or engineering root causes through dedicated reliability diagnostics. 

**14. Conclusion** 

The reliability analysis established a complete workflow from data validation and failure-age analysis to non-parametric survival estimation and parametric distribution comparison. 

Kaplan–Meier analysis provided survival estimates while accounting for right-censored units. Weibull analysis was used to examine the shape of the failure hazard and was validated against Kaplan–Meier estimates over the common 720-day observation horizon. 

The Weibull shape parameters were close to 1, with confidence intervals that included 1. The Exponential distribution also achieved the lowest AIC for both product families, while Weibull remained a close alternative. The Log-normal distribution received substantially weaker relative support. 

Based on these results, the Exponential model is the preferred candidate by AIC, with Weibull retained as a useful alternative for examining hazard behaviour. 

The analysis is limited to the observed warranty period and does not establish actual product lifetime or physical failure causes. 


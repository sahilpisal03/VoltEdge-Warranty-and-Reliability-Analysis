# **VoltEdge — Exploratory Data Analysis (EDA) Report** 

# **1. Project Overview** 

VoltEdge is a synthetic warranty and reliability analytics project designed to investigate product failures, manufacturing quality, warranty claims, financial exposure and operational performance. 

The objective of this EDA phase is to understand the underlying data, identify potential reliability concerns, discover patterns across products, batches and regions, and identify areas requiring deeper engineering investigation. 

The analysis uses five datasets: 

- Product Master 

- Sales Transactions 

- Unit Registry 

- Failure Events 

- Warranty Claims 

The datasets passed the structural and relational validation checks performed during data generation. 

# **2. Product Performance** 

# **Key findings** 

- VE-MCB-032 recorded the highest absolute failure count. 

- VE-MCCB-400 recorded the lowest absolute failure count. 

- VE-MCCB-250 was initially identified as having the highest failure rate. 

- VE-MCG-016 was initially identified as having the lowest failure rate. 

- Product rankings differed when comparing absolute failure counts with failure proportions. 

# **Business interpretation** 

Failure counts and failure rates provide different perspectives on product performance. 

A product with a high failure count may have a larger installed population, while a product with a lower failure count may have a higher proportion of affected units. 

VE-MCCB-250 was therefore identified as a potential reliability investigation priority, while VE-MCB-032 remains important because of its higher failure volume and warranty expenditure. 

**Investigation priority:** Compare product failure proportions, population sizes, product age and exposure before making final reliability decisions. 

# **3. Failure Mode Analysis** 

# **Key findings** 

- Most frequent failure mode: Contact Overheating. 

- Least frequent failure mode: Mechanical Failure. 

- Leading failure categories: 

   1. Contact Overheating 

   2. Terminal Connection Problems 

   3. Nuisance Tripping 

- Contact Overheating was also identified as the highest-cost failure category in the initial analysis. 

# **Business interpretation** 

Contact Overheating and Terminal Connection Problems deserve attention because of their reported frequency and financial impact. 

Nuisance Tripping is another important investigation area. 

However, failure frequency alone does not establish the engineering root cause. Potential contributing factors include electrical operating conditions, product selection, installation practices, component characteristics and manufacturing quality. 

Mechanical Failure being less frequent does not independently establish that mechanical product design is satisfactory. 

**Investigation priority:** Examine engineering test results, electrical operating conditions, terminal connections, manufacturing inspection records and installation quality. 

# **4. Batch Quality Analysis** 

# **Key findings** 

- Highest failure count batch: B2411_VE-MCB-032_1. 

- Initially reported highest failure-rate batch: B2411_VE-MCB-032_1. 

- Identified 3× risk batch: B2403_VE-MCB-016_1. 

- The highest-failure batch had a 1× risk multiplier. 

# **Business interpretation** 

The observation that a normal-risk batch recorded a high failure volume is worth investigating. 

The risk multiplier alone cannot explain the observed failures. Batch population, product distribution, manufacturing conditions and random variation must also be considered. 

# **Recommended investigation** 

- Compare the number of registered units across batches. 

- Identify the most frequent failure modes within each batch. 

- Compare product age at failure. 

- Investigate manufacturing dates, production shifts and inspection results. 

- Examine installation quality and warranty claim evidence. 

- Compare the 1× and 3× risk batches. 

**Investigation priority:** B2411_VE-MCB-032_1, subject to confirmation using the corrected batch-specific failure proportions. 

# **5. Regional Performance** 

# **Key findings** 

- West recorded the highest absolute failure count. 

- East was initially identified as having the highest failure rate. 

- West recorded approximately 350 failures and an initially reported failure rate of approximately 0.7%. 

# **Business interpretation** 

The region with the highest failure volume is not necessarily the region with the highest failure proportion. 

Potential contributing factors include: 

- Product mix across regions. 

- Batch distribution. 

- Installation quality. 

- Environmental conditions. 

- Electrical supply conditions. 

- Customer usage and application. 

- Regional operational differences. 

**Investigation priority:** Compare product-level and batch-level performance across regions before attributing differences to environmental or operational conditions. 

# **6. Failure Timing and Product Age** 

# **Key findings** 

- The product-age distribution showed fluctuations, with a noticeable reduction in observations beyond approximately 600 days. 

- The exposure distribution showed a concentration around 700–720 days. 

- Monthly failure observations generally increased over the analysed period, with fluctuations. 

# **Business interpretation** 

Product age and exposure are important dimensions of reliability analysis. 

The observed distributions require further investigation to determine whether failures are concentrated during early product life, during normal operation or at later stages. 

The decline in observations after 600 days does not necessarily indicate improved reliability. It could also reflect differences in the number of units reaching that age. 

**Investigation priority:** Analyse time-to-failure, product age, installation dates, units at risk and observation periods. 

# **7. Warranty Claims Analysis** 

# **Key findings** 

- Approximately 80% of claims were approved. 

- Approximately 20% were rejected. 

- VE-MCB-032 recorded the highest claim count in the initial analysis. 

- Monthly failure and claim trends showed broadly similar patterns with a potential timeline shift. 

# **Business interpretation** 

The difference between failure dates and claim submission dates may reflect the time required for customers to identify issues, report failures and submit warranty claims. 

However, similar monthly trends do not establish direct proportionality or causation. 

Approval and rejection outcomes also do not independently establish whether a failure was genuine or fraudulent. 

**Investigation priority:** Analyse the time between failure occurrence and claim submission, rejection reasons, supporting evidence and claim outcomes. 

# **8. Warranty Cost Analysis** 

# **Key findings** 

|**Metric**|**Initial finding**|
|---|---|
|Mean warranty cost|₹3,360|
|Median warranty cost<br>Total warranty expenditure|₹3,056<br> ₹31,37,771|
|Highest-cost product|VE-MCB-032|
|Highest-cost failure mode|Contact Overheating|



# **Business interpretation** 

Total warranty expenditure represents the overall financial exposure. 

The mean being higher than the median suggests that higher-cost claims may be influencing average expenditure. 

Contact Overheating deserves attention because it was identified as a leading failure category by both frequency and total cost. 

The frequently observed ₹250 charge may represent a standard visiting fee, but this requires confirmation from the actual cost components. 

**Investigation priority:** Examine warranty cost distribution, average cost per claim, cost by product and cost by failure mode. 

# **9. Operational Performance** 

# **Key findings** 

- Average resolution time: 17 days. 

- Median resolution time: 17 days. 

- Longest observed resolution time: 30 days. 

- Approved and rejected claims showed different monthly resolution patterns. 

- Claims received and claims resolved showed broadly similar trends with a potential timeline shift. 

# **Business interpretation** 

Resolution time is an important indicator of warranty operations. 

However, the average resolution time alone cannot establish whether the pending backlog is increasing. 

Backlog analysis requires opening backlog, new claims received and claims resolved. 

Recommended operational KPIs: 

- Average resolution time. 

- Median resolution time. 

- Claims received. 

- Claims resolved. 

- Pending claims. 

- Claim aging. 

- Percentage of claims resolved within SLA. 

- Approved and rejected claim counts. 

**Investigation priority:** Examine claim lifecycle data and identify potential operational bottlenecks. 

# **10. Relationships and Cross-Analysis** 

The initial EDA identified several relationships worth investigating: 

- Failure counts and warranty claims show broadly similar temporal patterns. 

- Contact Overheating was prominent in VE-MCB-032. 

- VE-MCB-032 was identified as a major contributor to warranty expenditure. 

- Contact Overheating, Terminal Connection Problems and Nuisance Tripping were leading failure categories. 

- Additional insulation degradation complaints were noted in the initial analysis and require verification against the underlying records. 

These observations provide potential investigation paths connecting product performance, failure modes, warranty costs and manufacturing quality. 

They should not be interpreted as confirmed causal relationships. 

# **11. Overall Business Findings** 

# **Five major findings** 

1. VE-MCB-032 recorded the highest absolute failure count, while VE-MCCB-250 was initially reported to have the highest failure proportion. 

2. Contact Overheating, Terminal Connection Problems and Nuisance Tripping were the leading failure categories. 

3. B2411_VE-MCB-032_1 was initially identified as the highest-failure batch despite its 1× risk multiplier. 

4. West recorded the highest failure count, while East was initially identified as having the highest failure rate. 

5. Initial warranty expenditure was approximately ₹31.38 lakh, with an average resolution time of 17 days. 

# **Recommended management actions** 

# **1. Product and batch investigation** 

Investigate VE-MCCB-250 based on its initially reported failure proportion and VE-MCB-032 based on its failure volume and warranty expenditure. 

# **2. Manufacturing and engineering quality** 

Investigate Contact Overheating, Terminal Connection Problems and Nuisance Tripping using engineering tests, production inspection records and installation data. 

# **3. Warranty process improvement** 

Monitor resolution time, SLA compliance, claim aging and pending backlog to identify potential operational bottlenecks. 

# **12. Data Limitations** 

This project uses synthetic data designed to simulate manufacturing sales, product failures and warranty operations. 

Although structural and relational validation checks were performed, the generated patterns may not accurately represent real-world manufacturing behaviour. 

Some relationships and risk patterns were deliberately introduced during data generation. 

Consequently, the findings should be treated as exploratory observations rather than verified engineering conclusions. 

# **Additional data required in a real-world environment** 

|**Department**|**Additional data**|
|---|---|
|Manufacturing|Production date, shift, line, machine, operator, inspection results|
|Quality|Defect classification, inspection reports, corrective actions|
|Engineering|Product specifications, electrical test results, root-cause reports|
|Installation|Installation date, technician, site conditions, installation checklist|
|Customer Service|Complaint date, complaint category, supporting evidence|
|Environment|Temperature, humidity, voltage fluctuations, electrical load|
|Warranty|Claim submission date, approval reason, rejection reason, pending status|
|Operations|Staffing, workload, SLA, processing and resolution timestamps|



# **13. Conclusion and Next Steps** 

The initial EDA identified potential product reliability concerns, leading failure categories, batch-level differences, regional variations, warranty expenditure and operational improvement opportunities. 

However, descriptive analysis alone is insufficient to establish product reliability or identify engineering root causes. 

The next phase will focus on: 

1. Reliability metrics and failure proportions. 

2. Product age and exposure analysis. 

3. Time-to-failure analysis. 

4. Reliability distributions and survival analysis. 

5. Statistical comparisons across products and batches. 

The objective is to move from describing observed failures to understanding how reliably products perform over time and identifying where further investigation is justified. 

**Project milestone completed: Initial Exploratory Data Analysis.** 


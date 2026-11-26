# Business Recommendations

## Data-backed recommendations

These recommendations apply only to the synthetic Kaggle data and must not be
presented as findings from an actual retail company.

## Recommended actions after actual results are verified

1. **Support Electronics:** it has the highest category sales (156,905).
   Track inventory and promotion response, without assuming causation.
2. **Monitor low-sales periods:** September 2023 recorded 23,620, the lowest
   observed month. Investigate synthetic campaign timing, stock, or seasonality
   as hypotheses rather than established causes.
3. **Compare category strategies:** Clothing (155,580) closely trails
   Electronics, while Beauty totals 143,515. Test category promotions using
   controlled, like-for-like periods.
4. **Improve source granularity:** add real product/SKU, region, and profit
   fields before treating product, regional, or profit findings as available.
5. **Improve data capture:** add or validate order IDs, dates, product/category,
   region, quantity, sales, and profit fields before publication.
6. **Control return and refund reporting:** document whether negative sales are
   returns, refunds, adjustments, or data errors, and apply one consistent
   business rule in Python, Oracle, and Power BI.
7. **Test opportunities:** use promotions, cross-selling, and stock-allocation
   experiments only after comparing like-for-like periods and actual segment
   performance.

## Acceptance condition

Replace these general recommendations with data-specific actions only after
`reports/validation_report.txt` confirms the source and cleaned totals agree
within 0.1%, or after documenting why they do not.
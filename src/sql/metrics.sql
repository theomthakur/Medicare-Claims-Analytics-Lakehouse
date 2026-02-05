SELECT
    provider_state,
    provider_type,
    data_year,
    SUM(tot_mdcr_pymt_amt) AS total_payments,
    SUM(tot_benes) AS total_beneficiaries,
    SUM(tot_srvcs) AS total_services,
    CASE
        WHEN SUM(tot_benes) > 0 THEN SUM(tot_mdcr_pymt_amt) / SUM(tot_benes)
        ELSE NULL
    END AS payment_per_beneficiary,
    CASE
        WHEN SUM(tot_benes) > 0 THEN SUM(bene_dual_cnt) / SUM(tot_benes)
        ELSE NULL
    END AS dual_share
FROM claims
GROUP BY provider_state, provider_type, data_year;

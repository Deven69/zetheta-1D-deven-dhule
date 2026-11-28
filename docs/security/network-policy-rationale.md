# Network policy rationale

The service graph comes from `docs/architecture/services.yaml`. The
generator applies service dependencies in all three environments.
RFC 5737 external CIDRs in the catalogue are documentation placeholders,
not real FinServ or provider addresses.

| # | From | To | Port | Rationale |
|---:|---|---|---:|---|
| 1 | payment-gateway (payments-dev) | transaction-processor (payments-dev) | 8443 | Submit an authorized payment for execution. |
| 2 | payment-gateway (payments-dev) | fraud-detection-engine (risk-dev) | 8443 | Check the payment for fraud before execution. |
| 3 | payment-gateway (payments-dev) | notification-service (customer-dev) | 8443 | Send the customer a payment status update. |
| 4 | payment-gateway (payments-dev) | configuration-service (platform-dev) | 8443 | Read approved payment service configuration. |
| 5 | payment-gateway (payments-dev) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 6 | payment-gateway (payments-dev) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 7 | monitoring/prometheus | payment-gateway (payments-dev) | 9102 | Scrape service metrics for operational monitoring. |
| 8 | transaction-processor (payments-dev) | settlement-engine (payments-dev) | 8443 | Forward captured transactions for settlement. |
| 9 | transaction-processor (payments-dev) | risk-scoring-engine (risk-dev) | 8443 | Obtain the risk score required for processing. |
| 10 | transaction-processor (payments-dev) | audit-log-aggregator (risk-dev) | 8443 | Record transaction processing events. |
| 11 | transaction-processor (payments-dev) | configuration-service (platform-dev) | 8443 | Read approved transaction processing configuration. |
| 12 | transaction-processor (payments-dev) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 13 | transaction-processor (payments-dev) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 14 | monitoring/prometheus | transaction-processor (payments-dev) | 9102 | Scrape service metrics for operational monitoring. |
| 15 | settlement-engine (payments-dev) | audit-log-aggregator (risk-dev) | 8443 | Record settlement decisions and outcomes. |
| 16 | settlement-engine (payments-dev) | compliance-reporting-service (risk-dev) | 8443 | Provide settlement records for compliance reporting. |
| 17 | settlement-engine (payments-dev) | configuration-service (platform-dev) | 8443 | Read approved settlement configuration. |
| 18 | settlement-engine (payments-dev) | 203.0.113.0/24 | 443 | Send settlement instructions to the payment processor. |
| 19 | settlement-engine (payments-dev) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 20 | settlement-engine (payments-dev) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 21 | monitoring/prometheus | settlement-engine (payments-dev) | 9102 | Scrape service metrics for operational monitoring. |
| 22 | refund-service (payments-dev) | transaction-processor (payments-dev) | 8443 | Verify the original transaction before refunding. |
| 23 | refund-service (payments-dev) | notification-service (customer-dev) | 8443 | Notify the customer about a refund. |
| 24 | refund-service (payments-dev) | audit-log-aggregator (risk-dev) | 8443 | Record refund decisions and outcomes. |
| 25 | refund-service (payments-dev) | configuration-service (platform-dev) | 8443 | Read approved refund service configuration. |
| 26 | refund-service (payments-dev) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 27 | refund-service (payments-dev) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 28 | monitoring/prometheus | refund-service (payments-dev) | 9102 | Scrape service metrics for operational monitoring. |
| 29 | recurring-payments-scheduler (payments-dev) | payment-gateway (payments-dev) | 8443 | Initiate scheduled payments through the payment gateway. |
| 30 | recurring-payments-scheduler (payments-dev) | configuration-service (platform-dev) | 8443 | Read approved schedule and retry settings. |
| 31 | recurring-payments-scheduler (payments-dev) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 32 | recurring-payments-scheduler (payments-dev) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 33 | monitoring/prometheus | recurring-payments-scheduler (payments-dev) | 9102 | Scrape service metrics for operational monitoring. |
| 34 | fraud-detection-engine (risk-dev) | risk-scoring-engine (risk-dev) | 8443 | Calculate a risk score for each transaction. |
| 35 | fraud-detection-engine (risk-dev) | aml-screening-service (risk-dev) | 8443 | Screen transaction parties for AML risk. |
| 36 | fraud-detection-engine (risk-dev) | configuration-service (platform-dev) | 8443 | Read approved fraud detection configuration. |
| 37 | fraud-detection-engine (risk-dev) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 38 | fraud-detection-engine (risk-dev) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 39 | monitoring/prometheus | fraud-detection-engine (risk-dev) | 9102 | Scrape service metrics for operational monitoring. |
| 40 | aml-screening-service (risk-dev) | audit-log-aggregator (risk-dev) | 8443 | Record AML screening decisions. |
| 41 | aml-screening-service (risk-dev) | configuration-service (platform-dev) | 8443 | Read approved AML screening configuration. |
| 42 | aml-screening-service (risk-dev) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 43 | aml-screening-service (risk-dev) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 44 | monitoring/prometheus | aml-screening-service (risk-dev) | 9102 | Scrape service metrics for operational monitoring. |
| 45 | risk-scoring-engine (risk-dev) | configuration-service (platform-dev) | 8443 | Read approved risk model and threshold configuration. |
| 46 | risk-scoring-engine (risk-dev) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 47 | risk-scoring-engine (risk-dev) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 48 | monitoring/prometheus | risk-scoring-engine (risk-dev) | 9102 | Scrape service metrics for operational monitoring. |
| 49 | compliance-reporting-service (risk-dev) | audit-log-aggregator (risk-dev) | 8443 | Retrieve retained audit events for compliance reports. |
| 50 | compliance-reporting-service (risk-dev) | configuration-service (platform-dev) | 8443 | Read approved reporting configuration. |
| 51 | compliance-reporting-service (risk-dev) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 52 | compliance-reporting-service (risk-dev) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 53 | monitoring/prometheus | compliance-reporting-service (risk-dev) | 9102 | Scrape service metrics for operational monitoring. |
| 54 | audit-log-aggregator (risk-dev) | configuration-service (platform-dev) | 8443 | Read approved log routing and retention configuration. |
| 55 | audit-log-aggregator (risk-dev) | 192.0.2.0/24 | 6514 | Forward encrypted audit events to the SIEM. |
| 56 | audit-log-aggregator (risk-dev) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 57 | audit-log-aggregator (risk-dev) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 58 | monitoring/prometheus | audit-log-aggregator (risk-dev) | 9102 | Scrape service metrics for operational monitoring. |
| 59 | user-management-service (customer-dev) | notification-service (customer-dev) | 8443 | Send account lifecycle notifications. |
| 60 | user-management-service (customer-dev) | configuration-service (platform-dev) | 8443 | Read approved user management configuration. |
| 61 | user-management-service (customer-dev) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 62 | user-management-service (customer-dev) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 63 | monitoring/prometheus | user-management-service (customer-dev) | 9102 | Scrape service metrics for operational monitoring. |
| 64 | kyc-verification-service (customer-dev) | aml-screening-service (risk-dev) | 8443 | Screen KYC subjects for AML risk. |
| 65 | kyc-verification-service (customer-dev) | configuration-service (platform-dev) | 8443 | Read approved KYC verification configuration. |
| 66 | kyc-verification-service (customer-dev) | 192.0.2.0/24 | 443 | Query the designated external KYC verification provider. |
| 67 | kyc-verification-service (customer-dev) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 68 | kyc-verification-service (customer-dev) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 69 | monitoring/prometheus | kyc-verification-service (customer-dev) | 9102 | Scrape service metrics for operational monitoring. |
| 70 | notification-service (customer-dev) | configuration-service (platform-dev) | 8443 | Read approved notification templates and routing settings. |
| 71 | notification-service (customer-dev) | 198.51.100.0/24 | 443 | Deliver notifications through the designated external provider. |
| 72 | notification-service (customer-dev) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 73 | notification-service (customer-dev) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 74 | monitoring/prometheus | notification-service (customer-dev) | 9102 | Scrape service metrics for operational monitoring. |
| 75 | customer-support-ticketing (customer-dev) | notification-service (customer-dev) | 8443 | Notify customers about support ticket updates. |
| 76 | customer-support-ticketing (customer-dev) | user-management-service (customer-dev) | 8443 | Resolve customer identity for support cases. |
| 77 | customer-support-ticketing (customer-dev) | configuration-service (platform-dev) | 8443 | Read approved support workflow configuration. |
| 78 | customer-support-ticketing (customer-dev) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 79 | customer-support-ticketing (customer-dev) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 80 | monitoring/prometheus | customer-support-ticketing (customer-dev) | 9102 | Scrape service metrics for operational monitoring. |
| 81 | preference-manager (customer-dev) | user-management-service (customer-dev) | 8443 | Associate preferences with the correct customer account. |
| 82 | preference-manager (customer-dev) | configuration-service (platform-dev) | 8443 | Read approved preference defaults and options. |
| 83 | preference-manager (customer-dev) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 84 | preference-manager (customer-dev) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 85 | monitoring/prometheus | preference-manager (customer-dev) | 9102 | Scrape service metrics for operational monitoring. |
| 86 | api-gateway (platform-dev) | payment-gateway (payments-dev) | 8443 | Route approved payment API requests. |
| 87 | api-gateway (platform-dev) | refund-service (payments-dev) | 8443 | Route authorized refund API requests. |
| 88 | api-gateway (platform-dev) | user-management-service (customer-dev) | 8443 | Route customer account API requests. |
| 89 | api-gateway (platform-dev) | kyc-verification-service (customer-dev) | 8443 | Route customer verification API requests. |
| 90 | api-gateway (platform-dev) | customer-support-ticketing (customer-dev) | 8443 | Route customer support API requests. |
| 91 | api-gateway (platform-dev) | preference-manager (customer-dev) | 8443 | Route customer preference API requests. |
| 92 | api-gateway (platform-dev) | report-generator (platform-dev) | 8443 | Route authorized report requests. |
| 93 | api-gateway (platform-dev) | configuration-service (platform-dev) | 8443 | Read approved gateway routing configuration. |
| 94 | api-gateway (platform-dev) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 95 | api-gateway (platform-dev) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 96 | monitoring/prometheus | api-gateway (platform-dev) | 9102 | Scrape service metrics for operational monitoring. |
| 97 | service-registry (platform-dev) | configuration-service (platform-dev) | 8443 | Read approved service registration policy. |
| 98 | service-registry (platform-dev) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 99 | service-registry (platform-dev) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 100 | monitoring/prometheus | service-registry (platform-dev) | 9102 | Scrape service metrics for operational monitoring. |
| 101 | configuration-service (platform-dev) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 102 | configuration-service (platform-dev) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 103 | monitoring/prometheus | configuration-service (platform-dev) | 9102 | Scrape service metrics for operational monitoring. |
| 104 | health-monitor (platform-dev) | service-registry (platform-dev) | 8443 | Check health endpoints for registered services. |
| 105 | health-monitor (platform-dev) | configuration-service (platform-dev) | 8443 | Read approved health-check intervals and thresholds. |
| 106 | health-monitor (platform-dev) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 107 | health-monitor (platform-dev) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 108 | monitoring/prometheus | health-monitor (platform-dev) | 9102 | Scrape service metrics for operational monitoring. |
| 109 | report-generator (platform-dev) | compliance-reporting-service (risk-dev) | 8443 | Retrieve compliance data for authorized reports. |
| 110 | report-generator (platform-dev) | audit-log-aggregator (risk-dev) | 8443 | Retrieve audit data for authorized reports. |
| 111 | report-generator (platform-dev) | configuration-service (platform-dev) | 8443 | Read approved report definitions and output settings. |
| 112 | report-generator (platform-dev) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 113 | report-generator (platform-dev) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 114 | monitoring/prometheus | report-generator (platform-dev) | 9102 | Scrape service metrics for operational monitoring. |
| 115 | payment-gateway (payments-staging) | transaction-processor (payments-staging) | 8443 | Submit an authorized payment for execution. |
| 116 | payment-gateway (payments-staging) | fraud-detection-engine (risk-staging) | 8443 | Check the payment for fraud before execution. |
| 117 | payment-gateway (payments-staging) | notification-service (customer-staging) | 8443 | Send the customer a payment status update. |
| 118 | payment-gateway (payments-staging) | configuration-service (platform-staging) | 8443 | Read approved payment service configuration. |
| 119 | payment-gateway (payments-staging) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 120 | payment-gateway (payments-staging) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 121 | monitoring/prometheus | payment-gateway (payments-staging) | 9102 | Scrape service metrics for operational monitoring. |
| 122 | transaction-processor (payments-staging) | settlement-engine (payments-staging) | 8443 | Forward captured transactions for settlement. |
| 123 | transaction-processor (payments-staging) | risk-scoring-engine (risk-staging) | 8443 | Obtain the risk score required for processing. |
| 124 | transaction-processor (payments-staging) | audit-log-aggregator (risk-staging) | 8443 | Record transaction processing events. |
| 125 | transaction-processor (payments-staging) | configuration-service (platform-staging) | 8443 | Read approved transaction processing configuration. |
| 126 | transaction-processor (payments-staging) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 127 | transaction-processor (payments-staging) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 128 | monitoring/prometheus | transaction-processor (payments-staging) | 9102 | Scrape service metrics for operational monitoring. |
| 129 | settlement-engine (payments-staging) | audit-log-aggregator (risk-staging) | 8443 | Record settlement decisions and outcomes. |
| 130 | settlement-engine (payments-staging) | compliance-reporting-service (risk-staging) | 8443 | Provide settlement records for compliance reporting. |
| 131 | settlement-engine (payments-staging) | configuration-service (platform-staging) | 8443 | Read approved settlement configuration. |
| 132 | settlement-engine (payments-staging) | 203.0.113.0/24 | 443 | Send settlement instructions to the payment processor. |
| 133 | settlement-engine (payments-staging) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 134 | settlement-engine (payments-staging) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 135 | monitoring/prometheus | settlement-engine (payments-staging) | 9102 | Scrape service metrics for operational monitoring. |
| 136 | refund-service (payments-staging) | transaction-processor (payments-staging) | 8443 | Verify the original transaction before refunding. |
| 137 | refund-service (payments-staging) | notification-service (customer-staging) | 8443 | Notify the customer about a refund. |
| 138 | refund-service (payments-staging) | audit-log-aggregator (risk-staging) | 8443 | Record refund decisions and outcomes. |
| 139 | refund-service (payments-staging) | configuration-service (platform-staging) | 8443 | Read approved refund service configuration. |
| 140 | refund-service (payments-staging) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 141 | refund-service (payments-staging) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 142 | monitoring/prometheus | refund-service (payments-staging) | 9102 | Scrape service metrics for operational monitoring. |
| 143 | recurring-payments-scheduler (payments-staging) | payment-gateway (payments-staging) | 8443 | Initiate scheduled payments through the payment gateway. |
| 144 | recurring-payments-scheduler (payments-staging) | configuration-service (platform-staging) | 8443 | Read approved schedule and retry settings. |
| 145 | recurring-payments-scheduler (payments-staging) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 146 | recurring-payments-scheduler (payments-staging) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 147 | monitoring/prometheus | recurring-payments-scheduler (payments-staging) | 9102 | Scrape service metrics for operational monitoring. |
| 148 | fraud-detection-engine (risk-staging) | risk-scoring-engine (risk-staging) | 8443 | Calculate a risk score for each transaction. |
| 149 | fraud-detection-engine (risk-staging) | aml-screening-service (risk-staging) | 8443 | Screen transaction parties for AML risk. |
| 150 | fraud-detection-engine (risk-staging) | configuration-service (platform-staging) | 8443 | Read approved fraud detection configuration. |
| 151 | fraud-detection-engine (risk-staging) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 152 | fraud-detection-engine (risk-staging) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 153 | monitoring/prometheus | fraud-detection-engine (risk-staging) | 9102 | Scrape service metrics for operational monitoring. |
| 154 | aml-screening-service (risk-staging) | audit-log-aggregator (risk-staging) | 8443 | Record AML screening decisions. |
| 155 | aml-screening-service (risk-staging) | configuration-service (platform-staging) | 8443 | Read approved AML screening configuration. |
| 156 | aml-screening-service (risk-staging) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 157 | aml-screening-service (risk-staging) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 158 | monitoring/prometheus | aml-screening-service (risk-staging) | 9102 | Scrape service metrics for operational monitoring. |
| 159 | risk-scoring-engine (risk-staging) | configuration-service (platform-staging) | 8443 | Read approved risk model and threshold configuration. |
| 160 | risk-scoring-engine (risk-staging) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 161 | risk-scoring-engine (risk-staging) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 162 | monitoring/prometheus | risk-scoring-engine (risk-staging) | 9102 | Scrape service metrics for operational monitoring. |
| 163 | compliance-reporting-service (risk-staging) | audit-log-aggregator (risk-staging) | 8443 | Retrieve retained audit events for compliance reports. |
| 164 | compliance-reporting-service (risk-staging) | configuration-service (platform-staging) | 8443 | Read approved reporting configuration. |
| 165 | compliance-reporting-service (risk-staging) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 166 | compliance-reporting-service (risk-staging) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 167 | monitoring/prometheus | compliance-reporting-service (risk-staging) | 9102 | Scrape service metrics for operational monitoring. |
| 168 | audit-log-aggregator (risk-staging) | configuration-service (platform-staging) | 8443 | Read approved log routing and retention configuration. |
| 169 | audit-log-aggregator (risk-staging) | 192.0.2.0/24 | 6514 | Forward encrypted audit events to the SIEM. |
| 170 | audit-log-aggregator (risk-staging) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 171 | audit-log-aggregator (risk-staging) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 172 | monitoring/prometheus | audit-log-aggregator (risk-staging) | 9102 | Scrape service metrics for operational monitoring. |
| 173 | user-management-service (customer-staging) | notification-service (customer-staging) | 8443 | Send account lifecycle notifications. |
| 174 | user-management-service (customer-staging) | configuration-service (platform-staging) | 8443 | Read approved user management configuration. |
| 175 | user-management-service (customer-staging) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 176 | user-management-service (customer-staging) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 177 | monitoring/prometheus | user-management-service (customer-staging) | 9102 | Scrape service metrics for operational monitoring. |
| 178 | kyc-verification-service (customer-staging) | aml-screening-service (risk-staging) | 8443 | Screen KYC subjects for AML risk. |
| 179 | kyc-verification-service (customer-staging) | configuration-service (platform-staging) | 8443 | Read approved KYC verification configuration. |
| 180 | kyc-verification-service (customer-staging) | 192.0.2.0/24 | 443 | Query the designated external KYC verification provider. |
| 181 | kyc-verification-service (customer-staging) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 182 | kyc-verification-service (customer-staging) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 183 | monitoring/prometheus | kyc-verification-service (customer-staging) | 9102 | Scrape service metrics for operational monitoring. |
| 184 | notification-service (customer-staging) | configuration-service (platform-staging) | 8443 | Read approved notification templates and routing settings. |
| 185 | notification-service (customer-staging) | 198.51.100.0/24 | 443 | Deliver notifications through the designated external provider. |
| 186 | notification-service (customer-staging) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 187 | notification-service (customer-staging) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 188 | monitoring/prometheus | notification-service (customer-staging) | 9102 | Scrape service metrics for operational monitoring. |
| 189 | customer-support-ticketing (customer-staging) | notification-service (customer-staging) | 8443 | Notify customers about support ticket updates. |
| 190 | customer-support-ticketing (customer-staging) | user-management-service (customer-staging) | 8443 | Resolve customer identity for support cases. |
| 191 | customer-support-ticketing (customer-staging) | configuration-service (platform-staging) | 8443 | Read approved support workflow configuration. |
| 192 | customer-support-ticketing (customer-staging) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 193 | customer-support-ticketing (customer-staging) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 194 | monitoring/prometheus | customer-support-ticketing (customer-staging) | 9102 | Scrape service metrics for operational monitoring. |
| 195 | preference-manager (customer-staging) | user-management-service (customer-staging) | 8443 | Associate preferences with the correct customer account. |
| 196 | preference-manager (customer-staging) | configuration-service (platform-staging) | 8443 | Read approved preference defaults and options. |
| 197 | preference-manager (customer-staging) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 198 | preference-manager (customer-staging) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 199 | monitoring/prometheus | preference-manager (customer-staging) | 9102 | Scrape service metrics for operational monitoring. |
| 200 | api-gateway (platform-staging) | payment-gateway (payments-staging) | 8443 | Route approved payment API requests. |
| 201 | api-gateway (platform-staging) | refund-service (payments-staging) | 8443 | Route authorized refund API requests. |
| 202 | api-gateway (platform-staging) | user-management-service (customer-staging) | 8443 | Route customer account API requests. |
| 203 | api-gateway (platform-staging) | kyc-verification-service (customer-staging) | 8443 | Route customer verification API requests. |
| 204 | api-gateway (platform-staging) | customer-support-ticketing (customer-staging) | 8443 | Route customer support API requests. |
| 205 | api-gateway (platform-staging) | preference-manager (customer-staging) | 8443 | Route customer preference API requests. |
| 206 | api-gateway (platform-staging) | report-generator (platform-staging) | 8443 | Route authorized report requests. |
| 207 | api-gateway (platform-staging) | configuration-service (platform-staging) | 8443 | Read approved gateway routing configuration. |
| 208 | api-gateway (platform-staging) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 209 | api-gateway (platform-staging) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 210 | monitoring/prometheus | api-gateway (platform-staging) | 9102 | Scrape service metrics for operational monitoring. |
| 211 | service-registry (platform-staging) | configuration-service (platform-staging) | 8443 | Read approved service registration policy. |
| 212 | service-registry (platform-staging) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 213 | service-registry (platform-staging) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 214 | monitoring/prometheus | service-registry (platform-staging) | 9102 | Scrape service metrics for operational monitoring. |
| 215 | configuration-service (platform-staging) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 216 | configuration-service (platform-staging) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 217 | monitoring/prometheus | configuration-service (platform-staging) | 9102 | Scrape service metrics for operational monitoring. |
| 218 | health-monitor (platform-staging) | service-registry (platform-staging) | 8443 | Check health endpoints for registered services. |
| 219 | health-monitor (platform-staging) | configuration-service (platform-staging) | 8443 | Read approved health-check intervals and thresholds. |
| 220 | health-monitor (platform-staging) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 221 | health-monitor (platform-staging) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 222 | monitoring/prometheus | health-monitor (platform-staging) | 9102 | Scrape service metrics for operational monitoring. |
| 223 | report-generator (platform-staging) | compliance-reporting-service (risk-staging) | 8443 | Retrieve compliance data for authorized reports. |
| 224 | report-generator (platform-staging) | audit-log-aggregator (risk-staging) | 8443 | Retrieve audit data for authorized reports. |
| 225 | report-generator (platform-staging) | configuration-service (platform-staging) | 8443 | Read approved report definitions and output settings. |
| 226 | report-generator (platform-staging) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 227 | report-generator (platform-staging) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 228 | monitoring/prometheus | report-generator (platform-staging) | 9102 | Scrape service metrics for operational monitoring. |
| 229 | payment-gateway (payments-prod) | transaction-processor (payments-prod) | 8443 | Submit an authorized payment for execution. |
| 230 | payment-gateway (payments-prod) | fraud-detection-engine (risk-prod) | 8443 | Check the payment for fraud before execution. |
| 231 | payment-gateway (payments-prod) | notification-service (customer-prod) | 8443 | Send the customer a payment status update. |
| 232 | payment-gateway (payments-prod) | configuration-service (platform-prod) | 8443 | Read approved payment service configuration. |
| 233 | payment-gateway (payments-prod) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 234 | payment-gateway (payments-prod) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 235 | monitoring/prometheus | payment-gateway (payments-prod) | 9102 | Scrape service metrics for operational monitoring. |
| 236 | transaction-processor (payments-prod) | settlement-engine (payments-prod) | 8443 | Forward captured transactions for settlement. |
| 237 | transaction-processor (payments-prod) | risk-scoring-engine (risk-prod) | 8443 | Obtain the risk score required for processing. |
| 238 | transaction-processor (payments-prod) | audit-log-aggregator (risk-prod) | 8443 | Record transaction processing events. |
| 239 | transaction-processor (payments-prod) | configuration-service (platform-prod) | 8443 | Read approved transaction processing configuration. |
| 240 | transaction-processor (payments-prod) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 241 | transaction-processor (payments-prod) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 242 | monitoring/prometheus | transaction-processor (payments-prod) | 9102 | Scrape service metrics for operational monitoring. |
| 243 | settlement-engine (payments-prod) | audit-log-aggregator (risk-prod) | 8443 | Record settlement decisions and outcomes. |
| 244 | settlement-engine (payments-prod) | compliance-reporting-service (risk-prod) | 8443 | Provide settlement records for compliance reporting. |
| 245 | settlement-engine (payments-prod) | configuration-service (platform-prod) | 8443 | Read approved settlement configuration. |
| 246 | settlement-engine (payments-prod) | 203.0.113.0/24 | 443 | Send settlement instructions to the payment processor. |
| 247 | settlement-engine (payments-prod) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 248 | settlement-engine (payments-prod) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 249 | monitoring/prometheus | settlement-engine (payments-prod) | 9102 | Scrape service metrics for operational monitoring. |
| 250 | refund-service (payments-prod) | transaction-processor (payments-prod) | 8443 | Verify the original transaction before refunding. |
| 251 | refund-service (payments-prod) | notification-service (customer-prod) | 8443 | Notify the customer about a refund. |
| 252 | refund-service (payments-prod) | audit-log-aggregator (risk-prod) | 8443 | Record refund decisions and outcomes. |
| 253 | refund-service (payments-prod) | configuration-service (platform-prod) | 8443 | Read approved refund service configuration. |
| 254 | refund-service (payments-prod) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 255 | refund-service (payments-prod) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 256 | monitoring/prometheus | refund-service (payments-prod) | 9102 | Scrape service metrics for operational monitoring. |
| 257 | recurring-payments-scheduler (payments-prod) | payment-gateway (payments-prod) | 8443 | Initiate scheduled payments through the payment gateway. |
| 258 | recurring-payments-scheduler (payments-prod) | configuration-service (platform-prod) | 8443 | Read approved schedule and retry settings. |
| 259 | recurring-payments-scheduler (payments-prod) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 260 | recurring-payments-scheduler (payments-prod) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 261 | monitoring/prometheus | recurring-payments-scheduler (payments-prod) | 9102 | Scrape service metrics for operational monitoring. |
| 262 | fraud-detection-engine (risk-prod) | risk-scoring-engine (risk-prod) | 8443 | Calculate a risk score for each transaction. |
| 263 | fraud-detection-engine (risk-prod) | aml-screening-service (risk-prod) | 8443 | Screen transaction parties for AML risk. |
| 264 | fraud-detection-engine (risk-prod) | configuration-service (platform-prod) | 8443 | Read approved fraud detection configuration. |
| 265 | fraud-detection-engine (risk-prod) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 266 | fraud-detection-engine (risk-prod) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 267 | monitoring/prometheus | fraud-detection-engine (risk-prod) | 9102 | Scrape service metrics for operational monitoring. |
| 268 | aml-screening-service (risk-prod) | audit-log-aggregator (risk-prod) | 8443 | Record AML screening decisions. |
| 269 | aml-screening-service (risk-prod) | configuration-service (platform-prod) | 8443 | Read approved AML screening configuration. |
| 270 | aml-screening-service (risk-prod) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 271 | aml-screening-service (risk-prod) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 272 | monitoring/prometheus | aml-screening-service (risk-prod) | 9102 | Scrape service metrics for operational monitoring. |
| 273 | risk-scoring-engine (risk-prod) | configuration-service (platform-prod) | 8443 | Read approved risk model and threshold configuration. |
| 274 | risk-scoring-engine (risk-prod) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 275 | risk-scoring-engine (risk-prod) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 276 | monitoring/prometheus | risk-scoring-engine (risk-prod) | 9102 | Scrape service metrics for operational monitoring. |
| 277 | compliance-reporting-service (risk-prod) | audit-log-aggregator (risk-prod) | 8443 | Retrieve retained audit events for compliance reports. |
| 278 | compliance-reporting-service (risk-prod) | configuration-service (platform-prod) | 8443 | Read approved reporting configuration. |
| 279 | compliance-reporting-service (risk-prod) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 280 | compliance-reporting-service (risk-prod) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 281 | monitoring/prometheus | compliance-reporting-service (risk-prod) | 9102 | Scrape service metrics for operational monitoring. |
| 282 | audit-log-aggregator (risk-prod) | configuration-service (platform-prod) | 8443 | Read approved log routing and retention configuration. |
| 283 | audit-log-aggregator (risk-prod) | 192.0.2.0/24 | 6514 | Forward encrypted audit events to the SIEM. |
| 284 | audit-log-aggregator (risk-prod) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 285 | audit-log-aggregator (risk-prod) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 286 | monitoring/prometheus | audit-log-aggregator (risk-prod) | 9102 | Scrape service metrics for operational monitoring. |
| 287 | user-management-service (customer-prod) | notification-service (customer-prod) | 8443 | Send account lifecycle notifications. |
| 288 | user-management-service (customer-prod) | configuration-service (platform-prod) | 8443 | Read approved user management configuration. |
| 289 | user-management-service (customer-prod) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 290 | user-management-service (customer-prod) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 291 | monitoring/prometheus | user-management-service (customer-prod) | 9102 | Scrape service metrics for operational monitoring. |
| 292 | kyc-verification-service (customer-prod) | aml-screening-service (risk-prod) | 8443 | Screen KYC subjects for AML risk. |
| 293 | kyc-verification-service (customer-prod) | configuration-service (platform-prod) | 8443 | Read approved KYC verification configuration. |
| 294 | kyc-verification-service (customer-prod) | 192.0.2.0/24 | 443 | Query the designated external KYC verification provider. |
| 295 | kyc-verification-service (customer-prod) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 296 | kyc-verification-service (customer-prod) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 297 | monitoring/prometheus | kyc-verification-service (customer-prod) | 9102 | Scrape service metrics for operational monitoring. |
| 298 | notification-service (customer-prod) | configuration-service (platform-prod) | 8443 | Read approved notification templates and routing settings. |
| 299 | notification-service (customer-prod) | 198.51.100.0/24 | 443 | Deliver notifications through the designated external provider. |
| 300 | notification-service (customer-prod) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 301 | notification-service (customer-prod) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 302 | monitoring/prometheus | notification-service (customer-prod) | 9102 | Scrape service metrics for operational monitoring. |
| 303 | customer-support-ticketing (customer-prod) | notification-service (customer-prod) | 8443 | Notify customers about support ticket updates. |
| 304 | customer-support-ticketing (customer-prod) | user-management-service (customer-prod) | 8443 | Resolve customer identity for support cases. |
| 305 | customer-support-ticketing (customer-prod) | configuration-service (platform-prod) | 8443 | Read approved support workflow configuration. |
| 306 | customer-support-ticketing (customer-prod) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 307 | customer-support-ticketing (customer-prod) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 308 | monitoring/prometheus | customer-support-ticketing (customer-prod) | 9102 | Scrape service metrics for operational monitoring. |
| 309 | preference-manager (customer-prod) | user-management-service (customer-prod) | 8443 | Associate preferences with the correct customer account. |
| 310 | preference-manager (customer-prod) | configuration-service (platform-prod) | 8443 | Read approved preference defaults and options. |
| 311 | preference-manager (customer-prod) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 312 | preference-manager (customer-prod) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 313 | monitoring/prometheus | preference-manager (customer-prod) | 9102 | Scrape service metrics for operational monitoring. |
| 314 | api-gateway (platform-prod) | payment-gateway (payments-prod) | 8443 | Route approved payment API requests. |
| 315 | api-gateway (platform-prod) | refund-service (payments-prod) | 8443 | Route authorized refund API requests. |
| 316 | api-gateway (platform-prod) | user-management-service (customer-prod) | 8443 | Route customer account API requests. |
| 317 | api-gateway (platform-prod) | kyc-verification-service (customer-prod) | 8443 | Route customer verification API requests. |
| 318 | api-gateway (platform-prod) | customer-support-ticketing (customer-prod) | 8443 | Route customer support API requests. |
| 319 | api-gateway (platform-prod) | preference-manager (customer-prod) | 8443 | Route customer preference API requests. |
| 320 | api-gateway (platform-prod) | report-generator (platform-prod) | 8443 | Route authorized report requests. |
| 321 | api-gateway (platform-prod) | configuration-service (platform-prod) | 8443 | Read approved gateway routing configuration. |
| 322 | api-gateway (platform-prod) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 323 | api-gateway (platform-prod) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 324 | monitoring/prometheus | api-gateway (platform-prod) | 9102 | Scrape service metrics for operational monitoring. |
| 325 | service-registry (platform-prod) | configuration-service (platform-prod) | 8443 | Read approved service registration policy. |
| 326 | service-registry (platform-prod) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 327 | service-registry (platform-prod) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 328 | monitoring/prometheus | service-registry (platform-prod) | 9102 | Scrape service metrics for operational monitoring. |
| 329 | configuration-service (platform-prod) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 330 | configuration-service (platform-prod) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 331 | monitoring/prometheus | configuration-service (platform-prod) | 9102 | Scrape service metrics for operational monitoring. |
| 332 | health-monitor (platform-prod) | service-registry (platform-prod) | 8443 | Check health endpoints for registered services. |
| 333 | health-monitor (platform-prod) | configuration-service (platform-prod) | 8443 | Read approved health-check intervals and thresholds. |
| 334 | health-monitor (platform-prod) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 335 | health-monitor (platform-prod) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 336 | monitoring/prometheus | health-monitor (platform-prod) | 9102 | Scrape service metrics for operational monitoring. |
| 337 | report-generator (platform-prod) | compliance-reporting-service (risk-prod) | 8443 | Retrieve compliance data for authorized reports. |
| 338 | report-generator (platform-prod) | audit-log-aggregator (risk-prod) | 8443 | Retrieve audit data for authorized reports. |
| 339 | report-generator (platform-prod) | configuration-service (platform-prod) | 8443 | Read approved report definitions and output settings. |
| 340 | report-generator (platform-prod) | vault/vault | 8200 | Retrieve short-lived credentials using the workload identity. |
| 341 | report-generator (platform-prod) | istio-system/istiod | 15012 | Allow the service-mesh proxy to receive control-plane configuration. |
| 342 | monitoring/prometheus | report-generator (platform-prod) | 9102 | Scrape service metrics for operational monitoring. |
| 343 | payments-dev | kube-system/coredns | 53/UDP,TCP | Resolve Kubernetes service names and approved external hostnames. |
| 344 | risk-dev | kube-system/coredns | 53/UDP,TCP | Resolve Kubernetes service names and approved external hostnames. |
| 345 | customer-dev | kube-system/coredns | 53/UDP,TCP | Resolve Kubernetes service names and approved external hostnames. |
| 346 | platform-dev | kube-system/coredns | 53/UDP,TCP | Resolve Kubernetes service names and approved external hostnames. |
| 347 | payments-staging | kube-system/coredns | 53/UDP,TCP | Resolve Kubernetes service names and approved external hostnames. |
| 348 | risk-staging | kube-system/coredns | 53/UDP,TCP | Resolve Kubernetes service names and approved external hostnames. |
| 349 | customer-staging | kube-system/coredns | 53/UDP,TCP | Resolve Kubernetes service names and approved external hostnames. |
| 350 | platform-staging | kube-system/coredns | 53/UDP,TCP | Resolve Kubernetes service names and approved external hostnames. |
| 351 | payments-prod | kube-system/coredns | 53/UDP,TCP | Resolve Kubernetes service names and approved external hostnames. |
| 352 | risk-prod | kube-system/coredns | 53/UDP,TCP | Resolve Kubernetes service names and approved external hostnames. |
| 353 | customer-prod | kube-system/coredns | 53/UDP,TCP | Resolve Kubernetes service names and approved external hostnames. |
| 354 | platform-prod | kube-system/coredns | 53/UDP,TCP | Resolve Kubernetes service names and approved external hostnames. |
| 355 | ingress/ingress-controller | api-gateway (platform-dev) | 8443 | Route approved external requests to the FinServ API entry point. |
| 356 | ingress/ingress-controller | api-gateway (platform-staging) | 8443 | Route approved external requests to the FinServ API entry point. |
| 357 | ingress/ingress-controller | api-gateway (platform-prod) | 8443 | Route approved external requests to the FinServ API entry point. |

Coverage: **357 of 357 declared paths** are represented.

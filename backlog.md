# AGRIMS — Product backlog

Single source of truth for the Agriculture & Agro-Processing Management System. Initial baseline: 2026-12-10. Derived from two anonymized commercial scenarios: estate-grown coffee and externally sourced dried fruit. No customer names, confidential source links or operational data are published. Requirements are proposed, not signed-off contractual commitments.

## Architecture and scope

Frappe v16 foundation; ERPNext and Frappe HR integrations planned. Support own estates, out-growers/cooperatives, independent processors and hybrid enterprises. Crop-specific logic belongs in configuration templates. Reuse existing ERPNext transactions rather than parallel stock/accounting ledgers. Company isolation, permissions, audit, unit conversions and idempotent posting are mandatory. Livestock, forestry, unrelated integrations and expansion to additional crops are separately scoped. Offline architecture, tax, accounting policy, bank formats and detailed rules require discovery.

## Requirement register

Every row starts Planned; PR and evidence are unassigned. Update this file with each implementation PR; do not mark Done without acceptance evidence and deployment gates. IDs are permanent. Priority order is dependency-driven, not a contractual delivery schedule.

| ID | Module | Origin | Requirement | Acceptance criteria | Status | PR | Evidence |
|---|---|---|---|---|---|---|---|
| AGR-001 | Foundation | Both | Scaffold, dependency declarations, versioning, release checks | Clean install and migration on v16; package imports; no implicit frappe hook dependency | Planned | — | — |
| AGR-002 | Foundation | Both | Onboarding and role-based navigation | Administrator installs and assigns roles; permitted user discovers first operational record; Desktop, Dock, Sidebar and Workspace verified | Planned | — | — |
| AGR-003 | Foundation | Both | Business model configuration | Enable own estate, external sourcing, processing or hybrid per company without code forks | Planned | — | — |
| AGR-004 | Masters | Both | Farm, estate, land unit and geographic hierarchy | Support internal/external ownership, GPS, region/district/village, area, parent blocks and historical changes | Planned | — | — |
| AGR-005 | Masters | Estate | Crop, variety, planting, season and population | Track perennial and annual crops, planting year, tree count, replacements, density and historical yield; no overlap ambiguity | Planned | — | — |
| AGR-006 | Masters | Outgrower | Farmer, cooperative, producer group and aggregator | Unique farmer identity, linked farms, group/program membership and controlled supplier/customer linkage | Planned | — | — |
| AGR-007 | Masters | Both | Activities, units, equipment and facilities | Configurable activities, UOM conversions, resources, warehouses and effective dates; validate dimensional compatibility | Planned | — | — |
| AGR-008 | Field | Estate | Agronomy planning and nursery | Plan pruning, weeding, spraying, fertilizing, irrigation, seedlings and transplantation; compare actual and planned usage and alert overdue work | Planned | — | — |
| AGR-009 | Field | Estate | Daily field operations | Capture block, crop, season, workers, quantity, inputs, equipment, supervisor, evidence and date; approve/return/reverse with audit | Planned | — | — |
| AGR-010 | Field | Estate | Material and equipment consumption | Link approved issues, fuel, tractor hours, PPE and maintenance to ERPNext; report variances and asset costs | Planned | — | — |
| AGR-011 | Labor | Estate | Worker engagement and attendance | Permanent, casual and seasonal workers, crews, supervisors, engagement history, attendance corrections and access controls | Planned | — | — |
| AGR-012 | Labor | Estate | Hybrid piecework rates | Effective-dated time, quantity and area rates, approved quantities, variable payroll frequencies and reproducible earnings | Planned | — | — |
| AGR-013 | Labor | Estate | Harvest tickets and measurement | Configurable bucket/crate/weight units including 20-litre bucket profile; unique ticket sequences, punch counts, replacements, missing/duplicate controls and reconciliation | Planned | — | — |
| AGR-014 | Labor | Estate | Payroll integration and corrections | Approved earnings transfer once to Frappe HR; monthly/biweekly periods, arrears, advances, reversals and payment failures; statutory rules stay in payroll | Planned | — | — |
| AGR-015 | Labor | Estate | Labor allocation | Distribute approved actual payroll costs by hours, days, quantity, area or approved driver across blocks/activities; reconcile totals and shared/statutory costs | Planned | — | — |
| AGR-016 | Harvest | Estate | Harvest collection and intake | Capture source block, worker/crew, date, quantity, UOM, verified tickets and intake lots; prevent duplicate posting | Planned | — | — |
| AGR-017 | Sourcing | Outgrower | Produce procurement | ERPNext quotation/proforma/PO references, agreed price and schedule, deductions, partial deliveries, amendments and approvals | Planned | — | — |
| AGR-018 | Sourcing | Outgrower | Collection and truck receiving | Driver/vehicle, gross/tare/net, crates, PO and farmer/farm split; block submission if split totals or sources missing | Planned | — | — |
| AGR-019 | Sourcing | Outgrower | Input distribution and credit | Issue/sell seedlings, fertilizer, pesticides and equipment through ERPNext; track farmer receivables and controlled dual-party creation | Planned | — | — |
| AGR-020 | Sourcing | Outgrower | Farmer settlement | Reconcile approved produce payable with input receivable, deductions, partial settlements and reversals using ERPNext accounting; no duplicate posting | Planned | — | — |
| AGR-021 | Intake | Both | Unified produce intake | Support own harvest, external procurement and mixed source lots; stock receipt references and quantity reconciliation | Planned | — | — |
| AGR-022 | Quality | Both | Configurable quality inspection | Use ERPNext inspection where possible; sampling, numeric/qualitative tests, formula/threshold, mandatory checks, approved grading and holds | Planned | — | — |
| AGR-023 | Quality | Both | Incoming acceptance and rejection | Split accepted/rejected quantities and grades; prevent batch release before approval; segregate rejected inventory | Planned | — | — |
| AGR-024 | Quality | Both | Lab and in-process testing | Unique sample IDs, multiple readings/testers, time series, approved results, exception alerts and historical comparisons | Planned | — | — |
| AGR-025 | Processing | Both | Configurable process routes | Stages, input/output items, BOM/work order mappings, equipment, time, labor, material, by-products and optional routes per crop | Planned | — | — |
| AGR-026 | Processing | Both | Stage execution and equipment | Record stage start/end, vessel/bed/line, capacity, cleaning, readings and overdue operations; validate resource conflicts | Planned | — | — |
| AGR-027 | Processing | Both | Conversion, yield and waste | Record input/output weights, moisture, loss, damaged in transit/receiving/production, waste and reason; mass balance within approved tolerances | Planned | — | — |
| AGR-028 | Processing | Both | Batch split, merge and repack | Preserve many-to-many genealogy and quantities, grade segregation, stock entries and allocation of cost/QC; prevent cyclic genealogy | Planned | — | — |
| AGR-029 | Traceability | Both | Farm-to-pack genealogy | Forward/backward traversal from field/farmer through receipt, intermediate, finished batch and shipment; verify multi-source lineage and recall queries | Planned | — | — |
| AGR-030 | Traceability | Outgrower | Batch and container QR labels | Unique lot/container/pack codes and configurable label formats; scan to exact source chain; avoid exposing sensitive data | Planned | — | — |
| AGR-031 | Traceability | Outgrower | Public traceability portal and API | Public allowlisted region/product/story; authenticated detailed chain with permissions; rate limits and no personal/GPS exposure without authorization | Planned | — | — |
| AGR-032 | Costing | Estate | Block, activity and season cost | Reconcile GL-linked labor, material, fuel, machinery and overheads; report cost per hectare, plant and activity | Planned | — | — |
| AGR-033 | Costing | Both | Production batch and unit cost | Allocate shared processing cost, split/merge cost and by-products; reconcile inventory and GL without double counting; cost per unit finished output | Planned | — | — |
| AGR-034 | Costing | Estate | Budget, WIP and capitalization | Reuse ERPNext budget and asset/project flows; confirm bearer plant, biological asset, harvest valuation and capitalization policies before posting | Planned | — | — |
| AGR-035 | Sales | Both | Produce contracts and lot reservation | Allocate multiple lots to contracts and vice versa, grade/quality constraints, substitutions, shipment windows and available stock controls | Planned | — | — |
| AGR-036 | Sales | Estate | Samples and prospects | Track sample quantities, lot, QC, customer feedback and conversion to contract; stock deduction when applicable | Planned | — | — |
| AGR-037 | Sales | Outgrower | Consignment stock and settlement | Dispatch to consignee, record sold/returned/damaged quantities, commissions, net payable, 30/60-day terms and aging; reconcile stock and AR | Planned | — | — |
| AGR-038 | Sales | Both | Export readiness and documents | Track packing list, invoice, certificates, permits, shipping references and quality release; jurisdiction-specific integrations separate | Planned | — | — |
| AGR-039 | Mobile | Estate | Mobile-first field capture | Fast phone-friendly forms, minimal input, role access, attachments and local language labels | Planned | — | — |
| AGR-040 | Mobile | Estate | Offline capture assessment and engine | Confirm connectivity and scope first; encrypted local queue, idempotency, conflict resolution, retries, sync status, authentication and offline test evidence | Planned | — | — |
| AGR-041 | Analytics | Both | Role dashboards and navigation | Director, finance, estate, HR, QC, export and sourcing views; permission-safe cards/charts, drilldowns, Dock/Sidebar/Workspace and actual data fixtures | Planned | — | — |
| AGR-042 | Analytics | Both | Operational reports and exceptions | Yield, activity, labor, cost, stock age/waste, QC, source participation, settlement, contract stock, budgets and exception alerts; scheduled reports and export permissions | Planned | — | — |
| AGR-043 | Controls | Both | Workflow and audit | Approval authority, segregation of duties, master changes, period lock/reopen, correction reasons, notification and audit retention | Planned | — | — |
| AGR-044 | Integration | Both | ERPNext core integration | Reuse Company, Item, UOM, Batch, Warehouse, Supplier, Customer, Purchase/Sales, Stock, Manufacturing, Accounts, Assets and Quality; atomic idempotent posting and cancellation | Planned | — | — |
| AGR-045 | Integration | Estate | Local payroll, tax and bank exports | Country-specific tax/payroll configuration and corporate tax support separate; bank file format confirmed before development; no hardcoded statutory rates | Planned | — | — |
| AGR-046 | Templates | Estate | Coffee configuration | Cherry intake, wet/dry routes, parchment, green coffee, 500g sample, cupping/hulling, moisture, grading and DEBE profile; validate with synthetic fixtures | Planned | — | — |
| AGR-047 | Templates | Outgrower | Mango configuration | Brix/ripeness, whole/sliced/dried conversion, citric soak, dryer cycle, grades A/B/C, QR and farmer splits; validate with synthetic fixtures | Planned | — | — |
| AGR-048 | Templates | Outgrower | Localization and additional crops | Mandinka/Wolof best-effort translation; configurable labels, other crops and juice only when separately scoped; no customer data in repo | Planned | — | — |
| AGR-049 | Delivery | Both | Migration and discovery confirmation | Confirm source data, opening balances, history, ownership, rules, thresholds and representative samples; no assumptions treated as approved | Planned | — | — |
| AGR-050 | Delivery | Both | UAT and release evidence | Test own-estate and external sourcing journeys, hybrid sourcing, stock/GL/payroll reconciliation, permissions, rollback, training and first-use onboarding | Planned | — | — |

## Release gate

- Static dependency/patch manifest validation, Pilot validator, supported Python and exact app versions.
- Clean install and upgrade migration at exact proposed SHA, module/controller import, CI and branch protection evidence.
- Role-aware Dock, Sidebar, Workspace, Number Cards, Dashboard Charts and Dashboard for implemented features; no placeholder metrics.
- Verified onboarding, first successful transaction, negative permissions and reconciliation tests.
- Maintain unresolved assumptions and limitations in each PR and update this register. Foundation scaffold is not a functional product or deployment-approved release.

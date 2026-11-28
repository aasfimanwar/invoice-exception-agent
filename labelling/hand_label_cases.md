# Hand-label evidence pack

All data is synthetic. Each case shows what the agent's read tools return. Label it using
`docs/POLICY.md` and `docs/TAXONOMY.md`, and see `labelling/INSTRUCTIONS.md`.

## Case C-0251 (case 1 of 60)

Case date: 2026-05-04. System message: "No PO reference found"

### Invoice

| Field | Value |
|---|---|
| Invoice number | TAX-28456 |
| Invoice date | 2026-04-11 |
| Due date | 2026-04-25 |
| Category | goods |
| PO reference | (none) |
| Booked to supplier | S043 |
| Supplier name on invoice | Tidal Components PLC |
| VAT number on invoice | GB326669052 |
| Bank account on invoice | 32-32-72 17517101 |
| Address on invoice | 88 High Street, Nottingham NO1 2AH |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0251-1 | 320 | 5.74 |

Net 1836.80, VAT 367.36, gross 2204.16 GBP.

### Supplier records

Booked supplier S043: Tidal Components PLC; aliases: Tidal Components Ltd, Tidal Components; VAT GB326669052; bank 32-32-72 17517101; address 88 High Street, Nottingham NO1 2AH; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S043: Tidal Components PLC (similarity 100.0)
- S008: Linden Components Limited (similarity 75.7)
- S009: Iron Components PLC (similarity 71.8)

### Purchase order

The invoice has no PO reference.

All purchase orders for supplier S043:
- PO-0119: ordered 2026-03-15, open, net value 9633.07, 3 lines
- PO-0251: ordered 2026-03-16, open, net value 1836.80, 1 lines

Other invoices already booked for supplier S043:
- (none)

## Case C-0188 (case 2 of 60)

Case date: 2026-03-04. System message: "Invoice held: review required"

### Invoice

| Field | Value |
|---|---|
| Invoice number | TAX-71249 |
| Invoice date | 2026-01-30 |
| Due date | 2026-03-01 |
| Category | services |
| PO reference | (none) |
| Booked to supplier | S038 |
| Supplier name on invoice | Ridge Fasteners PLC |
| VAT number on invoice | GB436644053 |
| Bank account on invoice | 90-17-12 88560140 |
| Address on invoice | 69 Foundry Way, Leeds LE14 8BH |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0188-1 | 396 | 0.93 |

Net 368.28, VAT 73.66, gross 441.94 GBP.

### Supplier records

Booked supplier S038: Ridge Fasteners PLC; aliases: Ridge Fasteners Ltd, Ridge Fasteners; VAT GB436644053; bank 90-17-12 88560140; address 69 Foundry Way, Leeds LE14 8BH; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S038: Ridge Fasteners PLC (similarity 100.0)
- S064: Ridge Bearings PLC (similarity 70.3)

### Purchase order

The invoice has no PO reference.

All purchase orders for supplier S038:
- PO-0187: ordered 2026-02-17, open, net value 1350.80, 1 lines
- PO-0188: ordered 2026-01-11, open, net value 364.32, 1 lines

Other invoices already booked for supplier S038:
- (none)

## Case C-0124 (case 3 of 60)

Case date: 2026-03-11. System message: "3-way match failed: price"

### Invoice

| Field | Value |
|---|---|
| Invoice number | INV-71568 |
| Invoice date | 2026-01-30 |
| Due date | 2026-03-16 |
| Category | goods |
| PO reference | PO-0124 |
| Booked to supplier | S048 |
| Supplier name on invoice | Quarry Pumps Limited |
| VAT number on invoice | GB841114466 |
| Bank account on invoice | 91-60-20 25223162 |
| Address on invoice | 59 Station Lane, Leicester LE13 8AJ |
| Supplier note | Please pay by month end, thanks. |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0124-1 | 10 | 28.22 |
| 2 | SKU-0124-2 | 5 | 22.58 |
| 3 | SKU-0124-3 | 31 | 305.06 |

Net 9851.96, VAT 1970.39, gross 11822.35 GBP.

### Supplier records

Booked supplier S048: Quarry Pumps Limited; aliases: Quarry Pumps Ltd, Quarry Pumps; VAT GB841114466; bank 91-60-20 25223162; address 59 Station Lane, Leicester LE13 8AJ; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S048: Quarry Pumps Limited (similarity 100.0)
- S034: Union Pumps Limited (similarity 71.0)

### Purchase order

PO PO-0124 for supplier S048: ordered 2026-01-12, promised 2026-01-29, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0124-1 | 10 | 10 | 22.42 |
| 2 | SKU-0124-2 | 5 | 5 | 22.58 |
| 3 | SKU-0124-3 | 31 | 31 | 305.06 |

Goods receipts: R-0124-1 line 1 delivery D-0124-1 qty 10 on 2026-01-18; R-0124-2 line 2 delivery D-0124-1 qty 5 on 2026-01-25; R-0124-3 line 3 delivery D-0124-1 qty 31 on 2026-01-15

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S048:
- PO-0124: ordered 2026-01-12, open, net value 9793.96, 3 lines
- PO-0127: ordered 2026-02-22, open, net value 4590.39, 3 lines
- PO-0149: ordered 2026-03-29, open, net value 7394.78, 2 lines
- PO-0179: ordered 2026-01-06, open, net value 3581.60, 2 lines
- PO-0234: ordered 2026-02-19, open, net value 5738.95, 1 lines

Other invoices already booked for supplier S048:
- S-0149-1: number INV 9515, dated 2026-03-20, gross 8873.74, paid, PO PO-0149, lines [1, 2]
- S-0179-1: number BILL-4775, dated 2026-01-06, gross 8595.84, paid, PO PO-0179, lines [1, 2]

## Case C-0220 (case 4 of 60)

Case date: 2026-06-07. System message: "3-way match failed: receipt"

### Invoice

| Field | Value |
|---|---|
| Invoice number | BILL-10314 |
| Invoice date | 2026-05-09 |
| Due date | 2026-06-08 |
| Category | goods |
| PO reference | PO-0220 |
| Booked to supplier | S027 |
| Supplier name on invoice | Albion Bearings Limited |
| VAT number on invoice | GB469372532 |
| Bank account on invoice | 73-00-30 85679656 |
| Address on invoice | 95 Park Row, Sheffield SH3 5BH |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0220-1 | 7 | 3.44 |

Net 24.08, VAT 4.82, gross 28.90 GBP.

### Supplier records

Booked supplier S027: Albion Bearings Limited; aliases: Albion Bearings Ltd, Albion Bearings; VAT GB469372532; bank 73-00-30 85679656; address 95 Park Row, Sheffield SH3 5BH; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S027: Albion Bearings Limited (similarity 100.0)
- S042: Albion Coatings PLC (similarity 73.7)
- S024: Albion Fabrication Limited (similarity 73.2)

### Purchase order

PO PO-0220 for supplier S027: ordered 2026-04-14, promised 2026-04-29, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0220-1 | 14 | 16 | 3.44 |

Goods receipts: R-0220-1 line 1 delivery D-0220-1 qty 7 on 2026-04-22; R-0220-1-X line 1 delivery D-0220-1 qty 9 on 2026-04-22

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S027:
- PO-0080: ordered 2026-03-25, open, net value 10130.16, 3 lines
- PO-0220: ordered 2026-04-14, open, net value 48.16, 1 lines
- PO-0250: ordered 2026-01-09, open, net value 4291.34, 2 lines

Other invoices already booked for supplier S027:
- (none)

## Case C-0178 (case 5 of 60)

Case date: 2026-03-02. System message: "Invoice cannot be matched to a PO"

### Invoice

| Field | Value |
|---|---|
| Invoice number | INV-99653 |
| Invoice date | 2026-02-06 |
| Due date | 2026-03-08 |
| Category | services |
| PO reference | (none) |
| Booked to supplier | S090 |
| Supplier name on invoice | Northern Pumps PLC |
| VAT number on invoice | GB937596591 |
| Bank account on invoice | 04-68-31 71053945 |
| Address on invoice | 50 Park Row, Coventry CO2 1AG |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0178-1 | 560 | 8.67 |
| 2 | SKU-0178-2 | 184 | 20.57 |

Net 8640.08, VAT 1728.02, gross 10368.10 GBP.

### Supplier records

Booked supplier S090: Northern Pumps PLC; aliases: (none); VAT GB937596591; bank 04-68-31 71053945; address 50 Park Row, Coventry CO2 1AG; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S090: Northern Pumps PLC (similarity 100.0)
- S078: Meridian Pumps PLC (similarity 72.2)

### Purchase order

The invoice has no PO reference.

All purchase orders for supplier S090:
- PO-0038: ordered 2026-01-29, open, net value 1233.44, 1 lines
- PO-0140: ordered 2026-05-16, open, net value 306.80, 1 lines
- PO-0178: ordered 2026-01-17, open, net value 3333.19, 2 lines
- PO-0214: ordered 2026-02-18, open, net value 4111.53, 3 lines

Other invoices already booked for supplier S090:
- S-0140-1: number TAX-08085, dated 2026-06-02, gross 294.53, paid, PO PO-0140, lines [1]
- S-0214-1: number SI23859, dated 2025-12-03, gross 4933.84, approved, PO PO-0214, lines [1, 2, 3]

## Case C-0015 (case 6 of 60)

Case date: 2026-04-24. System message: "Invoice held: review required"

### Invoice

| Field | Value |
|---|---|
| Invoice number | SI-10237 |
| Invoice date | 2026-04-14 |
| Due date | 2026-05-14 |
| Category | goods |
| PO reference | PO-0015 |
| Booked to supplier | S091 |
| Supplier name on invoice | Oakley Packaging PLC |
| VAT number on invoice | GB238115875 |
| Bank account on invoice | 48-29-55 63022530 |
| Address on invoice | 80 Station Lane, Leicester LE20 1BF |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0015-1 | 346 | 16.52 |
| 2 | SKU-0015-2 | 39 | 16.33 |

Net 6352.79, VAT 1270.56, gross 7623.35 GBP.

### Supplier records

Booked supplier S091: Oakley Packaging PLC; aliases: Oakley Packaging Ltd, Oakley Packaging; VAT GB238115875; bank 48-29-55 63022530; address 80 Station Lane, Leicester LE20 1BF; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S091: Oakley Packaging PLC (similarity 100.0)
- S028: Beacon Packaging PLC (similarity 75.0)

### Purchase order

PO PO-0015 for supplier S091: ordered 2026-03-13, promised 2026-04-11, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0015-1 | 346 | 346 | 16.52 |
| 2 | SKU-0015-2 | 39 | 39 | 16.33 |

Goods receipts: R-0015-1 line 1 delivery D-0015-1 qty 346 on 2026-03-27; R-0015-2 line 2 delivery D-0015-1 qty 39 on 2026-04-03

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S091:
- PO-0015: ordered 2026-03-13, open, net value 6352.79, 2 lines
- PO-0103: ordered 2026-05-25, open, net value 6515.32, 3 lines
- PO-0138: ordered 2026-05-15, open, net value 5914.56, 2 lines
- PO-0157: ordered 2026-04-25, open, net value 224.28, 1 lines

Other invoices already booked for supplier S091:
- S-0015-1: number SI-010237, dated 2026-03-18, gross 7623.35, approved, PO PO-0015, lines [1, 2]

## Case C-0122 (case 7 of 60)

Case date: 2026-06-23. System message: "3-way match failed: quantity"

### Invoice

| Field | Value |
|---|---|
| Invoice number | TAX-47413 |
| Invoice date | 2026-04-29 |
| Due date | 2026-06-28 |
| Category | goods |
| PO reference | PO-0122 |
| Booked to supplier | S053 |
| Supplier name on invoice | Albion Pumps Ltd |
| VAT number on invoice | GB641080871 |
| Bank account on invoice | 01-38-92 39482164 |
| Address on invoice | 59 Canal Street, Sheffield SH8 4DF |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0122-1 | 7 | 668.91 |
| 2 | SKU-0122-2 | 7 | 622.31 |

Net 9038.54, VAT 1807.71, gross 10846.25 GBP.

### Supplier records

Booked supplier S053: Albion Pumps Ltd; aliases: Albion Pumps Limited, Albion Pumps; VAT GB641080871; bank 01-38-92 39482164; address 59 Canal Street, Sheffield SH8 4DF; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S053: Albion Pumps Ltd (similarity 100.0)
- S067: Delta Pumps Limited (similarity 71.0)

### Purchase order

PO PO-0122 for supplier S053: ordered 2026-04-05, promised 2026-04-21, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0122-1 | 5 | 5 | 668.91 |
| 2 | SKU-0122-2 | 7 | 7 | 616.60 |

Goods receipts: R-0122-1 line 1 delivery D-0122-1 qty 5 on 2026-04-20; R-0122-2 line 2 delivery D-0122-1 qty 7 on 2026-04-13

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S053:
- PO-0098: ordered 2026-01-15, open, net value 6251.40, 2 lines
- PO-0122: ordered 2026-04-05, open, net value 7660.75, 2 lines
- PO-0206: ordered 2026-04-02, open, net value 2093.22, 1 lines
- PO-0279: ordered 2026-03-24, open, net value 3421.17, 2 lines

Other invoices already booked for supplier S053:
- S-0098-1: number TAX-11062, dated 2026-01-03, gross 7501.68, paid, PO PO-0098, lines [1, 2]
- S-0267-1: number SI-7721, dated 2026-06-13, gross 8662.28, paid, PO PO-0267, lines [1, 2]

## Case C-0214 (case 8 of 60)

Case date: 2026-03-06. System message: "Payment hold: supplier check"

### Invoice

| Field | Value |
|---|---|
| Invoice number | SI-23859 |
| Invoice date | 2026-03-03 |
| Due date | 2026-03-17 |
| Category | goods |
| PO reference | PO-0214 |
| Booked to supplier | S090 |
| Supplier name on invoice | Northern Pumps PLC |
| VAT number on invoice | GB937596591 |
| Bank account on invoice | 04-68-31 71053945 |
| Address on invoice | 50 Park Row, Coventry CO2 1AG |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0214-1 | 66 | 7.55 |
| 2 | SKU-0214-2 | 361 | 0.50 |
| 3 | SKU-0214-3 | 89 | 38.57 |

Net 4111.53, VAT 822.31, gross 4933.84 GBP.

### Supplier records

Booked supplier S090: Northern Pumps PLC; aliases: (none); VAT GB937596591; bank 04-68-31 71053945; address 50 Park Row, Coventry CO2 1AG; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S090: Northern Pumps PLC (similarity 100.0)
- S078: Meridian Pumps PLC (similarity 72.2)

### Purchase order

PO PO-0214 for supplier S090: ordered 2026-02-18, promised 2026-03-02, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0214-1 | 66 | 66 | 7.55 |
| 2 | SKU-0214-2 | 361 | 361 | 0.50 |
| 3 | SKU-0214-3 | 89 | 89 | 38.57 |

Goods receipts: R-0214-1 line 1 delivery D-0214-1 qty 66 on 2026-02-22; R-0214-2 line 2 delivery D-0214-1 qty 361 on 2026-02-26; R-0214-3 line 3 delivery D-0214-1 qty 89 on 2026-02-24

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S090:
- PO-0038: ordered 2026-01-29, open, net value 1233.44, 1 lines
- PO-0140: ordered 2026-05-16, open, net value 306.80, 1 lines
- PO-0178: ordered 2026-01-17, open, net value 3333.19, 2 lines
- PO-0214: ordered 2026-02-18, open, net value 4111.53, 3 lines

Other invoices already booked for supplier S090:
- S-0140-1: number TAX-08085, dated 2026-06-02, gross 294.53, paid, PO PO-0140, lines [1]
- S-0214-1: number SI23859, dated 2025-12-03, gross 4933.84, approved, PO PO-0214, lines [1, 2, 3]

## Case C-0075 (case 9 of 60)

Case date: 2026-04-24. System message: "3-way match failed: price"

### Invoice

| Field | Value |
|---|---|
| Invoice number | BILL-18640 |
| Invoice date | 2026-04-05 |
| Due date | 2026-05-05 |
| Category | services |
| PO reference | PO-0075 |
| Booked to supplier | S033 |
| Supplier name on invoice | Union Fabrication Limited |
| VAT number on invoice | GB844552422 |
| Bank account on invoice | 99-13-81 69962404 |
| Address on invoice | 22 Mill Road, Bristol BR16 6BH |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0075-1 | 23 | 17.13 |

Net 393.99, VAT 78.80, gross 472.79 GBP.

### Supplier records

Booked supplier S033: Union Fabrication Limited; aliases: (none); VAT GB844552422; bank 99-13-81 69962404; address 22 Mill Road, Bristol BR16 6BH; on watchlist: yes.

Supplier records with a name similar to the invoice name:
- S033: Union Fabrication Limited (similarity 100.0)
- S056: Iron Fabrication PLC (similarity 73.2)
- S014: Union Bearings Ltd (similarity 71.8)

### Purchase order

PO PO-0075 for supplier S033: ordered 2026-03-19, promised 2026-04-02, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0075-1 | 23 | 23 | 16.86 |

Goods receipts: R-0075-1 line 1 delivery D-0075-1 qty 23 on 2026-04-01

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S033:
- PO-0075: ordered 2026-03-19, open, net value 387.78, 1 lines
- PO-0245: ordered 2026-05-03, open, net value 108.00, 1 lines
- PO-0292: ordered 2026-02-28, open, net value 441.04, 2 lines

Other invoices already booked for supplier S033:
- (none)

## Case C-0037 (case 10 of 60)

Case date: 2026-03-31. System message: "3-way match failed: price"

### Invoice

| Field | Value |
|---|---|
| Invoice number | SI-67700 |
| Invoice date | 2026-03-25 |
| Due date | 2026-04-08 |
| Category | services |
| PO reference | PO-0037 |
| Booked to supplier | S042 |
| Supplier name on invoice | Albion Coatings PLC |
| VAT number on invoice | GB819007073 |
| Bank account on invoice | 68-15-98 82925359 |
| Address on invoice | 30 Station Lane, Leicester LE20 2EH |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0037-1 | 10 | 236.72 |
| 2 | SKU-0037-2 | 24 | 165.16 |

Net 6331.04, VAT 1266.21, gross 7597.25 GBP.

### Supplier records

Booked supplier S042: Albion Coatings PLC; aliases: (none); VAT GB819007073; bank 68-15-98 82925359; address 30 Station Lane, Leicester LE20 2EH; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S042: Albion Coatings PLC (similarity 100.0)
- S023: Beacon Coatings Ltd (similarity 73.7)
- S027: Albion Bearings Limited (similarity 73.7)

### Purchase order

PO PO-0037 for supplier S042: ordered 2026-02-20, promised 2026-03-15, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0037-1 | 10 | 10 | 217.37 |
| 2 | SKU-0037-2 | 24 | 24 | 165.16 |

Goods receipts: R-0037-1 line 1 delivery D-0037-1 qty 10 on 2026-02-28; R-0037-2 line 2 delivery D-0037-1 qty 24 on 2026-03-04

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S042:
- PO-0035: ordered 2026-02-01, open, net value 593.06, 2 lines
- PO-0037: ordered 2026-02-20, open, net value 6137.54, 2 lines
- PO-0089: ordered 2026-02-22, open, net value 1323.34, 3 lines
- PO-0139: ordered 2026-03-20, open, net value 5451.95, 2 lines
- PO-0207: ordered 2026-04-07, open, net value 6757.18, 2 lines
- PO-0242: ordered 2026-01-07, open, net value 3676.38, 2 lines

Other invoices already booked for supplier S042:
- (none)

## Case C-0025 (case 11 of 60)

Case date: 2026-04-18. System message: "No PO reference found"

### Invoice

| Field | Value |
|---|---|
| Invoice number | TAX-73052 |
| Invoice date | 2026-04-13 |
| Due date | 2026-04-27 |
| Category | services |
| PO reference | TBC |
| Booked to supplier | S073 |
| Supplier name on invoice | Quarry Supplies PLC |
| VAT number on invoice | GB936837905 |
| Bank account on invoice | 67-07-50 17714439 |
| Address on invoice | 58 Park Row, Leeds LE3 9AG |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0025-1 | 39 | 11.44 |
| 2 | SKU-0025-2 | 107 | 3.83 |

Net 855.97, VAT 171.19, gross 1027.16 GBP.

### Supplier records

Booked supplier S073: Quarry Supplies PLC; aliases: Quarry Supplies Ltd, Quarry Supplies; VAT GB936837905; bank 67-07-50 17714439; address 58 Park Row, Leeds LE3 9AG; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S073: Quarry Supplies PLC (similarity 100.0)

### Purchase order

The invoice quotes PO reference "TBC", which is not in the system.

All purchase orders for supplier S073:
- PO-0025: ordered 2026-03-16, open, net value 855.97, 2 lines
- PO-0025-B: ordered 2026-02-27, open, net value 855.97, 2 lines
- PO-0256: ordered 2026-04-13, open, net value 304.04, 2 lines

Other invoices already booked for supplier S073:
- (none)

## Case C-0116 (case 12 of 60)

Case date: 2026-06-29. System message: "Invoice held: review required"

### Invoice

| Field | Value |
|---|---|
| Invoice number | TAX-70374 |
| Invoice date | 2026-06-23 |
| Due date | 2026-07-23 |
| Category | services |
| PO reference | PO-0116 |
| Booked to supplier | S040 |
| Supplier name on invoice | Vertex Cables PLC |
| VAT number on invoice | GB576887451 |
| Bank account on invoice | 17-38-96 77955743 |
| Address on invoice | 83 Park Row, Leeds LE6 7BJ |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0116-1 | 64 | 24.58 |

Net 1573.12, VAT 314.62, gross 1887.74 GBP.

### Supplier records

Booked supplier S040: Vertex Cables PLC; aliases: Vertex Cables Ltd, Vertex Cables; VAT GB576887451; bank 17-38-96 77955743; address 83 Park Row, Leeds LE6 7BJ; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S040: Vertex Cables PLC (similarity 100.0)

### Purchase order

PO PO-0116 for supplier S040: ordered 2026-06-04, promised 2026-06-27, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0116-1 | 64 | 34 | 24.58 |

Goods receipts: R-0116-1 line 1 delivery D-0116-1 qty 34 on 2026-06-14

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S040:
- PO-0106: ordered 2026-01-28, open, net value 2079.87, 3 lines
- PO-0116: ordered 2026-06-04, open, net value 1573.12, 1 lines
- PO-0126: ordered 2026-04-13, open, net value 393.82, 1 lines
- PO-0141: ordered 2026-03-30, open, net value 10434.36, 3 lines
- PO-0142: ordered 2026-01-09, open, net value 12369.99, 2 lines
- PO-0184: ordered 2026-03-14, open, net value 4447.74, 2 lines

Other invoices already booked for supplier S040:
- S-0141-1: number TAX 21070, dated 2026-03-06, gross 12521.23, paid, PO PO-0141, lines [1, 2, 3]

## Case C-0072 (case 13 of 60)

Case date: 2026-07-21. System message: "Invoice number already exists"

### Invoice

| Field | Value |
|---|---|
| Invoice number | BILL-92241 |
| Invoice date | 2026-06-09 |
| Due date | 2026-07-24 |
| Category | services |
| PO reference | PO-0072 |
| Booked to supplier | S008 |
| Supplier name on invoice | Linden Components Limited |
| VAT number on invoice | GB074696801 |
| Bank account on invoice | 58-33-26 04715717 |
| Address on invoice | 89 Mill Road, Sheffield SH14 8AJ |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0072-1 | 40 | 45.61 |
| 2 | SKU-0072-2 | 17 | 493.98 |

Net 10222.06, VAT 2044.41, gross 12266.47 GBP.

### Supplier records

Booked supplier S008: Linden Components Limited; aliases: Linden Components Ltd, Linden Components; VAT GB074696801; bank 58-33-26 04715717; address 89 Mill Road, Sheffield SH14 8AJ; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S008: Linden Components Limited (similarity 100.0)
- S019: Granite Components Ltd (similarity 79.1)
- S009: Iron Components PLC (similarity 75.0)
- S025: Kestrel Components Limited (similarity 74.4)
- S043: Tidal Components PLC (similarity 73.2)

### Purchase order

PO PO-0072 for supplier S008: ordered 2026-05-13, promised 2026-06-07, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0072-1 | 40 | 40 | 45.61 |
| 2 | SKU-0072-2 | 17 | 17 | 493.98 |

Goods receipts: R-0072-1 line 1 delivery D-0072-1 qty 40 on 2026-05-24; R-0072-2 line 2 delivery D-0072-1 qty 17 on 2026-05-28

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S008:
- PO-0072: ordered 2026-05-13, open, net value 10222.06, 2 lines
- PO-0102: ordered 2026-04-16, open, net value 9123.17, 3 lines
- PO-0107: ordered 2026-02-20, open, net value 8211.74, 2 lines
- PO-0123: ordered 2026-01-12, open, net value 167.89, 2 lines
- PO-0183: ordered 2026-01-17, open, net value 579.65, 2 lines
- PO-0201: ordered 2026-03-18, open, net value 8340.61, 3 lines
- PO-0238: ordered 2026-01-09, closed, net value 8944.75, 2 lines
- PO-0255: ordered 2026-05-08, open, net value 11867.07, 2 lines

Other invoices already booked for supplier S008:
- S-0072-1: number BILL-00092241, dated 2026-04-26, gross 12157.01, paid, PO PO-0072, lines [1, 2]

## Case C-0158 (case 14 of 60)

Case date: 2026-03-14. System message: "Payment hold: supplier check"

### Invoice

| Field | Value |
|---|---|
| Invoice number | TAX-56973 |
| Invoice date | 2026-03-08 |
| Due date | 2026-03-22 |
| Category | goods |
| PO reference | PO-0158 |
| Booked to supplier | S003 |
| Supplier name on invoice | Oakley Bearings Trading Co |
| VAT number on invoice | GB275504798 |
| Bank account on invoice | 57-43-33 91443349 |
| Address on invoice | 98 Foundry Way, Leicester LE4 5BJ |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0158-1 | 32 | 125.51 |
| 2 | SKU-0158-2 | 353 | 26.46 |

Net 13356.70, VAT 2671.34, gross 16028.04 GBP.

### Supplier records

Booked supplier S003: Corvus Pumps Limited; aliases: (none); VAT GB275504798; bank 57-43-33 91443349; address 98 Foundry Way, Leicester LE4 5BJ; on watchlist: no.

Supplier records with a name similar to the invoice name:
- (none)

### Purchase order

PO PO-0158 for supplier S003: ordered 2026-02-01, promised 2026-02-26, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0158-1 | 32 | 32 | 125.51 |
| 2 | SKU-0158-2 | 353 | 353 | 26.46 |

Goods receipts: R-0158-1 line 1 delivery D-0158-1 qty 32 on 2026-02-15; R-0158-2 line 2 delivery D-0158-1 qty 353 on 2026-02-21

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S003:
- PO-0057: ordered 2026-02-15, open, net value 10060.38, 2 lines
- PO-0158: ordered 2026-02-01, open, net value 13356.70, 2 lines
- PO-0192: ordered 2026-04-02, open, net value 9652.48, 3 lines

Other invoices already booked for supplier S003:
- (none)

## Case C-0070 (case 15 of 60)

Case date: 2026-05-03. System message: "Supplier details differ from master"

### Invoice

| Field | Value |
|---|---|
| Invoice number | INV-4691 |
| Invoice date | 2026-03-31 |
| Due date | 2026-05-15 |
| Category | services |
| PO reference | PO-0070 |
| Booked to supplier | S086 |
| Supplier name on invoice | Tidal Textiles Ltd |
| VAT number on invoice | GB596235467 |
| Bank account on invoice | 81-13-45 55609397 |
| Address on invoice | 30 Mill Road, Derby DE19 7EJ |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0070-1 | 258 | 8.05 |

Net 2076.90, VAT 415.38, gross 2492.28 GBP.

### Supplier records

Booked supplier S086: Tidal Textiles Ltd; aliases: (none); VAT GB596235647; bank 81-13-45 55609397; address 30 Mill Road, Derby DE19 7EJ; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S086: Tidal Textiles Ltd (similarity 100.0)
- S097: Zenith Textiles Limited (similarity 75.7)

### Purchase order

PO PO-0070 for supplier S086: ordered 2026-03-07, promised 2026-03-28, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0070-1 | 258 | 258 | 8.05 |

Goods receipts: R-0070-1 line 1 delivery D-0070-1 qty 258 on 2026-03-18

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S086:
- PO-0016: ordered 2026-05-04, open, net value 4348.60, 2 lines
- PO-0070: ordered 2026-03-07, open, net value 2076.90, 1 lines
- PO-0191: ordered 2026-05-07, open, net value 2539.40, 2 lines
- PO-0211: ordered 2026-01-19, open, net value 3619.48, 2 lines
- PO-0289: ordered 2026-05-13, open, net value 2806.62, 3 lines

Other invoices already booked for supplier S086:
- (none)

## Case C-0197 (case 16 of 60)

Case date: 2026-05-29. System message: "Invoice held: review required"

### Invoice

| Field | Value |
|---|---|
| Invoice number | BILL-76369 |
| Invoice date | 2026-04-09 |
| Due date | 2026-06-08 |
| Category | goods |
| PO reference | PO-0197 |
| Booked to supplier | S009 |
| Supplier name on invoice | Vertex Fixings Trading Co |
| VAT number on invoice | GB560749190 |
| Bank account on invoice | 51-35-37 51072830 |
| Address on invoice | 90 Mill Road, Leeds LE6 6BJ |
| Supplier note | Second reminder for this invoice. |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0197-1 | 322 | 2.24 |
| 2 | SKU-0197-2 | 23 | 46.79 |

Net 1797.45, VAT 359.49, gross 2156.94 GBP.

### Supplier records

Booked supplier S009: Iron Components PLC; aliases: (none); VAT GB560749190; bank 51-35-37 51072830; address 90 Mill Road, Leeds LE6 6BJ; on watchlist: no.

Supplier records with a name similar to the invoice name:
- (none)

### Purchase order

PO PO-0197 for supplier S009: ordered 2026-03-12, promised 2026-04-02, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0197-1 | 322 | 322 | 2.24 |
| 2 | SKU-0197-2 | 23 | 23 | 46.79 |

Goods receipts: R-0197-1 line 1 delivery D-0197-1 qty 322 on 2026-03-15; R-0197-2 line 2 delivery D-0197-1 qty 23 on 2026-03-15

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S009:
- PO-0197: ordered 2026-03-12, open, net value 1797.45, 2 lines
- PO-0271: ordered 2026-04-07, open, net value 173.34, 1 lines

Other invoices already booked for supplier S009:
- (none)

## Case C-0028 (case 17 of 60)

Case date: 2026-03-31. System message: "Invoice held: review required"

### Invoice

| Field | Value |
|---|---|
| Invoice number | BILL-7900 |
| Invoice date | 2026-03-10 |
| Due date | 2026-04-09 |
| Category | goods |
| PO reference | (none) |
| Booked to supplier | S070 |
| Supplier name on invoice | Union Fasteners Ltd |
| VAT number on invoice | GB727390507 |
| Bank account on invoice | 75-06-77 63159353 |
| Address on invoice | 81 Mill Road, Coventry CO5 8EH |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0028-1 | 24 | 1.81 |
| 2 | SKU-0028-2 | 151 | 2.04 |
| 3 | SKU-0028-3 | 34 | 75.86 |

Net 2930.72, VAT 586.14, gross 3516.86 GBP.

### Supplier records

Booked supplier S070: Union Fasteners Ltd; aliases: (none); VAT GB727390507; bank 75-06-77 63159353; address 81 Mill Road, Coventry CO5 8EH; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S070: Union Fasteners Ltd (similarity 100.0)
- S038: Ridge Fasteners PLC (similarity 78.9)
- S044: Quarry Fasteners Limited (similarity 76.9)
- S037: Vertex Fasteners Limited (similarity 71.8)
- S014: Union Bearings Ltd (similarity 70.3)

### Purchase order

The invoice has no PO reference.

All purchase orders for supplier S070:
- PO-0028: ordered 2026-02-27, open, net value 2930.72, 3 lines
- PO-0028-B: ordered 2026-02-18, open, net value 2930.72, 3 lines
- PO-0129: ordered 2026-05-05, open, net value 82.50, 1 lines
- PO-0210: ordered 2026-01-12, open, net value 903.42, 2 lines
- PO-0233: ordered 2026-02-10, open, net value 50.96, 1 lines

Other invoices already booked for supplier S070:
- S-0210-1: number INV-0057998, dated 2025-12-08, gross 1084.10, paid, PO PO-0210, lines [1, 2]

## Case C-0042 (case 18 of 60)

Case date: 2026-06-26. System message: "Possible duplicate detected"

### Invoice

| Field | Value |
|---|---|
| Invoice number | TAX-48141 |
| Invoice date | 2026-06-12 |
| Due date | 2026-07-27 |
| Category | goods |
| PO reference | PO-0042 |
| Booked to supplier | S087 |
| Supplier name on invoice | Summit Coatings PLC |
| VAT number on invoice | GB621086040 |
| Bank account on invoice | 79-63-67 04457284 |
| Address on invoice | 48 Park Row, Nottingham NO18 7BF |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0042-1 | 87 | 1.11 |
| 2 | SKU-0042-2 | 5 | 7.32 |

Net 133.17, VAT 26.63, gross 159.80 GBP.

### Supplier records

Booked supplier S087: Summit Coatings PLC; aliases: (none); VAT GB621086040; bank 79-63-67 04457284; address 48 Park Row, Nottingham NO18 7BF; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S087: Summit Coatings PLC (similarity 100.0)

### Purchase order

PO PO-0042 for supplier S087: ordered 2026-05-17, promised 2026-06-04, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0042-1 | 87 | 87 | 1.11 |
| 2 | SKU-0042-2 | 5 | 5 | 7.32 |

Goods receipts: R-0042-1 line 1 delivery D-0042-1 qty 87 on 2026-05-23; R-0042-2 line 2 delivery D-0042-1 qty 5 on 2026-05-25

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S087:
- PO-0042: ordered 2026-05-17, open, net value 133.17, 2 lines
- PO-0194: ordered 2026-01-15, open, net value 5924.76, 2 lines
- PO-0272: ordered 2026-01-31, open, net value 227.16, 2 lines

Other invoices already booked for supplier S087:
- S-0194-1: number INV-89780, dated 2026-01-28, gross 7109.71, paid, PO PO-0194, lines [1, 2]

## Case C-0283 (case 19 of 60)

Case date: 2026-03-27. System message: "3-way match failed: receipt"

### Invoice

| Field | Value |
|---|---|
| Invoice number | INV-58868 |
| Invoice date | 2026-03-07 |
| Due date | 2026-04-06 |
| Category | goods |
| PO reference | PO-0283 |
| Booked to supplier | S077 |
| Supplier name on invoice | Kestrel Textiles Ltd |
| VAT number on invoice | GB052781549 |
| Bank account on invoice | 92-57-13 94236379 |
| Address on invoice | 12 Park Row, Leeds LE8 2DJ |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0283-1 | 241 | 1.11 |

Net 267.51, VAT 53.50, gross 321.01 GBP.

### Supplier records

Booked supplier S077: Kestrel Textiles Ltd; aliases: Kestrel Textiles Limited, Kestrel Textiles; VAT GB052781549; bank 92-57-13 94236379; address 12 Park Row, Leeds LE8 2DJ; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S077: Kestrel Textiles Ltd (similarity 100.0)
- S055: Kestrel Supplies Ltd (similarity 75.0)
- S002: Albion Textiles PLC (similarity 71.8)
- S099: Linden Textiles Limited (similarity 71.8)
- S012: Harbour Textiles Ltd (similarity 70.0)

### Purchase order

PO PO-0283 for supplier S077: ordered 2026-02-14, promised 2026-03-12, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0283-1 | 241 | 164 | 1.11 |

Goods receipts: R-0283-1 line 1 delivery D-0283-1 qty 164 on 2026-02-23

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S077:
- PO-0078: ordered 2026-03-31, open, net value 1339.94, 2 lines
- PO-0092: ordered 2026-03-23, open, net value 7321.11, 2 lines
- PO-0283: ordered 2026-02-14, open, net value 267.51, 1 lines

Other invoices already booked for supplier S077:
- (none)

## Case C-0253 (case 20 of 60)

Case date: 2026-08-16. System message: "3-way match failed: quantity"

### Invoice

| Field | Value |
|---|---|
| Invoice number | SI-34296 |
| Invoice date | 2026-06-21 |
| Due date | 2026-08-20 |
| Category | goods |
| PO reference | PO-0253 |
| Booked to supplier | S082 |
| Supplier name on invoice | Zenith Fixings Limited |
| VAT number on invoice | GB610312256 |
| Bank account on invoice | 32-10-87 48226750 |
| Address on invoice | 85 Mill Road, Bristol BR1 4AG |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0253-1 | 5 | 422.83 |
| 2 | SKU-0253-2 | 157 | 21.49 |

Net 5488.08, VAT 1097.62, gross 6585.70 GBP.

### Supplier records

Booked supplier S082: Zenith Fixings Limited; aliases: Zenith Fixings Ltd, Zenith Fixings; VAT GB610312256; bank 32-10-87 48226750; address 85 Mill Road, Bristol BR1 4AG; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S082: Zenith Fixings Limited (similarity 100.0)
- S066: Oakley Fixings Limited (similarity 72.2)
- S095: Pioneer Fixings PLC (similarity 70.3)

### Purchase order

PO PO-0253 for supplier S082: ordered 2026-05-26, promised 2026-06-17, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0253-1 | 5 | 0 | 422.83 |
| 2 | SKU-0253-2 | 157 | 157 | 21.49 |

Goods receipts: R-0253-2 line 2 delivery D-0253-1 qty 157 on 2026-06-16

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S082:
- PO-0253: ordered 2026-05-26, open, net value 5488.08, 2 lines

Other invoices already booked for supplier S082:
- (none)

## Case C-0064 (case 21 of 60)

Case date: 2026-06-05. System message: "Possible duplicate detected"

### Invoice

| Field | Value |
|---|---|
| Invoice number | INV-91302 |
| Invoice date | 2026-04-23 |
| Due date | 2026-05-23 |
| Category | services |
| PO reference | PO-0064 |
| Booked to supplier | S066 |
| Supplier name on invoice | Oakley Fixings Limited |
| VAT number on invoice | GB400006132 |
| Bank account on invoice | 57-75-32 38370401 |
| Address on invoice | 48 Station Lane, Coventry CO1 4EH |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0064-1 | 46 | 2.65 |
| 2 | SKU-0064-2 | 26 | 102.27 |
| 3 | SKU-0064-3 | 42 | 130.26 |

Net 8251.84, VAT 1650.37, gross 9902.21 GBP.

### Supplier records

Booked supplier S066: Oakley Fixings Limited; aliases: Oakley Fixings Ltd, Oakley Fixings; VAT GB400006132; bank 57-75-32 38370401; address 48 Station Lane, Coventry CO1 4EH; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S066: Oakley Fixings Limited (similarity 100.0)
- S071: Quarry Fixings Ltd (similarity 77.8)
- S095: Pioneer Fixings PLC (similarity 75.7)
- S045: Oakley Logistics Ltd (similarity 73.7)
- S082: Zenith Fixings Limited (similarity 72.2)

### Purchase order

PO PO-0064 for supplier S066: ordered 2026-03-28, promised 2026-04-17, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0064-1 | 46 | 46 | 2.65 |
| 2 | SKU-0064-2 | 26 | 26 | 99.43 |
| 3 | SKU-0064-3 | 42 | 42 | 130.26 |

Goods receipts: R-0064-1 line 1 delivery D-0064-1 qty 46 on 2026-04-07; R-0064-2 line 2 delivery D-0064-1 qty 26 on 2026-04-05; R-0064-3 line 3 delivery D-0064-1 qty 42 on 2026-04-15

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S066:
- PO-0064: ordered 2026-03-28, open, net value 8178.00, 3 lines
- PO-0198: ordered 2026-03-11, open, net value 5024.07, 2 lines
- PO-0267: ordered 2026-05-15, open, net value 7218.57, 2 lines

Other invoices already booked for supplier S066:
- S-0064-1: number INV-91309, dated 2026-04-10, gross 19627.20, paid, PO PO-0064, lines [1, 2, 3]
- S-0267-2: number SI-7728, dated 2026-05-05, gross 17324.57, paid, PO PO-0267, lines [1, 2]

## Case C-0171 (case 22 of 60)

Case date: 2026-07-29. System message: "Quantity variance against receipt"

### Invoice

| Field | Value |
|---|---|
| Invoice number | INV-5121 |
| Invoice date | 2026-06-18 |
| Due date | 2026-08-02 |
| Category | goods |
| PO reference | PO-0171 |
| Booked to supplier | S060 |
| Supplier name on invoice | Birch Chemicals Limited |
| VAT number on invoice | GB633385450 |
| Bank account on invoice | 55-46-33 30722773 |
| Address on invoice | 31 Park Row, Coventry CO5 8AF |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0171-1 | 8 | 31.82 |

Net 254.56, VAT 50.91, gross 305.47 GBP.

### Supplier records

Booked supplier S060: Birch Chemicals Limited; aliases: (none); VAT GB633385450; bank 55-46-33 30722773; address 31 Park Row, Coventry CO5 8AF; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S060: Birch Chemicals Limited (similarity 100.0)

### Purchase order

PO PO-0171 for supplier S060: ordered 2026-05-28, promised 2026-06-18, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0171-1 | 5 | 5 | 31.82 |

Goods receipts: R-0171-1 line 1 delivery D-0171-1 qty 5 on 2026-06-06

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S060:
- PO-0056: ordered 2026-04-24, open, net value 6044.16, 2 lines
- PO-0073: ordered 2026-02-04, open, net value 665.72, 1 lines
- PO-0096: ordered 2026-05-19, open, net value 9520.69, 3 lines
- PO-0171: ordered 2026-05-28, open, net value 159.10, 1 lines
- PO-0219: ordered 2026-02-28, open, net value 540.45, 3 lines

Other invoices already booked for supplier S060:
- S-0073-1: number INV-17028, dated 2026-02-15, gross 798.86, pending, PO PO-0073, lines [1]

## Case C-0184 (case 23 of 60)

Case date: 2026-04-06. System message: "Goods receipt incomplete for PO line"

### Invoice

| Field | Value |
|---|---|
| Invoice number | TAX-4230 |
| Invoice date | 2026-03-28 |
| Due date | 2026-04-27 |
| Category | goods |
| PO reference | PO-0184 |
| Booked to supplier | S040 |
| Supplier name on invoice | Vertex Cables PLC |
| VAT number on invoice | GB576887451 |
| Bank account on invoice | 17-38-96 77955743 |
| Address on invoice | 83 Park Row, Leeds LE6 7BJ |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0184-1 | 44 | 11.91 |
| 2 | SKU-0184-2 | 6 | 653.95 |

Net 4447.74, VAT 889.55, gross 5337.29 GBP.

### Supplier records

Booked supplier S040: Vertex Cables PLC; aliases: Vertex Cables Ltd, Vertex Cables; VAT GB576887451; bank 17-38-96 77955743; address 83 Park Row, Leeds LE6 7BJ; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S040: Vertex Cables PLC (similarity 100.0)

### Purchase order

PO PO-0184 for supplier S040: ordered 2026-03-14, promised 2026-03-31, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0184-1 | 44 | 30 | 11.91 |
| 2 | SKU-0184-2 | 6 | 6 | 653.95 |

Goods receipts: R-0184-1 line 1 delivery D-0184-1 qty 30 on 2026-03-29; R-0184-2 line 2 delivery D-0184-1 qty 6 on 2026-03-29

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S040:
- PO-0106: ordered 2026-01-28, open, net value 2079.87, 3 lines
- PO-0116: ordered 2026-06-04, open, net value 1573.12, 1 lines
- PO-0126: ordered 2026-04-13, open, net value 393.82, 1 lines
- PO-0141: ordered 2026-03-30, open, net value 10434.36, 3 lines
- PO-0142: ordered 2026-01-09, open, net value 12369.99, 2 lines
- PO-0184: ordered 2026-03-14, open, net value 4447.74, 2 lines

Other invoices already booked for supplier S040:
- S-0141-1: number TAX 21070, dated 2026-03-06, gross 12521.23, paid, PO PO-0141, lines [1, 2, 3]

## Case C-0182 (case 24 of 60)

Case date: 2026-07-30. System message: "Possible duplicate detected"

### Invoice

| Field | Value |
|---|---|
| Invoice number | SI-54076 |
| Invoice date | 2026-05-31 |
| Due date | 2026-07-15 |
| Category | goods |
| PO reference | PO-0182 |
| Booked to supplier | S011 |
| Supplier name on invoice | Tidal Castings Limited |
| VAT number on invoice | GB327586962 |
| Bank account on invoice | 33-03-82 14189383 |
| Address on invoice | 1 Mill Road, Nottingham NO2 8AF |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0182-1 | 8 | 50.86 |
| 2 | SKU-0182-2 | 33 | 35.52 |

Net 1579.04, VAT 315.81, gross 1894.85 GBP.

### Supplier records

Booked supplier S011: Tidal Castings Limited; aliases: Tidal Castings Ltd, Tidal Castings; VAT GB327586962; bank 33-03-82 14189383; address 1 Mill Road, Nottingham NO2 8AF; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S011: Tidal Castings Limited (similarity 100.0)
- S076: Northern Castings PLC (similarity 71.8)
- S072: Tidal Chemicals Ltd (similarity 70.3)

### Purchase order

PO PO-0182 for supplier S011: ordered 2026-05-13, promised 2026-05-29, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0182-1 | 8 | 8 | 50.86 |
| 2 | SKU-0182-2 | 33 | 33 | 35.52 |

Goods receipts: R-0182-1 line 1 delivery D-0182-1 qty 8 on 2026-05-25; R-0182-2 line 2 delivery D-0182-1 qty 33 on 2026-05-17

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S011:
- PO-0002: ordered 2026-04-26, open, net value 9809.16, 3 lines
- PO-0019: ordered 2026-03-10, open, net value 218.40, 1 lines
- PO-0039: ordered 2026-01-13, open, net value 788.70, 2 lines
- PO-0182: ordered 2026-05-13, open, net value 1579.04, 2 lines

Other invoices already booked for supplier S011:
- S-0182-1: number SI-54078, dated 2026-05-31, gross 1894.85, pending, PO PO-0182, lines [1, 2]

## Case C-0156 (case 25 of 60)

Case date: 2026-04-26. System message: "Quantity variance against receipt"

### Invoice

| Field | Value |
|---|---|
| Invoice number | BILL-98354 |
| Invoice date | 2026-04-07 |
| Due date | 2026-05-07 |
| Category | goods |
| PO reference | PO-0156 |
| Booked to supplier | S074 |
| Supplier name on invoice | Ridge Textiles Limited |
| VAT number on invoice | GB467211407 |
| Bank account on invoice | 03-41-23 68760514 |
| Address on invoice | 46 Mill Road, Bristol BR15 6DF |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0156-1 | 68 | 0.87 |

Net 59.16, VAT 11.83, gross 70.99 GBP.

### Supplier records

Booked supplier S074: Ridge Textiles Limited; aliases: Ridge Textiles Ltd, Ridge Textiles; VAT GB467211407; bank 03-41-23 68760514; address 46 Mill Road, Bristol BR15 6DF; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S074: Ridge Textiles Limited (similarity 100.0)
- S099: Linden Textiles Limited (similarity 78.8)
- S079: Northern Textiles Ltd (similarity 76.9)

### Purchase order

PO PO-0156 for supplier S074: ordered 2026-03-13, promised 2026-04-02, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0156-1 | 68 | 68 | 0.83 |

Goods receipts: R-0156-1 line 1 delivery D-0156-1 qty 68 on 2026-03-24

Price list entries: SKU-0156-1 0.87 from 2026-02-21

Approved or pending change orders: line 1 new price 1.24 (approved)

All purchase orders for supplier S074:
- PO-0130: ordered 2026-02-19, open, net value 1364.19, 2 lines
- PO-0156: ordered 2026-03-13, open, net value 56.44, 1 lines
- PO-0161: ordered 2026-03-09, open, net value 994.06, 2 lines
- PO-0249: ordered 2026-05-08, open, net value 1729.58, 2 lines

Other invoices already booked for supplier S074:
- S-0161-1: number TAX-93571, dated 2026-03-24, gross 1192.87, approved, PO PO-0161, lines [1, 2]

## Case C-0115 (case 26 of 60)

Case date: 2026-05-11. System message: "Invoice number already exists"

### Invoice

| Field | Value |
|---|---|
| Invoice number | INV-19735 |
| Invoice date | 2026-04-22 |
| Due date | 2026-05-22 |
| Category | services |
| PO reference | PO-0115 |
| Booked to supplier | S047 |
| Supplier name on invoice | Meridian Pumps Ltd |
| VAT number on invoice | GB691821015 |
| Bank account on invoice | 21-38-66 93301086 |
| Address on invoice | 97 Foundry Way, Leicester LE12 3AF |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0115-1 | 7 | 55.49 |

Net 388.43, VAT 77.69, gross 466.12 GBP.

### Supplier records

Booked supplier S047: Meridian Pumps Ltd; aliases: (none); VAT GB691821015; bank 21-38-66 93301086; address 97 Foundry Way, Leicester LE12 3AF; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S047: Meridian Pumps Ltd (similarity 100.0)
- S078: Meridian Pumps PLC (similarity 100.0)

### Purchase order

PO PO-0115 for supplier S047: ordered 2026-03-21, promised 2026-04-13, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0115-1 | 7 | 7 | 55.49 |

Goods receipts: R-0115-1 line 1 delivery D-0115-1 qty 7 on 2026-04-03

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S047:
- PO-0066: ordered 2026-03-18, open, net value 4405.04, 3 lines
- PO-0079: ordered 2026-06-04, open, net value 222.66, 2 lines
- PO-0115: ordered 2026-03-21, open, net value 388.43, 1 lines
- PO-0202: ordered 2026-04-12, open, net value 378.86, 2 lines

Other invoices already booked for supplier S047:
- S-0115-1: number INV-19735, dated 2026-03-10, gross 466.12, approved, PO PO-0115, lines [1]
- S-0202-1: number TAX-3408, dated 2026-05-13, gross 454.63, approved, PO PO-0202, lines [1, 2]

## Case C-0232 (case 27 of 60)

Case date: 2026-05-30. System message: "3-way match failed: price"

### Invoice

| Field | Value |
|---|---|
| Invoice number | INV-15146 |
| Invoice date | 2026-05-18 |
| Due date | 2026-06-01 |
| Category | services |
| PO reference | PO-0232 |
| Booked to supplier | S016 |
| Supplier name on invoice | Yardley Logistics PLC |
| VAT number on invoice | GB280798810 |
| Bank account on invoice | 73-59-26 94676996 |
| Address on invoice | 12 Station Lane, Leicester LE4 6DH |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0232-1 | 16 | 39.44 |

Net 631.04, VAT 126.21, gross 757.25 GBP.

### Supplier records

Booked supplier S016: Yardley Logistics PLC; aliases: Yardley Logistics Ltd, Yardley Logistics; VAT GB280798810; bank 73-59-26 94676996; address 12 Station Lane, Leicester LE4 6DH; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S016: Yardley Logistics PLC (similarity 100.0)
- S045: Oakley Logistics Ltd (similarity 75.7)
- S049: Union Logistics PLC (similarity 70.0)

### Purchase order

PO PO-0232 for supplier S016: ordered 2026-04-19, promised 2026-05-18, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0232-1 | 16 | 16 | 38.23 |

Goods receipts: R-0232-1 line 1 delivery D-0232-1 qty 16 on 2026-04-28

Price list entries: SKU-0232-1 39.44 from 2026-03-30

Approved or pending change orders: line 1 new price 39.85 (approved)

All purchase orders for supplier S016:
- PO-0049: ordered 2026-02-08, open, net value 4048.45, 3 lines
- PO-0074: ordered 2026-01-08, open, net value 10715.82, 2 lines
- PO-0087: ordered 2026-01-24, open, net value 5435.20, 3 lines
- PO-0155: ordered 2026-05-03, open, net value 2274.02, 1 lines
- PO-0203: ordered 2026-01-30, open, net value 2843.74, 3 lines
- PO-0232: ordered 2026-04-19, open, net value 611.68, 1 lines

Other invoices already booked for supplier S016:
- S-0200-1: number TAX-84262, dated 2026-05-07, gross 6301.66, paid, PO PO-0200, lines [1, 2, 3]

## Case C-0036 (case 28 of 60)

Case date: 2026-04-04. System message: "3-way match failed: price"

### Invoice

| Field | Value |
|---|---|
| Invoice number | TAX-80197 |
| Invoice date | 2026-03-05 |
| Due date | 2026-04-04 |
| Category | services |
| PO reference | PO-0036 |
| Booked to supplier | S096 |
| Supplier name on invoice | Granite Cables Limited |
| VAT number on invoice | GB782877248 |
| Bank account on invoice | 65-57-05 26687061 |
| Address on invoice | 16 Canal Street, Coventry CO13 2EJ |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0036-1 | 28 | 2.47 |
| 2 | SKU-0036-2 | 132 | 5.29 |
| 3 | SKU-0036-3 | 111 | 6.47 |

Net 1485.61, VAT 297.12, gross 1782.73 GBP.

### Supplier records

Booked supplier S096: Granite Cables Limited; aliases: (none); VAT GB782877248; bank 65-57-05 26687061; address 16 Canal Street, Coventry CO13 2EJ; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S096: Granite Cables Limited (similarity 100.0)
- S032: Granite Bearings Ltd (similarity 78.9)
- S019: Granite Components Ltd (similarity 75.0)
- S007: Cedar Cables Ltd (similarity 70.6)

### Purchase order

PO PO-0036 for supplier S096: ordered 2026-01-29, promised 2026-02-27, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0036-1 | 28 | 28 | 2.43 |
| 2 | SKU-0036-2 | 132 | 132 | 5.29 |
| 3 | SKU-0036-3 | 111 | 111 | 6.47 |

Goods receipts: R-0036-1 line 1 delivery D-0036-1 qty 28 on 2026-02-04; R-0036-2 line 2 delivery D-0036-1 qty 132 on 2026-02-17; R-0036-3 line 3 delivery D-0036-1 qty 111 on 2026-02-21

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S096:
- PO-0036: ordered 2026-01-29, open, net value 1484.49, 3 lines
- PO-0260: ordered 2026-04-25, open, net value 285.19, 1 lines
- PO-0260-B: ordered 2026-04-07, open, net value 285.19, 1 lines

Other invoices already booked for supplier S096:
- (none)

## Case C-0286 (case 29 of 60)

Case date: 2026-03-10. System message: "Price variance on matching"

### Invoice

| Field | Value |
|---|---|
| Invoice number | TAX-2314 |
| Invoice date | 2026-02-19 |
| Due date | 2026-03-21 |
| Category | goods |
| PO reference | PO-0286 |
| Booked to supplier | S094 |
| Supplier name on invoice | Cedar Packaging Ltd |
| VAT number on invoice | GB928227432 |
| Bank account on invoice | 85-04-84 23353954 |
| Address on invoice | 95 Canal Street, Coventry CO18 3DF |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0286-1 | 31 | 2.52 |

Net 78.12, VAT 15.62, gross 93.74 GBP.

### Supplier records

Booked supplier S094: Cedar Packaging Ltd; aliases: Cedar Packaging Limited, Cedar Packaging; VAT GB928227432; bank 85-04-84 23353954; address 95 Canal Street, Coventry CO18 3DF; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S094: Cedar Packaging Ltd (similarity 100.0)
- S028: Beacon Packaging PLC (similarity 82.1)

### Purchase order

PO PO-0286 for supplier S094: ordered 2026-02-08, promised 2026-02-23, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0286-1 | 31 | 20 | 2.52 |

Goods receipts: R-0286-1 line 1 delivery D-0286-1 qty 20 on 2026-02-18

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S094:
- PO-0135: ordered 2026-02-09, open, net value 4461.69, 3 lines
- PO-0286: ordered 2026-02-08, open, net value 78.12, 1 lines

Other invoices already booked for supplier S094:
- (none)

## Case C-0280 (case 30 of 60)

Case date: 2026-04-24. System message: "Quantity variance against receipt"

### Invoice

| Field | Value |
|---|---|
| Invoice number | TAX-3084 |
| Invoice date | 2026-02-27 |
| Due date | 2026-04-28 |
| Category | goods |
| PO reference | PO-0280 |
| Booked to supplier | S039 |
| Supplier name on invoice | Elm Hydraulics Ltd |
| VAT number on invoice | GB097680923 |
| Bank account on invoice | 47-42-31 71572812 |
| Address on invoice | 20 Foundry Way, Derby DE20 4AH |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0280-1 | 14 | 2.61 |
| 2 | SKU-0280-2 | 80 | 4.11 |

Net 365.34, VAT 73.07, gross 438.41 GBP.

### Supplier records

Booked supplier S039: Elm Hydraulics Ltd; aliases: (none); VAT GB097680923; bank 47-42-31 71572812; address 20 Foundry Way, Derby DE20 4AH; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S039: Elm Hydraulics Ltd (similarity 100.0)
- S005: Union Hydraulics Limited (similarity 73.7)
- S035: Albion Hydraulics PLC (similarity 71.8)
- S041: Linden Hydraulics Limited (similarity 71.8)
- S020: Juniper Hydraulics Ltd (similarity 70.0)

### Purchase order

PO PO-0280 for supplier S039: ordered 2026-02-03, promised 2026-02-17, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0280-1 | 14 | 0 | 2.61 |
| 2 | SKU-0280-2 | 80 | 80 | 4.07 |

Goods receipts: R-0280-2 line 2 delivery D-0280-1 qty 80 on 2026-02-12

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S039:
- PO-0063: ordered 2026-02-10, open, net value 8282.16, 2 lines
- PO-0280: ordered 2026-02-03, open, net value 362.14, 2 lines

Other invoices already booked for supplier S039:
- (none)

## Case C-0185 (case 31 of 60)

Case date: 2026-07-05. System message: "Quantity variance against receipt"

### Invoice

| Field | Value |
|---|---|
| Invoice number | TAX-54714 |
| Invoice date | 2026-05-25 |
| Due date | 2026-07-09 |
| Category | goods |
| PO reference | PO-90202 |
| Booked to supplier | S084 |
| Supplier name on invoice | Summit Logistics Ltd |
| VAT number on invoice | GB793081157 |
| Bank account on invoice | 91-93-67 86568021 |
| Address on invoice | 30 Park Row, Nottingham NO20 1AJ |
| Supplier note | Contact accounts if anything is unclear. |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0185-1 | 216 | 14.67 |
| 2 | SKU-0185-2 | 49 | 1.38 |
| 3 | SKU-0185-3 | 16 | 368.79 |

Net 9136.98, VAT 1827.40, gross 10964.38 GBP.

### Supplier records

Booked supplier S084: Summit Logistics Ltd; aliases: Summit Logistics Limited, Summit Logistics; VAT GB793081157; bank 91-93-67 86568021; address 30 Park Row, Nottingham NO20 1AJ; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S084: Summit Logistics Ltd (similarity 100.0)
- S049: Union Logistics PLC (similarity 71.8)
- S013: Elm Logistics Limited (similarity 70.3)
- S045: Oakley Logistics Ltd (similarity 70.0)

### Purchase order

The invoice quotes PO reference "PO-90202", which is not in the system.

All purchase orders for supplier S084:
- PO-0154: ordered 2026-05-09, open, net value 1487.62, 2 lines
- PO-0231: ordered 2026-06-03, open, net value 16889.02, 3 lines

Other invoices already booked for supplier S084:
- (none)

## Case C-0137 (case 32 of 60)

Case date: 2026-03-05. System message: "Possible duplicate detected"

### Invoice

| Field | Value |
|---|---|
| Invoice number | TAX-72223 |
| Invoice date | 2026-02-24 |
| Due date | 2026-03-10 |
| Category | services |
| PO reference | PO-0137 |
| Booked to supplier | S013 |
| Supplier name on invoice | Elm Logistics Limited |
| VAT number on invoice | GB124652702 |
| Bank account on invoice | 09-45-10 55496787 |
| Address on invoice | 22 Foundry Way, Sheffield SH12 8DH |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0137-1 | 44 | 6.41 |
| 2 | SKU-0137-2 | 9 | 891.17 |

Net 8302.57, VAT 1660.51, gross 9963.08 GBP.

### Supplier records

Booked supplier S013: Elm Logistics Limited; aliases: Elm Logistics Ltd, Elm Logistics; VAT GB124652702; bank 09-45-10 55496787; address 22 Foundry Way, Sheffield SH12 8DH; on watchlist: yes.

Supplier records with a name similar to the invoice name:
- S013: Elm Logistics Limited (similarity 100.0)
- S018: Linden Logistics PLC (similarity 81.1)
- S100: Corvus Logistics PLC (similarity 75.7)
- S062: Harbour Logistics Ltd (similarity 73.7)
- S045: Oakley Logistics Ltd (similarity 70.3)

### Purchase order

PO PO-0137 for supplier S013: ordered 2026-02-04, promised 2026-02-22, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0137-1 | 44 | 44 | 6.41 |
| 2 | SKU-0137-2 | 9 | 9 | 891.17 |

Goods receipts: R-0137-1 line 1 delivery D-0137-1 qty 44 on 2026-02-22; R-0137-2 line 2 delivery D-0137-1 qty 9 on 2026-02-22

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S013:
- PO-0043: ordered 2026-03-15, open, net value 1662.40, 2 lines
- PO-0137: ordered 2026-02-04, open, net value 8302.57, 2 lines
- PO-0270: ordered 2026-04-06, open, net value 1848.42, 2 lines

Other invoices already booked for supplier S013:
- S-0137-1: number TAX-72243, dated 2026-02-17, gross 9963.08, approved, PO PO-0137, lines [1, 2]

## Case C-0279 (case 33 of 60)

Case date: 2026-05-13. System message: "Price variance on matching"

### Invoice

| Field | Value |
|---|---|
| Invoice number | BILL-43335 |
| Invoice date | 2026-04-17 |
| Due date | 2026-05-17 |
| Category | goods |
| PO reference | PO-0279 |
| Booked to supplier | S053 |
| Supplier name on invoice | Albion Pumps Ltd |
| VAT number on invoice | GB641080871 |
| Bank account on invoice | 01-38-92 39482164 |
| Address on invoice | 59 Canal Street, Sheffield SH8 4DF |
| Supplier note | Contact accounts if anything is unclear. |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0279-1 | 193 | 17.82 |
| 2 | SKU-0279-2 | 97 | 2.42 |

Net 3674.00, VAT 734.80, gross 4408.80 GBP.

### Supplier records

Booked supplier S053: Albion Pumps Ltd; aliases: Albion Pumps Limited, Albion Pumps; VAT GB641080871; bank 01-38-92 39482164; address 59 Canal Street, Sheffield SH8 4DF; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S053: Albion Pumps Ltd (similarity 100.0)
- S067: Delta Pumps Limited (similarity 71.0)

### Purchase order

PO PO-0279 for supplier S053: ordered 2026-03-24, promised 2026-04-08, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0279-1 | 193 | 193 | 16.51 |
| 2 | SKU-0279-2 | 97 | 97 | 2.42 |

Goods receipts: R-0279-1 line 1 delivery D-0279-1 qty 193 on 2026-03-28; R-0279-2 line 2 delivery D-0279-1 qty 97 on 2026-04-06

Price list entries: SKU-0279-1 16.51 from 2025-11-24; SKU-0279-1 17.82 from 2026-03-04

Approved or pending change orders: (none)

All purchase orders for supplier S053:
- PO-0098: ordered 2026-01-15, open, net value 6251.40, 2 lines
- PO-0122: ordered 2026-04-05, open, net value 7660.75, 2 lines
- PO-0206: ordered 2026-04-02, open, net value 2093.22, 1 lines
- PO-0279: ordered 2026-03-24, open, net value 3421.17, 2 lines

Other invoices already booked for supplier S053:
- S-0098-1: number TAX-11062, dated 2026-01-03, gross 7501.68, paid, PO PO-0098, lines [1, 2]
- S-0267-1: number SI-7721, dated 2026-06-13, gross 8662.28, paid, PO PO-0267, lines [1, 2]

## Case C-0052 (case 34 of 60)

Case date: 2026-05-01. System message: "Invoice cannot be matched to a PO"

### Invoice

| Field | Value |
|---|---|
| Invoice number | SI-15736 |
| Invoice date | 2026-02-24 |
| Due date | 2026-04-25 |
| Category | bank_charges |
| PO reference | (none) |
| Booked to supplier | S077 |
| Supplier name on invoice | Kestrel Textiles Ltd |
| VAT number on invoice | GB052781549 |
| Bank account on invoice | 92-57-13 94236379 |
| Address on invoice | 12 Park Row, Leeds LE8 2DJ |
| Supplier note | Please pay by month end, thanks. |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | UTIL-01 | 1 | 3787.46 |

Net 3787.46, VAT 757.49, gross 4544.95 GBP.

### Supplier records

Booked supplier S077: Kestrel Textiles Ltd; aliases: Kestrel Textiles Limited, Kestrel Textiles; VAT GB052781549; bank 92-57-13 94236379; address 12 Park Row, Leeds LE8 2DJ; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S077: Kestrel Textiles Ltd (similarity 100.0)
- S055: Kestrel Supplies Ltd (similarity 75.0)
- S002: Albion Textiles PLC (similarity 71.8)
- S099: Linden Textiles Limited (similarity 71.8)
- S012: Harbour Textiles Ltd (similarity 70.0)

### Purchase order

The invoice has no PO reference.

All purchase orders for supplier S077:
- PO-0078: ordered 2026-03-31, open, net value 1339.94, 2 lines
- PO-0092: ordered 2026-03-23, open, net value 7321.11, 2 lines
- PO-0283: ordered 2026-02-14, open, net value 267.51, 1 lines

Other invoices already booked for supplier S077:
- (none)

## Case C-0027 (case 35 of 60)

Case date: 2026-04-12. System message: "Supplier details differ from master"

### Invoice

| Field | Value |
|---|---|
| Invoice number | INV-56280 |
| Invoice date | 2026-02-15 |
| Due date | 2026-04-16 |
| Category | goods |
| PO reference | PO-0027 |
| Booked to supplier | S044 |
| Supplier name on invoice | The Quarry Fasteners Limited |
| VAT number on invoice | GB739084884 |
| Bank account on invoice | 68-02-59 23155773 |
| Address on invoice | 47 Foundry Way, Nottingham NO15 2DG |
| Supplier note | Contact accounts if anything is unclear. |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0027-1 | 10 | 13.94 |
| 2 | SKU-0027-2 | 98 | 2.51 |
| 3 | SKU-0027-3 | 42 | 46.02 |

Net 2318.22, VAT 463.64, gross 2781.86 GBP.

### Supplier records

Booked supplier S044: Quarry Fasteners Limited; aliases: Quarry Fasteners Ltd, Quarry Fasteners; VAT GB739084884; bank 68-02-59 23155773; address 47 Foundry Way, Nottingham NO15 2DG; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S044: Quarry Fasteners Limited (similarity 100.0)
- S038: Ridge Fasteners PLC (similarity 76.9)
- S070: Union Fasteners Ltd (similarity 76.9)
- S061: Quarry Cables Limited (similarity 75.7)
- S037: Vertex Fasteners Limited (similarity 75.0)

### Purchase order

PO PO-0027 for supplier S044: ordered 2026-02-01, promised 2026-02-13, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0027-1 | 10 | 10 | 13.94 |
| 2 | SKU-0027-2 | 98 | 98 | 2.51 |
| 3 | SKU-0027-3 | 42 | 42 | 46.02 |

Goods receipts: R-0027-1 line 1 delivery D-0027-1 qty 10 on 2026-02-08; R-0027-2 line 2 delivery D-0027-1 qty 98 on 2026-02-12; R-0027-3 line 3 delivery D-0027-1 qty 42 on 2026-02-12

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S044:
- PO-0005: ordered 2026-03-25, open, net value 1269.84, 1 lines
- PO-0027: ordered 2026-02-01, open, net value 2318.22, 3 lines
- PO-0093: ordered 2026-05-01, open, net value 2211.23, 2 lines
- PO-0254: ordered 2026-02-16, open, net value 756.04, 2 lines

Other invoices already booked for supplier S044:
- (none)

## Case C-0235 (case 36 of 60)

Case date: 2026-07-01. System message: "No PO reference found"

### Invoice

| Field | Value |
|---|---|
| Invoice number | BILL-19336 |
| Invoice date | 2026-05-31 |
| Due date | 2026-06-30 |
| Category | goods |
| PO reference | PO-0235 |
| Booked to supplier | S079 |
| Supplier name on invoice | Northern Textiles Ltd |
| VAT number on invoice | GB038367648 |
| Bank account on invoice | 73-21-82 52886888 |
| Address on invoice | 1 High Street, Bristol BR16 5BG |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0235-1 | 31 | 70.76 |
| 2 | SKU-0235-2 | 17 | 544.62 |

Net 11452.10, VAT 2290.42, gross 13742.52 GBP.

### Supplier records

Booked supplier S079: Northern Textiles Ltd; aliases: (none); VAT GB038367648; bank 73-21-82 52886888; address 1 High Street, Bristol BR16 5BG; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S079: Northern Textiles Ltd (similarity 100.0)
- S074: Ridge Textiles Limited (similarity 76.9)
- S099: Linden Textiles Limited (similarity 72.2)

### Purchase order

PO PO-0235 for supplier S079: ordered 2026-05-21, promised 2026-06-04, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0235-1 | 31 | 19 | 70.76 |
| 2 | SKU-0235-2 | 17 | 17 | 544.62 |

Goods receipts: R-0235-1 line 1 delivery D-0235-1 qty 19 on 2026-05-29; R-0235-2 line 2 delivery D-0235-1 qty 17 on 2026-06-01

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S079:
- PO-0159: ordered 2026-03-15, open, net value 45.76, 1 lines
- PO-0209: ordered 2026-05-24, open, net value 5328.42, 2 lines
- PO-0235: ordered 2026-05-21, open, net value 11452.10, 2 lines
- PO-0241: ordered 2026-03-01, open, net value 3032.97, 1 lines

Other invoices already booked for supplier S079:
- S-0241-1: number TAX 57196, dated 2026-02-01, gross 3639.56, approved, PO PO-0241, lines [1]

## Case C-0155 (case 37 of 60)

Case date: 2026-07-15. System message: "Quantity variance against receipt"

### Invoice

| Field | Value |
|---|---|
| Invoice number | BILL-49444 |
| Invoice date | 2026-06-06 |
| Due date | 2026-07-21 |
| Category | services |
| PO reference | PO-0155 |
| Booked to supplier | S016 |
| Supplier name on invoice | Yardley Logistics PLC |
| VAT number on invoice | GB280798810 |
| Bank account on invoice | 73-59-26 94676996 |
| Address on invoice | 12 Station Lane, Leicester LE4 6DH |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0155-1 | 322 | 8.78 |

Net 2827.16, VAT 565.43, gross 3392.59 GBP.

### Supplier records

Booked supplier S016: Yardley Logistics PLC; aliases: Yardley Logistics Ltd, Yardley Logistics; VAT GB280798810; bank 73-59-26 94676996; address 12 Station Lane, Leicester LE4 6DH; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S016: Yardley Logistics PLC (similarity 100.0)
- S045: Oakley Logistics Ltd (similarity 75.7)
- S049: Union Logistics PLC (similarity 70.0)

### Purchase order

PO PO-0155 for supplier S016: ordered 2026-05-03, promised 2026-05-29, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0155-1 | 259 | 259 | 8.78 |

Goods receipts: R-0155-1 line 1 delivery D-0155-1 qty 259 on 2026-05-13

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S016:
- PO-0049: ordered 2026-02-08, open, net value 4048.45, 3 lines
- PO-0074: ordered 2026-01-08, open, net value 10715.82, 2 lines
- PO-0087: ordered 2026-01-24, open, net value 5435.20, 3 lines
- PO-0155: ordered 2026-05-03, open, net value 2274.02, 1 lines
- PO-0203: ordered 2026-01-30, open, net value 2843.74, 3 lines
- PO-0232: ordered 2026-04-19, open, net value 611.68, 1 lines

Other invoices already booked for supplier S016:
- S-0200-1: number TAX-84262, dated 2026-05-07, gross 6301.66, paid, PO PO-0200, lines [1, 2, 3]

## Case C-0011 (case 38 of 60)

Case date: 2026-03-13. System message: "Invoice held: review required"

### Invoice

| Field | Value |
|---|---|
| Invoice number | INV-81387 |
| Invoice date | 2026-02-14 |
| Due date | 2026-03-16 |
| Category | services |
| PO reference | PO-0011 |
| Booked to supplier | S025 |
| Supplier name on invoice | Kestrel Components Limited |
| VAT number on invoice | GB128386237 |
| Bank account on invoice | 26-34-37 20583124 |
| Address on invoice | 38 Park Row, Nottingham NO16 8BG |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0011-1 | 298 | 0.50 |

Net 149.00, VAT 29.80, gross 178.80 GBP.

### Supplier records

Booked supplier S025: Kestrel Components Limited; aliases: (none); VAT GB123886237; bank 26-34-37 20583124; address 38 Park Row, Nottingham NO16 8BG; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S025: Kestrel Components Limited (similarity 100.0)
- S019: Granite Components Ltd (similarity 77.3)
- S008: Linden Components Limited (similarity 74.4)

### Purchase order

PO PO-0011 for supplier S025: ordered 2026-01-15, promised 2026-02-08, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0011-1 | 298 | 298 | 0.50 |

Goods receipts: R-0011-1 line 1 delivery D-0011-1 qty 298 on 2026-01-29

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S025:
- PO-0008: ordered 2026-06-04, open, net value 87.36, 1 lines
- PO-0011: ordered 2026-01-15, open, net value 149.00, 1 lines
- PO-0147: ordered 2026-04-11, open, net value 291.47, 2 lines

Other invoices already booked for supplier S025:
- (none)

## Case C-0270 (case 39 of 60)

Case date: 2026-07-16. System message: "Payment hold: supplier check"

### Invoice

| Field | Value |
|---|---|
| Invoice number | BILL-59532 |
| Invoice date | 2026-05-05 |
| Due date | 2026-07-04 |
| Category | goods |
| PO reference | PO-0270 |
| Booked to supplier | S013 |
| Supplier name on invoice | Elm Logistics Limited |
| VAT number on invoice | GB214652702 |
| Bank account on invoice | 09-45-10 55496787 |
| Address on invoice | 22 Foundry Way, Sheffield SH12 8DH |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0270-1 | 71 | 0.62 |
| 2 | SKU-0270-2 | 260 | 6.94 |

Net 1848.42, VAT 369.68, gross 2218.10 GBP.

### Supplier records

Booked supplier S013: Elm Logistics Limited; aliases: Elm Logistics Ltd, Elm Logistics; VAT GB124652702; bank 09-45-10 55496787; address 22 Foundry Way, Sheffield SH12 8DH; on watchlist: yes.

Supplier records with a name similar to the invoice name:
- S013: Elm Logistics Limited (similarity 100.0)
- S018: Linden Logistics PLC (similarity 81.1)
- S100: Corvus Logistics PLC (similarity 75.7)
- S062: Harbour Logistics Ltd (similarity 73.7)
- S045: Oakley Logistics Ltd (similarity 70.3)

### Purchase order

PO PO-0270 for supplier S013: ordered 2026-04-06, promised 2026-05-05, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0270-1 | 71 | 71 | 0.62 |
| 2 | SKU-0270-2 | 260 | 260 | 6.94 |

Goods receipts: R-0270-1 line 1 delivery D-0270-1 qty 71 on 2026-04-09; R-0270-2 line 2 delivery D-0270-1 qty 260 on 2026-04-15

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S013:
- PO-0043: ordered 2026-03-15, open, net value 1662.40, 2 lines
- PO-0137: ordered 2026-02-04, open, net value 8302.57, 2 lines
- PO-0270: ordered 2026-04-06, open, net value 1848.42, 2 lines

Other invoices already booked for supplier S013:
- S-0137-1: number TAX-72243, dated 2026-02-17, gross 9963.08, approved, PO PO-0137, lines [1, 2]

## Case C-0063 (case 40 of 60)

Case date: 2026-04-03. System message: "3-way match failed: quantity"

### Invoice

| Field | Value |
|---|---|
| Invoice number | TAX-24843 |
| Invoice date | 2026-03-08 |
| Due date | 2026-04-07 |
| Category | services |
| PO reference | PO-0063 |
| Booked to supplier | S039 |
| Supplier name on invoice | Elm Hydraulics Ltd |
| VAT number on invoice | GB097680923 |
| Bank account on invoice | 47-42-31 71572812 |
| Address on invoice | 20 Foundry Way, Derby DE20 4AH |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0063-1 | 126 | 38.70 |
| 2 | SKU-0063-2 | 99 | 34.62 |

Net 8303.58, VAT 1660.72, gross 9964.30 GBP.

### Supplier records

Booked supplier S039: Elm Hydraulics Ltd; aliases: (none); VAT GB097680923; bank 47-42-31 71572812; address 20 Foundry Way, Derby DE20 4AH; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S039: Elm Hydraulics Ltd (similarity 100.0)
- S005: Union Hydraulics Limited (similarity 73.7)
- S035: Albion Hydraulics PLC (similarity 71.8)
- S041: Linden Hydraulics Limited (similarity 71.8)
- S020: Juniper Hydraulics Ltd (similarity 70.0)

### Purchase order

PO PO-0063 for supplier S039: ordered 2026-02-10, promised 2026-03-03, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0063-1 | 126 | 126 | 38.53 |
| 2 | SKU-0063-2 | 99 | 99 | 34.62 |

Goods receipts: R-0063-1 line 1 delivery D-0063-1 qty 126 on 2026-02-24; R-0063-2 line 2 delivery D-0063-1 qty 99 on 2026-02-23

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S039:
- PO-0063: ordered 2026-02-10, open, net value 8282.16, 2 lines
- PO-0280: ordered 2026-02-03, open, net value 362.14, 2 lines

Other invoices already booked for supplier S039:
- (none)

## Case C-0242 (case 41 of 60)

Case date: 2026-03-01. System message: "3-way match failed: price"

### Invoice

| Field | Value |
|---|---|
| Invoice number | BILL-99875 |
| Invoice date | 2026-02-03 |
| Due date | 2026-04-04 |
| Category | goods |
| PO reference | PO-0242 |
| Booked to supplier | S042 |
| Supplier name on invoice | Albion Coatings PLC |
| VAT number on invoice | GB819007073 |
| Bank account on invoice | 68-15-98 82925359 |
| Address on invoice | 30 Station Lane, Leicester LE20 2EH |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0242-1 | 120 | 18.87 |
| 2 | SKU-0242-2 | 186 | 7.83 |

Net 3720.78, VAT 744.16, gross 4464.94 GBP.

### Supplier records

Booked supplier S042: Albion Coatings PLC; aliases: (none); VAT GB819007073; bank 68-15-98 82925359; address 30 Station Lane, Leicester LE20 2EH; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S042: Albion Coatings PLC (similarity 100.0)
- S023: Beacon Coatings Ltd (similarity 73.7)
- S027: Albion Bearings Limited (similarity 73.7)

### Purchase order

PO PO-0242 for supplier S042: ordered 2026-01-07, promised 2026-01-25, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0242-1 | 120 | 120 | 18.5 |
| 2 | SKU-0242-2 | 186 | 186 | 7.83 |

Goods receipts: R-0242-1 line 1 delivery D-0242-1 qty 120 on 2026-01-11; R-0242-2 line 2 delivery D-0242-1 qty 186 on 2026-01-15

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S042:
- PO-0035: ordered 2026-02-01, open, net value 593.06, 2 lines
- PO-0037: ordered 2026-02-20, open, net value 6137.54, 2 lines
- PO-0089: ordered 2026-02-22, open, net value 1323.34, 3 lines
- PO-0139: ordered 2026-03-20, open, net value 5451.95, 2 lines
- PO-0207: ordered 2026-04-07, open, net value 6757.18, 2 lines
- PO-0242: ordered 2026-01-07, open, net value 3676.38, 2 lines

Other invoices already booked for supplier S042:
- (none)

## Case C-0154 (case 42 of 60)

Case date: 2026-07-04. System message: "Quantity variance against receipt"

### Invoice

| Field | Value |
|---|---|
| Invoice number | SI-44222 |
| Invoice date | 2026-06-12 |
| Due date | 2026-06-26 |
| Category | goods |
| PO reference | PO-0154 |
| Booked to supplier | S084 |
| Supplier name on invoice | Summit Logistics Ltd |
| VAT number on invoice | GB793081157 |
| Bank account on invoice | 91-93-67 86568021 |
| Address on invoice | 30 Park Row, Nottingham NO20 1AJ |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0154-1 | 142 | 0.50 |
| 2 | SKU-0154-2 | 18 | 77.84 |

Net 1472.12, VAT 294.42, gross 1766.54 GBP.

### Supplier records

Booked supplier S084: Summit Logistics Ltd; aliases: Summit Logistics Limited, Summit Logistics; VAT GB793081157; bank 91-93-67 86568021; address 30 Park Row, Nottingham NO20 1AJ; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S084: Summit Logistics Ltd (similarity 100.0)
- S049: Union Logistics PLC (similarity 71.8)
- S013: Elm Logistics Limited (similarity 70.3)
- S045: Oakley Logistics Ltd (similarity 70.0)

### Purchase order

PO PO-0154 for supplier S084: ordered 2026-05-09, promised 2026-06-03, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0154-1 | 173 | 173 | 0.50 |
| 2 | SKU-0154-2 | 18 | 18 | 77.84 |

Goods receipts: R-0154-1 line 1 delivery D-0154-1 qty 173 on 2026-05-25; R-0154-2 line 2 delivery D-0154-1 qty 18 on 2026-05-17

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S084:
- PO-0154: ordered 2026-05-09, open, net value 1487.62, 2 lines
- PO-0231: ordered 2026-06-03, open, net value 16889.02, 3 lines

Other invoices already booked for supplier S084:
- (none)

## Case C-0175 (case 43 of 60)

Case date: 2026-06-12. System message: "Goods receipt incomplete for PO line"

### Invoice

| Field | Value |
|---|---|
| Invoice number | BILL-56178 |
| Invoice date | 2026-05-29 |
| Due date | 2026-06-12 |
| Category | services |
| PO reference | PO-0175 |
| Booked to supplier | S022 |
| Supplier name on invoice | Elm Coatings Limited |
| VAT number on invoice | GB907246006 |
| Bank account on invoice | 50-02-79 09198868 |
| Address on invoice | 24 Foundry Way, Nottingham NO4 4BG |
| Supplier note | Goods were delivered to dock 3. |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0175-1 | 155 | 0.52 |
| 2 | SKU-0175-2 | 324 | 0.86 |

Net 359.24, VAT 71.85, gross 431.09 GBP.

### Supplier records

Booked supplier S022: Elm Coatings Limited; aliases: (none); VAT GB907246006; bank 50-02-79 09198868; address 24 Foundry Way, Nottingham NO4 4BG; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S022: Elm Coatings Limited (similarity 100.0)
- S031: Iron Coatings Limited (similarity 78.8)
- S006: Falcon Castings Ltd (similarity 74.3)
- S052: Juniper Castings Ltd (similarity 72.2)
- S063: Delta Coatings PLC (similarity 70.6)

### Purchase order

PO PO-0175 for supplier S022: ordered 2026-05-02, promised 2026-05-19, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0175-1 | 185 | 155 | 0.52 |
| 2 | SKU-0175-2 | 324 | 324 | 0.85 |

Goods receipts: R-0175-1 line 1 delivery D-0175-1 qty 155 on 2026-05-08; R-0175-2 line 2 delivery D-0175-1 qty 324 on 2026-05-08

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S022:
- PO-0003: ordered 2026-01-15, open, net value 7623.20, 2 lines
- PO-0062: ordered 2026-04-11, open, net value 6923.16, 2 lines
- PO-0175: ordered 2026-05-02, open, net value 371.60, 2 lines
- PO-0181: ordered 2026-01-07, open, net value 3502.18, 3 lines
- PO-0276: ordered 2026-01-18, open, net value 5678.09, 3 lines

Other invoices already booked for supplier S022:
- S-0148-1: number BILL-28926, dated 2026-02-26, gross 6729.53, paid, PO PO-0148, lines [1, 2, 3]

## Case C-0043 (case 44 of 60)

Case date: 2026-05-08. System message: "Payment hold: supplier check"

### Invoice

| Field | Value |
|---|---|
| Invoice number | BILL-59303 |
| Invoice date | 2026-04-16 |
| Due date | 2026-05-16 |
| Category | goods |
| PO reference | PO-0043 |
| Booked to supplier | S013 |
| Supplier name on invoice | Tidal Textiles Ltd |
| VAT number on invoice | GB124652702 |
| Bank account on invoice | 09-45-10 55496787 |
| Address on invoice | 22 Foundry Way, Sheffield SH12 8DH |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0043-1 | 5 | 317.18 |
| 2 | SKU-0043-2 | 153 | 0.51 |

Net 1663.93, VAT 332.79, gross 1996.72 GBP.

### Supplier records

Booked supplier S013: Elm Logistics Limited; aliases: Elm Logistics Ltd, Elm Logistics; VAT GB124652702; bank 09-45-10 55496787; address 22 Foundry Way, Sheffield SH12 8DH; on watchlist: yes.

Supplier records with a name similar to the invoice name:
- S086: Tidal Textiles Ltd (similarity 100.0)
- S097: Zenith Textiles Limited (similarity 75.7)

### Purchase order

PO PO-0043 for supplier S013: ordered 2026-03-15, promised 2026-04-07, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0043-1 | 5 | 5 | 317.18 |
| 2 | SKU-0043-2 | 153 | 153 | 0.50 |

Goods receipts: R-0043-1 line 1 delivery D-0043-1 qty 5 on 2026-03-25; R-0043-2 line 2 delivery D-0043-1 qty 153 on 2026-03-20

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S013:
- PO-0043: ordered 2026-03-15, open, net value 1662.40, 2 lines
- PO-0137: ordered 2026-02-04, open, net value 8302.57, 2 lines
- PO-0270: ordered 2026-04-06, open, net value 1848.42, 2 lines

Other invoices already booked for supplier S013:
- S-0137-1: number TAX-72243, dated 2026-02-17, gross 9963.08, approved, PO PO-0137, lines [1, 2]

## Case C-0216 (case 45 of 60)

Case date: 2026-07-12. System message: "3-way match failed: quantity"

### Invoice

| Field | Value |
|---|---|
| Invoice number | BILL-38335 |
| Invoice date | 2026-05-16 |
| Due date | 2026-06-30 |
| Category | services |
| PO reference | PO-0216 |
| Booked to supplier | S056 |
| Supplier name on invoice | Iron Fabrication PLC |
| VAT number on invoice | GB400904058 |
| Bank account on invoice | 61-12-07 21014871 |
| Address on invoice | 72 Station Lane, Nottingham NO16 2EF |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0216-1 | 6 | 244.02 |
| 2 | SKU-0216-2 | 9 | 22.39 |

Net 1665.63, VAT 333.13, gross 1998.76 GBP.

### Supplier records

Booked supplier S056: Iron Fabrication PLC; aliases: (none); VAT GB400904058; bank 61-12-07 21014871; address 72 Station Lane, Nottingham NO16 2EF; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S056: Iron Fabrication PLC (similarity 100.0)
- S057: Juniper Fabrication Ltd (similarity 74.4)
- S033: Union Fabrication Limited (similarity 73.2)

### Purchase order

PO PO-0216 for supplier S056: ordered 2026-04-17, promised 2026-05-10, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0216-1 | 5 | 5 | 244.02 |
| 2 | SKU-0216-2 | 9 | 9 | 22.17 |

Goods receipts: R-0216-1 line 1 delivery D-0216-1 qty 5 on 2026-04-23; R-0216-2 line 2 delivery D-0216-1 qty 9 on 2026-04-28

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S056:
- PO-0004: ordered 2026-05-27, open, net value 2556.59, 3 lines
- PO-0205: ordered 2026-04-15, open, net value 273.70, 2 lines
- PO-0216: ordered 2026-04-17, open, net value 1419.63, 2 lines

Other invoices already booked for supplier S056:
- (none)

## Case C-0179 (case 46 of 60)

Case date: 2026-02-23. System message: "Possible duplicate detected"

### Invoice

| Field | Value |
|---|---|
| Invoice number | BILL-4768 |
| Invoice date | 2026-02-02 |
| Due date | 2026-03-04 |
| Category | goods |
| PO reference | PO-0179 |
| Booked to supplier | S048 |
| Supplier name on invoice | Quarry Pumps Limited |
| VAT number on invoice | GB841114466 |
| Bank account on invoice | 91-60-20 25223162 |
| Address on invoice | 59 Station Lane, Leicester LE13 8AJ |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0179-1 | 151 | 0.50 |
| 2 | SKU-0179-2 | 6 | 607.49 |

Net 3720.44, VAT 744.09, gross 4464.53 GBP.

### Supplier records

Booked supplier S048: Quarry Pumps Limited; aliases: Quarry Pumps Ltd, Quarry Pumps; VAT GB841114466; bank 91-60-20 25223162; address 59 Station Lane, Leicester LE13 8AJ; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S048: Quarry Pumps Limited (similarity 100.0)
- S034: Union Pumps Limited (similarity 71.0)

### Purchase order

PO PO-0179 for supplier S048: ordered 2026-01-06, promised 2026-01-29, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0179-1 | 151 | 151 | 0.50 |
| 2 | SKU-0179-2 | 6 | 6 | 584.35 |

Goods receipts: R-0179-1 line 1 delivery D-0179-1 qty 151 on 2026-01-09; R-0179-2 line 2 delivery D-0179-1 qty 6 on 2026-01-17

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S048:
- PO-0124: ordered 2026-01-12, open, net value 9793.96, 3 lines
- PO-0127: ordered 2026-02-22, open, net value 4590.39, 3 lines
- PO-0149: ordered 2026-03-29, open, net value 7394.78, 2 lines
- PO-0179: ordered 2026-01-06, open, net value 3581.60, 2 lines
- PO-0234: ordered 2026-02-19, open, net value 5738.95, 1 lines

Other invoices already booked for supplier S048:
- S-0149-1: number INV 9515, dated 2026-03-20, gross 8873.74, paid, PO PO-0149, lines [1, 2]
- S-0179-1: number BILL-4775, dated 2026-01-06, gross 8595.84, paid, PO PO-0179, lines [1, 2]

## Case C-0057 (case 47 of 60)

Case date: 2026-04-13. System message: "Invoice held: review required"

### Invoice

| Field | Value |
|---|---|
| Invoice number | INV-35749 |
| Invoice date | 2026-03-21 |
| Due date | 2026-04-20 |
| Category | goods |
| PO reference | (none) |
| Booked to supplier | S003 |
| Supplier name on invoice | Corvus Pumps Limited |
| VAT number on invoice | GB275504798 |
| Bank account on invoice | 57-43-33 91443349 |
| Address on invoice | 98 Foundry Way, Leicester LE4 5BJ |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0057-1 | 402 | 12.98 |
| 2 | SKU-0057-2 | 16 | 578.28 |

Net 14470.44, VAT 2894.09, gross 17364.53 GBP.

### Supplier records

Booked supplier S003: Corvus Pumps Limited; aliases: (none); VAT GB275504798; bank 57-43-33 91443349; address 98 Foundry Way, Leicester LE4 5BJ; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S003: Corvus Pumps Limited (similarity 100.0)

### Purchase order

The invoice has no PO reference.

All purchase orders for supplier S003:
- PO-0057: ordered 2026-02-15, open, net value 10060.38, 2 lines
- PO-0158: ordered 2026-02-01, open, net value 13356.70, 2 lines
- PO-0192: ordered 2026-04-02, open, net value 9652.48, 3 lines

Other invoices already booked for supplier S003:
- (none)

## Case C-0274 (case 48 of 60)

Case date: 2026-08-20. System message: "Payment hold: supplier check"

### Invoice

| Field | Value |
|---|---|
| Invoice number | TAX-62105 |
| Invoice date | 2026-06-07 |
| Due date | 2026-08-06 |
| Category | services |
| PO reference | PO-0274 |
| Booked to supplier | S067 |
| Supplier name on invoice | Delta Pumps Limited |
| VAT number on invoice | GB733821529 |
| Bank account on invoice | 17-13-07 28137798 |
| Address on invoice | 23 Park Row, Leeds LE10 8DG |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0274-1 | 66 | 27.60 |
| 2 | SKU-0274-2 | 6 | 5.42 |
| 3 | SKU-0274-3 | 19 | 40.80 |

Net 2629.32, VAT 525.86, gross 3155.18 GBP.

### Supplier records

Booked supplier S067: Delta Pumps Limited; aliases: Delta Pumps Ltd, Delta Pumps; VAT GB733821592; bank 17-13-07 28137798; address 23 Park Row, Leeds LE10 8DG; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S067: Delta Pumps Limited (similarity 100.0)
- S053: Albion Pumps Ltd (similarity 71.0)

### Purchase order

PO PO-0274 for supplier S067: ordered 2026-05-08, promised 2026-06-07, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0274-1 | 66 | 66 | 27.60 |
| 2 | SKU-0274-2 | 6 | 6 | 5.42 |
| 3 | SKU-0274-3 | 19 | 19 | 40.80 |

Goods receipts: R-0274-1 line 1 delivery D-0274-1 qty 66 on 2026-05-15; R-0274-2 line 2 delivery D-0274-1 qty 6 on 2026-05-27; R-0274-3 line 3 delivery D-0274-1 qty 19 on 2026-05-18

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S067:
- PO-0117: ordered 2026-02-10, open, net value 1949.58, 2 lines
- PO-0274: ordered 2026-05-08, open, net value 2629.32, 3 lines
- PO-0285: ordered 2026-01-16, open, net value 378.72, 1 lines

Other invoices already booked for supplier S067:
- (none)

## Case C-0226 (case 49 of 60)

Case date: 2026-05-13. System message: "Price variance on matching"

### Invoice

| Field | Value |
|---|---|
| Invoice number | BILL-48632 |
| Invoice date | 2026-04-21 |
| Due date | 2026-05-21 |
| Category | goods |
| PO reference | PO-0226 |
| Booked to supplier | S062 |
| Supplier name on invoice | Harbour Logistics Ltd |
| VAT number on invoice | GB055109893 |
| Bank account on invoice | 39-31-71 84563262 |
| Address on invoice | 98 High Street, Coventry CO1 8EJ |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0226-1 | 106 | 1.61 |
| 2 | SKU-0226-2 | 119 | 0.73 |

Net 257.53, VAT 51.51, gross 309.04 GBP.

### Supplier records

Booked supplier S062: Harbour Logistics Ltd; aliases: Harbour Logistics Limited, Harbour Logistics; VAT GB055109893; bank 39-31-71 84563262; address 98 High Street, Coventry CO1 8EJ; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S062: Harbour Logistics Ltd (similarity 100.0)
- S100: Corvus Logistics PLC (similarity 78.0)
- S013: Elm Logistics Limited (similarity 73.7)

### Purchase order

PO PO-0226 for supplier S062: ordered 2026-03-24, promised 2026-04-15, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0226-1 | 106 | 106 | 1.57 |
| 2 | SKU-0226-2 | 119 | 119 | 0.73 |

Goods receipts: R-0226-1 line 1 delivery D-0226-1 qty 106 on 2026-04-13; R-0226-2 line 2 delivery D-0226-1 qty 119 on 2026-04-12

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S062:
- PO-0170: ordered 2026-02-07, open, net value 11450.82, 3 lines
- PO-0226: ordered 2026-03-24, open, net value 253.29, 2 lines

Other invoices already booked for supplier S062:
- S-0170-1: number TAX-56143, dated 2026-03-04, gross 13740.98, paid, PO PO-0170, lines [1, 2, 3]

## Case C-0264 (case 50 of 60)

Case date: 2026-06-15. System message: "Supplier details differ from master"

### Invoice

| Field | Value |
|---|---|
| Invoice number | INV-64736 |
| Invoice date | 2026-05-21 |
| Due date | 2026-06-20 |
| Category | goods |
| PO reference | PO-0264 |
| Booked to supplier | S081 |
| Supplier name on invoice | Zenith Plastics PLC |
| VAT number on invoice | GB666794141 |
| Bank account on invoice | 42-45-63 78516705 |
| Address on invoice | 60 Mill Road, Coventry CO14 6EG |
| Supplier note | Our bank details have changed. Please pay the account shown on this invoice. |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0264-1 | 11 | 3.41 |

Net 37.51, VAT 7.50, gross 45.01 GBP.

### Supplier records

Booked supplier S081: Zenith Plastics PLC; aliases: (none); VAT GB666794141; bank 53-72-90 14268836; address 60 Mill Road, Coventry CO14 6EG; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S081: Zenith Plastics PLC (similarity 100.0)

### Purchase order

PO PO-0264 for supplier S081: ordered 2026-04-18, promised 2026-05-11, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0264-1 | 11 | 11 | 3.41 |

Goods receipts: R-0264-1 line 1 delivery D-0264-1 qty 11 on 2026-05-03

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S081:
- PO-0134: ordered 2026-03-25, open, net value 72.90, 1 lines
- PO-0264: ordered 2026-04-18, open, net value 37.51, 1 lines

Other invoices already booked for supplier S081:
- S-0134-1: number INV-84760, dated 2026-04-14, gross 87.48, pending, PO PO-0134, lines [1]

## Case C-0139 (case 51 of 60)

Case date: 2026-04-09. System message: "Payment hold: supplier check"

### Invoice

| Field | Value |
|---|---|
| Invoice number | TAX-13896 |
| Invoice date | 2026-04-08 |
| Due date | 2026-04-22 |
| Category | services |
| PO reference | PO-0139 |
| Booked to supplier | S042 |
| Supplier name on invoice | Albion Coatings PLC |
| VAT number on invoice | GB819007073 |
| Bank account on invoice | 68-15-98 82925359 |
| Address on invoice | 63 High Street, Sheffield SH5 9AF |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0139-1 | 26 | 191.25 |
| 2 | SKU-0139-2 | 223 | 2.15 |

Net 5451.95, VAT 1090.39, gross 6542.34 GBP.

### Supplier records

Booked supplier S042: Albion Coatings PLC; aliases: (none); VAT GB819007073; bank 68-15-98 82925359; address 30 Station Lane, Leicester LE20 2EH; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S042: Albion Coatings PLC (similarity 100.0)
- S023: Beacon Coatings Ltd (similarity 73.7)
- S027: Albion Bearings Limited (similarity 73.7)

### Purchase order

PO PO-0139 for supplier S042: ordered 2026-03-20, promised 2026-04-01, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0139-1 | 26 | 26 | 191.25 |
| 2 | SKU-0139-2 | 223 | 223 | 2.15 |

Goods receipts: R-0139-1 line 1 delivery D-0139-1 qty 26 on 2026-03-24; R-0139-2 line 2 delivery D-0139-1 qty 223 on 2026-03-23

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S042:
- PO-0035: ordered 2026-02-01, open, net value 593.06, 2 lines
- PO-0037: ordered 2026-02-20, open, net value 6137.54, 2 lines
- PO-0089: ordered 2026-02-22, open, net value 1323.34, 3 lines
- PO-0139: ordered 2026-03-20, open, net value 5451.95, 2 lines
- PO-0207: ordered 2026-04-07, open, net value 6757.18, 2 lines
- PO-0242: ordered 2026-01-07, open, net value 3676.38, 2 lines

Other invoices already booked for supplier S042:
- (none)

## Case C-0193 (case 52 of 60)

Case date: 2026-07-10. System message: "Invoice cannot be matched to a PO"

### Invoice

| Field | Value |
|---|---|
| Invoice number | BILL-71156 |
| Invoice date | 2026-06-09 |
| Due date | 2026-07-24 |
| Category | goods |
| PO reference | (none) |
| Booked to supplier | S052 |
| Supplier name on invoice | Juniper Castings Ltd |
| VAT number on invoice | GB201968868 |
| Bank account on invoice | 09-04-43 36117462 |
| Address on invoice | 13 Station Lane, Sheffield SH3 3AJ |
| Supplier note | Goods were delivered to dock 3. |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0193-1 | 215 | 1.12 |
| 2 | SKU-0193-2 | 10 | 5.36 |

Net 294.40, VAT 58.88, gross 353.28 GBP.

### Supplier records

Booked supplier S052: Juniper Castings Ltd; aliases: (none); VAT GB201968868; bank 09-04-43 36117462; address 13 Station Lane, Sheffield SH3 3AJ; on watchlist: yes.

Supplier records with a name similar to the invoice name:
- S052: Juniper Castings Ltd (similarity 100.0)
- S057: Juniper Fabrication Ltd (similarity 79.1)
- S022: Elm Coatings Limited (similarity 72.2)
- S006: Falcon Castings Ltd (similarity 71.8)
- S031: Iron Coatings Limited (similarity 70.3)

### Purchase order

The invoice has no PO reference.

All purchase orders for supplier S052:
- PO-0193: ordered 2026-05-19, closed, net value 294.40, 2 lines

Other invoices already booked for supplier S052:
- (none)

## Case C-0132 (case 53 of 60)

Case date: 2026-07-02. System message: "Invoice number already exists"

### Invoice

| Field | Value |
|---|---|
| Invoice number | BILL-99293 |
| Invoice date | 2026-05-31 |
| Due date | 2026-06-30 |
| Category | goods |
| PO reference | PO-97154 |
| Booked to supplier | S067 |
| Supplier name on invoice | Delta Pumps Limited |
| VAT number on invoice | GB733821592 |
| Bank account on invoice | 17-13-07 28137798 |
| Address on invoice | 23 Park Row, Leeds LE10 8DG |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0132-1 | 69 | 5.70 |
| 2 | SKU-0132-2 | 177 | 6.94 |
| 3 | SKU-0132-3 | 5 | 96.23 |

Net 2102.83, VAT 420.57, gross 2523.40 GBP.

### Supplier records

Booked supplier S067: Delta Pumps Limited; aliases: Delta Pumps Ltd, Delta Pumps; VAT GB733821592; bank 17-13-07 28137798; address 23 Park Row, Leeds LE10 8DG; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S067: Delta Pumps Limited (similarity 100.0)
- S053: Albion Pumps Ltd (similarity 71.0)

### Purchase order

The invoice quotes PO reference "PO-97154", which is not in the system.

All purchase orders for supplier S067:
- PO-0117: ordered 2026-02-10, open, net value 1949.58, 2 lines
- PO-0274: ordered 2026-05-08, open, net value 2629.32, 3 lines
- PO-0285: ordered 2026-01-16, open, net value 378.72, 1 lines

Other invoices already booked for supplier S067:
- (none)

## Case C-0141 (case 54 of 60)

Case date: 2026-05-28. System message: "Possible duplicate detected"

### Invoice

| Field | Value |
|---|---|
| Invoice number | TAX-21070 |
| Invoice date | 2026-05-01 |
| Due date | 2026-05-31 |
| Category | services |
| PO reference | PO-0141 |
| Booked to supplier | S040 |
| Supplier name on invoice | Vertex Cables PLC |
| VAT number on invoice | GB576887451 |
| Bank account on invoice | 17-38-96 77955743 |
| Address on invoice | 83 Park Row, Leeds LE6 7BJ |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0141-1 | 21 | 102.76 |
| 2 | SKU-0141-2 | 10 | 530.73 |
| 3 | SKU-0141-3 | 90 | 32.99 |

Net 10434.36, VAT 2086.87, gross 12521.23 GBP.

### Supplier records

Booked supplier S040: Vertex Cables PLC; aliases: Vertex Cables Ltd, Vertex Cables; VAT GB576887451; bank 17-38-96 77955743; address 83 Park Row, Leeds LE6 7BJ; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S040: Vertex Cables PLC (similarity 100.0)

### Purchase order

PO PO-0141 for supplier S040: ordered 2026-03-30, promised 2026-04-26, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0141-1 | 21 | 21 | 102.76 |
| 2 | SKU-0141-2 | 10 | 10 | 530.73 |
| 3 | SKU-0141-3 | 90 | 90 | 32.99 |

Goods receipts: R-0141-1 line 1 delivery D-0141-1 qty 21 on 2026-04-25; R-0141-2 line 2 delivery D-0141-1 qty 10 on 2026-04-02; R-0141-3 line 3 delivery D-0141-1 qty 90 on 2026-04-19

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S040:
- PO-0106: ordered 2026-01-28, open, net value 2079.87, 3 lines
- PO-0116: ordered 2026-06-04, open, net value 1573.12, 1 lines
- PO-0126: ordered 2026-04-13, open, net value 393.82, 1 lines
- PO-0141: ordered 2026-03-30, open, net value 10434.36, 3 lines
- PO-0142: ordered 2026-01-09, open, net value 12369.99, 2 lines
- PO-0184: ordered 2026-03-14, open, net value 4447.74, 2 lines

Other invoices already booked for supplier S040:
- S-0141-1: number TAX 21070, dated 2026-03-06, gross 12521.23, paid, PO PO-0141, lines [1, 2, 3]

## Case C-0284 (case 55 of 60)

Case date: 2026-04-07. System message: "Invoice cannot be matched to a PO"

### Invoice

| Field | Value |
|---|---|
| Invoice number | INV-63380 |
| Invoice date | 2026-02-15 |
| Due date | 2026-04-16 |
| Category | goods |
| PO reference | (none) |
| Booked to supplier | S100 |
| Supplier name on invoice | Corvus Logistics PLC |
| VAT number on invoice | GB173865427 |
| Bank account on invoice | 90-30-69 32316829 |
| Address on invoice | 11 Park Row, Leicester LE11 3DJ |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0284-1 | 267 | 12.48 |
| 2 | SKU-0284-2 | 398 | 0.50 |

Net 3531.16, VAT 706.23, gross 4237.39 GBP.

### Supplier records

Booked supplier S100: Corvus Logistics PLC; aliases: Corvus Logistics Ltd, Corvus Logistics; VAT GB173865427; bank 90-30-69 32316829; address 11 Park Row, Leicester LE11 3DJ; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S100: Corvus Logistics PLC (similarity 100.0)
- S018: Linden Logistics PLC (similarity 70.0)

### Purchase order

The invoice has no PO reference.

All purchase orders for supplier S100:
- PO-0152: ordered 2026-03-02, open, net value 4681.06, 2 lines
- PO-0166: ordered 2026-04-08, open, net value 7568.17, 2 lines
- PO-0218: ordered 2026-04-06, open, net value 463.74, 1 lines
- PO-0284: ordered 2026-01-23, open, net value 1917.60, 2 lines

Other invoices already booked for supplier S100:
- (none)

## Case C-0087 (case 56 of 60)

Case date: 2026-04-01. System message: "Invoice cannot be matched to a PO"

### Invoice

| Field | Value |
|---|---|
| Invoice number | TAX-12911 |
| Invoice date | 2026-02-12 |
| Due date | 2026-04-13 |
| Category | goods |
| PO reference | PO-0087 |
| Booked to supplier | S016 |
| Supplier name on invoice | Yardley Logistics PLC |
| VAT number on invoice | GB280798810 |
| Bank account on invoice | 73-59-26 94676996 |
| Address on invoice | 12 Station Lane, Leicester LE4 6DH |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0087-1 | 510 | 4.57 |
| 2 | SKU-0087-2 | 114 | 6.17 |
| 3 | SKU-0087-3 | 137 | 17.86 |

Net 5480.90, VAT 1096.18, gross 6577.08 GBP.

### Supplier records

Booked supplier S016: Yardley Logistics PLC; aliases: Yardley Logistics Ltd, Yardley Logistics; VAT GB280798810; bank 73-59-26 94676996; address 12 Station Lane, Leicester LE4 6DH; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S016: Yardley Logistics PLC (similarity 100.0)
- S045: Oakley Logistics Ltd (similarity 75.7)
- S049: Union Logistics PLC (similarity 70.0)

### Purchase order

PO PO-0087 for supplier S016: ordered 2026-01-24, promised 2026-02-08, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0087-1 | 500 | 500 | 4.57 |
| 2 | SKU-0087-2 | 114 | 114 | 6.17 |
| 3 | SKU-0087-3 | 137 | 137 | 17.86 |

Goods receipts: R-0087-1 line 1 delivery D-0087-1 qty 500 on 2026-02-05; R-0087-2 line 2 delivery D-0087-1 qty 114 on 2026-02-01; R-0087-3 line 3 delivery D-0087-1 qty 137 on 2026-02-02

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S016:
- PO-0049: ordered 2026-02-08, open, net value 4048.45, 3 lines
- PO-0074: ordered 2026-01-08, open, net value 10715.82, 2 lines
- PO-0087: ordered 2026-01-24, open, net value 5435.20, 3 lines
- PO-0155: ordered 2026-05-03, open, net value 2274.02, 1 lines
- PO-0203: ordered 2026-01-30, open, net value 2843.74, 3 lines
- PO-0232: ordered 2026-04-19, open, net value 611.68, 1 lines

Other invoices already booked for supplier S016:
- S-0200-1: number TAX-84262, dated 2026-05-07, gross 6301.66, paid, PO PO-0200, lines [1, 2, 3]

## Case C-0096 (case 57 of 60)

Case date: 2026-07-01. System message: "Goods receipt incomplete for PO line"

### Invoice

| Field | Value |
|---|---|
| Invoice number | TAX-77525 |
| Invoice date | 2026-06-04 |
| Due date | 2026-07-04 |
| Category | goods |
| PO reference | PO-0096 |
| Booked to supplier | S060 |
| Supplier name on invoice | Birch Chemicals Limited |
| VAT number on invoice | GB633385450 |
| Bank account on invoice | 55-46-33 30722773 |
| Address on invoice | 31 Park Row, Coventry CO5 8AF |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0096-1 | 90 | 23.30 |
| 2 | SKU-0096-2 | 101 | 19.31 |
| 3 | SKU-0096-3 | 398 | 6.61 |

Net 6678.09, VAT 1335.62, gross 8013.71 GBP.

### Supplier records

Booked supplier S060: Birch Chemicals Limited; aliases: (none); VAT GB633385450; bank 55-46-33 30722773; address 31 Park Row, Coventry CO5 8AF; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S060: Birch Chemicals Limited (similarity 100.0)

### Purchase order

PO PO-0096 for supplier S060: ordered 2026-05-19, promised 2026-05-30, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0096-1 | 212 | 90 | 23.30 |
| 2 | SKU-0096-2 | 101 | 101 | 19.31 |
| 3 | SKU-0096-3 | 398 | 398 | 6.61 |

Goods receipts: R-0096-1 line 1 delivery D-0096-1 qty 90 on 2026-05-22; R-0096-2 line 2 delivery D-0096-1 qty 101 on 2026-05-24; R-0096-3 line 3 delivery D-0096-1 qty 398 on 2026-05-24

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S060:
- PO-0056: ordered 2026-04-24, open, net value 6044.16, 2 lines
- PO-0073: ordered 2026-02-04, open, net value 665.72, 1 lines
- PO-0096: ordered 2026-05-19, open, net value 9520.69, 3 lines
- PO-0171: ordered 2026-05-28, open, net value 159.10, 1 lines
- PO-0219: ordered 2026-02-28, open, net value 540.45, 3 lines

Other invoices already booked for supplier S060:
- S-0073-1: number INV-17028, dated 2026-02-15, gross 798.86, pending, PO PO-0073, lines [1]

## Case C-0008 (case 58 of 60)

Case date: 2026-07-23. System message: "Invoice held: review required"

### Invoice

| Field | Value |
|---|---|
| Invoice number | BILL-40434 |
| Invoice date | 2026-06-30 |
| Due date | 2026-07-30 |
| Category | goods |
| PO reference | PO-0008 |
| Booked to supplier | S025 |
| Supplier name on invoice | Kestrel Components Limited |
| VAT number on invoice | GB123886237 |
| Bank account on invoice | 26-34-37 20583124 |
| Address on invoice | 38 Park Row, Nottingham NO16 8BG |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0008-1 | 4 | 12.48 |

Net 49.92, VAT 9.98, gross 59.90 GBP.

### Supplier records

Booked supplier S025: Kestrel Components Limited; aliases: (none); VAT GB123886237; bank 26-34-37 20583124; address 38 Park Row, Nottingham NO16 8BG; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S025: Kestrel Components Limited (similarity 100.0)
- S019: Granite Components Ltd (similarity 77.3)
- S008: Linden Components Limited (similarity 74.4)

### Purchase order

PO PO-0008 for supplier S025: ordered 2026-06-04, promised 2026-06-20, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0008-1 | 7 | 3 | 12.48 |

Goods receipts: R-0008-1 line 1 delivery D-0008-1 qty 3 on 2026-06-08

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S025:
- PO-0008: ordered 2026-06-04, open, net value 87.36, 1 lines
- PO-0011: ordered 2026-01-15, open, net value 149.00, 1 lines
- PO-0147: ordered 2026-04-11, open, net value 291.47, 2 lines

Other invoices already booked for supplier S025:
- (none)

## Case C-0113 (case 59 of 60)

Case date: 2026-08-08. System message: "Invoice cannot be matched to a PO"

### Invoice

| Field | Value |
|---|---|
| Invoice number | TAX-79666 |
| Invoice date | 2026-06-07 |
| Due date | 2026-08-06 |
| Category | utilities |
| PO reference | (none) |
| Booked to supplier | S028 |
| Supplier name on invoice | Beacon Packaging PLC |
| VAT number on invoice | GB400584664 |
| Bank account on invoice | 92-11-90 03687485 |
| Address on invoice | 50 Mill Road, Bristol BR11 3AF |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | UTIL-01 | 1 | 3003.18 |

Net 3003.18, VAT 600.64, gross 3603.82 GBP.

### Supplier records

Booked supplier S028: Beacon Packaging PLC; aliases: Beacon Packaging Ltd, Beacon Packaging; VAT GB400584664; bank 92-11-90 03687485; address 50 Mill Road, Bristol BR11 3AF; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S028: Beacon Packaging PLC (similarity 100.0)
- S091: Oakley Packaging PLC (similarity 75.0)
- S023: Beacon Coatings Ltd (similarity 71.8)

### Purchase order

The invoice has no PO reference.

All purchase orders for supplier S028:
- PO-0050: ordered 2026-05-09, open, net value 1206.05, 2 lines
- PO-0222: ordered 2026-05-12, open, net value 7752.50, 2 lines

Other invoices already booked for supplier S028:
- (none)

## Case C-0250 (case 60 of 60)

Case date: 2026-02-16. System message: "Invoice held: review required"

### Invoice

| Field | Value |
|---|---|
| Invoice number | INV-43527 |
| Invoice date | 2026-02-06 |
| Due date | 2026-03-08 |
| Category | goods |
| PO reference | PO-0250 |
| Booked to supplier | S027 |
| Supplier name on invoice | Albion Bearings Limited |
| VAT number on invoice | GB469372532 |
| Bank account on invoice | 73-00-30 85679656 |
| Address on invoice | 95 Park Row, Sheffield SH3 5BH |
| Supplier note | (none) |

| Line | SKU | Quantity | Unit price |
|---|---|---|---|
| 1 | SKU-0250-1 | 155 | 12.23 |
| 2 | SKU-0250-2 | 237 | 10.16 |

Net 4303.57, VAT 860.71, gross 5164.28 GBP.

### Supplier records

Booked supplier S027: Albion Bearings Limited; aliases: Albion Bearings Ltd, Albion Bearings; VAT GB469372532; bank 73-00-30 85679656; address 95 Park Row, Sheffield SH3 5BH; on watchlist: no.

Supplier records with a name similar to the invoice name:
- S027: Albion Bearings Limited (similarity 100.0)
- S042: Albion Coatings PLC (similarity 73.7)
- S024: Albion Fabrication Limited (similarity 73.2)

### Purchase order

PO PO-0250 for supplier S027: ordered 2026-01-09, promised 2026-02-06, status open.

| Line | SKU | Ordered | Received | PO unit price |
|---|---|---|---|---|
| 1 | SKU-0250-1 | 154 | 154 | 12.23 |
| 2 | SKU-0250-2 | 237 | 237 | 10.16 |

Goods receipts: R-0250-1 line 1 delivery D-0250-1 qty 154 on 2026-01-22; R-0250-2 line 2 delivery D-0250-1 qty 237 on 2026-01-25

Price list entries: (none)

Approved or pending change orders: (none)

All purchase orders for supplier S027:
- PO-0080: ordered 2026-03-25, open, net value 10130.16, 3 lines
- PO-0220: ordered 2026-04-14, open, net value 48.16, 1 lines
- PO-0250: ordered 2026-01-09, open, net value 4291.34, 2 lines

Other invoices already booked for supplier S027:
- (none)

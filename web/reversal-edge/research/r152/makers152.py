"""The official market makers of the Saudi main market: first day a licensed firm had to quote a share, from news reports of the exchange's approvals (Argaam, Maaal, Al Arabiya, Arab News, Al-Eqtisadiah; read as search extracts on 31 December 2026).
MS = Morgan Stanley Saudi Arabia, ML = Merrill Lynch Saudi Arabia. A share with an earlier maker keeps the first date. Makers of 2023-24 whose names were not found may be missing: 25 securities had one at the end of 2024, 9 of them are here."""
MAKERS = {
    ("2024-03-19", "ML"): "2222", ("2024-10-30", "ML"): "8313", ("2024-11-28", "ML"): "8060 4110 8200 8190",
    ("2025-03-10", "MS"): "7202 1303 7203 8010", ("2025-03-13", "MS"): "1321 2110 2230 4013 4031 4072 4142 4263 4300 8210", ("2025-03-20", "ML"): "1213 2150 4291 1214 2270 2190 4261 4004 8250 4163 4170",
    ("2025-07-01", "MS"): "1010 1060 1140 1120 1150 1180 1211 2010 2222 2290 2310 1212 2082 2382 5110 2200 2240 2320 2050 2280 4001 4190 4191 4321 7010 7020 7030 4002 4005 4165 4200 6017 8030 4170 1820 4130",
    ("2025-07-03", "MS"): "1020 1050 1080 1111 1320 1810 1833 2020 2083 2160 2281 4003 4083 4230 6004 6010 8190 4061 8230 8240", ("2025-07-15", "MS"): "1830 1831 2081 2300 3020 3092 4015 4016 4050 4071 4150 4160 4240 4290 4322 6016 6060 7200 8040 8300",
    ("2025-08-28", "ML"): "4325 2223 2084 4009 2381 4084 4210 2330 2120 4140", ("2025-09-02", "MS"): "1302 1835 2080 2140 2170 4020 4262 6050", ("2025-11-19", "ML"): "8120 6015 2380", ("2026-02-04", "ML"): "1322", ("2026-07-15", "MS"): "6090 8050 8280"}
FIRST = {}
for (d, w), s in sorted(MAKERS.items()):
    for c in s.split(): FIRST.setdefault(c, (d, w))

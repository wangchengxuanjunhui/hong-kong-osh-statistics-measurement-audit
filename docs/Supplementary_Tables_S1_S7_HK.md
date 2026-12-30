# Supplementary Tables S1-S7 (Hong Kong occupational safety and health statistics measurement audit, 2016-2025)

> Version 3, generated on 2026-12-31 from the 19 frozen stage-2 CSV panels and the stage-1 cross-edition results. All values are as published in the frozen source documents. All 70 source files with SHA-256 checksums and source URLs or derivation notes are listed in Table S1b and in the stage-1 source manifest.

## Table S1. Panel inventory, row counts, and field dictionary
| Panel | File | Content | Rows | Fields | Coverage | Source |
|---|---|---|---|---|---|---|
| 1 | hk_industrial_annual_2016_2025.csv | Industrial accidents, deaths, employment, accident rate and fatality rate, 2016-2025 | 10 | year, accidents, fatalities, employment, accident_rate_per_1000, fatality_rate_per_1000, source_page | 2016-2025 | annual_2025 p39 |
| 2 | hk_industrial_by_industry_2024_2025.csv | Industrial accidents and deaths by industry and manufacturing subsector, 2024-2025 | 13 | industry, accidents_2024, fatalities_2024, accidents_2025, fatalities_2025, source_page | 2024-2025 | annual_2025 p38-39 |
| 3 | hk_industrial_by_accident_type_2024_2025.csv | Industrial accidents and deaths by 23 accident types, 2024-2025 | 24 | accident_type, accidents_2024, fatalities_2024, accidents_2025, fatalities_2025, source_page | 2024-2025 | annual_2025 p40-41 |
| 4 | hk_industrial_construction_2016_2025.csv | Construction industrial accidents, deaths, manual-worker employment and rates, 2016-2025 | 10 | year, accidents, fatalities, employment_manual_workers, accident_rate_per_1000, fatality_rate_per_1000, source_page | 2016-2025 | annual_2025 p35 |
| 5 | hk_industrial_food_beverage_2016_2025.csv | Food and beverage services industrial accidents, deaths, employment and rates, 2016-2025 | 10 | year, accidents, fatalities, employment, accident_rate_per_1000, fatality_rate_per_1000, source_page | 2016-2025 | annual_2025 p36 |
| 6 | hk_industrial_manufacturing_2016_2025.csv | Manufacturing industrial accidents, deaths, employment and rates, 2016-2025 | 10 | year, accidents, fatalities, employment, accident_rate_per_1000, fatality_rate_per_1000, source_page | 2016-2025 | annual_2025 p37 |
| 7 | hk_industrial_major_industries_2016_2025.csv | Construction, food and beverage services, and manufacturing industrial accident counts and rates, 2016-2025 | 30 | year, industry, accidents, accident_rate_per_1000, source_page | 2016-2025 | annual_2025 p38 |
| 8 | hk_occupational_injuries_annual_2016_2025.csv | Occupational injuries and published injury rate, 2016-2025 | 10 | year, occupational_injuries, injury_rate_per_1000, source_page | 2016-2025 | annual_2025 p40 |
| 9 | hk_occupational_fatalities_2016_2025.csv | Occupational injury deaths, 2016-2025 | 10 | year, occupational_fatalities, source | 2016-2025 | bulletin_26 |
| 10 | hk_occupational_injuries_by_industry_2024_2025.csv | Occupational injuries and deaths by 14 industry sections, 2024-2025 | 15 | industry_section, injuries_2024, fatalities_2024, injuries_2025, fatalities_2025, source_page | 2024-2025 | annual_2025 p15-16 |
| 11 | hk_occupational_injuries_by_accident_type_2024_2025.csv | Occupational injuries and deaths by 23 accident types, 2024-2025 | 24 | accident_type, injuries_2024, fatalities_2024, injuries_2025, fatalities_2025, source_page | 2024-2025 | annual_2025 p17-18 |
| 12 | hk_occupational_diseases_by_type_2016_2025.csv | Occupational disease confirmed cases by 22 disease types and total, 2016-2025 | 230 | disease, year, confirmed_cases, gas_poisoning_incidents, source_page | 2016-2025 | annual_2025 p42 |
| 13 | hk_occupational_diseases_by_industry_2024_2025.csv | Occupational disease cases by 14 industry sections and five disease codes, 2024-2025 | 15 | industry_section, code3_2024, code8_2024, code14_2024, code16_2024, code40_2024, total_2024, code3_2025, code8_2025, code14_2025, code16_2025, code40_2025, total_2025, source_page | 2024-2025 | annual_2025 p33 |
| 14 | hk_occupational_diseases_2025_detail.csv | Occupational disease confirmed cases and gas poisoning incidents, 2024-2025 | 11 | disease, cases_2024, incidents_2024, cases_2025, incidents_2025, source_page | 2024-2025 | annual_2025 p34 |
| 15 | hk_work_fatalities_2016_2025.csv | Work fatalities and published work fatality rate, 2016-2025 | 10 | year, work_fatalities, fatality_rate_per_1000, source_page | 2016-2025 | annual_2025 p41 |
| 16 | hk_censtatd_employment_quarterly_2016_2025.csv | C&SD persons engaged by quarter and annual average, 2016-2025 | 40 | year, quarter, source_file, private, civil_service, total, annual_average | 2016-2025 | C&SD quarterly reports |
| 17 | hk_rate_recheck_2016_2025.csv | Rate recomputation cells for industrial, industry-specific, work-fatality and occupational injury rates | 110 | year, metric, numerator, denominator_source, denominator, published_rate, recomputed_rate, match | 2016-2025 | derived |
| 18 | hk_disease_exclusion_reconciliation_2016_2025.csv | Occupational disease total, five excluded categories, residual and industry table total, 2016-2025 | 10 | year, total_disease_cases, excluded_five_cases, residual_total_minus_excluded, industry_table_total, match | 2016-2025 | annual_2025 p33-34, p42 |
| 19 | hk_external_benchmark_2025.csv | External benchmark values from Hong Kong, Singapore and Korea, 2025 | 9 | economy, indicator, value, unit, year, source, scope_note | 2025 | LD 2025; MOM 2025; MOEL 2025 |

Note: C&SD = Census and Statistics Department; LD = Labour Department; MOM = Ministry of Manpower, Singapore; MOEL = Ministry of Employment and Labor, Republic of Korea. The stage-1 manifest lists 70 frozen source files (11 annual reports 2015-2025, 11 bulletins, the 2026 first-half summary, 3 web archive pages, 41 quarterly employment PDFs, the Shafique and Rafiq 2019 full text, and 2 derived JSON files); Table S1b reproduces all 70 entries.

### Table S1b. Frozen source manifest (70 files): file, bytes, SHA-256, source URL or derivation note
| # | File | Bytes | SHA-256 | URL or derivation note |
|---|---|---|---|---|
| 1 | annual_2025 | 2265104 | 8ebfef1be2c4fd587b4c6e85241a73ba9a544f0656f627e8acbda367487178fc | https://www.labour.gov.hk/common/osh/pdf/OSH_Statistics_2025_en.pdf |
| 2 | annual_2024 | 2037736 | b897714bebf1c441bace4231dc355fbe000ecd0f2a580494384004f6eb64a1b2 | https://www.labour.gov.hk/common/osh/pdf/OSH_Statistics_2024_en.pdf |
| 3 | annual_2023 | 1990121 | 7ab04e0df5a649441974e1d8789d22287c6d33a6046e831ee8c00ca6a1737df4 | https://www.labour.gov.hk/common/osh/pdf/OSH_Statistics_2023_en.pdf |
| 4 | annual_2022 | 2106698 | 21bdd7f98105c521c5fd01b909f4cf5dce5b5aa1e4613f0dec0171069496322a | https://www.labour.gov.hk/common/osh/pdf/OSH_Statistics_2022_en.pdf |
| 5 | annual_2021 | 2026158 | 1b4218fe504f212620ff2a8a01ae4619e4c0933e2433cbe7fe556a17c55f9fbd | https://www.labour.gov.hk/common/osh/pdf/OSH_Statistics_2021_en.pdf |
| 6 | annual_2020 | 1296648 | 6c9f9ed96f95230ce18914013b644375646709f95688493da592c5a9cba6234b | https://www.labour.gov.hk/common/osh/pdf/archive/statistics/OSH_Statistics_2020_en.pdf |
| 7 | annual_2019 | 1095569 | 074de1940859bfa3b20485c9c84ece0eed2acc470c7a259e8b50b71e0945a36c | https://www.labour.gov.hk/eng/osh/pdf/archive/statistics/OSH_Statistics_2019_eng.pdf |
| 8 | annual_2018 | 1178983 | e8fd9cebcf69e1e727428bb23b5ae93a5881a85026430bbc500527f535c145af | https://www.labour.gov.hk/eng/osh/pdf/archive/statistics/OSH_Statistics_2018_eng.pdf |
| 9 | annual_2017 | 1645189 | bf727536706aaa26881f34c7343561a70e8a0a9e0ff017d6888b2bd7a85f9d0e | https://www.labour.gov.hk/eng/osh/pdf/archive/statistics/OSH_Statistics_2017_eng.pdf |
| 10 | annual_2016 | 1370035 | 4d77250e91f8e2d695bda1faa0f2b52857fb4a9d15634d4c08ecb9785e9134c0 | https://www.labour.gov.hk/eng/osh/pdf/OSH_Statistics_2016_EN.pdf |
| 11 | annual_2015 | 1035887 | fb9b739810d1051efdcd9c4d453634f4c088c05d5901fba2d031d0c1a164bfbd | https://www.labour.gov.hk/eng/osh/pdf/OSH_Statistics_2015_EN.pdf |
| 12 | bulletin_26 | 460929 | eb8c8619e698b07c3a26e7a7dd69e547b2d1cdb109e45c780b3cd96f394de445 | https://www.labour.gov.hk/common/osh/pdf/Bulletin2025_issue26_en.pdf |
| 13 | bulletin_25 | 478674 | 80873ec78171db6b5f9d56824a4bd6efcb1862b636e2a856132369d946107404 | https://www.labour.gov.hk/common/osh/pdf/Bulletin2024_issue25_en.pdf |
| 14 | bulletin_24 | 535957 | 0bf83726e97a0abc04295e9652c3cdf3993f71883c89b1e3914fc197784ac49d | https://www.labour.gov.hk/common/osh/pdf/Bulletin2023_issue24_en.pdf |
| 15 | bulletin_23 | 424034 | 1126aab329697c7d63e544389623844a510263771b1acc885dd3329b77166b7d | https://www.labour.gov.hk/common/osh/pdf/Bulletin2022_issue23_en.pdf |
| 16 | bulletin_22 | 421094 | 5640b751db9ea58a7b624ad2e8f413faffaa82a9b53cff252f2a68d0d4b45674 | https://www.labour.gov.hk/common/osh/pdf/Bulletin2021_issue22_en.pdf |
| 17 | bulletin_21 | 418298 | a767b91afd0d45f92e193399d78fd6e0846ae4065bfb8c956d8c8a20af3a2aa6 | https://www.labour.gov.hk/common/osh/pdf/Bulletin2020_issue21_en.pdf |
| 18 | bulletin_20 | 245381 | 3e3ed6da71e510adf494ed08ad1cd81020ef1d9c31c8652d46f9076202c3bd94 | https://www.labour.gov.hk/eng/osh/pdf/Bulletin2019_issue20_eng.pdf |
| 19 | bulletin_19 | 428653 | d5d6b894024aa7edccfe276c7d38bf563192011ba01a5431772ba595070d097c | https://www.labour.gov.hk/eng/osh/pdf/Bulletin2018_issue19_eng.pdf |
| 20 | bulletin_18 | 318701 | d03c68a649caab8e359eb2e67e7bc1664356479eb07e90079f899b009a71616e | https://www.labour.gov.hk/eng/osh/pdf/Bulletin2017_issue18_eng.pdf |
| 21 | bulletin_17 | 200710 | 9704c0effe3ef25d6ebbc82ae2dbd67895b2542c4441a7092c40dc44d5294683 | https://www.labour.gov.hk/eng/osh/pdf/Bulletin2016.pdf |
| 22 | bulletin_16 | 194508 | 202393ce040912ec41acd66d38681451bf9c7b755347fd1342b0631b6305e4af | https://www.labour.gov.hk/eng/osh/pdf/Bulletin2015.pdf |
| 23 | summary_osh_h1_2026 | 325197 | f02844c8c110563d500871463dea91a741f657b25701cb83cf66666b3a32e8d4 | https://www.labour.gov.hk/common/osh/pdf/summary_OSH_Statistics_en.pdf |
| 24 | hk_osh_stats_archive.html | 7379 | 72b8c2fc981d91efa18cde40df579499d58a977bbcebac0e8abb5bd95669cf69 | cached |
| 25 | hk_osh_bulletin_list.html | 7528 | 2b944b0c0dc35d1d2de9cb5bf87dea40a21b17f04101e143cbda5c774f34613a | cached |
| 26 | hk_osh_stats_page.html | 5716 | ca0f5ce7ddf84d558ad1686fa06035620cb4efc4e2baa25b4313bd806f9e3375 | cached |
| 27 | B10500032015QQ04B0100.pdf | 3968031 | eb8134262d1208d86c0d9e2a8b45bacd44ef91035fd441fb1cc06f39183c3c0b | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 28 | B10500032016QQ01B0100.pdf | 2978304 | f5f37147e2028387af1de808214b96279b8d4cc9f5746523738cb0f33ec01eb8 | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 29 | B10500032016QQ02B0100.pdf | 4002709 | 55da7e84a4b01a0f584ccaac4cab8332800caa34f81c6ce191ff64360b1ff751 | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 30 | B10500032016QQ03B0100.pdf | 4112534 | 1ebd33c427816f9e9e20abbc98b06644527d64b6108363073cdb6de94c805354 | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 31 | B10500032016QQ04B0100.pdf | 3579522 | 6675c89dec46586ff2afb7e7525db864c5170fd1c5a0fcbd2dcae97933a6b38e | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 32 | B10500032017QQ01B0100.pdf | 3588330 | bc9ec6812ac70a009a24640398fcea6723f6324feb7b8eabcb2160fe77b5cb8d | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 33 | B10500032017QQ02B0100.pdf | 3588123 | 977966ceb3829303516e2d9d3bc5b57b6aebad1b37decb677a98485e0b717957 | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 34 | B10500032017QQ03B0100.pdf | 3586646 | d13406767f5eda41f965e9750ac1dea5d26d04aeb1ed8ded8f6382d02d5dd01b | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 35 | B10500032017QQ04B0100.pdf | 3588437 | 05d5d0a4b5cd8948475d063ab180b702689c96fcd323297b9e9e4356fab8d1b6 | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 36 | B10500032018QQ01B0100.pdf | 3592231 | 5ba858f2055cd261d0ed1db4da42b0a07cefbcee3980b9350f2a79091ae283cc | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 37 | B10500032018QQ02B0100.pdf | 3592695 | 300ebd78866b0bb59c88a1312f8bf22c1b4f1fdc41c33a323702085ce102d313 | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 38 | B10500032018QQ03B0100.pdf | 3591365 | 55a1bc0b594a9909cc55a21dce36a2fba0db4ceae5289490a5b9065c26c361a8 | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 39 | B10500032018QQ04B0100.pdf | 3592901 | 621c49c985e7922663668d7ab081dba6a316ff4bd12b0ab2aebd685e1af1615d | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 40 | B10500032019QQ01B0100.pdf | 3591574 | 853d46350e8ba1a03afcfed69f8ff377f3f62aca4432b32db2a3669b071def87 | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 41 | B10500032019QQ02B0100.pdf | 3591608 | e72afcd1982b5782ff64c0e5cf52c1e98fd407a26c19e88a20a75f04e2fbb80e | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 42 | B10500032019QQ03B0100.pdf | 3591392 | 7446a12dcb0a4fa01a20a0649999379e3781b889203d786fe787f8d6f0e831a8 | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 43 | B10500032019QQ04B0100.pdf | 3595308 | b75c793273a4a2591e3eef10495e8c1e98edcf7de182d8206e26d12b73be1769 | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 44 | B10500032020QQ01B0100.pdf | 3561463 | 6de5269511210a18a63aabe648b66f0b998f5e4ef3c134182d0442a0ca40be76 | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 45 | B10500032020QQ02B0100.pdf | 3559739 | 0b6645da98ecf89db204dabe312b3f941356634d8e4b347fcac67857a38d4ed7 | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 46 | B10500032020QQ03B0100.pdf | 3542590 | ebfc831c9957c83cd0d9784c5544dd87026af38a7e8052a6502212a8bfb7abc8 | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 47 | B10500032020QQ04B0100.pdf | 3984059 | 79a1b8adc1eb20e2ba6f44c77fd4d2df9d0d8b63e6d55999663aabe71a89bc92 | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 48 | B10500032021QQ01B0100.pdf | 3942499 | 0d336721d71ea67b8ee70c504d51c0e0ee2f72ab726f44cd3224b358d4d5397f | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 49 | B10500032021QQ02B0100.pdf | 3940350 | 8832ecfb748177280b83104eb4e755ac97d9f1be2d38fbabc31d034e783a1c8e | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 50 | B10500032021QQ03B0100.pdf | 4960047 | f2dcfbfd72d07bde0f35a2b105264adafd5aa5cfb6f6a8f923845d14e8d9fcf3 | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 51 | B10500032021QQ04B0100.pdf | 4953936 | a369cba218b223d833d3f890a3b14e980f2278b6e08d9230e33a5254de3f8db0 | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 52 | B10500032022QQ01B0100.pdf | 5733172 | 99a691ffcf814aef38abfa8d81aaf74ba096341d841992d570d49703c1e5261f | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 53 | B10500032022QQ02B0100.pdf | 5306988 | 2d7ce571695d57a64c3abc4d75b9e2e5d81ab3974e1a85e5aa8d223789be0660 | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 54 | B10500032022QQ03B0100.pdf | 5304282 | 91e1193d3d1b1bc477f7d52f587159834ddc4bb8791a6eda83c1e7bd5a8d8770 | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 55 | B10500032022QQ04B0100.pdf | 5306862 | f6c971e8e32bf8bae2c3048aafe92f7763723e5bc37358d2d2c4b2dd284abb1d | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 56 | B10500032023QQ01.pdf | 2360567 | 7b98b2042a3edc4855751ea3c5d8a8ff1511c5b7b3a979c8ccf174844112d123 | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 57 | B10500032023QQ02.pdf | 2367980 | be93fa25be6cfaeb6c4fa177b36590ce0e2c988190fb136b6e8c93b546aba56b | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 58 | B10500032023QQ03.pdf | 2365408 | b764063e790e251a22e1e09a367f52bee759ac191a9db3d9dd390f872200a01b | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 59 | B10500032023QQ04.pdf | 2363499 | 7b95934b19d93c6be1e10c53e409083aac42b1e15b87885dd2d169900285b82f | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 60 | B10500032024QQ01.pdf | 2363327 | b9f875a7a2c3f5490dbb3620e2b9bd42e257f86e57e481c9c31181aa9858d77d | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 61 | B10500032024QQ02.pdf | 2364397 | 8f15575aa3d56833172179f8f9a405f117dc5d0a377fb7f09ca8b4028e8f4061 | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 62 | B10500032024QQ03.pdf | 2361772 | f0481505826ee7520984e2234088f13e6eb3e7ed019bd98c998615bb82e2343d | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 63 | B10500032024QQ04.pdf | 2360564 | 344c633eafb588a966b4e49c8714a302b2b881587a79bdc176b08b93f1ef4671 | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 64 | B10500032025QQ01.pdf | 2368095 | 34bc2535a860c5dcf194b4322f1af0c56e7adc1729dadc4d056877a7fe6a9e82 | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 65 | B10500032025QQ02.pdf | 2363772 | cf767b671770d777900e0c8f9155048f29e895d03cf2fb98256d0da63384e92b | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 66 | B10500032025QQ03.pdf | 2407708 | 095381be38b0212b6324520f81ee5dd7f131eeb56e3422ffbbd313e92f2d71ee | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 67 | B10500032025QQ04.pdf | 2411273 | 31539f4570bf75529796141eaf3667eb7120440335cb255e216224d193a9439b | C&SD Quarterly Report of Employment and Vacancies Statistics (archived/current PDF) |
| 68 | Shafique_Rafiq_2019_applsci.pdf | 1575221 | e79fdae859207f3e544b1fb765186ad734b91854f61ece789142c5afdc8b430d | https://www.mdpi.com/2076-3417/9/10/2069/pdf?version=1558341116 |
| 69 | censtatd_quarterly_totals.json | 4883 | 4e9f73c7efcf71f7c8374c221951be88ff4a021e133eb0fbbccdbb00d1bbb260 | derived from C&SD quarterly reports |
| 70 | censtatd_annual_average.json | 1358 | 0fc5438ab3383247adc640b2da20bae7a28f86831434c8d26127ed09b322c1b9 | derived from C&SD quarterly reports |

Note: 68 source documents plus two derived JSON files (censtatd_quarterly_totals.json and censtatd_annual_average.json, derived from the 41 quarterly C&SD reports) make 70 files. The two derived JSON entries carry a derivation note rather than a URL.

## Table S2. Industrial accidents by accident type and manufacturing subsector, 2024-2025
### S2a. Accident types
| Accident type | Accidents 2024 | Deaths 2024 | Accidents 2025 | Deaths 2025 |
|---|---|---|---|---|
| Trapped in or between objects | 222 | 5 | 202 | 3 |
| Injured whilst lifting or carrying | 1246 | 0 | 1034 | 0 |
| Slip, trip or fall on same level | 2048 | 0 | 1786 | 0 |
| Fall of person from height | 276 | 5 | 278 | 6 |
| Striking against fixed or stationary object | 659 | 0 | 532 | 0 |
| Striking against or struck by moving object | 660 | 5 | 581 | 2 |
| Stepping on object | 56 | 0 | 43 | 0 |
| Exposure to or contact with harmful substance | 71 | 2 | 61 | 0 |
| Contact with electricity or electric discharge | 13 | 0 | 5 | 0 |
| Trapped by collapsing or overturning object | 14 | 0 | 21 | 1 |
| Struck by falling object | 139 | 3 | 136 | 3 |
| Struck by moving vehicle | 43 | 1 | 49 | 0 |
| Contact with moving machinery or object being machined | 355 | 0 | 329 | 1 |
| Drowning | 1 | 1 | 1 | 1 |
| Exposure to fire | 11 | 0 | 4 | 0 |
| Exposure to explosion | 6 | 0 | 1 | 0 |
| Injured by hand tool | 659 | 0 | 583 | 0 |
| Injured by fall of ground | 0 | 0 | 0 | 0 |
| Asphyxiation | 0 | 0 | 4 | 4 |
| Contact with hot surface or substance | 773 | 0 | 777 | 0 |
| Injured by animal | 22 | 0 | 9 | 0 |
| Injured in workplace violence | 0 | 0 | 0 | 0 |
| Others | 97 | 0 | 50 | 1 |
| TOTAL | 7371 | 22 | 6486 | 22 |

### S2b. Manufacturing subsectors
| Manufacturing subsector | Accidents 2024 | Deaths 2024 | Accidents 2025 | Deaths 2025 |
|---|---|---|---|---|
| Textiles | 6 | 0 | 2 | 0 |
| Wearing apparel | 4 | 0 | 1 | 0 |
| Electronics | 8 | 0 | 3 | 0 |
| Fabricated metal products | 17 | 0 | 26 | 0 |
| Rubber and plastics products | 4 | 0 | 3 | 0 |
| Shipbuilding and shiprepairing | 9 | 0 | 17 | 0 |
| Printing and reproduction of recorded media | 21 | 0 | 24 | 0 |
| Other Manufacturing Industries | 674 | 1 | 610 | 0 |

## Table S3. Occupational injuries by industry section and accident type, 2024-2025
### S3a. Industry sections
| Industry section | Injuries 2024 | Deaths 2024 | Injuries 2025 | Deaths 2025 |
|---|---|---|---|---|
| Agriculture, forestry and fishing | 27 | 0 | 18 | 0 |
| Mining and quarrying | 0 | 0 | 0 | 0 |
| Manufacturing | 988 | 7 | 955 | 12 |
| Electricity, gas and waste management | 116 | 1 | 119 | 2 |
| Construction | 3215 | 51 | 2699 | 51 |
| Import/export, wholesale and retail trades | 2129 | 22 | 1949 | 19 |
| Transportation, storage, postal and courier services | 3036 | 38 | 2702 | 35 |
| Accommodation and food services | 4484 | 18 | 4093 | 17 |
| Information and communications | 200 | 1 | 168 | 3 |
| Financing and insurance | 270 | 3 | 227 | 1 |
| Real estate | 2417 | 27 | 2521 | 30 |
| Professional and business services | 4087 | 44 | 3995 | 47 |
| Public administration, and social and personal services | 7441 | 15 | 6718 | 31 |
| Other industries | 202 | 5 | 201 | 25 |
| TOTAL | 28612 | 232 | 26365 | 273 |

### S3b. Accident types
| Accident type | Injuries 2024 | Deaths 2024 | Injuries 2025 | Deaths 2025 |
|---|---|---|---|---|
| Trapped in or between objects | 818 | 5 | 789 | 4 |
| Injured whilst lifting or carrying | 4942 | 0 | 4228 | 0 |
| Slip, trip or fall on same level | 9962 | 0 | 9406 | 2 |
| Fall of person from height | 794 | 9 | 731 | 8 |
| Striking against fixed or stationary object | 1917 | 0 | 1719 | 0 |
| Striking against or struck by moving object | 2327 | 6 | 1981 | 5 |
| Stepping on object | 193 | 0 | 159 | 0 |
| Exposure to or contact with harmful substance | 223 | 2 | 212 | 0 |
| Contact with electricity or electric discharge | 31 | 0 | 17 | 1 |
| Trapped by collapsing or overturning object | 35 | 0 | 30 | 1 |
| Struck by falling object | 433 | 4 | 392 | 3 |
| Struck by moving vehicle | 1286 | 13 | 1194 | 14 |
| Contact with moving machinery or object being machined | 469 | 0 | 434 | 1 |
| Drowning | 2 | 2 | 1 | 1 |
| Exposure to fire | 19 | 0 | 16 | 0 |
| Exposure to explosion | 11 | 0 | 7 | 0 |
| Injured by hand tool | 1262 | 0 | 1076 | 1 |
| Injured by fall of ground | 1 | 0 | 0 | 0 |
| Asphyxiation | 0 | 0 | 4 | 4 |
| Contact with hot surface or substance | 1156 | 0 | 1109 | 0 |
| Injured by animal | 378 | 0 | 401 | 0 |
| Injured in workplace violence | 865 | 1 | 783 | 0 |
| Others | 1488 | 190 | 1676 | 228 |
| TOTAL | 28612 | 232 | 26365 | 273 |

## Table S4. Occupational disease confirmed cases by disease type, 2016-2025
| Disease | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|---|---|---|
| Compressed Air Illness | 0 | 1 | 1 | 1 | 0 | 1 | 1 | 2 | 1 | 4 |
| Tenosynovitis of the Hand or Forearm | 63 | 39 | 39 | 35 | 17 | 28 | 21 | 14 | 18 | 13 |
| Carpal Tunnel Syndrome | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Beat Knee | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| Tuberculosis | 6 | 9 | 4 | 5 | 3 | 11 | 2 | 6 | 3 | 4 |
| Streptococcus suis Infection | 1 | 1 | 2 | 0 | 0 | 0 | 0 | 2 | 0 | 1 |
| Cadmium Poisoning | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Occupational Dermatitis | 11 | 3 | 3 | 5 | 2 | 1 | 1 | 0 | 1 | 1 |
| Poisoning by Halogen Derivatives of Hydrocarbons of the Aliphatic Series | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Inflammation or Ulceration of the Mucous Membrane of the Upper Respiratory Passages or Mouth produced by Dust, Liquid or Vapour | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Brucellosis | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Phosphorous Poisoning | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Leptospirosis | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Avian chlamydiosis | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Occupational Asthma | 0 | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| Silicosis | 43 | 54 | 59 | 52 | 88 | 67 | 79 | 78 | 79 | 89 |
| Asbestosis | 4 | 2 | 2 | 7 | 12 | 7 | 3 | 3 | 3 | 9 |
| Mesothelioma | 7 | 16 | 10 | 10 | 12 | 20 | 21 | 17 | 8 | 22 |
| Occupational Deafness | 184 | 177 | 275 | 308 | 78 | 394 | 330 | 238 | 160 | 186 |
| Legionnaires' Disease | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| Gas Poisoning | 14 | 1 | 4 | 17 | 3 | 5 | 6 | 23 | 16 | 3 |
| Mercury Poisoning | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Total | 334 | 304 | 400 | 442 | 216 | 534 | 464 | 383 | 289 | 332 |

Note: The table lists the 22 disease categories published in the 2025 annual report (page 42) plus the total row. Gas poisoning incidents (separate from cases) are 10 in 2024 and 2 in 2025.

## Table S5. Occupational disease industry table and 2025 disease detail
### S5a. Industry table, five disease codes, 2024 and 2025
| Industry section | Code 3 2024 | Code 8 2024 | Code 14 2024 | Code 16 2024 | Code 40 2024 | Total 2024 | Code 3 2025 | Code 8 2025 | Code 14 2025 | Code 16 2025 | Code 40 2025 | Total 2025 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Agriculture, forestry and fishing | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Mining and quarrying | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Manufacturing | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Electricity, gas and waste management | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Construction | 0 | 1 | 0 | 0 | 0 | 1 | 1 | 1 | 0 | 0 | 0 | 2 |
| Import/export, wholesale and retail trades | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 1 |
| Transportation, storage, postal and courier services | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| Accommodation and food services | 0 | 3 | 0 | 0 | 0 | 3 | 0 | 6 | 0 | 1 | 0 | 7 |
| Information and communications | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| Financing and insurance | 0 | 2 | 0 | 0 | 0 | 2 | 0 | 1 | 0 | 0 | 0 | 1 |
| Real estate | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Professional and business services | 0 | 2 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| Public administration, and social and personal services | 1 | 7 | 3 | 0 | 1 | 12 | 3 | 4 | 4 | 0 | 1 | 12 |
| Other industries | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Total | 1 | 18 | 3 | 0 | 1 | 23 | 4 | 13 | 4 | 1 | 1 | 23 |

Note: Codes 3, 8, 14, 16, and 40 correspond to compressed air illness, tenosynovitis of the hand or forearm, tuberculosis, Streptococcus suis (S. suis) infection, and occupational dermatitis in the 2025 edition. The excluded categories are occupational deafness, silicosis, mesothelioma, asbestosis, and gas poisoning.

### S5b. 2025 disease detail
| Disease | Cases 2024 | Incidents 2024 | Cases 2025 | Incidents 2025 |
|---|---|---|---|---|
| Occupational Deafness | 160 | 0 | 186 | 0 |
| Silicosis | 79 | 0 | 89 | 0 |
| Tenosynovitis of the Hand or Forearm | 18 | 0 | 13 | 0 |
| Mesothelioma | 8 | 0 | 22 | 0 |
| Tuberculosis | 3 | 0 | 4 | 0 |
| Asbestosis | 3 | 0 | 9 | 0 |
| Streptococcus suis Infection | 0 | 0 | 1 | 0 |
| Compressed Air Illness | 1 | 0 | 4 | 0 |
| Occupational Dermatitis | 1 | 0 | 1 | 0 |
| Gas Poisoning | 16 | 10 | 3 | 2 |
| Total | 289 | 0 | 332 | 0 |

## Table S6. External benchmarks and data-access probes, 2025
| Economy | Indicator | Value | Unit | Year | Scope | Source |
|---|---|---|---|---|---|---|
| Hong Kong | work_fatality_rate | 0.011 | per 1000 employees | 2025 | FIUO industrial undertakings plus OSHO workplaces | LD 2025 annual report p41 (p42 PDF) |
| Hong Kong | work_fatality_rate_per_100000 | 1.1 | per 100000 employees | 2025 | FIUO plus OSHO workplaces | LD 2025 annual report p41 converted x100 |
| Hong Kong | industrial_fatality_rate_per_100000 | 3.8 | per 100000 industrial workers | 2025 | FIUO industrial undertakings only | LD 2025 annual report p39 converted x100 |
| Hong Kong | occupational_injury_rate_per_100000 | 910.0 | per 100000 employees | 2025 | ECO reported injuries over 3 days, all workplaces | LD 2025 annual report p40 converted x100 |
| Singapore | fatal_injury_rate_per_100000 | 0.96 | per 100000 workers | 2025 | WSH report fatal injuries, all workplaces | MOM WSH National Statistics 2025 via frozen stage1_sg_audit_quantities.json |
| Singapore | major_injury_rate_per_100000 | 15.7 | per 100000 workers | 2025 | WSH report major injuries, excluding platform workers | MOM WSH National Statistics 2025 via frozen stage1_sg_audit_quantities.json |
| Singapore | minor_injury_rate_new_per_100000 | 592.0 | per 100000 workers | 2025 | post-2021 WICA new definition | MOM WSH National Statistics 2025 via frozen stage1_sg_audit_quantities.json |
| Korea | accident_death_rate_per_100000 | 3.83 | per 100000 insured workers | 2025 | establishment accident deaths, insured workers, excludes commuting and disease deaths | 2025 industrial accident summary via frozen stage1_kr_annual2025.json (0.383 per 10000) |
| Korea | all_death_rate_per_100000 | 9.9 | per 100000 insured workers | 2025 | all accident and disease deaths, insured workers | 2025 industrial accident summary via frozen stage1_kr_annual2025.json (0.99 per 10000) |

Probe records (2026-12-31): Eurostat ESAW hsw_n2_01 with geo=HK and time=2023 returned HTTP 200 with an empty value object and geo dimension size 0; the same query with geo=BE returned HTTP 200 and 18,359 bytes. Eurostat ESAW is a European statistical collection that does not cover Hong Kong; one ILOSTAT SDMX indicator query for HKG timed out after 25 seconds and one fallback rplumber endpoint attempt returned HTTP 400; no further retries were made, so no usable series was returned. Neither absence is a quality judgement. Direct frozen documents: Singapore 2025 report https://www.mom.gov.sg/-/media/mom/documents/safety-health/reports-stats/wsh-national-statistics/wsh-national-stats-2025.pdf; Korea 2025 summary https://www.index.go.kr/unity/potal/FileDown.do?seq=17182&id=1514&div=1. Conversions: per 1,000 x 100 = per 100,000 (Hong Kong work fatality 0.011 x 100 = 1.1; industrial fatality 0.038 x 100 = 3.8; occupational injury rate 9.1 x 100 = 910); Korea per 10,000 x 10 = per 100,000 (0.383 -> 3.83; 0.99 -> 9.9).

## Table S7. Cross-edition consistency checks
### S7a. Adjacent annual editions, 2015-2025
| Editions | Overlapping years | Differences | Status |
|---|---|---|---|
| 2015-2016 | 7 | 0 | none |
| 2016-2017 | 8 | 0 | none |
| 2017-2018 | 9 | 0 | none |
| 2018-2019 | 9 | 0 | none |
| 2019-2020 | 9 | 0 | none |
| 2020-2021 | 9 | 0 | none |
| 2021-2022 | 9 | 0 | none |
| 2022-2023 | 9 | 0 | none |
| 2023-2024 | 9 | 0 | none |
| 2024-2025 | 9 | 0 | none |

Across the 10 adjacent pairs, 87 overlapping years and 241 metric-year cells observed in at least two editions showed no differences (stage-1 data check). Stage-2 comparison of the 2024 and 2025 editions found identical 2024 columns in six detailed tables.

### S7b. Metric-level mismatch counts across editions
| Metric | Edition-year observations | Mismatch years |
|---|---|---|
| diseases.Asbestosis | 20 | 0 |
| diseases.Gas Poisoning | 20 | 0 |
| diseases.Mesothelioma | 20 | 0 |
| diseases.Occupational Deafness | 20 | 0 |
| diseases.Silicosis | 20 | 0 |
| diseases.total | 20 | 0 |
| fatalities.fatality_rate | 11 | 0 |
| fatalities.work_fatalities | 11 | 0 |
| industrial.acc_rate | 17 | 0 |
| industrial.accidents | 17 | 0 |
| industrial.employment | 17 | 0 |
| industrial.fat_rate | 17 | 0 |
| industrial.fatalities | 17 | 0 |
| injuries.injuries | 20 | 0 |
| injuries.injury_rate | 20 | 0 |

### S7c. 2024-2025 edition detailed table comparison
| Table | Compared cells | Result | Differences |
|---|---|---|---|
| Industrial accidents by industry | 13 data rows (total plus 12 subsector rows) | 13 rows identical | 0 differences |
| Industrial accidents by accident type | 24 rows (23 types plus total) | 24 rows identical | 0 differences |
| Occupational injuries by industry section | 15 rows (14 sections plus total) | 15 rows identical | 0 differences |
| Occupational injuries by accident type | 24 rows (23 types plus total) | 24 rows identical | 0 differences |
| Occupational diseases by industry | 15 rows x 12 value columns (codes 3, 8, 14, 16, 40 plus total for 2024 and for 2025) | 15 rows x 12 value columns identical | 0 differences |
| Occupational diseases by type | 23 rows (22 diseases plus total) | 23 rows identical | 0 differences |

Note: The 2025 annual report records 2025 accident figures as at 31 March 2026 and 2024 figures as at 28 March 2025. Later editions may revise the 2025 values; the comparison covers the editions available on 2026-12-31.


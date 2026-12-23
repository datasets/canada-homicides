Police in Canada recorded 672 homicides in 2025, or 1.6 for every 100,000 people. That is about half the 1975 peak of 3.0. This dataset gives the number and the rate for Canada and every province and territory, each year since 1961. It also covers city areas (25 from 1981, 42 now) and the method used from 1974.

Updated annually, after Statistics Canada publishes the new year in July (see Upkeep). The 2025 figures came out on 22 July 2026.

## What stands out

- **2025 had the biggest fall since 1986.** There were 125 fewer homicides than in 2024, and the rate dropped 16% to its lowest since 2014. It had peaked at 2.3 in 2022.
- **More than half of that fall was in the Toronto area.** Homicides there more than halved, from 133 to 64. Its rate, 0.9, is the lowest since the city figures begin in 1981.
- **Saskatchewan and Manitoba have the highest rates of any province.** One or the other has been top every year since 2000. From 2021 to 2025 both averaged more than 5 per 100,000 (the simple average of the yearly rates), against 2.0 for Canada.
- **Quebec went from above the national rate to well below it.** Its rate was 3.6 in 1975 and 1.0 in 2025, the lowest of any province that year.
- **One homicide in three in 2025 was a shooting.** In 1974 it was nearly half. Shootings fell from 287 in 2024 to 221 in 2025, and stabbings from 250 to 205.

## Data

- `data/homicides.csv`: one row per year and region, with the number of homicides and the rate per 100,000 people.
- `data/by-city.csv`: the same for metropolitan areas, meaning a city and its surrounding towns, plus a row for the rest of Canada.
- `data/by-method.csv`: the number by method for Canada as a whole.

To compare Canada with other countries, see [homicide rates by country](https://datahub.io/core/homicide-rates). It has UN figures from 2003, one row per country, without provinces or cities.

## Caveats

- **Homicide is wider than murder.** Statistics Canada says it "includes Criminal Code offences of murder, manslaughter and infanticide". Its Homicide Survey covered only murder until 1974, so [earlier totals](https://www150.statcan.gc.ca/n1/daily-quotidien/181121/dq181121a-eng.htm) add the other two from police crime statistics. Statistics Canada gives no yearly change for 1974.
- **The year is when police report a homicide, not always when it happened.** The source notes that investigations in British Columbia put 15 earlier deaths into its 2002 total, 7 into 2003, 5 into 2004 and 5 into 2007. Toronto's 2018 total [includes eight victims](https://www150.statcan.gc.ca/n1/daily-quotidien/191127/dq191127a-eng.htm) killed between 2010 and 2017.
- **The 1985 Air India bombing is not included.** Statistics Canada leaves its 329 victims [out of the long-term trend](https://www150.statcan.gc.ca/n1/daily-quotidien/191127/dq191127a-eng.htm). The 1985 figure here is 704.
- **Small places swing wildly.** Nunavut's rate went from 2.5 in 2022 to 16.7 in 2025, on one and seven homicides. Don't rank the territories, Prince Edward Island or small cities on one year.
- **The Northwest Territories change in 1999.** Until 1998 the row includes what is now Nunavut.
- **Past figures get revised.** The count for 2024 was 788 when [first published](https://www150.statcan.gc.ca/n1/daily-quotidien/250722/dq250722a-eng.htm) and is now 797. New population estimates change rates too.
- **City rates change basis in 1986.** Rates for 1981 to 1985 rest on different population figures, so don't compare a city's rate across 1985 and 1986.
- **City areas follow police boundaries,** which don't always match the census ones. New areas join over the years, so "Rest of Canada" covers less. Ottawa and Gatineau are separate rows. For 1983 the cities add up to two homicides fewer than the main table.

The data doesn't show why rates rise or fall.

## Source and licence

Adapted from Statistics Canada, Homicide Survey, Tables [35-10-0068-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=3510006801), [35-10-0069-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=3510006901) and [35-10-0071-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=3510007101), 22 July 2026, retrieved 23 December 2026. This does not constitute an endorsement by Statistics Canada of this product.

Licence: [Statistics Canada Open Licence](https://www.statcan.gc.ca/en/terms-conditions/open-licence). It grants "a worldwide, royalty-free, non-exclusive licence to: use, reproduce, publish, freely distribute, or sell the Information". Adapted versions must carry this notice: "Adapted from Statistics Canada, name of product, reference date. This does not constitute an endorsement by Statistics Canada of this product." DataHub's own work on the tables and this page is CC BY 4.0.

The unaltered files kept in the repository's `archive/` folder: Source: Statistics Canada, Tables 35-10-0068-01, 35-10-0069-01 and 35-10-0071-01, 22 July 2026. Reproduced and distributed on an "as is" basis with the permission of Statistics Canada.

## Upkeep

Living: a [GitHub Actions workflow](https://github.com/datasets/canada-homicides/blob/main/.github/workflows/update.yml) downloads the three tables on 4 August, for the new year, and 4 January, for corrections. The build stops if a year or region is missing, or if provinces, cities or methods don't add up to the totals. By hand: run `scripts/fetch.py`, then `scripts/build.py` (Python 3, standard library only).

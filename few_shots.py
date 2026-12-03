# Few-shot examples for the Eurostat database.
#
# Table names come from TABLE_NAMES in sqlMaker.py: GDP, GERD, Employed,
# Unemployed, Employed_by_Education, Population_by_Education.
# Every table has: geo (code, e.g. 'DE' or 'DE21'), `Geopolitical entity (reporting)`
# (region name), TIME_PERIOD (year, 2019-2024), OBS_VALUE (the measure) and
# region_type ('Country', 'NUTS 1', 'NUTS 2' or 'NUTS 3', derived from the length of geo).
# The Employed, Unemployed and *_by_Education tables also have sex and age;
# the *_by_Education tables also have `International Standard Classification of Education (ISCED 2011)`.
#
# The SQLResult / Answer values are illustrative placeholders, not real data.
# All values must be strings (langchain_helper.py joins them for embedding).

few_shots = [
    {'Question': "What was the GDP of Germany in 2022?",
     'SQLQuery': "SELECT `OBS_VALUE` FROM GDP WHERE `geo` = 'DE' AND `TIME_PERIOD` = 2022",
     'SQLResult': "Result of the SQL query",
     'Answer': "The GDP of Germany in 2022 was the OBS_VALUE returned by the query."},

    {'Question': "Which five NUTS 2 regions had the highest GDP in 2022?",
     'SQLQuery': """SELECT `Geopolitical entity (reporting)`, `OBS_VALUE`
FROM GDP
WHERE `region_type` = 'NUTS 2' AND `TIME_PERIOD` = 2022
ORDER BY `OBS_VALUE` DESC
LIMIT 5""",
     'SQLResult': "Result of the SQL query",
     'Answer': "The five regions with the highest GDP in 2022, with their values, as returned by the query."},

    {'Question': "How did the GDP of Oberbayern change from 2019 to 2024?",
     'SQLQuery': """SELECT `TIME_PERIOD`, `OBS_VALUE`
FROM GDP
WHERE `geo` = 'DE21'
ORDER BY `TIME_PERIOD`""",
     'SQLResult': "Result of the SQL query",
     'Answer': "The GDP of Oberbayern for each year from 2019 to 2024, as returned by the query."},

    {'Question': "Which five NUTS 2 regions in Germany spent the most on research and development in 2021?",
     'SQLQuery': """SELECT `Geopolitical entity (reporting)`, `OBS_VALUE`
FROM GERD
WHERE `geo` LIKE 'DE%' AND `region_type` = 'NUTS 2' AND `TIME_PERIOD` = 2021
ORDER BY `OBS_VALUE` DESC
LIMIT 5""",
     'SQLResult': "Result of the SQL query",
     'Answer': "The five German NUTS 2 regions with the highest GERD in 2021, as returned by the query."},

    {'Question': "Which NUTS 2 regions in France had the most employed persons in 2022, counting both sexes?",
     'SQLQuery': """SELECT `Geopolitical entity (reporting)`, `OBS_VALUE`
FROM Employed
WHERE `geo` LIKE 'FR%' AND `region_type` = 'NUTS 2' AND `TIME_PERIOD` = 2022 AND `sex` = 'T'
ORDER BY `OBS_VALUE` DESC
LIMIT 10""",
     'SQLResult': "Result of the SQL query",
     'Answer': "The French NUTS 2 regions with the most employed persons in 2022, as returned by the query."},

    {'Question': "How many NUTS 2 regions have GDP data for 2022?",
     'SQLQuery': """SELECT COUNT(DISTINCT `geo`)
FROM GDP
WHERE `region_type` = 'NUTS 2' AND `TIME_PERIOD` = 2022""",
     'SQLResult': "Result of the SQL query",
     'Answer': "The number of NUTS 2 regions with GDP data for 2022, as returned by the query."},
]
